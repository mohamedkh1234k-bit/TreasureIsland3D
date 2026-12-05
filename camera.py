"""
camera.py — Third-person camera that follows the player.
The camera sits behind and above the player, at a distance
that depends on its yaw (mouse) and pitch.  The view matrix
is built by hand (projection.look_at) — no gluLookAt.

    yaw = 0   -> camera at (px, py+4, pz+9), looking north (-z)
    forward   = (-sin yaw, 0, -cos yaw)
    eye       = target - forward * distance + (0, height, 0)
    target    = player position + (0, 1.6, 0)   (chest height)

Mouse: moving the mouse right increases yaw (camera orbits
clockwise around the player).  Arrow keys Left/Right do the
same thing, for computers without a mouse.
"""

import math

from projection import look_at


class Camera:
    def __init__(self):
        self.reset()

    def reset(self):
        self.yaw_deg = 0.0
        self.pitch_deg = 14.0     # how far above the player we look down
        self.distance = 9.0
        self.height = 3.2

    def rotate(self, dyaw_deg, dpitch_deg):
        self.yaw_deg = (self.yaw_deg + dyaw_deg) % 360.0
        self.pitch_deg = max(2.0, min(55.0, self.pitch_deg + dpitch_deg))

    def eye_and_target(self, player_x, player_y, player_z):
        yaw = math.radians(self.yaw_deg)
        fx, fz = -math.sin(yaw), -math.cos(yaw)
        target = (player_x, player_y + 1.6, player_z)
        eye = (player_x - fx * self.distance,
               player_y + self.height + math.sin(math.radians(self.pitch_deg)) * 2.0,
               player_z - fz * self.distance)
        return eye, target

    def view_matrix(self, player_x, player_y, player_z):
        eye, target = self.eye_and_target(player_x, player_y, player_z)
        return look_at(eye, target, up=(0.0, 1.0, 0.0))

    def forward_right(self):
        """Camera-relative forward/right unit vectors (XZ plane),
        used by the player movement code."""
        yaw = math.radians(self.yaw_deg)
        forward = (-math.sin(yaw), -math.cos(yaw))
        right = (math.cos(yaw), -math.sin(yaw))
        return forward, right
