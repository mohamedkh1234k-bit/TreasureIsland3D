"""
world.py — The island: terrain, ocean, trees, rocks, chests,
coins and the exit gate.  All positions are fixed (hand-placed),
so the game is the same every run and easy to explain.

Layout (x, z), island radius 18, north = -z:
    start (player)   (0, 12)      south beach
    chest 1          (-11, -7)    west
    chest 2          (12, -9)     east
    chest 3          (2, -14)     north, near the gate
    exit gate        (0, -16.5)   north edge
    coins            8, spread around the island
    trees / rocks    scattered, never on a chest or the gate
"""

import math

from objects import (
    chest_mesh, coin_mesh, gate_mesh, ocean_mesh, rock_mesh,
    terrain_mesh, tree_mesh,
)

ISLAND_RADIUS = 18.0
GATE_POS = (0.0, -16.5)
CHEST_POSITIONS = [(-11.0, -7.0), (12.0, -9.0), (2.0, -14.0)]
COIN_POSITIONS = [(-6.0, 0.0), (0.0, 4.0), (6.0, 0.0), (-10.0, 6.0),
                  (10.0, 8.0), (-2.0, -8.0), (8.0, -6.0), (-13.0, -4.0)]
TREE_POSITIONS = [(-7.0, 4.0), (8.0, 6.0), (-14.0, 2.0), (14.0, 3.0),
                  (-4.0, -11.0), (6.0, -13.0), (-13.0, -12.0), (15.0, -13.0)]
ROCK_POSITIONS = [(-5.0, -3.0), (10.0, -4.0), (3.0, 8.0),
                  (-9.0, 9.0), (13.0, 10.0)]


def terrain_height(x, z):
    """Gentle hills on the island, falling away into the ocean
    outside radius 17-19.  The player walks on this height."""
    r = math.hypot(x, z)
    if r > 19.0:
        return -1.2
    # base height 0.45 keeps the island green; the two sine waves
    # only add gentle hills (no fast ripple -> no patchwork)
    h = 0.45 + 0.30 * math.sin(x * 0.30) * math.cos(z * 0.35) \
        + 0.12 * math.sin(x * 0.45 + z * 0.35)
    if r > 17.0:  # beach slope down to the water
        h -= (r - 17.0) * 0.7
    return h


class World:
    def __init__(self):
        # Static meshes, computed once at startup.
        self.terrain = terrain_mesh(42, 2.0, terrain_height)
        self.ocean = ocean_mesh(120, -0.45)
        self.trees = []
        for x, z in TREE_POSITIONS:
            self.trees.append((x, z, tree_mesh(x, z, terrain_height(x, z))))
        self.rocks = []
        for x, z in ROCK_POSITIONS:
            self.rocks.append((x, z, rock_mesh(x, z, terrain_height(x, z))))

        # Game objects (state lives in game.py, meshes rebuilt
        # each frame only for the animated ones: chests, coins).
        self.chests = list(CHEST_POSITIONS)          # (x, z)
        self.coins = list(COIN_POSITIONS)            # (x, z)
        self.gate = GATE_POS

    # -- collision obstacles: (x, z, radius) -------------------------
    def obstacles(self, collected_chests):
        obs = []
        for x, z in TREE_POSITIONS:
            obs.append((x, z, 0.8))
        for x, z in ROCK_POSITIONS:
            obs.append((x, z, 1.0))
        for i, (x, z) in enumerate(self.chests):
            if i not in collected_chests:
                obs.append((x, z, 1.1))
        # gate pillars
        gx, gz = self.gate
        obs.append((gx - 2.2, gz, 0.7))
        obs.append((gx + 2.2, gz, 0.7))
        return obs

    # -- meshes for one frame ----------------------------------------
    def chest_meshes(self, lid_angles):
        return [chest_mesh(x, z, terrain_height(x, z), lid_angles[i])
                for i, (x, z) in enumerate(self.chests)]

    def coin_meshes(self, spin_deg, time_s):
        out = []
        for i, (x, z) in enumerate(self.coins):
            bob = 0.12 * math.sin(time_s * 2.0 + i)
            out.append(coin_mesh(x, z, terrain_height(x, z), spin_deg, bob))
        return out

    def gate_mesh(self, open_amount):
        gx, gz = self.gate
        return gate_mesh(gx, gz, terrain_height(gx, gz), open_amount)
