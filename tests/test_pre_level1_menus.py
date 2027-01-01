"""Smoke tests for pre-Level 1 flow: Splash -> MainMenu -> Settings/Controls -> StoryState."""

import json
import os
import sys
import pygame as pg
import pytest
from unittest.mock import MagicMock

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

if not pg.get_init():
    pg.init()
if not pg.display.get_surface():
    pg.display.set_mode((1280, 720), pg.NOFRAME)

@pytest.fixture(autouse=True)
def _restore_pygame_display():
    """Keep these UI smoke tests independent of other modules' pygame teardown."""
    if not pg.get_init():
        pg.init()
    if not pg.display.get_init():
        pg.display.init()
    if pg.display.get_surface() is None:
        pg.display.set_mode((1280, 720), pg.NOFRAME)
    yield


from v3x_zulfiqar_gideon import UITheme
from src.game.states.splash_state import SplashState
from src.game.states.main_menu_state import MainMenuState
from src.game.states.settings_state import SettingsState
from src.game.states.controls_state import ControlsState
from src.game.states.story_state import StoryState
from src.game.ui.cinematic_video_player import CinematicVideoPlayer

UITheme.configure_buttons(
    assets={
        "big": ("assets/graphics/UI/PNG/TextBTN_Big.png", "assets/graphics/UI/PNG/TextBTN_Big_Pressed.png"),
        "medium": ("assets/graphics/UI/PNG/TextBTN_Medium.png", "assets/graphics/UI/PNG/TextBTN_Medium_Pressed.png"),
    },
    font_path="assets/font/Abaddon Bold.ttf",
)
UITheme.configure_overlays(
    stone_path="assets/graphics/UI/PNG/UI board Medium  stone.png",
    parchment_path="assets/graphics/UI/PNG/UI board Medium  parchment.png",
    title_font_path="assets/font/Abaddon Bold.ttf",
    body_font_path="assets/font/Abaddon Bold.ttf",
    text_color=(60, 40, 20),
    font_size=24,
    backdrop_alpha=170,
)


def _mock_manager():
    mgr = MagicMock()
    mgr.audio_manager = MagicMock()
    mgr.router = None
    return mgr


def test_splash_state_skip_and_render():
    os.chdir(PROJECT_ROOT)
    mgr = _mock_manager()
    splash = SplashState(mgr)
    splash.next_state = MainMenuState(mgr)
    splash.loading_timer = 0.5
    splash.state = "WAIT"
    splash.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
    assert splash.state == "FADE_OUT"
    surf = pg.Surface((1280, 720))
    splash.draw(surf)


def test_main_menu_buttons_navigation_and_submenus():
    os.chdir(PROJECT_ROOT)
    mgr = _mock_manager()
    menu = MainMenuState(mgr)
    labels = [lbl for lbl, _ in menu._menu_items]
    assert "NEW GAME" in labels
    assert "SETTINGS" in labels
    assert "CONTROLS" in labels
    assert "QUIT" in labels

    # Open Settings and Controls
    menu.open_settings()
    assert mgr.push.called
    pushed_settings = mgr.push.call_args[0][0]
    assert isinstance(pushed_settings, SettingsState)
    pushed_settings.draw(pg.Surface((1280, 720)))

    # Verify Cancel reverts unsaved change, while Save persists
    orig_fps = pushed_settings.current_fps
    pushed_settings._set_value("fps", 30 if orig_fps != 30 else 60)
    pushed_settings._on_cancel()
    assert pushed_settings.current_fps == orig_fps
    pushed_settings._set_value("fps", 30 if orig_fps != 30 else 60)
    pushed_settings._on_save_and_confirm()
    assert pushed_settings.settings.get("fps_cap") == (30 if orig_fps != 30 else 60)
    pushed_settings._set_value("fps", orig_fps)
    pushed_settings.settings.save()

    menu.open_controls()
    pushed_controls = mgr.push.call_args[0][0]
    assert isinstance(pushed_controls, ControlsState)
    pushed_controls.draw(pg.Surface((1280, 720)))
    pushed_controls.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
    assert mgr.pop.called

    # Keyboard wrap & start
    menu.time_entered = -10.0
    menu.selected_index = 0
    menu.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_DOWN))
    assert menu.selected_index == 1
    menu.draw(pg.Surface((1280, 720)))


def test_story_state_video_and_fallback_chapters():
    os.chdir(PROJECT_ROOT)
    mgr = _mock_manager()

    # Fallback chapter mode
    st_text = StoryState(mgr, text="Test chapter text", title="TEST")
    st_text.on_enter()
    st_text.update(0.05)
    st_text.draw(pg.Surface((1280, 720)))
    st_text.on_exit()

    # Intro video when the media codec is available; otherwise the story must
    # fall back cleanly to the chapter presentation.
    st_vid = StoryState(mgr)
    st_vid.on_enter()
    st_vid.update(0.05)
    st_vid.draw(pg.Surface((1280, 720)))
    if st_vid._video_mode:
        st_vid.elapsed = 1.0
        st_vid.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
        # Skipping the intro chains to journey_to_forest (or exits if it
        # cannot be loaded).
        if st_vid._current_video_key == "journey_to_forest":
            assert st_vid.is_exiting is False
            st_vid.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
            assert st_vid.is_exiting is True
        else:
            assert st_vid.is_exiting is True
        assert st_vid._video_mode is True  # Keep the last frame during fade-out.
        st_vid.update(1000.0)
        assert st_vid._video_mode is False
    else:
        assert len(st_vid._chapters) >= 3
        space = pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)
        for _ in range(len(st_vid._chapters) * 2):
            st_vid.handle_event(space)
        assert st_vid.is_exiting is True
    st_vid.on_exit()


def test_cinematic_videos_config_journey_to_forest():
    """journey_to_forest config entry exists with silent=true and pause points."""
    with open("game_data/cinematic_videos.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    entry = data.get("journey_to_forest")
    assert entry is not None, "journey_to_forest entry missing from config"
    assert entry.get("silent") is True, "journey_to_forest must be silent"
    assert entry.get("video", "").endswith("journey_to_forest.mp4")
    pause_points = entry.get("pause_points", [])
    assert len(pause_points) == 3, "expected three pause points"
    assert [p["timestamp"] for p in pause_points] == [3.0, 6.0, 8.0]
    assert all(p["duration"] == 3.0 for p in pause_points)


def test_cinematic_video_player_silent_playback():
    """Silent playback never extracts or plays embedded MP4 audio."""
    player = CinematicVideoPlayer((1280, 720), on_complete=lambda: None)
    assert player.play("assets/video/journey_to_forest.mp4", silent=True) is True
    assert player.is_playing is True
    assert player.is_paused is False
    assert player._audio_channel is None
    assert player._temp_audio_path is None
    player.stop()


def test_cinematic_video_player_pause_points_hold_and_resume():
    """Pause points hold each frame for the configured duration, then resume."""
    player = CinematicVideoPlayer((1280, 720), on_complete=lambda: None)
    pause_points = [
        {"timestamp": 3.0, "duration": 3.0},
        {"timestamp": 6.0, "duration": 3.0},
        {"timestamp": 8.0, "duration": 3.0},
    ]
    assert player.play(
        "assets/video/journey_to_forest.mp4",
        silent=True,
        pause_points=pause_points,
    ) is True

    # Advance to the first pause point (~3 seconds of video).
    reached_pause = False
    for _ in range(30):
        if player.is_paused or player.is_finished:
            reached_pause = True
            break
        player.update(1.0)
    assert reached_pause, "Should reach the 3-second pause point"
    assert player.is_paused is True
    video_time_at_pause = player._video_time

    # Hold less than the full pause duration — still paused.
    player.update(1.0)
    assert player.is_paused is True
    player.update(1.0)
    assert player.is_paused is True

    # Full pause duration elapsed — resumes playback.
    player.update(1.0)
    assert player.is_paused is False

    # No duplicated or skipped frames: video time continued from the pause point.
    assert player._video_time >= video_time_at_pause

    # Advance to the second pause point (~6 seconds).
    reached_second = False
    for _ in range(30):
        if player.is_paused or player.is_finished:
            reached_second = True
            break
        player.update(1.0)
    assert reached_second, "Should reach the 6-second pause point"
    assert player.is_paused is True

    # Resume from the second pause (3 seconds of pause time).
    player.update(1.0)
    player.update(1.0)
    player.update(1.0)
    assert player.is_paused is False

    # Advance to the third pause point (~8 seconds).
    reached_third = False
    for _ in range(30):
        if player.is_paused or player.is_finished:
            reached_third = True
            break
        player.update(1.0)
    assert reached_third, "Should reach the 8-second pause point"
    assert player.is_paused is True

    player.stop()


def test_cinematic_video_player_skip_during_pause():
    """Skipping during a pause fires the completion callback once."""
    calls = []

    def on_complete():
        calls.append(1)

    player = CinematicVideoPlayer((1280, 720), on_complete=on_complete)
    pause_points = [{"timestamp": 3.0, "duration": 3.0}]
    assert player.play(
        "assets/video/journey_to_forest.mp4",
        silent=True,
        pause_points=pause_points,
    ) is True

    # Advance to the pause point.
    for _ in range(30):
        if player.is_paused or player.is_finished:
            break
        player.update(1.0)
    assert player.is_paused is True

    # Skip while paused.
    ev = pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE)
    assert player.handle_event(ev) is True
    assert len(calls) == 1
    assert player.is_finished is True

    player.stop()


def test_story_state_intro_chains_to_journey_to_forest():
    """Intro completion starts journey_to_forest; its completion triggers NEW_GAME."""
    mgr = _mock_manager()
    st = StoryState(mgr)
    st.on_enter()
    if st._video_mode:
        st.elapsed = 1.0
        # Intro completes naturally → chains to journey_to_forest, does not exit.
        st._on_video_complete()
        assert st.is_exiting is False
        assert st._current_video_key == "journey_to_forest"
        assert st._video_player is not None
        assert st._video_player.is_playing
        # Second video completes → NEW_GAME.
        st._on_video_complete()
        assert st.is_exiting is True
    else:
        # Video unavailable — falls back to chapters.
        assert len(st._chapters) >= 3
    st.on_exit()


def test_story_state_skip_intro_chains_not_exits():
    """Skipping the intro starts journey_to_forest without exiting to NEW_GAME."""
    mgr = _mock_manager()
    st = StoryState(mgr)
    st.on_enter()
    if st._video_mode:
        st.elapsed = 1.0
        st.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
        # Skipping intro chains to the second video, does not exit.
        assert st.is_exiting is False
        assert st._current_video_key == "journey_to_forest"
        # Skipping the second video exits to NEW_GAME.
        st.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
        assert st.is_exiting is True
    else:
        assert len(st._chapters) >= 3
    st.on_exit()


def test_story_state_journey_to_forest_missing_falls_back():
    """Missing journey_to_forest video proceeds to NEW_GAME after intro."""
    mgr = _mock_manager()
    st = StoryState(mgr)
    st.on_enter()
    if st._video_mode:
        st.elapsed = 1.0

        orig_load = StoryState._load_cinematic_config

        def broken_config(_self):
            cfg = orig_load(_self)
            cfg["journey_to_forest"] = {
                "video": "assets/video/nonexistent_journey.mp4",
                "audio": None,
                "silent": True,
                "pause_points": [],
            }
            return cfg

        st._load_cinematic_config = lambda: broken_config(st)
        st._on_video_complete()
        assert st.is_exiting is True
        del st._load_cinematic_config
    else:
        assert len(st._chapters) >= 3
    st.on_exit()
