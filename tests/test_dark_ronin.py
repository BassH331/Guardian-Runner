from unittest.mock import MagicMock
import pygame as pg

pg.init()
pg.display.set_mode((1280, 720), pg.NOFRAME)

from src.game.entities.dark_ronin import DarkRonin, DarkRoninState
from src.game.ai import AlertLevel


def test_dark_ronin_initialization():
    player_mock = MagicMock()
    player_mock.rect = pg.Rect(800, 540, 40, 60)
    player_mock.sprite = player_mock
    ronin = DarkRonin(500, 600, player_mock)

    assert ronin.health == 35.0
    assert ronin._state == DarkRoninState.IDLE
    assert not ronin.is_invincible
    assert ronin.rect.bottom == ronin.y_ground


def test_dark_ronin_chase_and_attack_state():
    player_mock = MagicMock()
    p_sprite = MagicMock()
    p_sprite.rect = pg.Rect(520, 540, 40, 60)  # Body edges overlap
    player_mock.sprite = p_sprite

    ronin = DarkRonin(500, 600, player_mock)
    ronin.rect = pg.Rect(500, 540, 40, 60)
    ronin.perception.update = lambda *args, **kwargs: AlertLevel.ENGAGED

    # Within melee range -> transition to ATTACK state
    ronin.update(16.67)
    assert ronin._state == DarkRoninState.ATTACK


def test_dark_ronin_dash_strike_trigger():
    player_mock = MagicMock()
    p_sprite = MagicMock()
    p_sprite.rect = pg.Rect(700, 540, 40, 60)  # 160px center distance
    p_sprite.direction = 1
    player_mock.sprite = p_sprite

    ronin = DarkRonin(500, 600, player_mock)
    ronin.rect = pg.Rect(500, 540, 40, 60)
    ronin.perception.update = lambda *args, **kwargs: AlertLevel.ENGAGED
    ronin.update(16.67)

    # Should enter DASH_STRIKE state
    assert ronin._state == DarkRoninState.DASH_STRIKE


def test_dark_ronin_take_damage_and_death():
    player_mock = MagicMock()
    player_mock.rect = pg.Rect(800, 540, 40, 60)
    player_mock.sprite = player_mock
    ronin = DarkRonin(500, 600, player_mock)

    # Take damage (not dead yet)
    damaged = ronin.take_damage(15.0)
    assert damaged
    assert ronin.health == 20.0
    assert ronin._state == DarkRoninState.HURT

    # Fatal damage -> DEATH state
    ronin.take_damage(25.0)
    assert ronin.health == 0.0
    assert ronin._state == DarkRoninState.DEATH



def test_dark_ronin_melee_range_uses_body_edge_gap():
    player_mock = MagicMock()
    player_sprite = MagicMock()
    player_sprite.rect = pg.Rect(590, 540, 40, 60)
    player_mock.sprite = player_sprite

    ronin = DarkRonin(500, 600, player_mock)
    ronin.rect = pg.Rect(500, 540, 40, 60)
    ronin.perception.update = lambda *args, **kwargs: AlertLevel.ENGAGED

    # 50px edge gap, but 90px center distance: the configured melee reach
    # is interpreted as the visible body-to-body gap.
    ronin.update(16.67)
    assert ronin._state == DarkRoninState.ATTACK
