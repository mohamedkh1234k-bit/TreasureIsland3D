"""
main.py — Treasure Island 3D (PyOpenGL + FreeGLUT)
===================================================
Run:
    pip install -r requirements.txt
    python main.py
    python main.py --screenshot shot.png --frames 30
    python main.py --demo --screenshot demo.png --frames 30
    python main.py --win --screenshot win.png --frames 30

Controls:
    W/A/S/D  move (camera-relative)      Mouse: rotate camera
    Arrows   Left/Right rotate camera, Up/Down pitch
    Space    pause / resume              R  restart
    P        perspective / orthographic  F1 CG Demo Mode (1-9 select)
    ESC      exit

How the scene is rendered: the projection matrix and the view
matrix are built by hand in projection.py and loaded with
glLoadMatrixf.  Lighting is one directional light + ambient.
All objects are triangle lists built in objects.py.
"""

import argparse
import sys
import time

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

from game import Game
from graphics_demo import Demo
from objects import draw_mesh, player_mesh
from projection import (
    as_column_major, look_at, orthographic_matrix, perspective_matrix,
)
from ui import draw_hud, draw_paused, draw_win
from world import terrain_height

WIN_W, WIN_H = 1000, 750
game = Game()
demo = Demo()
demo_mode = False
keys = set()
ARGS = None
LAST_TIME = None
FRAMES = 0
LAST_MOUSE = None


# ----------------------------------------------------------------------
# 3D rendering
# ----------------------------------------------------------------------
def setup_lighting():
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT, GL_AMBIENT_AND_DIFFUSE)
    # directional light from the sun's direction
    glLightfv(GL_LIGHT0, GL_POSITION, (20.0, 30.0, 10.0, 0.0))
    glLightfv(GL_LIGHT0, GL_DIFFUSE, (1.0, 1.0, 1.0, 1.0))
    glLightfv(GL_LIGHT0, GL_AMBIENT, (0.35, 0.35, 0.35, 1.0))


def render_game():
    w, h = WIN_W, WIN_H
    glViewport(0, 0, w, h)
    glClearColor(0.53, 0.81, 0.98, 1.0)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)

    # --- projection: manual matrix, P switches the type ---
    aspect = w / h
    glMatrixMode(GL_PROJECTION)
    if game.projection_mode == "perspective":
        proj = perspective_matrix(60, aspect, 0.1, 200)
    else:
        # orthographic box sized to the island, aspect-corrected
        proj = orthographic_matrix(-22 * aspect, 22 * aspect, -22, 22, 0.1, 200)
    glLoadMatrixf(as_column_major(proj))

    # --- view: manual lookAt from the third-person camera ---
    py = game.player.y(terrain_height)
    view = game.camera.view_matrix(game.player.x, py, game.player.z)
    glMatrixMode(GL_MODELVIEW)
    glLoadMatrixf(as_column_major(view))

    # --- world ---
    draw_mesh(game.world.ocean)
    draw_mesh(game.world.terrain)
    for _x, _z, tris in game.world.trees:
        draw_mesh(tris)
    for _x, _z, tris in game.world.rocks:
        draw_mesh(tris)
    for tris in game.world.chest_meshes(game.lid_angles):
        draw_mesh(tris)
    for i, tris in enumerate(game.world.coin_meshes(game.coin_spin_deg, game.time)):
        if i not in game.collected_coins:
            draw_mesh(tris)
    draw_mesh(game.world.gate_mesh(game.gate_open_amount))

    # --- player (low-poly, built from cuboids, rotated to face) ---
    draw_mesh(player_mesh(game.player.x, py, game.player.z,
                          game.player.facing_deg, game.player.walk_phase))

    # --- HUD (2D overlay) ---
    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, w, 0, h)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    draw_hud(game, w, h)
    if game.state == "paused":
        draw_paused(w, h)
    elif game.state == "won":
        draw_win(game, w, h)


def display():
    global FRAMES
    if demo_mode:
        demo.draw(WIN_W, WIN_H)
    else:
        render_game()
    glutSwapBuffers()
    FRAMES += 1
    if ARGS and ARGS.screenshot and FRAMES >= ARGS.frames:
        save_screenshot(ARGS.screenshot)
        print(f"saved {ARGS.screenshot} after {FRAMES} frames", flush=True)
        # sys.exit() does not work inside a GLUT callback (ctypes
        # swallows it) — ask FreeGLUT to leave the main loop.
        try:
            glutLeaveMainLoop()
        except Exception:
            pass


def save_screenshot(path):
    from PIL import Image
    w, h = glutGet(GLUT_WINDOW_WIDTH), glutGet(GLUT_WINDOW_HEIGHT)
    data = glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE)
    img = Image.frombytes("RGB", (w, h), data)
    img = img.transpose(Image.FLIP_TOP_BOTTOM)
    img.save(path)


def timer(_value):
    global LAST_TIME
    now = time.time()
    dt = 0.033 if LAST_TIME is None else min(0.05, now - LAST_TIME)
    LAST_TIME = now
    if demo_mode:
        demo.time += dt
    else:
        game.update(dt, keys)
    glutPostRedisplay()
    glutTimerFunc(33, timer, 0)


# ----------------------------------------------------------------------
# Input
# ----------------------------------------------------------------------
def _key_name(key):
    if isinstance(key, bytes):
        return key.decode("utf-8", errors="ignore").lower()
    return str(key).lower()


def keyboard(key, _x, _y):
    k = _key_name(key)
    if demo_mode and k in "123456789":
        demo.select(int(k))
        glutPostRedisplay()
        return
    if k == " ":
        game.toggle_pause()
    elif k == "r":
        game.reset()
    elif k == "p":
        game.toggle_projection()
    elif k == "\x1b":  # ESC
        try:
            glutLeaveMainLoop()
        except Exception:
            pass
        sys.exit(0)
    else:
        keys.add(k)
    glutPostRedisplay()


def keyboard_up(key, _x, _y):
    keys.discard(_key_name(key))
    glutPostRedisplay()


def special(key, _x, _y):
    global demo_mode
    if key == GLUT_KEY_F1:
        demo_mode = not demo_mode
    elif key == GLUT_KEY_LEFT:
        game.camera.rotate(-6, 0)
    elif key == GLUT_KEY_RIGHT:
        game.camera.rotate(6, 0)
    elif key == GLUT_KEY_UP:
        game.camera.rotate(0, 3)
    elif key == GLUT_KEY_DOWN:
        game.camera.rotate(0, -3)
    glutPostRedisplay()


def mouse_motion(x, y):
    """Passive mouse motion rotates the camera.  The delta from
    the last position is used, so the camera keeps turning as
    long as the mouse keeps moving."""
    global LAST_MOUSE
    if LAST_MOUSE is None:
        LAST_MOUSE = (x, y)
        return
    dx, dy = x - LAST_MOUSE[0], y - LAST_MOUSE[1]
    LAST_MOUSE = (x, y)
    if abs(dx) + abs(dy) > 0:
        game.camera.rotate(dx * 0.4, -dy * 0.25)
        glutPostRedisplay()


def reshape(w, h):
    global WIN_W, WIN_H
    WIN_W, WIN_H = max(1, w), max(1, h)
    glViewport(0, 0, WIN_W, WIN_H)


def main():
    global ARGS, demo_mode
    ap = argparse.ArgumentParser(description="Treasure Island 3D (PyOpenGL)")
    ap.add_argument("--screenshot", help="save a PNG after --frames frames, then exit")
    ap.add_argument("--frames", type=int, default=30)
    ap.add_argument("--demo", action="store_true", help="start in CG Demo Mode")
    ap.add_argument("--demo-id", type=int, default=1, help="demo to show with --demo")
    ap.add_argument("--win", action="store_true", help="force the win screen (test)")
    ARGS = ap.parse_args()
    if ARGS.demo:
        demo_mode = True
        demo.select(ARGS.demo_id)
    if ARGS.win:
        game.debug_win()

    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_W, WIN_H)
    glutInitWindowPosition(100, 50)
    glutCreateWindow(b"Treasure Island 3D")
    setup_lighting()

    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(keyboard)
    glutKeyboardUpFunc(keyboard_up)
    glutSpecialFunc(special)
    glutPassiveMotionFunc(mouse_motion)
    glutMotionFunc(mouse_motion)
    glutTimerFunc(33, timer, 0)
    glutMainLoop()
    if ARGS and ARGS.screenshot:
        sys.exit(0)


if __name__ == "__main__":
    main()
