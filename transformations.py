"""
transformations.py — 2D and 3D transformations, manual matrices
================================================================
No glTranslatef / glRotatef / glScalef are used for the objects:
every matrix below is built and applied in Python (numpy), and
OpenGL only receives the final vertices.

2D — homogeneous coordinates, 3x3 matrices, point (x, y, 1):
    [x']   [a b tx] [x]
    [y'] = [c d ty] [y]
    [1 ]   [0 0  1] [1]

3D — homogeneous coordinates, 4x4 matrices, point (x, y, z, 1):
    [x']   [ ...  tx] [x]
    [y']   [ ...  ty] [y]
    [z'] = [ ...  tz] [z]
    [1 ]   [0 0 0  1] [1]

Rotation about a point/axis = translate to origin, rotate/scale,
translate back:  M = T(c) * R * T(-c).  Matrices compose right to
left: in  M = T * R * S,  S is applied first.
"""

import math

import numpy as np


# ----------------------------------------------------------------------
# 2D — 3x3
# ----------------------------------------------------------------------
def mat2_translate(tx, ty):
    return np.array([[1, 0, tx],
                     [0, 1, ty],
                     [0, 0, 1]], dtype=float)


def mat2_rotate(angle_deg, cx=0.0, cy=0.0):
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    rot = np.array([[c, -s, 0],
                    [s, c, 0],
                    [0, 0, 1]], dtype=float)
    return mat2_translate(cx, cy) @ rot @ mat2_translate(-cx, -cy)


def mat2_scale(sx, sy, cx=0.0, cy=0.0):
    sc = np.array([[sx, 0, 0],
                   [0, sy, 0],
                   [0, 0, 1]], dtype=float)
    return mat2_translate(cx, cy) @ sc @ mat2_translate(-cx, -cy)


def mat2_reflect(axis="y"):
    """'x': (x,y)->(x,-y) | 'y': (x,y)->(-x,y) | 'origin': (-x,-y)."""
    if axis == "x":
        return np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=float)
    if axis == "y":
        return np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
    return np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], dtype=float)


def apply2(points, matrix):
    """[(x, y), ...] -> [(x, y), ...] (floats)."""
    out = []
    for x, y in points:
        nx, ny, _ = matrix @ np.array([float(x), float(y), 1.0])
        out.append((float(nx), float(ny)))
    return out


def to_pixels(points):
    return [(int(round(x)), int(round(y))) for x, y in points]


def translate2(points, tx, ty):
    return to_pixels(apply2(points, mat2_translate(tx, ty)))


def rotate2(points, angle_deg, cx=0.0, cy=0.0):
    return to_pixels(apply2(points, mat2_rotate(angle_deg, cx, cy)))


def scale2(points, sx, sy, cx=0.0, cy=0.0):
    return to_pixels(apply2(points, mat2_scale(sx, sy, cx, cy)))


def reflect2(points, axis="y", cx=0.0, cy=0.0):
    m = mat2_translate(cx, cy) @ mat2_reflect(axis) @ mat2_translate(-cx, -cy)
    return to_pixels(apply2(points, m))


# ----------------------------------------------------------------------
# 3D — 4x4
# ----------------------------------------------------------------------
def mat_translate(tx, ty, tz):
    return np.array([[1, 0, 0, tx],
                     [0, 1, 0, ty],
                     [0, 0, 1, tz],
                     [0, 0, 0, 1]], dtype=float)


def mat_scale(sx, sy, sz, cx=0.0, cy=0.0, cz=0.0):
    sc = np.array([[sx, 0, 0, 0],
                   [0, sy, 0, 0],
                   [0, 0, sz, 0],
                   [0, 0, 0, 1]], dtype=float)
    return mat_translate(cx, cy, cz) @ sc @ mat_translate(-cx, -cy, -cz)


def mat_rotate_x(angle_deg, cy=0.0, cz=0.0):
    """Rotation about an axis parallel to X through (y=cy, z=cz)."""
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    rot = np.array([[1, 0, 0, 0],
                    [0, c, -s, 0],
                    [0, s, c, 0],
                    [0, 0, 0, 1]], dtype=float)
    return mat_translate(0, cy, cz) @ rot @ mat_translate(0, -cy, -cz)


def mat_rotate_y(angle_deg, cx=0.0, cz=0.0):
    """Rotation about an axis parallel to Y through (x=cx, z=cz)."""
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    rot = np.array([[c, 0, s, 0],
                    [0, 1, 0, 0],
                    [-s, 0, c, 0],
                    [0, 0, 0, 1]], dtype=float)
    return mat_translate(cx, 0, cz) @ rot @ mat_translate(-cx, 0, -cz)


def mat_rotate_z(angle_deg, cx=0.0, cy=0.0):
    """Rotation about an axis parallel to Z through (x=cx, y=cy)."""
    a = math.radians(angle_deg)
    c, s = math.cos(a), math.sin(a)
    rot = np.array([[c, -s, 0, 0],
                    [s, c, 0, 0],
                    [0, 0, 1, 0],
                    [0, 0, 0, 1]], dtype=float)
    return mat_translate(cx, cy, 0) @ rot @ mat_translate(-cx, -cy, 0)


def mat_reflect(axis="y"):
    """Reflect across a coordinate plane through the origin.
    'x': (x,y,z)->(-x,y,z) | 'y': ->(x,-y,z) | 'z': ->(x,y,-z)."""
    d = {"x": (-1, 1, 1), "y": (1, -1, 1), "z": (1, 1, -1)}[axis]
    return np.diag([d[0], d[1], d[2], 1.0])


def apply3(point, matrix):
    """One (x, y, z) -> (x, y, z)."""
    x, y, z, _ = matrix @ np.array([float(point[0]), float(point[1]),
                                    float(point[2]), 1.0])
    return (float(x), float(y), float(z))


def apply3_points(points, matrix):
    return [apply3(p, matrix) for p in points]


def transform_mesh(triangles, matrix):
    """Triangles: [((x,y,z)x3, colour), ...] -> same shape, moved.
    Used for every animated object: player, coins, chest lids."""
    return [((apply3(v0, matrix), apply3(v1, matrix),
              apply3(v2, matrix)), colour)
            for (v0, v1, v2), colour in triangles]
