from types import SimpleNamespace
from unittest.mock import MagicMock

import pygame as pg

from src.game.systems.combat_system import CombatSystem


def _make_combat_system():
    system = CombatSystem.__new__(CombatSystem)
    system.game = SimpleNamespace(is_interacting=False)
    return system


def test_enemy_attack_requires_active_hitbox_collision():
    system = _make_combat_system()
    player = MagicMock()
    player.rect = pg.Rect(100, 100, 40, 60)
    player.health = 100

    enemy = MagicMock()
    enemy.state = SimpleNamespace(name="ATTACK")
    enemy.should_deal_damage.return_value = True
    enemy.get_attack_hitbox.return_value = None
    enemy.register_hit.return_value = True

    system._handle_skeleton_attack(player, enemy)

    enemy.register_hit.assert_not_called()
    player.take_damage.assert_not_called()


def test_enemy_attack_does_not_apply_damage_when_hit_already_registered():
    system = _make_combat_system()
    player = MagicMock()
    player.rect = pg.Rect(100, 100, 40, 60)
    player.health = 100

    enemy = MagicMock()
    enemy.state = SimpleNamespace(name="ATTACK")
    enemy.should_deal_damage.return_value = True
    enemy.get_attack_hitbox.return_value = pg.Rect(120, 100, 80, 60)
    enemy.register_hit.return_value = False

    system._handle_skeleton_attack(player, enemy)

    enemy.register_hit.assert_called_once_with(id(player))
    player.take_damage.assert_not_called()


def test_enemy_attack_requires_directional_attack_hitbox_api():
    system = _make_combat_system()
    player = MagicMock()
    player.rect = pg.Rect(100, 100, 40, 60)
    player.health = 100

    enemy = MagicMock()
    enemy.state = SimpleNamespace(name="ATTACK")
    enemy.should_deal_damage.return_value = True
    enemy.register_hit.return_value = True
    # No get_attack_hitbox method: body contact must not become melee damage.
    del enemy.get_attack_hitbox

    system._handle_skeleton_attack(player, enemy)

    player.take_damage.assert_not_called()
