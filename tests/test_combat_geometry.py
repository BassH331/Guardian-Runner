import pygame as pg

from src.game.ai.combat_geometry import horizontal_edge_distance


def test_horizontal_edge_distance_handles_separation_and_overlap():
    left = pg.Rect(10, 20, 30, 40)
    right = pg.Rect(80, 20, 25, 40)
    assert horizontal_edge_distance(left, right) == 40
    assert horizontal_edge_distance(right, left) == 40

    touching = pg.Rect(40, 20, 40, 40)
    overlapping = pg.Rect(35, 20, 40, 40)
    assert horizontal_edge_distance(left, touching) == 0
    assert horizontal_edge_distance(left, overlapping) == 0
