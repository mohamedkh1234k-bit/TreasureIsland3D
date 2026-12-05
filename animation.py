"""
animation.py — Small animation helpers (delta time based)
=========================================================
Every animation in the game is a function of time, driven by
the delta time (dt) of the game loop — never by the frame
count — so the game runs at the same speed on any computer.

    angle(t) = angle0 + speed * t        (coins spinning)
    lid(t)   -> target angle, moved at a fixed rate (chest lid)
    bob(t)   = sin(2*pi*t / period)      (bobbing / walking)
"""

import math


def clamp(value, low, high):
    return max(low, min(high, value))


def lerp(a, b, t):
    """Linear interpolation: t=0 -> a, t=1 -> b."""
    return a + (b - a) * t


def ease_out(t):
    """Fast start, slow finish (used for the chest lid)."""
    t = clamp(t, 0.0, 1.0)
    return 1.0 - (1.0 - t) * (1.0 - t)


def spin_angle(time_s, speed=2.5):
    """Rotation angle (radians) of a spinning coin at time t."""
    return (time_s * speed) % (2.0 * math.pi)


def bob(time_s, amplitude=0.08, period=0.6):
    """Vertical bob, e.g. the player's walk bounce."""
    return amplitude * math.sin(2.0 * math.pi * time_s / period)


def move_towards(current, target, max_step):
    """Move current towards target by at most max_step.
    Used for the chest lid: it opens smoothly, not instantly."""
    if current < target:
        return min(current + max_step, target)
    if current > target:
        return max(current - max_step, target)
    return current
