"""Shared geometry helpers for enemy combat spacing."""

from __future__ import annotations

import pygame as pg


def horizontal_edge_distance(first: pg.Rect, second: pg.Rect) -> float:
    """Return the non-negative horizontal gap between two rectangles.

    Overlapping or touching rectangles have a distance of zero. This is the
    common distance metric used for melee initiation, independent of sprite
    widths and animation frame dimensions.
    """
    if first.right < second.left:
        return float(second.left - first.right)
    if second.right < first.left:
        return float(first.left - second.right)
    return 0.0
