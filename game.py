"""
game.py — Game state and rules (no OpenGL in here).
=====================================================
The Game owns the world, the player and the camera, and
advances everything by delta time (dt) each frame:

    update(dt, keys):
        1. move the player (WASD, camera-relative)
        2. keep him on the island + push him out of obstacles
        3. collect chests / coins by proximity
        4. animate coin spin + chest lids
        5. win check: all 3 treasures + reach the exit gate

States: 'playing' | 'paused' | 'won'.  R restarts from any
state.  The exit gate stays locked (red beam) until all
three treasures are collected, then it opens (green beam).
"""

import math

from animation import move_towards, spin_angle
from camera import Camera
from collision import clamp_to_island, circles_collide, dist2d, resolve_circle
from player import Player
from world import ISLAND_RADIUS, World

COLLECT_CHEST_DIST = 1.9
COLLECT_COIN_DIST = 1.3
WIN_GATE_DIST = 2.4
LID_OPEN_DEG = -110.0


class Game:
    def __init__(self):
        self.world = World()
        self.player = Player()
        self.camera = Camera()
        self.reset()

    def reset(self):
        self.player.reset()
        self.camera.reset()
        self.state = "playing"          # playing | paused | won
        self.time = 0.0
        self.score = 0
        self.treasures = 0
        self.coins_collected = 0
        self.collected_chests = set()   # indices into world.chests
        self.collected_coins = set()    # indices into world.coins
        self.lid_angles = {i: 0.0 for i in range(len(self.world.chests))}
        self.coin_spin_deg = 0.0
        self.projection_mode = "perspective"   # or "orthographic"

    # -- derived state --------------------------------------------------
    @property
    def gate_open(self):
        return self.treasures >= 3

    @property
    def gate_open_amount(self):
        return 1.0 if self.gate_open else 0.0

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def toggle_projection(self):
        self.projection_mode = ("orthographic" if self.projection_mode == "perspective"
                                else "perspective")

    # -- main update -----------------------------------------------------
    def update(self, dt, keys):
        """keys: a set of lowercase key names, e.g. {'w', 'a'}.
        dt is in seconds.  Does nothing while paused or won
        (except letting the lid/coin animations finish)."""
        self.time += dt
        self.coin_spin_deg = math.degrees(spin_angle(self.time, 2.5))
        for i in self.lid_angles:
            target = LID_OPEN_DEG if i in self.collected_chests else 0.0
            self.lid_angles[i] = move_towards(
                self.lid_angles[i], target, 90.0 * dt)
        if self.state != "playing":
            return

        # --- movement (WASD, camera-relative) ---
        fwd = (1 if "w" in keys else 0) - (1 if "s" in keys else 0)
        rgt = (1 if "d" in keys else 0) - (1 if "a" in keys else 0)
        if fwd or rgt:
            self.player.move(fwd, rgt, dt, self.camera.yaw_deg)

        # --- collision: island boundary, then obstacles ---
        px, pz = clamp_to_island(self.player.x, self.player.z,
                                 0.55, ISLAND_RADIUS)
        self.player.x, self.player.z = px, pz
        for ox, oz, orad in self.world.obstacles(self.collected_chests):
            if circles_collide(self.player.x, self.player.z, 0.55,
                               ox, oz, orad):
                self.player.x, self.player.z = resolve_circle(
                    self.player.x, self.player.z, 0.55, ox, oz, orad)

        # --- collect treasures (proximity) ---
        for i, (cx, cz) in enumerate(self.world.chests):
            if i in self.collected_chests:
                continue
            if dist2d(self.player.x, self.player.z, cx, cz) < COLLECT_CHEST_DIST:
                self.collected_chests.add(i)
                self.treasures += 1
                self.score += 100

        # --- collect coins (optional, +10 each) ---
        for i, (cx, cz) in enumerate(self.world.coins):
            if i in self.collected_coins:
                continue
            if dist2d(self.player.x, self.player.z, cx, cz) < COLLECT_COIN_DIST:
                self.collected_coins.add(i)
                self.coins_collected += 1
                self.score += 10

        # --- win: reach the gate after collecting all 3 ---
        gx, gz = self.world.gate
        if self.gate_open and dist2d(self.player.x, self.player.z, gx, gz) < WIN_GATE_DIST:
            self.state = "won"

    # -- test / demo helpers ---------------------------------------------
    def debug_win(self):
        """Force a win (used by the --win screenshot test): collect
        everything and stand at the gate."""
        self.collected_chests = set(range(len(self.world.chests)))
        self.treasures = 3
        self.score = 300
        self.player.x, self.player.z = self.world.gate
        self.state = "won"
