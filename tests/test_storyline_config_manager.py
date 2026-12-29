"""
Unit tests for StorylineConfigManager data-driven plugin architecture.
"""
import os
import json
import pytest
from src.game.systems.storyline_config_manager import StorylineConfigManager, CONFIG_PATH


def test_storyline_config_manager_load():
    manager = StorylineConfigManager.get_instance()
    data = manager.data

    assert "relics" in data
    assert "corruption" in data
    assert "boss_hierarchy" in data
    assert "whisperers" in data


def test_relics_config_content():
    manager = StorylineConfigManager.get_instance()
    relics = manager.get_relics()

    canonical_relics = {"the_sight", "the_grasp", "the_veil", "the_heart", "the_crown"}
    assert set(relics) == canonical_relics
    for relic_id in canonical_relics:
        relic = relics[relic_id]
        assert relic["id"] == relic_id
        assert relic["title"]
        assert relic["memory_text"]
        assert relic["lore"]
        assert set(relic["corruption_variants"]) == {"low", "mid", "high"}


def test_corruption_config_values():
    manager = StorylineConfigManager.get_instance()
    corr = manager.get_corruption_config()

    assert corr.get("dash_speed_multiplier") == 1.5
    assert corr.get("damage_multiplier") == 1.5
    assert corr.get("instability_enabled") is True


def test_boss_hierarchy_config():
    manager = StorylineConfigManager.get_instance()
    hierarchy = manager.get_boss_hierarchy()

    assert hierarchy == ["green_monster", "gatekeeper", "necromancer", "fire_wizard", "dark_ronin"]
