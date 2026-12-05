"""
projection.py — Projection and view matrices, built manually
=============================================================
How a 3D point becomes a 2D screen pixel:

    clip  =  Projection  *  View  *  Model  *  (x, y, z, 1)
    ndc   =  clip.xyz / clip.w          (perspective divide)
    screen = (ndc.x + 1) / 2 * width,  (1 - ndc.y) / 2 * height

Perspective projection (the game default):
    f = 1 / tan(fov / 2)
    [ f/aspect   0    0                  0        ]
    [   0        f    0                  0        ]
    [   0        0    (far+near)/(near-far)   2*far*near/(near-far) ]
    [   0        0    -1                 0        ]
    The -1 in row 4 makes w = -z_eye, so the divide by w makes
    far objects smaller — that IS perspective.  The third row
    maps eye-space z in [near, far] to NDC z in [-1, 1]; anything
    outside is clipped by the near / far planes.

Orthographic projection (P key):
    [ 2/(r-l)  0        0        -(r+l)/(r-l) ]
    [ 0        2/(t-b)  0        -(t+b)/(t-b) ]
    [ 0        0        -2/(f-n) -(f+n)/(f-n) ]
    [ 0        0        0         1           ]
    w stays 1, so there is no perspective divide and no
    foreshortening: a far cube looks exactly as big as a near one.

View matrix (lookAt, manual): given eye, target and up,
    z_axis = normalize(eye - target)      (camera looks down -z)
    x_axis = normalize(cross(up, z_axis))
    y_axis = cross(z_axis, x_axis)
    View = [x_axis | y_axis | z_axis | -dot(axis, eye)]  (rotation
    part transposed, translation = -axis . eye).

All matrices here are row-major numpy arrays.  OpenGL's
glLoadMatrixf expects column-major, so use as_column_major()
before loading — that is only a memory layout change, not a
different matrix.
"""

import math

import numpy as np


def perspective_matrix(fov_deg, aspect, near, far):
    """Manual perspective projection matrix (row-major 4x4)."""
    f = 1.0 / math.tan(math.radians(fov_deg) / 2.0)
    return np.array([
        [f / aspect, 0, 0, 0],
        [0, f, 0, 0],
        [0, 0, (far + near) / (near - far), 2 * far * near / (near - far)],
        [0, 0, -1, 0],
    ], dtype=float)


def orthographic_matrix(left, right, bottom, top, near, far):
    """Manual orthographic projection matrix (row-major 4x4)."""
    return np.array([
        [2 / (right - left), 0, 0, -(right + left) / (right - left)],
        [0, 2 / (top - bottom), 0, -(top + bottom) / (top - bottom)],
        [0, 0, -2 / (far - near), -(far + near) / (far - near)],
        [0, 0, 0, 1],
    ], dtype=float)


def look_at(eye, target, up=(0.0, 1.0, 0.0)):
    """Manual view matrix (row-major 4x4)."""
    eye = np.array(eye, dtype=float)
    target = np.array(target, dtype=float)
    up = np.array(up, dtype=float)
    z = eye - target
    z = z / np.linalg.norm(z)
    x = np.cross(up, z)
    x = x / np.linalg.norm(x)
    y = np.cross(z, x)
    view = np.eye(4)
    view[0, :3] = x
    view[1, :3] = y
    view[2, :3] = z
    view[0, 3] = -float(np.dot(x, eye))
    view[1, 3] = -float(np.dot(y, eye))
    view[2, 3] = -float(np.dot(z, eye))
    return view


def as_column_major(matrix):
    """Row-major numpy matrix -> flat list in column-major order,
    exactly what glLoadMatrixf expects."""
    return matrix.T.flatten().tolist()


def project_point(point, view, projection):
    """Apply view + projection to a 3D point and return NDC (x, y, z)
    plus the clip-space w.  Pure Python — used by the unit tests
    and by Demo 9 to show what the GPU does."""
    v = np.array([point[0], point[1], point[2], 1.0])
    clip = projection @ view @ v
    w = clip[3]
    if abs(w) < 1e-9:
        return (0.0, 0.0, 0.0, w)
    return (float(clip[0] / w), float(clip[1] / w),
            float(clip[2] / w), float(w))
