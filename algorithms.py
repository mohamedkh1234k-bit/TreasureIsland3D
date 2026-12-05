"""
algorithms.py — 2D drawing algorithms, implemented manually
=============================================================
Every function returns integer pixel coordinates [(x, y), ...].
OpenGL is never used here: it only displays these pixels later
(as GL_POINTS in the Demo Mode, graphics_demo.py).

  1. DDA line
  2. Bresenham line
  3. Midpoint circle  (8-way symmetry)
  4. Midpoint ellipse (2 regions, 4-way symmetry)
  5. Flood fill       (iterative stack, 4-connected)
  6. Boundary fill    (iterative stack, stops at a boundary set)

The maths is explained in README.md, section 5.
"""

# ----------------------------------------------------------------------
# 1) DDA line: steps = max(|dx|, |dy|);  x += dx/steps, y += dy/steps
# ----------------------------------------------------------------------
def dda_line(x0, y0, x1, y1):
    points = []
    dx, dy = x1 - x0, y1 - y0
    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        return [(int(round(x0)), int(round(y0)))]
    x_inc, y_inc = dx / steps, dy / steps
    x, y = float(x0), float(y0)
    for _ in range(steps + 1):
        points.append((int(round(x)), int(round(y))))
        x += x_inc
        y += y_inc
    return points


# ----------------------------------------------------------------------
# 2) Bresenham line — integer arithmetic only.
#    err = dx - dy decides East vs North-East at every step.
# ----------------------------------------------------------------------
def bresenham_line(x0, y0, x1, y1):
    points = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = int(x0), int(y0)
    while True:
        points.append((x, y))
        if x == int(x1) and y == int(y1):
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return points


# ----------------------------------------------------------------------
# 3) Midpoint circle — F(x,y) = x^2 + y^2 - r^2, d starts at 1 - r.
#    One octant is computed, the other seven come from symmetry.
# ----------------------------------------------------------------------
def midpoint_circle(cx, cy, r):
    points = []
    r = int(r)
    x, y = 0, r
    d = 1 - r
    while x <= y:
        for px, py in [(x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)]:
            points.append((cx + px, cy + py))
        if d < 0:                      # midpoint inside -> East
            d += 2 * x + 3
        else:                          # midpoint outside -> South-East
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
    return points


# ----------------------------------------------------------------------
# 4) Midpoint ellipse — F(x,y) = ry^2 x^2 + rx^2 y^2 - rx^2 ry^2
#    Region 1 (slope > -1) and Region 2 (slope < -1), 4-way symmetry.
# ----------------------------------------------------------------------
def midpoint_ellipse(cx, cy, rx, ry):
    points = []
    rx, ry = int(rx), int(ry)
    x, y = 0, ry
    rx2, ry2 = rx * rx, ry * ry

    def _sym(px, py):
        for sx, sy in [(px, py), (-px, py), (px, -py), (-px, -py)]:
            points.append((cx + sx, cy + sy))

    d1 = ry2 - rx2 * ry + 0.25 * rx2
    dx, dy = 2 * ry2 * x, 2 * rx2 * y
    while dx < dy:  # Region 1
        _sym(x, y)
        if d1 < 0:
            x += 1
            dx += 2 * ry2
            d1 += dx + ry2
        else:
            x += 1
            y -= 1
            dx += 2 * ry2
            dy -= 2 * rx2
            d1 += dx - dy + ry2

    d2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:  # Region 2
        _sym(x, y)
        if d2 > 0:
            y -= 1
            dy -= 2 * rx2
            d2 += rx2 - dy
        else:
            y -= 1
            x += 1
            dx += 2 * ry2
            dy -= 2 * rx2
            d2 += dx - dy + rx2
    return points


# ----------------------------------------------------------------------
# Boundaries (sets of pixels) — the input to the fill algorithms.
# ----------------------------------------------------------------------
def polygon_boundary(vertices):
    pts = set()
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        pts.update(bresenham_line(int(x0), int(y0), int(x1), int(y1)))
    return pts


def circle_boundary(cx, cy, r):
    return set(midpoint_circle(cx, cy, r))


def ellipse_boundary(cx, cy, rx, ry):
    return set(midpoint_ellipse(cx, cy, rx, ry))


# ----------------------------------------------------------------------
# 5) Flood fill — fills a region that is NOT the boundary.
#    Iterative stack (no recursion limit), 4-connected.
# ----------------------------------------------------------------------
def flood_fill(seed_x, seed_y, boundary, width, height):
    boundary = set(boundary)
    filled = set()
    stack = [(int(seed_x), int(seed_y))]
    while stack:
        x, y = stack.pop()
        if (x, y) in filled or (x, y) in boundary:
            continue
        if not (0 <= x < width and 0 <= y < height):
            continue
        filled.add((x, y))
        stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    return filled


# ----------------------------------------------------------------------
# 6) Boundary fill — fills until it meets a boundary pixel.
#    Same engine, different stopping condition (the textbook
#    distinction): a pixel is skipped if it is boundary-coloured
#    OR already fill-coloured.
# ----------------------------------------------------------------------
def boundary_fill(seed_x, seed_y, boundary, already_filled, width, height):
    boundary = set(boundary)
    already_filled = set(already_filled)
    filled = set()
    stack = [(int(seed_x), int(seed_y))]
    while stack:
        x, y = stack.pop()
        if (x, y) in filled or (x, y) in boundary or (x, y) in already_filled:
            continue
        if not (0 <= x < width and 0 <= y < height):
            continue
        filled.add((x, y))
        stack.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    return filled
