"""
Unit tests for BloodZombie AI behavior, attack triggering in close range,
and metadata/telemetry structure tracking.
"""

from unittest.mock import MagicMock
import pygame as pg

from src.game.entities.bloo_zombie import BloodZombie, BloodZombieState
from src.game.ai import SquadTokenManager, SquadCoordinator


def setup_module():
    if not pg.display.get_init():
        pg.init()
        pg.display.set_mode((800, 600))


def test_blood_zombie_metadata_and_telemetry():
    """Verify that get_metadata() and get_telemetry() return rich structured dicts."""
    player_mock = MagicMock()
    player_mock.rect = pg.Rect(500, 300, 40, 60)
    player_mock.is_dead = False
    player_mock.facing_left = False
    player_mock.is_attacking = False
    player_mock.is_recovering = False

    zombie = BloodZombie(x=400, y=300, player=player_mock, tier="boss")
    
    metadata = zombie.get_metadata()
    assert isinstance(metadata, dict)
    assert metadata["entity_type"] == "blood_zombie"
    assert metadata["tier"] == "boss"
    assert "health" in metadata
    assert "position" in metadata
    assert "perception" in metadata
    assert "tactics" in metadata
    assert "combat_stats" in metadata
    assert metadata["combat_stats"]["attack_count"] == 0

    telemetry = zombie.get_telemetry()
    assert telemetry == metadata


def test_blood_zombie_attacks_when_in_range():
    """Verify that when close and in range, BloodZombie triggers an attack instead of walking away."""
    SquadTokenManager.get_instance().clear()

    player_mock = MagicMock()
    player_mock.rect = pg.Rect(420, 240, 40, 60)
    player_mock.is_dead = False
    player_mock.facing_left = False
    player_mock.is_attacking = False
    player_mock.is_recovering = False

    # Spawn zombie right next to player (within attack range)
    zombie = BloodZombie(x=400, y=300, player=player_mock, tier="boss")
    
    # Pre-engage perception with filled reaction timer
    zombie.perception.alert_level = zombie.perception.alert_level.ENGAGED
    zombie.perception._reaction_timer = 0.5

    # Update AI step
    zombie._update_ai(0.016)

    # Zombie should enter ATTACK state and increment attack_count
    assert zombie.state == BloodZombieState.ATTACK
    assert zombie.attack_count == 1
    assert zombie.facing_left == False  # Player is to the right (x=450 vs x=400)


def test_blood_zombie_shield_shatter_mechanic():
    """Verify shield damage absorption, crystal shard shatter particle burst, damage spillover, and recharge."""
    player_mock = MagicMock()
    player_mock.rect = pg.Rect(500, 300, 40, 60)
    player_mock.is_dead = False

    zombie = BloodZombie(x=400, y=300, player=player_mock, tier="boss")
    initial_hp = zombie._health
    initial_shield_hp = zombie._shield_health

    assert initial_shield_hp > 0.0

    # 1. Partial damage absorbed into shield HP
    zombie.take_damage(20.0)
    assert zombie._health == initial_hp
    assert zombie._shield_health == initial_shield_hp - 20.0

    zombie.set_state(BloodZombieState.IDLE, force=True)

    # 2. Damage exceeding shield HP triggers shatter explosion and health spillover
    shatter_damage = zombie._shield_health + 15.0
    zombie.take_damage(shatter_damage)
    assert zombie._shield_health == 0.0
    assert zombie._health == initial_hp - 15.0
    assert len(zombie._shield_shatter_particles) == 32
    assert zombie._shield_recharge_timer > 0.0

    # 3. Simulate recharge completion
    for _ in range(18):
        zombie.set_state(BloodZombieState.IDLE, force=True)
        zombie.update(0.5)

    assert zombie._shield_health == zombie._max_shield_health




def test_blood_zombie_does_not_start_melee_attack_outside_edge_range(monkeypatch):
    """A narrow pair of sprites must not gain reach from center-distance padding."""
    SquadTokenManager.get_instance().clear()
    SquadCoordinator.get_instance().clear()

    player = MagicMock()
    player.rect = pg.Rect(210, 100, 20, 60)
    player.is_dead = False
    player.facing_left = False
    player.is_attacking = False
    player.is_recovering = False

    zombie = BloodZombie(x=110, y=160, player=player, tier="minion")
    zombie.rect = pg.Rect(100, 100, 20, 60)
    zombie._attack_range = 70
    zombie.perception.update = lambda *args, **kwargs: zombie.perception.alert_level.ENGAGED

    # Edge gap is 90px; center gap is 110px. The old +40 center allowance
    # could make this case eligible despite the configured 70px edge range.
    zombie._update_ai(0.016)

    assert zombie.state != BloodZombieState.ATTACK


def test_blood_zombie_attack_hitbox_respects_facing_and_runtime_offset():
    player = MagicMock()
    player.rect = pg.Rect(300, 100, 40, 60)
    zombie = BloodZombie(x=200, y=160, player=player, tier="minion")
    zombie.rect = pg.Rect(200, 100, 80, 60)
    zombie._scaled_hitbox_w = 90
    zombie._scaled_hitbox_h = 100
    zombie._scaled_hitbox_offset_x = 12
    zombie.should_deal_damage = lambda: True

    zombie.facing_left = False
    right_hitbox = zombie.get_attack_hitbox()
    assert right_hitbox == pg.Rect(zombie.rect.right + 12, zombie.rect.centery - 50, 90, 100)

    zombie.facing_left = True
    left_hitbox = zombie.get_attack_hitbox()
    assert left_hitbox == pg.Rect(zombie.rect.left - 90 - 12, zombie.rect.centery - 50, 90, 100)
