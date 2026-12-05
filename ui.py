"""
ui.py — Text rendering and the HUD (2D overlay on the 3D game).
All text is drawn with GLUT bitmap characters, in an
orthographic 2D projection that main.py sets up after the
3D scene is drawn.  No textures, no external fonts.
"""

from OpenGL.GL import (
    glColor3f, glRasterPos2i,
)
from OpenGL.GLUT import GLUT_BITMAP_HELVETICA_18, glutBitmapCharacter


def draw_text(x, y, text, colour=(1, 1, 1), font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(*colour)
    glRasterPos2i(int(x), int(y))
    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def text_width(text):
    return len(text) * 10  # Helvetica 18 is ~10 px per character


def draw_hud(game, width, height):
    """Top bar: title, treasure counter, score, projection mode."""
    draw_text(15, height - 28, "TREASURE ISLAND 3D", (1, 0.85, 0.2))
    draw_text(15, height - 55,
              f"Treasures: {game.treasures}/3    Coins: {game.coins_collected}/8    "
              f"Score: {game.score}", (1, 1, 1))
    draw_text(width - 260, height - 28,
              f"Projection: {game.projection_mode}", (0.7, 0.9, 1))
    if game.gate_open:
        draw_text(width - 260, height - 55, "GATE OPEN - go north!",
                  (0.4, 1, 0.4))
    else:
        draw_text(width - 260, height - 55, "Gate locked: find 3 treasures",
                  (1, 0.5, 0.5))
    draw_text(15, 20,
              "WASD move   Mouse: camera   Space: pause   P: projection   "
              "F1: CG Demo   R: restart   ESC: exit", (0.85, 0.85, 0.85))


def draw_centred(width, y, text, colour=(1, 1, 1)):
    draw_text(width / 2 - text_width(text) / 2, y, text, colour)


def draw_paused(width, height):
    draw_centred(width, height / 2 + 20, "PAUSED", (1, 0.85, 0.2))
    draw_centred(width, height / 2 - 20, "Press Space to resume, R to restart")


def draw_win(game, width, height):
    draw_centred(width, height / 2 + 60, "YOU WIN!", (1, 0.85, 0.2))
    draw_centred(width, height / 2 + 20,
                 f"You found all 3 treasures!   Score: {game.score}")
    draw_centred(width, height / 2 - 20, "Press R to play again, ESC to exit")
