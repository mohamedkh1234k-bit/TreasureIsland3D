"""
graphics_demo.py — F1 Computer Graphics Demo Mode
===================================================
A 2D panel (100 x 75 world, same idea as the stickman project)
where every required algorithm is shown live, drawn with
GL_POINTS from the pixel lists in algorithms.py — never with
built-in line/circle drawing.

Keys 1-9 select a demo, F1 returns to the game:
    1 DDA line            2 Bresenham line      3 Midpoint circle
    4 Midpoint ellipse    5 Flood fill          6 Boundary fill
    7 2D transformations  8 Cohen-Sutherland    9 Projection
       (translation / rotation / scaling / reflection)
"""

import math

from OpenGL.GL import (
    GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST,
    GL_LIGHTING, GL_MODELVIEW, GL_POINTS, GL_PROJECTION,
    glBegin, glClear, glClearColor, glColor3f, glDisable, glEnable,
    glEnd, glLoadIdentity, glLoadMatrixf, glMatrixMode, glPointSize,
    glPopMatrix, glPushMatrix, glVertex2f, glViewport,
)
from OpenGL.GLU import gluOrtho2D

from algorithms import (
    boundary_fill, bresenham_line, circle_boundary, dda_line,
    ellipse_boundary, flood_fill, midpoint_circle, midpoint_ellipse,
    polygon_boundary,
)
from clipping import clip_status, cohen_sutherland_clip
from objects import cuboid, draw_mesh
from projection import (
    as_column_major, look_at, orthographic_matrix, perspective_matrix,
)
from transformations import (
    apply2, mat2_rotate, mat2_scale, mat2_translate, mat_rotate_y,
    to_pixels, transform_mesh,
)
from ui import draw_text

DEMOS = [
    (1, "DDA Line Drawing"),
    (2, "Bresenham Line Drawing"),
    (3, "Midpoint Circle"),
    (4, "Midpoint Ellipse"),
    (5, "Flood Fill"),
    (6, "Boundary Fill"),
    (7, "2D Transformations"),
    (8, "Cohen-Sutherland Clipping"),
    (9, "Projection: Perspective vs Orthographic"),
]

W2D, H2D = 100, 75


def _pts(points, colour, size=6):
    glPointSize(float(size))
    glColor3f(*colour)
    glBegin(GL_POINTS)
    for x, y in points:
        glVertex2f(float(x), float(y))
    glEnd()


def _line(points, colour, size=5):
    _pts(points, colour, size)


class Demo:
    def __init__(self):
        self.selected = 1
        self.time = 0.0

    def select(self, n):
        if 1 <= n <= 9:
            self.selected = n

    def draw(self, width, height):
        """Full-screen 2D demo.  Assumes the caller will swap buffers."""
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_LIGHTING)
        glViewport(0, 0, width, height)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, W2D, 0, H2D)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glClearColor(0.93, 0.94, 0.97, 1.0)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        title = f"CG DEMO {self.selected}/9: {DEMOS[self.selected - 1][1]}"
        draw_text(2, 72, title, (0.1, 0.1, 0.4))
        draw_text(2, 3, "Keys 1-9: select demo    F1: back to game",
                  (0.2, 0.2, 0.2))
        draw_text(2, 68, "1:DDA  2:Bresenham  3:Circle  4:Ellipse  5:Flood  "
                         "6:Boundary  7:2D-Trans  8:Clip  9:Proj",
                  (0.3, 0.3, 0.3))

        getattr(self, f"_demo_{self.selected}")()

    # -- demos ------------------------------------------------------------
    def _demo_1(self):
        pts = dda_line(10, 20, 85, 55)
        _line(pts, (0.85, 0.15, 0.15), 7)
        draw_text(10, 60, "DDA: steps=max(|dx|,|dy|)=75, x+=dx/steps, y+=dy/steps",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Line (10,20) -> (85,55)", (0.1, 0.1, 0.1))

    def _demo_2(self):
        _line(bresenham_line(10, 20, 85, 55), (0.1, 0.3, 0.85), 7)
        _line(bresenham_line(20, 55, 45, 18), (0.1, 0.6, 0.2), 7)
        draw_text(10, 60, "Bresenham: integer decision variable, no floats",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Two slopes: gentle and steep — both work",
                  (0.1, 0.1, 0.1))

    def _demo_3(self):
        _pts(midpoint_circle(50, 35, 16), (0.85, 0.6, 0.05), 7)
        _pts(midpoint_circle(82, 52, 6), (0.85, 0.6, 0.05), 6)
        draw_text(10, 60, "Midpoint circle: d=1-r, 8-way symmetry",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Centre (50,35) r=16 — same maths as a coin outline",
                  (0.1, 0.1, 0.1))

    def _demo_4(self):
        _pts(midpoint_ellipse(50, 35, 28, 14), (0.5, 0.2, 0.7), 7)
        draw_text(10, 60, "Midpoint ellipse: region 1 + region 2, 4-way symmetry",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "rx=28, ry=14", (0.1, 0.1, 0.1))

    def _demo_5(self):
        boundary = polygon_boundary([(30, 18), (70, 18), (70, 52), (30, 52)])
        filled = flood_fill(50, 35, boundary, W2D, H2D)
        _pts(sorted(filled), (0.25, 0.7, 0.3), 8)
        _pts(sorted(boundary), (0.1, 0.1, 0.1), 7)
        draw_text(10, 60, "Flood fill: stack, 4-connected, stops at the boundary",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Seed (50,35) — interior replaced, boundary kept",
                  (0.1, 0.1, 0.1))

    def _demo_6(self):
        boundary = ellipse_boundary(50, 35, 25, 14)
        filled = boundary_fill(50, 35, boundary, set(), W2D, H2D)
        _pts(sorted(filled), (0.2, 0.5, 0.9), 8)
        _pts(sorted(boundary), (0.1, 0.1, 0.1), 7)
        draw_text(10, 60, "Boundary fill: fills until a boundary-coloured pixel",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Same engine as flood fill, different stop rule",
                  (0.1, 0.1, 0.1))

    def _demo_7(self):
        # triangle outline (Bresenham edges) — the matrices are
        # applied to every outline pixel, not just the vertices
        verts = [(40, 20), (58, 20), (49, 38)]
        outline = []
        for i in range(3):
            outline += bresenham_line(*verts[i], *verts[(i + 1) % 3])
        cx, cy = 49, 26
        _pts(outline, (0.1, 0.1, 0.1), 7)
        draw_text(36, 14, "original", (0.1, 0.1, 0.1))
        # translation +28 in x (red)
        moved = to_pixels(apply2(outline, mat2_translate(28, 0)))
        _pts(moved, (0.85, 0.15, 0.15), 7)
        draw_text(66, 14, "translate +28", (0.85, 0.15, 0.15))
        # rotation 45 deg about its centre (blue, upper area)
        rot = to_pixels(apply2(outline, mat2_rotate(45, cx, cy)))
        rot = [(x, y + 18) for x, y in rot]
        _pts(rot, (0.1, 0.3, 0.85), 7)
        draw_text(36, 62, "rotate 45 deg", (0.1, 0.3, 0.85))
        # scaling 0.6 about its centre (green)
        sc = to_pixels(apply2(outline, mat2_scale(0.6, 0.6, cx, cy)))
        sc = [(x + 28, y + 18) for x, y in sc]
        _pts(sc, (0.1, 0.6, 0.2), 7)
        draw_text(66, 62, "scale 0.6", (0.1, 0.6, 0.2))
        draw_text(10, 56, "M = T * R * S  (3x3 homogeneous, applied right to left)",
                  (0.1, 0.1, 0.1))

    def _demo_8(self):
        xmin, ymin, xmax, ymax = 25, 18, 75, 52
        window = polygon_boundary([(xmin, ymin), (xmax, ymin),
                                   (xmax, ymax), (xmin, ymax)])
        _pts(sorted(window), (0.1, 0.6, 0.2), 7)
        lines = [
            ((32, 26), (68, 46)),   # fully inside -> accept
            ((5, 60), (15, 68)),    # fully outside -> reject
            ((5, 30), (95, 44)),    # crossing -> partial
            ((50, 5), (55, 68)),    # crossing vertically -> partial
        ]
        for (x0, y0), (x1, y1) in lines:
            status = clip_status(x0, y0, x1, y1, xmin, ymin, xmax, ymax)
            _line(dda_line(x0, y0, x1, y1), (0.75, 0.75, 0.75), 4)
            clipped = cohen_sutherland_clip(x0, y0, x1, y1,
                                            xmin, ymin, xmax, ymax)
            if clipped:
                colour = (0.1, 0.6, 0.2) if status == "accept" else (0.85, 0.5, 0.05)
                _line(bresenham_line(int(clipped[0]), int(clipped[1]),
                                     int(clipped[2]), int(clipped[3])),
                      colour, 8)
        draw_text(10, 60, "Cohen-Sutherland: region codes, accept / reject / partial",
                  (0.1, 0.1, 0.1))
        draw_text(10, 12, "Grey = original line, green/orange = visible part",
                  (0.1, 0.1, 0.1))

    def _demo_9(self):
        """Two viewports, same rotating cube: left = perspective
        matrix, right = orthographic matrix.  Watch the cube's
        far face: in perspective it shrinks, in ortho it does not."""
        cube = cuboid(0, 0, 0, 2.2, 2.2, 2.2, (0.9, 0.55, 0.2))
        cube = transform_mesh(cube, mat_rotate_y(self.time * 35))
        view = look_at((0, 1.5, 7), (0, 0, 0))
        half_w = 500
        # left: perspective
        glViewport(0, 110, half_w, 480)
        glMatrixMode(GL_PROJECTION)
        glLoadMatrixf(as_column_major(
            perspective_matrix(60, 1.0, 0.1, 100)))
        glMatrixMode(GL_MODELVIEW)
        glLoadMatrixf(as_column_major(view))
        glEnable(GL_DEPTH_TEST)
        draw_mesh(cube)
        # right: orthographic
        glViewport(half_w, 110, half_w, 480)
        glMatrixMode(GL_PROJECTION)
        glLoadMatrixf(as_column_major(
            orthographic_matrix(-3, 3, -3, 3, 0.1, 100)))
        glMatrixMode(GL_MODELVIEW)
        glLoadMatrixf(as_column_major(view))
        draw_mesh(cube)
        # back to full-screen 2D for the labels
        glViewport(0, 0, 1000, 750)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluOrtho2D(0, W2D, 0, H2D)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glDisable(GL_DEPTH_TEST)
        draw_text(8, 60, "PERSPECTIVE", (0.1, 0.1, 0.4))
        draw_text(58, 60, "ORTHOGRAPHIC", (0.1, 0.1, 0.4))
        draw_text(10, 12, "Same cube, same camera — only the projection differs",
                  (0.1, 0.1, 0.1))
