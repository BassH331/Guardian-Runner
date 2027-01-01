"""
CinematicVideoPlayer — reusable fullscreen MP4 playback component for
in-game cinematics.

Features
--------
* Fullscreen playback with aspect-ratio preservation (letterbox / pillarbox).
* Synchronised audio: embedded MP4 audio (extracted via the FFmpeg executable
  provided by ``imageio_ffmpeg``) or an optional external WAV path.
* Optional silent playback that never extracts, loads or plays embedded audio.
* SPACE / ENTER / ESC to skip.
* Completion callback invoked exactly once (on natural end or skip).
* Clean shutdown of FFmpeg readers, audio channels and temporary files.
* Graceful degradation: missing / invalid video paths fail without raising.
* Optional timestamp-based reading pauses that hold a single frame for a
  configurable duration before resuming.

All video/audio paths are resolved by the caller from
``game_data/cinematic_videos.json``; this component never hardcodes a path.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from typing import Callable, Optional

import pygame as pg

try:
    import imageio_ffmpeg  # type: ignore
except Exception:  # pragma: no cover - dependency is optional at import time
    imageio_ffmpeg = None

# Keys consumed to skip a cinematic.
_SKIP_KEYS = (pg.K_SPACE, pg.K_RETURN, pg.K_ESCAPE)

# Tolerance (seconds) when comparing decoded video time against pause points.
_TIME_EPSILON: float = 1e-6


class CinematicVideoPlayer:
    """Plays a single MP4 cinematic fullscreen, preserving aspect ratio.

    Args:
        screen_size: (width, height) of the target display surface.
        on_complete: Optional callback fired exactly once when playback ends
            naturally or is skipped.
    """

    def __init__(
        self,
        screen_size: tuple[int, int],
        on_complete: Optional[Callable[[], None]] = None,
    ) -> None:
        self.screen_w, self.screen_h = int(screen_size[0]), int(screen_size[1])
        self._on_complete = on_complete
        self._completed = False  # guards the "callback only once" invariant

        # FFmpeg video decoding state.
        self._reader = None
        self._video_size: tuple[int, int] = (1280, 720)
        self._video_fps: float = 24.0
        self._frame_duration: float = 1.0 / 24.0
        self._video_accum: float = 0.0
        self._video_time: float = 0.0  # seconds of video decoded so far
        self._video_surf: Optional[pg.Surface] = None

        # Audio playback state.
        self._audio_channel = None
        self._audio_sound: Optional[pg.mixer.Sound] = None
        self._temp_audio_path: Optional[str] = None

        # Pause / silent playback state.
        self._silent: bool = False
        self._pause_points: list[dict] = []
        self._pause_index: int = 0
        self._paused: bool = False
        self._pause_timer: float = 0.0
        self._pause_duration: float = 0.0

        self.is_playing: bool = False
        self.is_finished: bool = False

    # ── Public API ──────────────────────────────────────────────────────

    @property
    def is_paused(self) -> bool:
        """``True`` when playback is currently held at a reading pause."""
        return self._paused

    def play(
        self,
        video_path: str,
        audio_path: Optional[str] = None,
        silent: bool = False,
        pause_points: Optional[list[dict]] = None,
    ) -> bool:
        """Start decoding and playback.

        Args:
            video_path: Repository-relative path to the MP4 file.
            audio_path: Optional external WAV audio path. Ignored when
                ``silent`` is ``True`` or when no audio is configured.
            silent: When ``True``, no embedded MP4 audio is extracted and no
                external audio is started. Playback proceeds silently.
            pause_points: Optional list of ``{"timestamp": float, "duration":
                float}}`` dicts. Playback pauses at each video timestamp and
                holds the current frame for ``duration`` seconds before
                resuming. Each pause point fires at most once.

        Returns ``True`` when playback began, ``False`` when the video cannot
        be loaded (missing file, bad format, missing dependency, etc.).
        """
        if self.is_playing:
            return False
        if imageio_ffmpeg is None:
            return False
        if not video_path or not os.path.exists(video_path):
            return False

        try:
            reader = imageio_ffmpeg.read_frames(video_path)
            meta = next(reader)
            self._video_size = tuple(meta["size"])  # type: ignore[arg-type]
            self._video_fps = float(meta.get("fps") or 24.0)
            self._frame_duration = 1.0 / max(1.0, self._video_fps)
            self._reader = reader

            first = next(reader, None)
            if first is None:
                self.stop()
                return False
            self._video_surf = self._to_surface(first)
            self._video_accum = 0.0
            self._video_time = 0.0
            self._completed = False
            self.is_finished = False
            self.is_playing = True
            self._silent = silent
            self._pause_points = sorted(
                (
                    p
                    for p in (pause_points or [])
                    if p.get("timestamp") is not None
                ),
                key=lambda p: float(p["timestamp"]),
            )
            self._pause_index = 0
            self._paused = False
            self._pause_timer = 0.0
            self._pause_duration = 0.0

            if not self._silent:
                self._start_audio(audio_path, video_path)
            return True
        except Exception:
            self.stop()
            return False

    def update(self, dt: float) -> None:
        """Advance playback by ``dt``. ``dt`` may be seconds or milliseconds."""
        if not self.is_playing or self.is_finished or self._reader is None:
            return

        dt_sec = dt / 1000.0 if dt > 1.0 else dt

        # While paused, hold the current frame and count down the pause
        # duration. The decoder is not advanced while paused.
        if self._paused:
            self._pause_timer += dt_sec
            if self._pause_timer >= self._pause_duration:
                self._paused = False
                self._pause_timer = 0.0
                self._pause_index += 1
            return

        self._video_accum += dt_sec
        while self._video_accum >= self._frame_duration and not self._paused:
            self._video_accum -= self._frame_duration
            try:
                raw = next(self._reader)
                self._video_surf = self._to_surface(raw)
                self._video_time += self._frame_duration
            except StopIteration:
                self._finish()
                return

            self._check_pause_points()

        # Handle any pause point that lands exactly on the current position
        # without consuming an additional frame.
        self._check_pause_points()

    def draw(self, surface: pg.Surface) -> None:
        """Draw the current (or last) frame fullscreen, preserving aspect ratio.

        The last decoded frame remains visible after playback ends so an exit
        fade can be composited on top; calling :meth:`stop` clears it.
        """
        if self._video_surf is None:
            return
        sw, sh = self._video_surf.get_size()
        if sw <= 0 or sh <= 0:
            return
        dw, dh = surface.get_width(), surface.get_height()
        scale = min(dw / sw, dh / sh)
        new_w = max(1, int(sw * scale))
        new_h = max(1, int(sh * scale))
        scaled = pg.transform.scale(self._video_surf, (new_w, new_h))
        surface.blit(scaled, ((dw - new_w) // 2, (dh - new_h) // 2))

    def handle_event(self, event: pg.event.Event) -> bool:
        """Handle skip input. Returns ``True`` if a skip key was consumed."""
        if not self.is_playing:
            return False
        if (
            event.type == pg.KEYDOWN
            and event.key in _SKIP_KEYS
        ):
            self.skip()
            return True
        return False

    def skip(self) -> None:
        """Skip the current cinematic and fire the completion callback once."""
        self._finish()

    def stop(self) -> None:
        """Stop playback and release all resources without firing the callback."""
        self.is_playing = False
        self.is_finished = False
        self._completed = False
        self._on_complete = None
        self._silent = False
        self._pause_points = []
        self._pause_index = 0
        self._paused = False
        self._pause_timer = 0.0
        self._pause_duration = 0.0
        self._stop_audio()
        self._close_reader()
        self._remove_temp_audio()
        self._reader = None
        self._video_surf = None

    # ── Internal ────────────────────────────────────────────────────────

    def _to_surface(self, raw: bytes) -> pg.Surface:
        surf = pg.image.frombuffer(raw, self._video_size, "RGB")
        if pg.display.get_surface() is not None:
            try:
                surf = surf.convert()
            except Exception:
                pass
        return surf

    def _start_audio(self, audio_path: Optional[str], video_path: str) -> None:
        """Begin playback of external WAV audio or embedded MP4 audio.

        No audio is started when silent playback is enabled.
        """
        if self._silent:
            return  # silent playback: never extract or play audio
        source: Optional[str] = None
        if audio_path and os.path.exists(audio_path):
            source = audio_path
        else:
            source = self._extract_embedded_audio(video_path)

        if source is None or not pg.mixer.get_init():
            return  # silent playback
        try:
            self._audio_sound = pg.mixer.Sound(source)
            self._audio_channel = self._audio_sound.play()
        except Exception:
            self._audio_sound = None
            self._audio_channel = None

    def _extract_embedded_audio(self, video_path: str) -> Optional[str]:
        """Extract embedded MP4 audio to a temporary WAV via FFmpeg.

        Returns the temp WAV path, or ``None`` when extraction fails (e.g. no
        audio stream), in which case playback continues silently.
        """
        if imageio_ffmpeg is None:
            return None
        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
        fd, tmp_path = tempfile.mkstemp(suffix=".wav", prefix="cinematic_audio_", dir="scratch")
        os.close(fd)
        try:
            subprocess.run(
                [
                    ffmpeg_exe,
                    "-y",
                    "-i",
                    video_path,
                    "-vn",
                    "-acodec",
                    "pcm_s16le",
                    "-ar",
                    "44100",
                    "-ac",
                    "2",
                    tmp_path,
                ],
                capture_output=True,
                check=True,
                timeout=30,
            )
            if os.path.exists(tmp_path) and os.path.getsize(tmp_path) > 0:
                self._temp_audio_path = tmp_path
                return tmp_path
        except Exception:
            pass
        try:
            os.remove(tmp_path)
        except Exception:
            pass
        return None

    def _check_pause_points(self) -> None:
        """Pause playback when the decoded video time reaches a pause point.

        Each pause point fires at most once. The current frame (already decoded)
        is held for the configured duration; the decoder is not advanced while
        paused.
        """
        if self._paused or self._pause_index >= len(self._pause_points):
            return
        point = self._pause_points[self._pause_index]
        timestamp = float(point.get("timestamp", 0.0))
        if self._video_time >= timestamp - _TIME_EPSILON:
            self._paused = True
            self._pause_timer = 0.0
            self._pause_duration = float(point.get("duration", 0.0))

    def _finish(self) -> None:
        """Mark playback finished, release resources, fire callback once."""
        if self._completed:
            return
        self._completed = True
        self.is_finished = True
        self.is_playing = False
        self._stop_audio()
        self._close_reader()
        self._remove_temp_audio()
        callback = self._on_complete
        self._on_complete = None
        if callback is not None:
            try:
                callback()
            except Exception:
                pass

    def _stop_audio(self) -> None:
        if self._audio_channel is not None:
            try:
                self._audio_channel.stop()
            except Exception:
                pass
            self._audio_channel = None
        self._audio_sound = None

    def _close_reader(self) -> None:
        if self._reader is not None:
            try:
                self._reader.close()
            except Exception:
                pass
            self._reader = None

    def _remove_temp_audio(self) -> None:
        if self._temp_audio_path and os.path.exists(self._temp_audio_path):
            try:
                os.remove(self._temp_audio_path)
            except Exception:
                pass
        self._temp_audio_path = None
