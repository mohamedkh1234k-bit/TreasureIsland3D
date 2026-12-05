# Treasure Island 3D — Python & OpenGL

**A complete, beginner-friendly 3D treasure-hunt game for a
university Computer Graphics course — and a live demonstration
of every algorithm it is built on.**

You explore a small 3D island, collect **3 treasure chests**,
pick up optional **coins**, and reach the **exit gate** — which
stays locked until all three treasures are found. Press **F1**
any time to open the **CG Demo Mode**, where the same algorithms
that build the game are drawn and explained one by one.

> **The point is the maths, not just the picture.** Every
> algorithm is implemented by hand in Python. OpenGL only
> renders triangles, vertices and pixels, and provides lighting
> and depth testing. No Unity, no Ursina, no Pygame drawing,
> no external 3D models.

---

## 1. How to run

### Windows — easiest way (no manual setup)

```bat
git clone https://github.com/mohamedkh1234k-bit/TreasureIsland3D.git
cd TreasureIsland3D
setup.bat
```

`setup.bat` restores `freeglut.dll` (needed to open the game window),
installs `PyOpenGL` + `numpy`, then starts the game. You only need
Python 3.10+ installed — check **"Add python.exe to PATH"** during
the Python install.

### Requirements

- Python 3.10+
- FreeGLUT (the window library):
  - **Ubuntu / Debian:** `sudo apt install freeglut3-dev`
  - **Windows:** `setup.bat` restores `freeglut.dll` next to `main.py`
    automatically (or put it there yourself / next to `python.exe`)
  - **macOS:** `brew install freeglut`
- Python packages: `pip install -r requirements.txt`
  (`PyOpenGL`, `PyOpenGL_accelerate`, `numpy`, `Pillow`) — or
  `pip install -r requirements-minimal.txt` (`PyOpenGL` + `numpy`
  only, enough to play; use this on a low-disk PC)

### Run

```bash
python test_game.py     # unit tests — no window needed
python main.py          # the game
```

Or `bash run.sh` (Linux/macOS) / `run.bat` (Windows), which
create a virtual environment, install the packages, run the
tests, then start the game.

In **VS Code / PyCharm**: open the folder, pick the Python
interpreter, right-click `main.py` → *Run*.

### Headless test (no screen)

```bash
xvfb-run -a python main.py --screenshot shot.png --frames 30
python main.py --demo --demo-id 9 --screenshot demo9.png --frames 30
python main.py --win --screenshot win.png --frames 30   # win screen
```

---

## 2. Controls

| Key | Action |
|---|---|
| W / A / S / D | Move (camera-relative) |
| Mouse | Rotate the third-person camera |
| Arrow Left / Right | Rotate camera (no mouse needed) |
| Arrow Up / Down | Camera pitch |
| Space | Pause / resume |
| R | Restart the game |
| P | Switch perspective / orthographic projection |
| F1 | CG Demo Mode (keys 1–9 select a demo, F1 returns) |
| ESC | Exit |

## 3. Gameplay

1. Start on the south beach. The HUD shows `Treasures: 0/3`,
   coins, score and whether the gate is locked.
2. Walk up to a treasure chest (within ~2 units): it is
   collected, its lid swings open, **+100 points**.
3. Coins are optional: walk over one for **+10 points**.
4. Trees, rocks, chests and gate pillars are solid — the
   player is pushed out of them (circle-circle collision).
   The island edge also stops you: you cannot walk into
   the ocean.
5. When all 3 treasures are collected the gate beam turns
   green and rises. Walk into the gate to win.
6. **R** restarts at any time.

---

## 4. Project architecture

```
main.py               GLUT window, lighting, game loop, input, screenshots
game.py               Game state: update, collect, win, reset (no OpenGL)
player.py             Player position, camera-relative movement, walk
camera.py             Third-person camera, manual view matrix
world.py              Island layout: terrain height, trees, rocks,
                      chests, coins, gate positions
objects.py            Manually defined triangles: cuboid, cylinder,
                      cone, octahedron rock, terrain grid, chest
                      (hinged lid), coin, gate, tree, player
algorithms.py         DDA, Bresenham, midpoint circle/ellipse,
                      flood fill, boundary fill (pure Python)
transformations.py    2D 3x3 and 3D 4x4 matrices (manual)
projection.py         Manual perspective + orthographic matrices,
                      manual lookAt, project_point()
clipping.py           Cohen-Sutherland 2D clipping + 3D frustum
                      clipping explained
collision.py          Circle-circle collision, island clamp, push-out
animation.py          Delta-time helpers: spin, bob, lid easing
ui.py                 HUD text, pause screen, win screen
graphics_demo.py      F1 Demo Mode: 9 demos drawn with GL_POINTS
test_game.py          Unit tests for everything above (no window)
```

---

## 5. The algorithms — maths and where they are used

### 5.1 DDA line

```
steps = max(|dx|, |dy|);  x_inc = dx/steps, y_inc = dy/steps
(x, y) += (x_inc, y_inc) each step, rounded to a pixel
```

**Used in:** Demo 1. (In the 3D game, lines are replaced by
triangle edges — the demo is where the algorithm lives.)

### 5.2 Bresenham line

Integer arithmetic only. Decision variable `err = dx - dy`
chooses East vs North-East at each step — no floats, no
division. Works for gentle and steep slopes.

**Used in:** Demo 2, and to build every polygon boundary that
the fill algorithms later fill.

### 5.3 Midpoint circle

`F(x, y) = x² + y² - r²`, decision variable starts `d = 1 - r`.
One octant is computed, the other seven come from 8-way
symmetry. **Used in:** Demo 3 — the same maths as a coin
outline (a coin is a circle swept into a cylinder).

### 5.4 Midpoint ellipse

`F(x, y) = ry²x² + rx²y² - rx²ry²`, split into Region 1
(slope > −1) and Region 2 (slope < −1), each with its own
decision variable, 4-way symmetry. **Used in:** Demo 4.

### 5.5 Flood fill & Boundary fill

Both are 4-connected and iterative (a stack, so there is no
recursion limit). From a seed pixel, spread to the four
neighbours until the boundary is hit.

- **Flood fill** fills a region that is *not* the boundary.
- **Boundary fill** fills until it meets a pixel of the
  *boundary colour*. Same engine, different stop rule.

**Used in:** Demo 5 (square) and Demo 6 (ellipse). They work
on a 2D pixel grid — they are deliberately *not* presented as
3D mesh filling.

### 5.6 Cohen-Sutherland clipping (Demo 8)

Every endpoint gets a 4-bit region code (LEFT/RIGHT/BOTTOM/
TOP). Trivial accept if both codes are 0; trivial reject if
the codes share a bit; otherwise intersect the line with the
window edge of the outside region and repeat.

**3D frustum clipping — how OpenGL does it:** OpenGL does not
run Cohen-Sutherland on 3D lines. After the vertex stage every
vertex is in clip space `(x, y, z, w)` and the GPU clips each
triangle against the six planes `-w ≤ x,y,z ≤ w` (Sutherland–
Hodgman in 3D, one plane at a time). That is why the near plane
cuts objects that get too close to the camera. The 2D version
above is the same *idea* — region codes + edge intersection —
applied to a 2D window.

---

## 6. Transformations — matrices, not OpenGL calls

### 2D (3×3, Demo 7)

| | Matrix | Formula |
|---|---|---|
| Translation | `[[1,0,tx],[0,1,ty],[0,0,1]]` | `x' = x + tx` |
| Rotation (about (cx,cy)) | `T(cx,cy)·R·T(-cx,-cy)` | `x' = cx + (x-cx)cos a − (y-cy)sin a` |
| Scaling (about (cx,cy)) | `T(cx,cy)·S·T(-cx,-cy)` | `x' = cx + (x-cx)·sx` |
| Reflection (y-axis) | `[[-1,0,0],[0,1,0],[0,0,1]]` | `(x, y) → (−x, y)` |

### 3D (4×4, used on real game objects)

Same idea with 4×4 matrices: `mat_translate`, `mat_scale`,
`mat_rotate_x/y/z` (rotation about an axis through a point),
`mat_reflect`. Matrices compose right to left.

**Where they are used in the game:**

- **Translation** — the player walks, coins bob up and down.
- **Rotation about Y** — coins spin, the player turns to face
  his movement direction, the camera orbits.
- **Rotation about X through a hinge** — the chest lid:
  `M = T(hinge) · Rx(angle) · T(-hinge)`. The lid opens from
  0° to −110° when its chest is collected.
- **Rotation about X** — a coin is built as a flat cylinder
  and tipped onto its edge (`Rx(90°)`) before spinning.
- **Scaling** — rocks are squashed (`sy = 0.95`) so they look
  like boulders, trees are built at different scales.

---

## 7. Projection

```
clip = Projection * View * Model * (x, y, z, 1)
ndc  = clip.xyz / clip.w        (perspective divide)
```

- **Perspective** (`P` key, the default): `f = 1/tan(fov/2)`,
  the matrix has `-1` in the last row, so `w = -z_eye` and
  the divide makes far objects smaller. `near = 0.1`,
  `far = 200`: eye-space z in `[near, far]` maps to NDC z
  in `[-1, 1]`; anything outside is clipped.
- **Orthographic** (`P` key again): `w` stays 1, there is no
  divide and no foreshortening — a far cube looks exactly as
  big as a near one. Demo 9 shows the same cube under both
  projections, side by side.

The matrices are built by hand in `projection.py` and loaded
with `glLoadMatrixf` (column-major layout only). The view
matrix is a hand-written `lookAt` in `camera.py`.

---

## 8. Animation (delta time)

The timer fires every 33 ms, but every movement uses the real
`dt` (clamped to 0.05 s), so the game speed does not depend on
the frame rate:

- Player: `speed = 6 units/s`, walk phase advances with
  `dt * 9`, legs swing with `sin(walk_phase)`.
- Coins: `angle = 2.5 * time`, bob `0.12 * sin(2t + i)`.
- Chest lids: move towards their target angle at 90°/s
  (smooth, not instant).
- Camera: follows the player every frame.

---

## 9. Tests

```bash
python test_game.py
```

13 tests, no window: DDA/Bresenham endpoints and steep slopes,
circle/ellipse points on their equations, flood/boundary fill
filling exactly the 8×8 interior of a 10×10 square, 2D and 3D
matrices (rotate (1,0,0) 90° about Y gives (0,0,−1), reflect,
and that translate-then-rotate ≠ rotate-then-translate),
projection (centre point maps to NDC 0, ortho does not change
size with depth, perspective does), clipping (accept / reject /
partial), collision (push-out distance, island clamp), and
full gameplay: collect all 3 chests → gate opens → reach the
gate → win; gate stays locked at 0/3; coins give score; pause
freezes movement; restart restores everything.

---

## 10. Discussion — questions you should be able to answer

1. **Why DDA vs Bresenham?** DDA is simpler but uses floats
   every step; Bresenham uses only integers and is faster —
   that is why it builds the polygon boundaries.
2. **Why is flood fill iterative?** Recursion would overflow
   the call stack on a large region; a stack/queue has no
   such limit.
3. **What does the `w` in clip space do?** It carries the
   depth used by the perspective divide; without it there is
   no perspective.
4. **Why does the lid rotate about a point, not the origin?**
   Because rotation is always about the origin of the local
   frame — `T(hinge)·R·T(-hinge)` moves the hinge to the
   origin, rotates, and moves it back.
5. **How does collision work?** Circles in the XZ plane:
   `dist < r1 + r2` means overlap; push-out moves the player
   along the centre line until the circles just touch.
6. **Perspective vs orthographic?** Perspective divides by
   depth (far = smaller); orthographic does not (far = same
   size). Press **P** in the game and **9** in Demo Mode to
   see both.
7. **Where is clipping in 3D?** In clip space, against the
   six frustum planes — see section 5.6.
