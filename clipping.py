"""
clipping.py — Cohen-Sutherland 2D line clipping (manual)
=========================================================
A clipping window [xmin, xmax] x [ymin, ymax] divides the plane
into 9 regions.  Every endpoint gets a 4-bit region code:

    bit 3 (8): above  (y > ymax)   TOP
    bit 2 (4): below  (y < ymin)   BOTTOM
    bit 1 (2): right  (x > xmax)   RIGHT
    bit 0 (1): left   (x < xmin)   LEFT
    code 0 = inside the window.

Algorithm (Cohen-Sutherland):
    1. code0 == 0 and code1 == 0  -> trivially accept the line.
    2. code0 & code1 != 0         -> both endpoints share an
       outside region -> trivially reject the line.
    3. Otherwise pick an outside endpoint, intersect the line
       with the window edge of that region, replace the endpoint
       with the intersection, and repeat.

Returns the clipped segment (x0, y0, x1, y1) or None.

3D view-frustum clipping (how OpenGL does it — explanation):
OpenGL does NOT run Cohen-Sutherland on 3D lines.  After the
vertex shader, every vertex is in clip space (x, y, z, w).  The
GPU clips each triangle against the six planes of the view
frustum, in clip space, before the perspective divide:
    -w <= x <= w,  -w <= y <= w,  -w <= z <= w.
A triangle crossing a plane is cut and re-triangulated (the
Sutherland-Hodgman algorithm, in 3D, against each plane in
turn).  That is why the near plane (z = -near in eye space)
cuts objects that get too close to the camera, and why the
far plane discards the ocean far away.  The 2D Cohen-Sutherland
above is the same *idea* — region codes + edge intersection —
applied to a 2D window, and it is what the Demo Mode shows.
"""

INSIDE, LEFT, RIGHT, BOTTOM, TOP = 0, 1, 2, 4, 8


def region_code(x, y, xmin, ymin, xmax, ymax):
    code = INSIDE
    if x < xmin:
        code |= LEFT
    elif x > xmax:
        code |= RIGHT
    if y < ymin:
        code |= BOTTOM
    elif y > ymax:
        code |= TOP
    return code


def cohen_sutherland_clip(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    """Clip a 2D line segment to a window.  Returns the visible
    segment (x0, y0, x1, y1) or None if it is fully outside."""
    c0 = region_code(x0, y0, xmin, ymin, xmax, ymax)
    c1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
    while True:
        if c0 == 0 and c1 == 0:
            return (x0, y0, x1, y1)          # trivially accept
        if c0 & c1:
            return None                        # trivially reject
        code = c0 if c0 else c1
        if code & TOP:
            x = x0 + (x1 - x0) * (ymax - y0) / (y1 - y0)
            y = ymax
        elif code & BOTTOM:
            x = x0 + (x1 - x0) * (ymin - y0) / (y1 - y0)
            y = ymin
        elif code & RIGHT:
            y = y0 + (y1 - y0) * (xmax - x0) / (x1 - x0)
            x = xmax
        else:  # LEFT
            y = y0 + (y1 - y0) * (xmin - x0) / (x1 - x0)
            x = xmin
        if code == c0:
            x0, y0, c0 = x, y, region_code(x, y, xmin, ymin, xmax, ymax)
        else:
            x1, y1, c1 = x, y, region_code(x, y, xmin, ymin, xmax, ymax)


def clip_status(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    """Human-readable status for the demo: 'accept', 'reject' or
    'partial' (part of the line is visible)."""
    c0 = region_code(x0, y0, xmin, ymin, xmax, ymax)
    c1 = region_code(x1, y1, xmin, ymin, xmax, ymax)
    if c0 == 0 and c1 == 0:
        return "accept"
    if c0 & c1:
        return "reject"
    return "partial"
