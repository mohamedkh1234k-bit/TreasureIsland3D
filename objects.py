"""
objects.py — Manually defined 3D geometry
===========================================
Every object is a list of triangles:
    [ ((x,y,z), (x,y,z), (x,y,z)), colour ), ... ]
built from vertices written out by hand — no external models,
no loaded files.  OpenGL only renders these triangles
(glBegin(GL_TRIANGLES)) with a per-triangle normal for lighting.

Helpers: cuboid, cylinder, cone, octahedron (rock), terrain grid,
chest (base + hinged lid), coin, gate, tree, player.
"""

import math

from transformations import mat_rotate_x, mat_rotate_y, mat_translate, transform_mesh

# Colours (r, g, b) ------------------------------------------------------
GREEN = (0.25, 0.62, 0.25)
GREEN_DARK = (0.16, 0.45, 0.18)
SAND = (0.85, 0.75, 0.45)
OCEAN = (0.10, 0.35, 0.75)
TRUNK = (0.45, 0.28, 0.12)
ROCK = (0.55, 0.55, 0.58)
WOOD = (0.55, 0.35, 0.15)
WOOD_DARK = (0.40, 0.24, 0.10)
GOLD = (1.00, 0.80, 0.15)
GOLD_DARK = (0.80, 0.60, 0.10)
COIN = (1.00, 0.85, 0.20)
STONE = (0.70, 0.70, 0.72)
SKIN = (0.95, 0.75, 0.55)
SHIRT = (0.20, 0.40, 0.85)
PANTS = (0.25, 0.25, 0.35)


def _tri(a, b, c, colour):
    return ((tuple(a), tuple(b), tuple(c)), colour)


def _quad(a, b, c, d, colour):
    """Two triangles for one rectangular face (a,b,c,d in order)."""
    return [_tri(a, b, c, colour), _tri(a, c, d, colour)]


def cuboid(cx, cy, cz, sx, sy, sz, colour):
    """Axis-aligned box centred at (cx, cy, cz), size (sx, sy, sz).
    6 faces, 12 triangles.  Vertices are written out explicitly."""
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z0, z1 = cz - sz / 2, cz + sz / 2
    v = {
        "000": (x0, y0, z0), "100": (x1, y0, z0),
        "110": (x1, y1, z0), "010": (x0, y1, z0),
        "001": (x0, y0, z1), "101": (x1, y0, z1),
        "111": (x1, y1, z1), "011": (x0, y1, z1),
    }
    tris = []
    tris += _quad(v["001"], v["101"], v["111"], v["011"], colour)  # front +z
    tris += _quad(v["100"], v["000"], v["010"], v["110"], colour)  # back -z
    tris += _quad(v["101"], v["100"], v["110"], v["111"], colour)  # right +x
    tris += _quad(v["000"], v["001"], v["011"], v["010"], colour)  # left -x
    tris += _quad(v["011"], v["111"], v["110"], v["010"], colour)  # top +y
    tris += _quad(v["000"], v["100"], v["101"], v["001"], colour)  # bottom -y
    return tris


def cylinder(cx, cy, cz, radius, height, segments, colour, colour_top=None):
    """Vertical cylinder (axis = Y), centred at (cx, cy, cz).
    Side = segments quads, caps = triangle fans."""
    top = colour_top or colour
    tris = []
    y0, y1 = cy - height / 2, cy + height / 2
    ring0, ring1 = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        ring0.append((cx + radius * math.cos(a), y0, cz + radius * math.sin(a)))
        ring1.append((cx + radius * math.cos(a), y1, cz + radius * math.sin(a)))
    for i in range(segments):
        j = (i + 1) % segments
        tris += _quad(ring0[i], ring0[j], ring1[j], ring1[i], colour)
        tris.append(_tri((cx, y1, cz), ring1[j], ring1[i], top))
        tris.append(_tri((cx, y0, cz), ring0[i], ring0[j], colour))
    return tris


def cone(cx, cy, cz, radius, height, segments, colour):
    """Cone with apex at (cx, cy + height/2, cz), base at cy - height/2."""
    tris = []
    y0, y1 = cy - height / 2, cy + height / 2
    apex = (cx, y1, cz)
    ring = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        ring.append((cx + radius * math.cos(a), y0, cz + radius * math.sin(a)))
    for i in range(segments):
        j = (i + 1) % segments
        tris.append(_tri(apex, ring[j], ring[i], colour))
        tris.append(_tri((cx, y0, cz), ring[i], ring[j], colour))
    return tris


def octahedron(cx, cy, cz, radius, colour):
    """8-triangle low-poly rock: 6 vertices, 8 faces."""
    top = (cx, cy + radius, cz)
    bot = (cx, cy - radius * 0.7, cz)
    ring = [(cx + radius * math.cos(2 * math.pi * i / 4),
             cy, cz + radius * math.sin(2 * math.pi * i / 4))
            for i in range(4)]
    tris = []
    for i in range(4):
        j = (i + 1) % 4
        tris.append(_tri(top, ring[i], ring[j], colour))
        tris.append(_tri(bot, ring[j], ring[i], colour))
    return tris


def terrain_mesh(size=42, step=2.0, height_fn=None):
    """Island terrain: a grid of squares, each split into 2
    triangles.  Colour varies with height (sand at the beach,
    green on top, grey on the underwater slope)."""
    tris = []
    half = size / 2
    n = int(size / step)

    def colour_for(x, z, y):
        if y < -0.3:
            return (0.45, 0.40, 0.30)          # underwater sand
        if y < 0.05:
            return SAND                          # beach ring
        # green, darker in the hollows
        g = 0.55 + 0.15 * y
        return (0.22, min(0.75, g), 0.22)

    for i in range(n):
        for j in range(n):
            x0, x1 = -half + i * step, -half + (i + 1) * step
            z0, z1 = -half + j * step, -half + (j + 1) * step
            p00 = (x0, height_fn(x0, z0), z0)
            p10 = (x1, height_fn(x1, z0), z0)
            p01 = (x0, height_fn(x0, z1), z1)
            p11 = (x1, height_fn(x1, z1), z1)
            c = colour_for((x0 + x1) / 2, (z0 + z1) / 2,
                           (p00[1] + p11[1]) / 2)
            tris.append(_tri(p00, p10, p11, c))
            tris.append(_tri(p00, p11, p01, c))
    return tris


def ocean_mesh(size=120, y=-0.45):
    """One huge flat blue square under the island."""
    h = size / 2
    return _quad((-h, y, -h), (h, y, -h), (h, y, h), (-h, y, h), OCEAN)


# ----------------------------------------------------------------------
# Game objects (built from the primitives above)
# ----------------------------------------------------------------------
def tree_mesh(x, z, ground_y, scale=1.0):
    """Trunk = cylinder, foliage = two cones (custom triangle mesh)."""
    tris = []
    tris += cylinder(x, ground_y + 1.0 * scale, z, 0.28 * scale,
                     2.0 * scale, 8, TRUNK)
    tris += cone(x, ground_y + 3.0 * scale, z, 1.7 * scale,
                 2.6 * scale, 8, GREEN)
    tris += cone(x, ground_y + 4.4 * scale, z, 1.1 * scale,
                 1.8 * scale, 8, GREEN_DARK)
    return tris


def rock_mesh(x, z, ground_y, scale=1.0):
    tris = octahedron(x, ground_y + 0.55 * scale, z, 0.9 * scale, ROCK)
    # squash it a little so it looks like a boulder, not a diamond:
    # scale about the rock's own centre (x, ground_y, z)
    from transformations import mat_scale
    return transform_mesh(tris, mat_rotate_y(30) @
                          mat_scale(1.1, 0.95, 1.0, x, ground_y, z))


def chest_mesh(x, z, ground_y, lid_angle_deg=0.0):
    """Treasure chest.  The lid is built in local coordinates
    around its hinge (the back top edge), rotated by
    lid_angle_deg, then moved to (x, z).  Lid closed = 0 deg,
    fully open = about -110 deg (rotation about the X axis)."""
    # base: box, gold trim on the front
    tris = cuboid(x, ground_y + 0.45, z, 1.7, 0.9, 1.1, WOOD)
    tris += cuboid(x, ground_y + 0.45, z + 0.56, 0.3, 0.5, 0.06, GOLD)
    tris += cuboid(x, ground_y + 0.90, z, 1.74, 0.08, 1.14, GOLD_DARK)
    # Lid, built in local coords around the origin.  Its hinge is
    # the back top edge, local point (0, 0.45, -0.55).  Opening the
    # lid is the classic "rotate about a point" composition:
    #   M = T(hinge_world) * Rx(angle) * T(-hinge_local)
    lid_local = cuboid(0, 0.22, 0.0, 1.7, 0.45, 1.1, WOOD_DARK)
    lid_local += cuboid(0, 0.22, 0.56, 0.3, 0.3, 0.06, GOLD)
    hinge_local = (0, 0.45, -0.55)
    hinge_world = (x, ground_y + 0.95, z - 0.55)
    lid = transform_mesh(
        lid_local,
        mat_translate(*hinge_world)
        @ mat_rotate_x(lid_angle_deg)
        @ mat_translate(-hinge_local[0], -hinge_local[1],
                        -hinge_local[2]))
    tris += lid
    return tris


def coin_mesh(x, z, ground_y, spin_deg=0.0, bob=0.0):
    """A coin standing upright, spinning around the Y axis.
    Built as a thin cylinder (axis Y), tipped onto its edge
    (rotate -90 about X), then spun around Y."""
    local = cylinder(0, 0, 0, 0.5, 0.12, 20, COIN, GOLD)
    m = (mat_translate(x, ground_y + 0.9 + bob, z)
         @ mat_rotate_y(spin_deg)
         @ mat_rotate_x(90))
    return transform_mesh(local, m)


def gate_mesh(x, z, ground_y, open_amount=0.0):
    """Exit gate: two stone pillars + a top beam.  The beam
    slides up / turns green as open_amount goes 0 -> 1."""
    tris = []
    tris += cuboid(x - 2.2, ground_y + 1.6, z, 0.9, 3.2, 0.9, STONE)
    tris += cuboid(x + 2.2, ground_y + 1.6, z, 0.9, 3.2, 0.9, STONE)
    beam_y = ground_y + 3.4 + open_amount * 0.9
    beam_col = (0.85, 0.25, 0.25) if open_amount < 1 else (0.25, 0.85, 0.35)
    tris += cuboid(x, beam_y, z, 5.6, 0.6, 0.9, beam_col)
    tris += cone(x, beam_y + 0.9, z, 0.5, 1.0, 4, GOLD)
    return tris


def player_mesh(x, y, z, facing_deg=0.0, walk_phase=0.0):
    """Low-poly player, built from cuboids in local coords
    (feet at the origin, facing +z), then rotated to face
    facing_deg and translated to (x, y, z).  Legs swing with
    sin(walk_phase); the whole body bobs a little."""
    swing = math.sin(walk_phase) * 0.35
    bob_y = abs(math.sin(walk_phase)) * 0.06
    tris = []
    # legs (swing forward/back around the hip, y = 0.55)
    for side, s in ((-0.16, 1), (0.16, -1)):
        leg = cuboid(side, 0.28, 0, 0.22, 0.55, 0.24, PANTS)
        leg = transform_mesh(
            leg,
            mat_translate(side, 0.55, 0)
            @ mat_rotate_x(math.degrees(s * swing) * 0.6)
            @ mat_translate(-side, -0.55, 0))
        tris += leg
    # body, arms, head
    tris += cuboid(0, 0.95, 0, 0.62, 0.75, 0.36, SHIRT)
    for side in (-0.42, 0.42):
        tris += cuboid(side, 1.0, 0, 0.18, 0.6, 0.2, SHIRT)
    tris += cuboid(0, 1.55, 0, 0.45, 0.42, 0.42, SKIN)
    tris += cuboid(0, 1.82, 0, 0.52, 0.12, 0.48, GOLD_DARK)  # hat
    m = (mat_translate(x, y + bob_y, z)
         @ mat_rotate_y(facing_deg))
    return transform_mesh(tris, m)


# ----------------------------------------------------------------------
# Rendering helper (OpenGL only draws the triangles we built)
# ----------------------------------------------------------------------
def triangle_normal(v0, v1, v2):
    """Face normal = normalize((v1-v0) x (v2-v0)), for lighting."""
    import numpy as np
    a = np.array(v1) - np.array(v0)
    b = np.array(v2) - np.array(v0)
    n = np.cross(a, b)
    length = float(np.linalg.norm(n))
    if length < 1e-9:
        return (0.0, 1.0, 0.0)
    return tuple(n / length)


def draw_mesh(tris):
    """Render a triangle list with per-face normals."""
    from OpenGL.GL import glBegin, glColor3f, glEnd, glNormal3f, glVertex3f, GL_TRIANGLES
    glBegin(GL_TRIANGLES)
    for (v0, v1, v2), colour in tris:
        nx, ny, nz = triangle_normal(v0, v1, v2)
        glNormal3f(nx, ny, nz)
        glColor3f(*colour)
        glVertex3f(*v0)
        glVertex3f(*v1)
        glVertex3f(*v2)
    glEnd()
