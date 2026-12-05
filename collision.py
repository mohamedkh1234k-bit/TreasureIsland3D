"""
collision.py — Simple 2D circle collision on the island plane
==============================================================
The island is mostly flat, so collision is done in the XZ
plane: every object is a circle (centre x, z and a radius).
This is the same maths as circle-circle collision in 2D.

    dist = sqrt((x1-x2)^2 + (z1-z2)^2)
    collide  <=>  dist < r1 + r2

Push-out (resolution): if the player is inside an obstacle,
move him out along the line between the centres until the
circles just touch:

    overlap = (r1 + r2) - dist
    player += normalize(player - obstacle) * overlap
"""

import math


def dist2d(x0, z0, x1, z1):
    return math.hypot(x1 - x0, z1 - z0)


def circles_collide(x0, z0, r0, x1, z1, r1):
    """True if two circles overlap (touching counts as colliding
    only when the distance is strictly smaller than r0 + r1)."""
    return dist2d(x0, z0, x1, z1) < r0 + r1


def resolve_circle(px, pz, pr, ox, oz, oradius):
    """Push a player circle out of an obstacle circle.
    Returns the corrected (px, pz).  If the centres coincide,
    push along +x so the result is deterministic."""
    dx, dz = px - ox, pz - oz
    d = math.hypot(dx, dz)
    min_dist = pr + oradius
    if d >= min_dist:
        return px, pz
    if d < 1e-6:
        return ox + min_dist, oz
    push = min_dist - d
    return px + dx / d * push, pz + dz / d * push


def clamp_to_island(px, pz, radius, island_radius):
    """Keep the player on the island: clamp his position to a
    disc of (island_radius - player radius) around the origin."""
    limit = island_radius - radius
    d = math.hypot(px, pz)
    if d <= limit:
        return px, pz
    return px / d * limit, pz / d * limit
