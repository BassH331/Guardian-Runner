"""
Prologue Story State  -  Atmospheric scene with NPC-style dialogue presentation.

Presents the core story premise ("The Root Below") using the established
in-game dialogue aesthetic: dark translucent slate, luminous gold typography,
atmospheric backdrop, multi-beat narrative progression, and pulsing continue prompt.
"""

from __future__ import annotations

import json
import math
import os
from typing import Optional
import pygame as pg

from v3x_zulfiqar_gideon import State, AssetManager
from src.game.ui.animated_dialogue_renderer import AnimatedDialogueRenderer
from src.game.audio.voiceover_manager import VoiceoverManager
from src.game.ui.cinematic_video_player import CinematicVideoPlayer

CINEMATIC_CONFIG_PATH = os.path.join("game_data", "cinematic_videos.json")


class StoryState(State):
    """Atmospheric prologue state displaying the core pitch in NPC-dialogue style."""

    _PROLOGUE_TEXT = (
        "Black sap bleeds from trees along Elderwood's edge, animals flee the deeper trails, "
        "and Dain's adoptive father has vanished without a word. Taking only his ordinary scythe "
        "and the survival skills his father taught him, Dain steps beneath the canopy — unaware "
        "his bloodline holds the key to an ancient prison beneath the Great Tree."
    )

    _PROLOGUE_CHAPTERS = [
        (
            "I. THE DISAPPEARANCE",
            "Dain grew up knowing he was adopted, raised by a father who loved him and "
            "deliberately kept his biological parents' past hidden. Then strange signs stir "
            "around the settlement: animals flee Elderwood in silence, black sap weeps down "
            "living bark, and Dain's father vanishes into the trees.",
        ),
        (
            "II. AN ORDINARY SCYTHE",
            "Dain was never trained to fight demons or fulfil a prophecy. His father taught him "
            "practical survival skills — how to read tracks, recognize danger, and handle an "
            "ordinary scythe in the woods. Now he steps into Elderwood with nothing more than "
            "determination to bring his father home.",
        ),
        (
            "III. THE ROOT BELOW",
            "Beneath the Great Tree at Elderwood's heart waits Andras — bound generations ago "
            "by an ancient civilisation that grew dependent on his gifts. Only a descendant of "
            "that custodian bloodline can release the final binding. Something beneath the "
            "forest has been waiting for Dain to come looking.",
        ),
    ]

    def __init__(
        self,
        manager,
        *args,
        text: Optional[str] = None,
        title: str = "THE ROOT BELOW",
        **kwargs,
    ):
        super().__init__(manager)
        surf = pg.display.get_surface()
        self.width = surf.get_width() if surf else 1280
        self.height = surf.get_height() if surf else 720

        if text is not None:
            self._chapters = [(title, text)]
        else:
            self._chapters = list(self._PROLOGUE_CHAPTERS)

        self._chapter_index: int = 0
        self.title: str = self._chapters[0][0]
        self.story_text: str = self._chapters[0][1]

        # ── Fonts (Clean, crisp, highly legible pixel fonts matching the title) ──
        self.title_font = AssetManager.get_font(
            "assets/font/Abaddon Bold.ttf",
            36,
        )
        self.font = AssetManager.get_font(
            "assets/font/Abaddon Bold.ttf",
            24,
        )
        self.prompt_font = AssetManager.get_font(
            "assets/font/Abaddon Bold.ttf",
            20,
        )

        # ── Background Art & Parallax ─────────────────────────────────────────
        bg_path = "assets/graphics/Pixel-Art-Battlegrounds/PNG/Battleground3/Bright/jungle_bg.png"
        trees_path = "assets/graphics/Pixel-Art-Battlegrounds/PNG/Battleground3/Bright/trees&bushes.png"
        sky_path = "assets/graphics/Pixel-Art-Battlegrounds/PNG/Battleground3/Bright/sky.png"

        self._sky_img: Optional[pg.Surface] = None
        self._bg_img: Optional[pg.Surface] = None
        self._trees_img: Optional[pg.Surface] = None

        try:
            raw_sky = AssetManager.get_texture(sky_path)
            self._sky_img = pg.transform.smoothscale(raw_sky, (self.width, self.height))
        except Exception:
            pass

        try:
            raw_bg = AssetManager.get_texture(bg_path)
            self._bg_img = pg.transform.smoothscale(raw_bg, (self.width, self.height))
        except Exception:
            pass

        try:
            raw_trees = AssetManager.get_texture(trees_path)
            self._trees_img = pg.transform.smoothscale(raw_trees, (self.width, self.height))
        except Exception:
            pass

        # ── Ambient Ember Particles ──────────────────────────────────────────
        self._particles = [
            {
                "x": float((i * 37) % self.width),
                "y": float(self.height - 180 + (i * 13) % 150),
                "speed_x": 12.0 + (i % 5) * 6.0,
                "speed_y": -15.0 - (i % 4) * 8.0,
                "size": 2 + (i % 3),
                "alpha_phase": (i * 0.7),
            }
            for i in range(35)
        ]

        # ── Dialogue Box Dimensions ──────────────────────────────────────────
        self.box_w = min(1160, self.width - 80)
        self.box_h = 280
        self.box_x = (self.width - self.box_w) // 2
        self.box_y = self.height - self.box_h - 35

        # ── Dialogue Box & Typewriter State ──────────────────────────────────
        self.alpha: float = 0.0
        self.fade_speed: float = 300.0
        self.elapsed: float = 0.0
        self.text_progress: float = 0.0
        self.text_speed: float = 52.0
        self.is_text_complete: bool = False
        self.is_exiting: bool = False
        self.exit_alpha: float = 0.0

        self.anim_renderer = AnimatedDialogueRenderer(
            typing_speed=self.text_speed,
            scale_duration=0.12,
            max_scale=1.08,
            theme="default",
        )
        self.anim_renderer.set_text(self.story_text)

        # Word wrap pre-calculation (box_w - 70 padding)
        self._wrapped_lines: list[str] = self._word_wrap(self.story_text, max_width=self.box_w - 70)
        self._black_overlay = pg.Surface((self.width, self.height), pg.SRCALPHA)

        # Voiceover for prologue narration  -  disabled until WAV assets are recorded.
        self._voiceover = VoiceoverManager()

        # Intro video playback (active only when text is None).
        self._allow_video: bool = (text is None)
        self._video_player: Optional[CinematicVideoPlayer] = None
        self._video_mode: bool = False
        # Key of the cinematic currently playing ("intro" or "journey_to_forest").
        self._current_video_key: Optional[str] = None

    def _load_chapter(self, idx: int) -> None:
        """Load the specified prologue chapter into the typewriter renderer."""
        self._chapter_index = max(0, min(idx, len(self._chapters) - 1))
        self.title, self.story_text = self._chapters[self._chapter_index]
        self.text_progress = 0.0
        self.is_text_complete = False
        self.anim_renderer.set_text(self.story_text)
        self._wrapped_lines = self._word_wrap(self.story_text, max_width=self.box_w - 70)
        if hasattr(self.manager, "audio_manager") and self.manager.audio_manager:
            try:
                self.manager.audio_manager.play_sound("magic_sfx", volume=0.25)
            except Exception:
                pass

    def _word_wrap(self, text: str, max_width: int) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        curr = ""
        for w in words:
            test = f"{curr} {w}".strip() if curr else w
            if self.font.size(test)[0] <= max_width:
                curr = test
            else:
                if curr:
                    lines.append(curr)
                curr = w
        if curr:
            lines.append(curr)
        return lines

    # ── Lifecycle ────────────────────────────────────────────────────────────

    def on_enter(self):
        self.alpha = 0.0
        self.elapsed = 0.0
        self._chapter_index = 0
        self.title, self.story_text = self._chapters[0]
        self.text_progress = 0.0
        self.is_text_complete = False
        self.is_exiting = False
        self.exit_alpha = 0.0
        self.anim_renderer.set_text(self.story_text)
        if self._start_intro_video():
            return
        if hasattr(self.manager, "audio_manager") and self.manager.audio_manager:
            self.manager.audio_manager.play_music("background_music", volume=0.45)

    def _load_cinematic_config(self) -> dict:
        """Load video/audio paths from game_data/cinematic_videos.json."""
        try:
            with open(CINEMATIC_CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _start_intro_video(self) -> bool:
        config = self._load_cinematic_config()
        intro = config.get("intro", {}) if isinstance(config, dict) else {}
        video_path = intro.get("video", "assets/video/intro.mp4")
        audio_path = intro.get("audio")
        if not self._allow_video or not video_path or pg.display.get_surface() is None:
            return False
        try:
            self._current_video_key = "intro"
            self._video_player = CinematicVideoPlayer(
                (self.width, self.height),
                on_complete=self._on_video_complete,
            )
            if self._video_player.play(video_path, audio_path):
                self._video_mode = True
                return True
            self._video_player = None
            self._current_video_key = None
            return False
        except Exception as e:
            print(f"[StoryState] Intro video fallback to chapters: {e}")
            self._stop_video_mode()
            return False

    def _start_journey_to_forest(self) -> bool:
        """Start the second cinematic (journey_to_forest) after the intro.

        Returns ``True`` when playback began. When the video cannot be loaded,
        falls through to the normal ``NEW_GAME`` transition.
        """
        config = self._load_cinematic_config()
        entry = config.get("journey_to_forest", {}) if isinstance(config, dict) else {}
        video_path = entry.get("video")
        audio_path = entry.get("audio")
        silent = bool(entry.get("silent", False))
        pause_points = entry.get("pause_points")
        if not video_path or pg.display.get_surface() is None:
            return False
        try:
            self._current_video_key = "journey_to_forest"
            self._video_player = CinematicVideoPlayer(
                (self.width, self.height),
                on_complete=self._on_video_complete,
            )
            if self._video_player.play(
                video_path,
                audio_path,
                silent=silent,
                pause_points=pause_points,
            ):
                self._video_mode = True
                # Play game background music during the journey_to_forest cinematic.
                if hasattr(self.manager, "audio_manager") and self.manager.audio_manager:
                    try:
                        self.manager.audio_manager.play_music("background_music", volume=0.45)
                    except Exception:
                        pass
                return True
            self._video_player = None
            self._current_video_key = None
            return False
        except Exception as e:
            print(f"[StoryState] journey_to_forest fallback to NEW_GAME: {e}")
            self._stop_video_mode()
            return False

    def _on_video_complete(self) -> None:
        """Fired once when the current cinematic video ends or is skipped.

        Chains the intro into journey_to_forest, then transitions to NEW_GAME
        once the second video finishes. Never transitions between the two
        videos.
        """
        if self._current_video_key == "intro":
            if not self._start_journey_to_forest():
                # Second video unavailable — proceed directly to NEW_GAME.
                self.is_exiting = True
        else:
            # journey_to_forest finished — proceed to NEW_GAME.
            self.is_exiting = True

    def _stop_video_mode(self) -> None:
        self._video_mode = False
        if self._video_player is not None:
            self._video_player.stop()
            self._video_player = None
        if hasattr(self.manager, "audio_manager") and self.manager.audio_manager:
            try:
                self.manager.audio_manager.stop_music()
            except Exception:
                pass
        if pg.mixer.get_init():
            try:
                pg.mixer.music.stop()
            except Exception:
                pass

    def on_exit(self):
        self._stop_video_mode()

    # ── Events ───────────────────────────────────────────────────────────────

    def handle_event(self, event: pg.event.Event):
        if self._video_mode:
            skip_pressed = (
                (event.type == pg.KEYDOWN and event.key in (pg.K_RETURN, pg.K_SPACE, pg.K_ESCAPE))
                or (event.type == pg.JOYBUTTONDOWN and event.button in (0, 1, 7))
            )
            if skip_pressed and self.elapsed >= 0.4 and not self.is_exiting:
                if self._video_player is not None:
                    current_key = self._current_video_key
                    self._video_player.skip()
                    # Skipping the intro chains to journey_to_forest via the
                    # completion callback; only exit when the second video is
                    # skipped or finishes.
                    if current_key != "intro":
                        self.is_exiting = True
                else:
                    self.is_exiting = True
            return

        advance_pressed = (
            (event.type == pg.KEYDOWN and event.key in (pg.K_RETURN, pg.K_SPACE, pg.K_e, pg.K_x))
            or (event.type == pg.JOYBUTTONDOWN and event.button in (0, 1, 2, 6, 7))
        )

        if advance_pressed:
            if not self.is_text_complete:
                # First press instantly completes the current chapter's text
                self.anim_renderer.skip_to_end()
                self.text_progress = float(len(self.story_text))
                self.is_text_complete = True
            elif self._chapter_index + 1 < len(self._chapters):
                # Advance to next prologue chapter
                self._load_chapter(self._chapter_index + 1)
            elif not self.is_exiting:
                # Final chapter complete -> transition to cutscene / game
                self.is_exiting = True

    # ── Update ───────────────────────────────────────────────────────────────

    def update(self, dt: float):
        dt_sec = dt / 1000.0 if dt > 0.5 else dt
        self.elapsed += dt_sec

        # Fade in screen
        if self.alpha < 255.0:
            self.alpha = min(255.0, self.alpha + self.fade_speed * dt_sec)

        if self._video_mode:
            if (
                self._video_player is not None
                and self._video_player.is_playing
                and not self.is_exiting
            ):
                self._video_player.update(dt_sec)
            if self.is_exiting:
                self.exit_alpha += 450.0 * dt_sec
                if self.exit_alpha >= 255.0:
                    self._stop_video_mode()
                    self.finish("NEW_GAME")
            return

        # Advance typewriter text
        if not self.is_text_complete:
            self.anim_renderer.update(dt_sec)
            self.text_progress = float(self.anim_renderer.current_char_count)
            if self.anim_renderer.is_complete:
                self.text_progress = float(len(self.story_text))
                self.is_text_complete = True

        # Update ambient embers
        for p in self._particles:
            p["x"] += p["speed_x"] * dt_sec
            p["y"] += p["speed_y"] * dt_sec
            if p["x"] > self.width + 20:
                p["x"] = -20
            if p["y"] < -20:
                p["y"] = float(self.height - 200)

        # Handle exit fade
        if self.is_exiting:
            self.exit_alpha += 450.0 * dt_sec
            if self.exit_alpha >= 255.0:
                self.finish("NEW_GAME")

    # ── Draw ─────────────────────────────────────────────────────────────────

    def draw(self, surface: pg.Surface):
        if self._video_mode and self._video_player is not None:
            surface.fill((0, 0, 0))
            self._video_player.draw(surface)
            if self.elapsed >= 0.8:
                skip_str = "[ SPACE / ESC ] SKIP INTRO"
                s_surf = self.prompt_font.render(skip_str, True, (235, 215, 165))
                pad_box = pg.Surface((s_surf.get_width() + 24, s_surf.get_height() + 12), pg.SRCALPHA)
                pad_box.fill((10, 8, 16, 170))
                bx = self.width - pad_box.get_width() - 24
                by = self.height - pad_box.get_height() - 20
                surface.blit(pad_box, (bx, by))
                surface.blit(s_surf, (bx + 12, by + 6))
            if self.is_exiting and self.exit_alpha > 0.0:
                exit_overlay = pg.Surface((self.width, self.height), pg.SRCALPHA)
                exit_overlay.fill((0, 0, 0, int(min(255.0, self.exit_alpha))))
                surface.blit(exit_overlay, (0, 0))
            return

        surface.fill((12, 10, 20))

        # 1. Background Layers with gentle subtle drift
        drift = math.sin(self.elapsed * 0.3) * 6.0
        if self._sky_img:
            surface.blit(self._sky_img, (0, 0))
        if self._bg_img:
            surface.blit(self._bg_img, (int(drift * 0.5), 0))
        if self._trees_img:
            surface.blit(self._trees_img, (int(drift), 0))

        # Dark atmospheric vignette / gradient over top and bottom
        vignette = pg.Surface((self.width, self.height), pg.SRCALPHA)
        vignette.fill((8, 6, 14, 140))
        surface.blit(vignette, (0, 0))

        # 2. Ambient Glowing Particles (Embers / Fireflies)
        ticks = pg.time.get_ticks()
        for p in self._particles:
            p_pulse = (math.sin(ticks * 0.004 + p["alpha_phase"]) + 1.0) * 0.5
            p_alpha = int(120 + 110 * p_pulse)
            glow_surf = pg.Surface((16, 16), pg.SRCALPHA)
            pg.draw.circle(glow_surf, (255, 180, 40, int(p_alpha * 0.4)), (8, 8), 6)
            pg.draw.circle(glow_surf, (255, 220, 100, p_alpha), (8, 8), p["size"])
            surface.blit(glow_surf, (int(p["x"]) - 8, int(p["y"]) - 8))

        # 3. Bottom NPC-Style Dialogue Box
        box_w = self.box_w
        box_h = self.box_h
        box_x = self.box_x
        box_y = self.box_y

        # Obsidian Dark Slate Background with Gold Border
        box_surf = pg.Surface((box_w, box_h), pg.SRCALPHA)
        box_surf.fill((10, 6, 18, 232))
        pg.draw.rect(
            box_surf,
            (255, 190, 50, 200),
            (0, 0, box_w, box_h),
            width=2,
            border_radius=10,
        )
        pg.draw.rect(
            box_surf,
            (120, 80, 20, 90),
            (4, 4, box_w - 8, box_h - 8),
            width=1,
            border_radius=8,
        )
        surface.blit(box_surf, (box_x, box_y))

        # 4. Title Header Tag & Chapter Counter
        title_y = box_y + 18
        title_x = box_x + 35

        t_shd = self.title_font.render(self.title, True, (0, 0, 0))
        surface.blit(t_shd, (title_x + 2, title_y + 2))
        t_surf = self.title_font.render(self.title, True, (255, 205, 70))
        surface.blit(t_surf, (title_x, title_y))

        if len(self._chapters) > 1:
            chap_str = f"MEMORY {self._chapter_index + 1} / {len(self._chapters)}"
            c_surf = self.prompt_font.render(chap_str, True, (180, 150, 210))
            surface.blit(c_surf, (box_x + box_w - c_surf.get_width() - 35, title_y + 8))

        # 5. Typewriter Story Text
        text_start_y = title_y + 48
        text_rect = pg.Rect(box_x + 35, text_start_y, box_w - 70, box_h - 88)
        self.anim_renderer.render(
            surface=surface,
            font=self.font,
            rect=text_rect,
            color=(245, 235, 215),
            shadow_color=(0, 0, 0),
            align="left",
            line_spacing=6,
        )

        # 6. Pulsing Continue Prompt
        if self.is_text_complete:
            p_pulse = (math.sin(ticks * 0.007) + 1.0) * 0.5
            p_alpha = int(140 + 115 * p_pulse)
            is_last = (self._chapter_index + 1 >= len(self._chapters))
            prompt_str = (
                "[ PRESS SPACE OR ENTER TO AWAKEN ]"
                if is_last
                else "[ PRESS SPACE OR ENTER TO CONTINUE ]"
            )

            p_w = self.prompt_font.size(prompt_str)[0]
            px = box_x + box_w - p_w - 30
            py = box_y + box_h - 36

            p_shd = self.prompt_font.render(prompt_str, True, (0, 0, 0))
            p_shd.set_alpha(int(p_alpha * 0.85))
            surface.blit(p_shd, (px + 2, py + 2))

            p_txt = self.prompt_font.render(prompt_str, True, (255, 215, 90))
            p_txt.set_alpha(p_alpha)
            surface.blit(p_txt, (px, py))

        # 7. Cinematic Fade-In / Exit Transition
        if self.alpha < 255.0:
            fade_overlay = pg.Surface((self.width, self.height), pg.SRCALPHA)
            fade_overlay.fill((0, 0, 0, int(255 - self.alpha)))
            surface.blit(fade_overlay, (0, 0))

        if self.is_exiting and self.exit_alpha > 0.0:
            exit_overlay = pg.Surface((self.width, self.height), pg.SRCALPHA)
            exit_overlay.fill((0, 0, 0, int(min(255.0, self.exit_alpha))))
            surface.blit(exit_overlay, (0, 0))
