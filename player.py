"""
player.py — The player character (position + facing + walk).
The player is a point on the XZ plane with a radius for
collision; his height (y) always follows the terrain.
Movement is camera-relative: W walks in the direction the
camera is looking, A/D strafe left/right.
"""

import math

SPEED = 6.0          # world units per second
RADIUS = 0.55
START_POS = (0.0, 12.0)   # south beach, facing north (-z)


class Player:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x, self.z = START_POS
        self.facing_deg = 0.0      # 0 = facing north (-z)
        self.walk_phase = 0.0
        self.moving = False

    @property
    def pos(self):
        return (self.x, self.z)

    def move(self, forward, right, dt, camera_yaw_deg):
        """forward/right: -1..1 in camera space.  camera_yaw_deg
        is the camera's yaw (W walks where the camera looks).
        Returns True if the player actually moved (drives the
        walk animation)."""
        if forward == 0 and right == 0:
            self.moving = False
            return False
        yaw = math.radians(camera_yaw_deg)
        fx, fz = -math.sin(yaw), -math.cos(yaw)   # forward (-z at yaw 0)
        rx, rz = math.cos(yaw), -math.sin(yaw)   # right (+x at yaw 0)
        dx = fx * forward + rx * right
        dz = fz * forward + rz * right
        length = math.hypot(dx, dz)
        dx, dz = dx / length, dz / length
        self.x += dx * SPEED * dt
        self.z += dz * SPEED * dt
        # face the direction of movement
        self.facing_deg = math.degrees(math.atan2(-dx, -dz))
        self.walk_phase += dt * 9.0
        self.moving = True
        return True

    def y(self, terrain_height):
        """Feet height = terrain height + walk bob."""
        base = terrain_height(self.x, self.z)
        return base + (abs(math.sin(self.walk_phase)) * 0.06
                       if self.moving else 0.0)
