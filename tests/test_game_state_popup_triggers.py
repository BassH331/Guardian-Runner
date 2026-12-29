"""
Regression tests for Root Below scene notifications and Level 1 entity wiring.
These tests validate the current narrative contract rather than retired Pixel Runner lore.
"""
from __future__ import annotations

import json
import os

import pytest
import pygame as pg

from src.game.systems.popup_scene_manager import PopupSceneManager
from src.game.systems.notification_config_manager import THEME_PRESETS
from src.game.systems.whisperer_system import WhispererSystem


SCENE_CONFIG_PATH = "game_data/scene_popups_config.json"
LEVEL_CONFIG_PATH = "game_data/level_1.json"

# IDs looked up directly by GameState. Entity-driven scenes are checked separately.
GAMESTATE_SCENE_IDS = {
    "event_prologue_awakening",
    "event_book_ponder",
    "event_first_encounter",
    "event_first_kill",
    "event_soul_quota_betrayal",
    "event_level_complete",
    "event_demon_time_unlocked",
}


@pytest.fixture(scope="module", autouse=True)
def headless_pygame():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    if not pg.get_init():
        pg.init()
    if not pg.font.get_init():
        pg.font.init()
    if pg.display.get_surface() is None:
        pg.display.set_mode((1280, 720), pg.HIDDEN)
    yield


@pytest.fixture
def scene_data():
    with open(SCENE_CONFIG_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture
def level_data():
    with open(LEVEL_CONFIG_PATH, "r", encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture
def popup_manager():
    PopupSceneManager.reset_instance()
    manager = PopupSceneManager.get_instance()
    assert manager.load_config()
    return manager


def test_all_gamestate_scene_lookups_resolve(scene_data, popup_manager):
    """Every direct GameState scene lookup must have a config entry."""
    configured_ids = {scene.get("id") for scene in scene_data.get("scenes", [])}
    assert GAMESTATE_SCENE_IDS <= configured_ids
    for scene_id in GAMESTATE_SCENE_IDS:
        assert popup_manager.get_popup(scene_id) is not None


def test_scene_schema_and_theme_integrity(scene_data):
    """Every scene has renderable content and a supported theme."""
    scenes = scene_data.get("scenes", [])
    assert scenes
    scene_ids = [scene.get("id") for scene in scenes]
    assert len(scene_ids) == len(set(scene_ids)), "Scene IDs must be unique"

    for scene in scenes:
        assert isinstance(scene.get("title"), str) and scene["title"].strip()
        assert isinstance(scene.get("text"), str) and scene["text"].strip()
        assert isinstance(scene.get("hold"), (int, float)) and scene["hold"] > 0
        assert scene.get("theme") in THEME_PRESETS
        assert isinstance(scene.get("icon"), str) and scene["icon"].strip()
        assert isinstance(scene.get("enabled", True), bool)


def test_prologue_notification_matches_dains_motivation(scene_data, popup_manager):
    """The opening notification must establish the missing-father search."""
    prologue = popup_manager.get_popup("event_prologue_awakening")
    assert prologue is not None
    assert prologue["enabled"] is True
    assert prologue["distance"] == 0
    text = prologue["text"].lower()
    assert "adoptive father" in text
    assert "elderwood" in text
    assert "scythe" in text
    assert "black sap" in text


def test_entity_scenes_match_level_one_world_events(scene_data, level_data, popup_manager):
    """Entity popups must resolve to real Level 1 events at the same distance."""
    level_events = {
        event.get("id"): event
        for event in level_data.get("world_events", [])
        if event.get("id") is not None
    }
    entity_scenes = [
        scene for scene in scene_data.get("scenes", [])
        if scene.get("trigger_type") == "entity"
    ]
    assert entity_scenes, "At least one entity-driven scene must be configured"

    for scene in entity_scenes:
        entity_id = scene.get("entity_id")
        assert entity_id in level_events, f"Scene {scene['id']} references missing entity {entity_id}"
        level_event = level_events[entity_id]
        assert scene.get("distance") == level_event.get("distance"), (
            f"Scene {scene['id']} distance does not match Level 1 entity {entity_id}"
        )
        resolved = popup_manager.get_popup_by_entity(entity_id)
        assert resolved is not None
        assert resolved["id"] == scene["id"]


def test_default_level_pointer_is_valid():
    pointer_path = "game_data/.level_default.json"
    assert os.path.exists(pointer_path)
    with open(pointer_path, "r", encoding="utf-8") as handle:
        pointer = json.load(handle)

    target = pointer.get("last_level")
    assert target == LEVEL_CONFIG_PATH
    assert os.path.exists(target)
    with open(target, "r", encoding="utf-8") as handle:
        level = json.load(handle)
    assert level.get("level_end_distance") == 36000
    assert isinstance(level.get("world_events"), list)


def test_ambient_whisperers_remain_disabled_by_default():
    """Narrative barks stay opt-in until their pacing is deliberately enabled."""
    assert WhispererSystem.ENABLED is False
