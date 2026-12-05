"""Unit tests for Treasure Island 3D — no window needed.
Run:  python test_game.py
"""
import math

import numpy as np

from algorithms import (
    boundary_fill, bresenham_line, dda_line, flood_fill,
    midpoint_circle, midpoint_ellipse, polygon_boundary,
)
from clipping import clip_status, cohen_sutherland_clip, region_code
from collision import circles_collide, clamp_to_island, resolve_circle
from game import Game
from projection import (
    look_at, orthographic_matrix, perspective_matrix, project_point,
)
from transformations import (
    apply2, apply3, mat2_reflect, mat2_rotate, mat2_scale,
    mat2_translate, mat_reflect, mat_rotate_x, mat_rotate_y,
    mat_rotate_z, mat_scale, mat_translate, reflect2, rotate2,
    scale2, translate2,
)
from world import terrain_height


def test_dda():
    assert dda_line(0, 0, 4, 0) == [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]
    assert len(dda_line(0, 0, 3, 3)) == 4


def test_bresenham():
    pts = bresenham_line(0, 0, 5, 2)
    assert pts[0] == (0, 0) and pts[-1] == (5, 2) and len(pts) == 6
    # steep slope also works
    pts = bresenham_line(0, 0, 2, 5)
    assert pts[0] == (0, 0) and pts[-1] == (2, 5) and len(pts) == 6


def test_circle_ellipse():
    pts = midpoint_circle(0, 0, 5)
    assert (5, 0) in pts and (0, 5) in pts
    for x, y in pts:
        assert abs(x * x + y * y - 25) <= 5
    pts = midpoint_ellipse(0, 0, 6, 3)
    assert (6, 0) in pts and (0, 3) in pts


def test_fills():
    boundary = polygon_boundary([(0, 0), (9, 0), (9, 9), (0, 9)])
    assert len(flood_fill(5, 5, boundary, 10, 10)) == 64
    assert len(boundary_fill(5, 5, boundary, set(), 10, 10)) == 64


def test_2d_transforms():
    assert translate2([(1, 2)], 3, 4) == [(4, 6)]
    assert scale2([(2, 3)], 2, 3) == [(4, 9)]
    x, y = rotate2([(1, 0)], 90)[0]
    assert abs(x) < 1e-9 and abs(y - 1) < 1e-9
    assert reflect2([(3, 2)], "y") == [(-3, 2)]
    assert reflect2([(3, 2)], "x") == [(3, -2)]
    # rotation about a point: (2,0) rotated 90 deg about (1,0) -> (1,1)
    assert rotate2([(2, 0)], 90, 1, 0) == [(1, 1)]


def test_3d_transforms():
    assert apply3((1, 2, 3), mat_translate(1, 1, 1)) == (2, 3, 4)
    assert apply3((2, 3, 4), mat_scale(2, 2, 2)) == (4, 6, 8)
    # rotate (1,0,0) 90 deg about Y -> (0,0,-1)
    x, y, z = apply3((1, 0, 0), mat_rotate_y(90))
    assert abs(x) < 1e-9 and abs(y) < 1e-9 and abs(z + 1) < 1e-9
    # rotate (0,1,0) 90 deg about X -> (0,0,1)
    x, y, z = apply3((0, 1, 0), mat_rotate_x(90))
    assert abs(x) < 1e-9 and abs(y) < 1e-9 and abs(z - 1) < 1e-9
    # rotate (1,0,0) 90 deg about Z -> (0,1,0)
    x, y, z = apply3((1, 0, 0), mat_rotate_z(90))
    assert abs(x) < 1e-9 and abs(y - 1) < 1e-9 and abs(z) < 1e-9
    # reflect across the y-plane: y flips sign
    assert apply3((1, 2, 3), mat_reflect("y")) == (1, -2, 3)
    # translate then rotate is not the same as rotate then translate
    m1 = mat_translate(1, 0, 0) @ mat_rotate_y(90)
    m2 = mat_rotate_y(90) @ mat_translate(1, 0, 0)
    assert apply3((0, 0, 0), m1) != apply3((0, 0, 0), m2)


def test_projection():
    view = look_at((0, 0, 5), (0, 0, 0))
    persp = perspective_matrix(60, 1.0, 0.1, 100)
    # a point at the origin, 5 units in front of the camera,
    # projects to the centre of the screen (NDC 0, 0)
    x, y, z, w = project_point((0, 0, 0), view, persp)
    assert abs(x) < 1e-9 and abs(y) < 1e-9 and -1 <= z <= 1
    # a point to the right projects to positive NDC x
    x, _, _, _ = project_point((1, 0, 0), view, persp)
    assert x > 0
    # perspective: a far point and a near point on the same ray
    # land on the same NDC xy (foreshortening is in the divide)
    # orthographic: size does not change with distance
    ortho = orthographic_matrix(-5, 5, -5, 5, 0.1, 100)
    x1, _, _, _ = project_point((2, 0, 0), view, ortho)
    x2, _, _, _ = project_point((2, 0, -10), view, ortho)
    assert abs(x1 - x2) < 1e-9, "ortho must not change size with depth"
    x1, _, _, _ = project_point((2, 0, 0), view, persp)
    x2, _, _, _ = project_point((2, 0, -10), view, persp)
    assert abs(x1 - x2) > 1e-6, "perspective must shrink with depth"


def test_clipping():
    # fully inside -> accept, unchanged
    assert cohen_sutherland_clip(6, 6, 9, 9, 5, 5, 15, 15) == (6, 6, 9, 9)
    # fully outside, same region -> reject
    assert cohen_sutherland_clip(0, 0, 2, 2, 5, 5, 15, 15) is None
    # crossing -> partial, endpoints on the window
    clipped = cohen_sutherland_clip(0, 10, 20, 10, 5, 5, 15, 15)
    assert clipped == (5, 10, 15, 10), clipped
    assert clip_status(0, 10, 20, 10, 5, 5, 15, 15) == "partial"
    assert clip_status(6, 6, 9, 9, 5, 5, 15, 15) == "accept"
    assert clip_status(0, 0, 2, 2, 5, 5, 15, 15) == "reject"
    assert region_code(0, 10, 5, 5, 15, 15) == 1  # LEFT


def test_collision():
    assert circles_collide(0, 0, 1, 1.5, 0, 1)
    assert not circles_collide(0, 0, 1, 3, 0, 1)
    # push-out: player at distance 1 from a radius-1 obstacle
    # (player radius 0.5) must end up 1.5 away
    px, pz = resolve_circle(1, 0, 0.5, 0, 0, 1.0)
    assert abs(math.hypot(px, pz) - 1.5) < 1e-9
    # island clamp
    px, pz = clamp_to_island(30, 0, 0.5, 18)
    assert abs(math.hypot(px, pz) - 17.5) < 1e-9


def test_game_collect_and_win():
    g = Game()
    assert g.state == "playing" and g.treasures == 0
    # walk onto each chest: teleport, then one update collects it
    for i, (cx, cz) in enumerate(g.world.chests):
        g.player.x, g.player.z = cx, cz
        g.update(0.016, set())
        assert i in g.collected_chests, f"chest {i} not collected"
        assert g.treasures == i + 1
    assert g.score == 300
    assert g.gate_open
    # gate still locked before? no — after 3/3 it must open; check
    # the win only happens AT the gate, not at the last chest
    assert g.state == "playing"
    gx, gz = g.world.gate
    g.player.x, g.player.z = gx, gz
    g.update(0.016, set())
    assert g.state == "won"
    # restart restores everything
    g.reset()
    assert g.state == "playing" and g.treasures == 0 and g.score == 0
    assert not g.collected_chests and not g.collected_coins


def test_game_gate_locked():
    g = Game()
    gx, gz = g.world.gate
    g.player.x, g.player.z = gx, gz
    g.update(0.016, set())
    assert g.state == "playing", "gate must stay locked with 0/3 treasures"
    # a coin gives score but does not open the gate
    cx, cz = g.world.coins[0]
    g.player.x, g.player.z = cx, cz
    g.update(0.016, set())
    assert g.coins_collected == 1 and g.score == 10
    assert not g.gate_open


def test_game_pause_and_movement():
    g = Game()
    x0, z0 = g.player.x, g.player.z
    g.update(0.1, {"w"})
    assert (g.player.x, g.player.z) != (x0, z0), "W must move the player"
    g.toggle_pause()
    x1, z1 = g.player.x, g.player.z
    g.update(0.1, {"w"})
    assert (g.player.x, g.player.z) == (x1, z1), "paused game must not move"
    # an obstacle pushes the player out
    ox, oz, _ = g.world.obstacles(set())[0]
    g.state = "playing"
    g.player.x, g.player.z = ox, oz
    g.update(0.016, set())
    assert math.hypot(g.player.x - ox, g.player.z - oz) >= 1.3


def test_terrain():
    assert abs(terrain_height(0, 0)) < 1.0
    assert terrain_height(30, 0) == -1.2  # outside the island: ocean floor


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("All Treasure Island tests passed.")
