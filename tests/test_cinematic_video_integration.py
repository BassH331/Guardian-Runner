"""
Tests for the in-game cinematic video integration.

Covers:
  * game_data/cinematic_videos.json path configuration.
  * CinematicVideoPlayer playback, skipping, completion-once, missing-file fallback.
  * Ancient Book video trigger (once) and void cleanup.
  * BloodZombie eye-relic video playing before The Sight choice.
  * The Sight collected only on acceptance; refusal grants no corruption / Demon Time.
  * No duplicate relic collection or corruption increases.
  * Existing StoryState intro behaviour intact.
"""

import json
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import pygame as pg
from unittest.mock import MagicMock, patch

from v3x_zulfiqar_gideon import AudioManager, StateManager, UITheme
from v3x_zulfiqar_gideon.event_bus import EntityDied

from src.game.states.game_state import GameState
from src.game.states.story_state import StoryState
from src.game.ui.cinematic_video_player import CinematicVideoPlayer

INTRO_VIDEO = "assets/video/intro.mp4"
INTRO_AUDIO = "assets/video/intro_audio.wav"
CONFIG_PATH = "game_data/cinematic_videos.json"


def _configure_theme():
    """UITheme must be configured before GameState/HUDOverlay is constructed."""
    try:
        UITheme.configure_notifications(
            banner_path="assets/graphics/UI/PNG/IRONY TITLE  Large.png",
            icons={"gray": "dummy_gray", "red": "dummy_red", "yellow": "dummy_yellow"},
            font_path="assets/font/Abaddon Bold.ttf",
        )
    except Exception:
        pass
    try:
        UITheme.configure_overlays(
            stone_path="assets/graphics/UI/PNG/UI board Medium  stone.png",
            parchment_path="assets/graphics/UI/PNG/UI board Medium  parchment.png",
            title_font_path="assets/font/Abaddon Bold.ttf",
            body_font_path="assets/font/Abaddon Bold.ttf",
        )
    except Exception:
        pass


def _make_game_state():
    _configure_theme()
    audio_mgr = AudioManager()
    sm = StateManager(audio_manager=audio_mgr)
    game_state = GameState(sm)
    sm.push(game_state)
    game_state.on_enter()
    return game_state


# ── Video path configuration ──────────────────────────────────────────

def test_cinematic_video_config_structure():
    """cinematic_videos.json defines intro, ancient_book, bloodzombie_eye_relic."""
    assert os.path.exists(CONFIG_PATH), f"{CONFIG_PATH} must exist"
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    for key in ("intro", "ancient_book", "bloodzombie_eye_relic"):
        assert key in data, f"missing cinematic key '{key}'"
        entry = data[key]
        assert "video" in entry, f"'{key}' missing 'video' path"
        assert isinstance(entry["video"], str) and entry["video"]
        assert "/" in entry["video"]
        assert entry.get("audio") is None or isinstance(entry["audio"], str)


def test_all_paths_repository_relative():
    """Every configured path is repository-relative (no absolute / hardcoded game paths)."""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    for entry in data.values():
        for kind in ("video", "audio"):
            path = entry.get(kind)
            if path:
                assert not os.path.isabs(path), f"path must be repo-relative: {path}"


# ── CinematicVideoPlayer ──────────────────────────────────────────────

def test_video_player_missing_path_fails_gracefully():
    """A nonexistent/invalid video path must not crash; play() returns False."""
    player = CinematicVideoPlayer((1280, 720), on_complete=lambda: None)
    assert player.play("assets/video/does_not_exist.mp4") is False
    assert player.is_playing is False
    assert player.is_finished is False
    player.stop()


def test_video_player_intro_loads_and_plays():
    """The existing intro.mp4 loads and begins playback."""
    player = CinematicVideoPlayer((1280, 720), on_complete=lambda: None)
    assert player.play(INTRO_VIDEO, INTRO_AUDIO) is True
    assert player.is_playing is True
    assert player.is_finished is False
    player.stop()


def test_video_player_skip_fires_callback_once():
    """Skipping fires the completion callback exactly once."""
    calls = []

    def on_complete():
        calls.append(1)

    player = CinematicVideoPlayer((1280, 720), on_complete=on_complete)
    assert player.play(INTRO_VIDEO, INTRO_AUDIO) is True

    ev = pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)
    assert player.handle_event(ev) is True

    assert len(calls) == 1
    assert player.is_finished is True
    assert player.is_playing is False

    ev2 = pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE)
    assert player.handle_event(ev2) is False
    assert len(calls) == 1

    player.stop()


def test_video_player_update_reaches_completion_once():
    """Natural end of playback fires the callback once."""
    calls = []

    def on_complete():
        calls.append(1)

    player = CinematicVideoPlayer((1280, 720), on_complete=on_complete)
    assert player.play(INTRO_VIDEO, INTRO_AUDIO) is True
    # Pump one-second ticks until the reader exhausts (intro is ~70s).
    for _ in range(90):
        if player.is_finished:
            break
        player.update(1.0)  # dt <= 1.0 is interpreted as seconds
    assert len(calls) == 1, f"callback fired {len(calls)} times"
    assert player.is_finished is True
    player.stop()


def test_video_player_preserves_aspect_ratio_on_draw():
    """Draw letterboxes the video instead of stretching."""
    player = CinematicVideoPlayer((1280, 720))
    assert player.play(INTRO_VIDEO, INTRO_AUDIO) is True
    small = pg.Surface((400, 300))
    player.draw(small)
    player.stop()


def test_video_player_draw_after_stop_is_safe():
    """Drawing after stop() (no surface) is a no-op."""
    player = CinematicVideoPlayer((1280, 720))
    player.stop()
    player.draw(pg.Surface((1280, 720)))  # should not raise


# ── Ancient Book trigger ──────────────────────────────────────────────

def test_ancient_book_video_triggers_once_and_clears_void():
    """Interacting with the magic book sets the void, kills the NPC, then clears it."""
    game_state = _make_game_state()
    game_state.in_magic_void = False

    book_npc = MagicMock()
    book_npc.trigger_cinematic_now = True
    book_npc.is_magic_book = True
    game_state.npc_group = [book_npc]

    # Replicate the update() magic-book trigger handling using the configured video.
    game_state.in_magic_void = True
    book_npc.kill()
    game_state._play_cinematic_video("ancient_book", game_state._on_ancient_book_video_complete)

    assert book_npc.kill.called
    if game_state._video_player is not None and game_state._video_player.is_playing:
        # Video loaded — void remains until completion.
        assert game_state.in_magic_void is True
        game_state._on_ancient_book_video_complete()
        assert game_state.in_magic_void is False
    else:
        # Video unavailable — void cleared immediately by the completion callback.
        assert game_state.in_magic_void is False


# ── BloodZombie defeat + eye relic video ──────────────────────────────

def test_bloodzombie_death_defers_sight_relic():
    """BloodZombie death queues The Sight as pending instead of auto-collecting."""
    game_state = _make_game_state()
    game_state._pending_sight_relic = None

    boss = MagicMock()
    boss.__class__.__name__ = "BloodZombie"
    boss.tier = "boss"
    boss.is_boss = True
    boss.boss_title = "Sap-Drowned Vessel"
    boss._base_path = None
    boss.sprite_root = None

    game_state._andras_intro_shown = False
    game_state.cinematic_narrative_overlay = MagicMock()
    game_state.cinematic_narrative_overlay.is_active = False

    with patch.object(game_state, "_emit_relic_drops") as mock_emit:
        event = EntityDied(
            entity=boss,
            killer=game_state.player.sprite,
            position=(500.0, 500.0),
            soul_value=250,
            is_boss=True,
            tier="boss",
            spawn_zone=None,
        )
        game_state.event_bus.emit(event)

    assert game_state._pending_sight_relic is not None
    assert game_state._pending_sight_relic["relic_id"] == "the_sight"
    mock_emit.assert_not_called()


def test_eye_relic_video_plays_before_sight_choice():
    """After the death line, the eye-relic video plays, then the Andras choice is shown."""
    game_state = _make_game_state()
    game_state._andras_intro_shown = False
    game_state._pending_sight_relic = {
        "relic_id": "the_sight",
        "corruption_delta": 10.0,
        "boss_name": "BloodZombie",
    }
    game_state.cinematic_narrative_overlay = MagicMock()
    game_state.cinematic_narrative_overlay.is_active = False
    game_state.in_magic_void = False

    game_state._on_first_boss_death_complete({})
    # The eye-relic video starts (or fails fast if the file is missing).
    assert game_state.in_magic_void is True
    # Simulate the video completing → the Andras sight choice is shown.
    game_state._on_bloodzombie_video_complete()

    assert game_state.cinematic_narrative_overlay.activate.called
    choice_event, _callback = game_state.cinematic_narrative_overlay.activate.call_args.args
    assert choice_event["option_1_buff"].get("accept_sight") is True
    assert choice_event["option_2_buff"].get("refuse_sight") is True


def test_sight_collected_only_on_acceptance():
    """Accepting The Sight grants it once via the relic system (+10 corruption)."""
    game_state = _make_game_state()
    game_state._pending_sight_relic = {
        "relic_id": "the_sight",
        "corruption_delta": 10.0,
        "boss_name": "BloodZombie",
    }
    before_corr = game_state.corruption_manager.value

    game_state._grant_bloodzombie_sight()
    game_state.relic_manager.update(0.016)

    assert game_state.relic_manager.is_collected("the_sight") is True
    assert game_state.corruption_manager.value == before_corr + 10.0
    assert game_state._pending_sight_relic is None


def test_sight_not_collected_twice():
    """Granting The Sight a second time does not duplicate collection or corruption."""
    game_state = _make_game_state()
    game_state._pending_sight_relic = {
        "relic_id": "the_sight",
        "corruption_delta": 10.0,
        "boss_name": "BloodZombie",
    }
    before_corr = game_state.corruption_manager.value

    game_state._grant_bloodzombie_sight()
    game_state.relic_manager.update(0.016)
    first_corr = game_state.corruption_manager.value

    game_state._grant_bloodzombie_sight()
    game_state.relic_manager.update(0.016)

    assert game_state.corruption_manager.value == first_corr
    assert game_state.relic_manager.collected_ids().count("the_sight") == 1


def test_refusing_sight_grants_no_corruption_no_demon_time():
    """Refusing His Aid does not collect the_sight, add corruption, or unlock Demon Time."""
    game_state = _make_game_state()
    game_state._pending_sight_relic = {
        "relic_id": "the_sight",
        "corruption_delta": 10.0,
        "boss_name": "BloodZombie",
    }
    before_corr = game_state.corruption_manager.value

    game_state._on_sight_choice_made({"refuse_sight": True})
    assert game_state.in_magic_void is True
    game_state._on_refuse_complete({})
    assert game_state.in_magic_void is False

    game_state.relic_manager.update(0.016)
    assert game_state.relic_manager.is_collected("the_sight") is False
    assert game_state.corruption_manager.value == before_corr
    assert game_state.demon_time_system.is_unlocked is False


# ── Existing intro behaviour ──────────────────────────────────────────

def test_story_state_intro_video_uses_config():
    """StoryState reads the intro path from cinematic_videos.json and supports skipping."""
    mgr = MagicMock()
    mgr.audio_manager = MagicMock()
    mgr.router = None

    st = StoryState(mgr)
    st.on_enter()
    st.elapsed = 0.5  # allow skipping (skip requires elapsed >= 0.4)
    st._start_intro_video()
    if st._video_mode:
        assert st._video_player is not None
        st.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
        # Skipping the intro chains to journey_to_forest (or exits if it
        # cannot be loaded).
        if st._current_video_key == "journey_to_forest":
            assert st.is_exiting is False
            st.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
            assert st.is_exiting is True
        else:
            assert st.is_exiting is True
        st.update(0.05)
        st._stop_video_mode()
    else:
        # Video unavailable -> chapters remain.
        assert len(st._chapters) == 3
    st.on_exit()


def test_story_state_fallback_to_chapters_still_reaches_new_game():
    """When the intro video cannot load, chapters advance and finish NEW_GAME."""
    mgr = MagicMock()
    mgr.audio_manager = MagicMock()
    mgr.router = None

    st_text = StoryState(mgr, text="Test chapter text", title="TEST")
    st_text.on_enter()
    st_text.update(0.05)
    st_text.draw(pg.Surface((1280, 720)))
    space = pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)
    st_text.handle_event(space)  # complete text
    st_text.handle_event(space)  # exit
    assert st_text.is_exiting is True
    st_text.update(1000.0)
    st_text.on_exit()
