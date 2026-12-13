"""worldgen: a toolkit of Roblox-style (blocky) building pieces + many ready sets made from it.

Everything is boxes and cones merged into a few meshes, so a whole street costs almost nothing to draw.
Layout rule for every outdoor set: actors play on a sidewalk / plaza near the origin (x -20..20, y -3..8), the
default camera is on the +y side looking toward -y. Scenery sits behind the actors (y < -8) and on the far +y side
(y > 28) for reverse shots; nothing tall stands between the stage and the camera.
"""
import math
import random

import sets as S
from sets import Batch, mat, plane, cutaway

_MAT = {}


def M(color, rough=0.7):
    k = (color, rough)
    if k not in _MAT:
        _MAT[k] = mat("wg%d" % len(_MAT), color, rough)
    return _MAT[k]


def reset():
    _MAT.clear()


# ------------------------------------------------------------------ palettes
HOUSE = ["#f2d5a0", "#e8a598", "#a9c7e8", "#c5e0b4", "#f4e285", "#d9b8f0", "#f5b87a", "#e9e4d8"]
ROOF = ["#a64b3c", "#5d6b8a", "#7a4a2c", "#3f4a3c", "#8c3b2a", "#4a4a55"]
CARS = ["#d93636", "#2f6fdb", "#f2c230", "#2fb36b", "#e8e8ee", "#222831", "#e07a1f"]
SKINS = ["#f3c9a0", "#d9a074", "#a8734a", "#6b4630"]


# ------------------------------------------------------------------ ground & roads
def ground(kind):
    col = {"grass": "#6fbf4a", "sand": "#e8d29a", "dune": "#e3b878", "snow": "#f3f7fb", "cobble": "#a89f91",
           "dirt": "#a67c52", "concrete": "#b9b9bf", "asphalt": "#4a4d57", "water": "#3aa7e8", "stone": "#c9b68f"}[kind]
    plane("wg_ground_" + kind, -900, -900, 900, 900, 0.0, M(col, 0.85))


def road(B, y0, y1, x0=-600, x1=600, lines=True, color="#4a4d57"):
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.05), (x1 - x0, y1 - y0, 0.1), M(color, 0.9))
    if lines:
        y = (y0 + y1) / 2
        for x in range(int(x0), int(x1), 12):
            B.box((x + 3, y, 0.11), (6, 0.5, 0.04), M("#f2c230", 0.8))


def sidewalk(B, y0, y1, x0=-600, x1=600, color="#c9c9cf"):
    B.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.15), (x1 - x0, y1 - y0, 0.3), M(color, 0.85))


def fence(B, x0, x1, y, color="#fff8ec", h=2.2, step=1.6):
    k = x0
    while k < x1:
        B.box((k, y, h / 2), (0.3, 0.3, h), M(color))
        k += step
    B.box(((x0 + x1) / 2, y, h * 0.75), (x1 - x0, 0.2, 0.3), M(color))
    B.box(((x0 + x1) / 2, y, h * 0.3), (x1 - x0, 0.2, 0.3), M(color))


# ------------------------------------------------------------------ plants
def tree(B, x, y, s=1.0, rng=None, kind="round"):
    r = rng or random
    B.box((x, y, 1.6 * s), (0.9 * s, 0.9 * s, 3.2 * s), M("#7a4a2c", 0.9))
    if kind == "pine":
        for i, (r0, h) in enumerate(((3.2, 3.0), (2.4, 3.0), (1.6, 3.0))):
            B.cone((x, y, 2.6 * s + i * 2.2 * s), r0 * s, 0.0, h * s, M("#2f6b48", 0.85), 6, r.uniform(0, 1))
    else:
        c = r.choice(["#3fa548", "#5cc24a", "#4aa84f"])
        B.box((x, y, 4.6 * s), (4.2 * s, 4.2 * s, 3.4 * s), M(c, 0.8))
        B.box((x, y, 6.6 * s), (2.8 * s, 2.8 * s, 2.2 * s), M(c, 0.8))


def palm(B, x, y, s=1.0, rng=None):
    r = rng or random
    lean = r.uniform(-0.6, 0.6)
    for i in range(6):
        B.box((x + lean * i * 0.35 * s, y, (0.9 + i * 1.3) * s), (0.7 * s, 0.7 * s, 1.4 * s), M("#a57b4e", 0.9))
    tx, tz = x + lean * 2.1 * s, 8.4 * s
    for a in range(0, 360, 45):
        for k in range(1, 4):
            B.box((tx + math.cos(math.radians(a)) * k * 1.2 * s, y + math.sin(math.radians(a)) * k * 1.2 * s, tz - k * 0.35 * s),
                  (1.5 * s, 0.6 * s, 0.35 * s), M("#3f9d3a" if k % 2 else "#58b546", 0.8), yaw=a)
    B.box((tx, y, tz - 0.4), (0.9 * s, 0.9 * s, 0.9 * s), M("#6b4423", 0.9))


def cypress(B, x, y, s=1.0):
    B.cone((x, y, 0.0), 1.3 * s, 0.0, 9 * s, M("#2f5e3a", 0.9), 6)


def cactus(B, x, y, s=1.0):
    B.box((x, y, 2.2 * s), (1.0 * s, 1.0 * s, 4.4 * s), M("#4c9a4a"))
    B.box((x - 1.0 * s, y, 3.0 * s), (1.2 * s, 0.7 * s, 0.7 * s), M("#4c9a4a"))
    B.box((x - 1.5 * s, y, 3.8 * s), (0.7 * s, 0.7 * s, 1.6 * s), M("#4c9a4a"))
    B.box((x + 1.0 * s, y, 2.4 * s), (1.2 * s, 0.7 * s, 0.7 * s), M("#4c9a4a"))
    B.box((x + 1.5 * s, y, 3.2 * s), (0.7 * s, 0.7 * s, 1.4 * s), M("#4c9a4a"))


def rock(B, x, y, s=1.0, color="#8b8f98"):
    B.box((x, y, 0.8 * s), (2.6 * s, 2.0 * s, 1.6 * s), M(color, 0.95), yaw=20)
    B.box((x + 0.3 * s, y, 1.7 * s), (1.6 * s, 1.3 * s, 1.2 * s), M(color, 0.95), yaw=-10)


def mountain(B, x, y, s=1.0, color="#8a8f9c", snow=True):
    B.cone((x, y, 0.0), 26 * s, 0.0, 34 * s, M(color, 0.95), 6, 0.3)
    if snow:
        B.cone((x, y, 24 * s), 8.5 * s, 0.0, 10 * s, M("#f3f7fb", 0.8), 6, 0.3)


def dune(B, x, y, s=1.0):
    B.cone((x, y, 0.0), 30 * s, 8 * s, 7 * s, M("#e3b878", 0.95), 8, 0.2)
    B.cone((x + 14 * s, y - 4 * s, 0.0), 22 * s, 6 * s, 5.5 * s, M("#d9a867", 0.95), 8, 0.5)


# ------------------------------------------------------------------ buildings
def windows(B, x, y, w, h, floors, cols, face=1, z0=2.5, color="#9bd1f5", frame="#fff8ec", depth=0.2):
    """Window grid on the +y face (face=1) or -y face (face=-1) of a box centred at (x, y)."""
    for f in range(floors):
        for c in range(cols):
            wx = x - w / 2 + (c + 0.5) * w / cols
            wz = z0 + f * (h - z0) / max(1, floors)
            B.box((wx, y + face * depth * 0.5, wz + 1.0), (w / cols * 0.55, depth, 2.0), M(frame, 0.6))
            B.box((wx, y + face * depth * 0.62, wz + 1.0), (w / cols * 0.42, depth, 1.6), M(color, 0.2))


def house(B, x, y, w=20, d=16, h=11, rng=None, style="suburb", yaw_face=1, wall=None, roof=None):
    """A house centred at (x, y); its front is on the +y side (yaw_face=1) or the -y side (-1)."""
    r = rng or random
    wall = wall or r.choice(HOUSE)
    roof = roof or r.choice(ROOF)
    B.box((x, y, h / 2), (w, d, h), M(wall, 0.85))
    fy = y + yaw_face * d / 2
    if style == "suburb":
        B.cone((x, y, h), (w * 0.78), 0.0, 6.5, M(roof, 0.8), 4, math.pi / 4)
        B.box((x + w * 0.25, y, h + 4.5), (1.8, 1.8, 3.5), M("#8c5a44", 0.9))
    elif style == "flat":
        B.box((x, y, h + 0.4), (w + 0.6, d + 0.6, 0.8), M(roof, 0.8))
    elif style == "dome":
        B.cone((x, y, h), w * 0.42, w * 0.42, 0.4, M(roof, 0.5), 12)
        B.cone((x, y, h + 0.4), w * 0.42, w * 0.05, w * 0.34, M(roof, 0.4), 12)
        B.box((x, y, h + w * 0.34 + 1.2), (0.3, 0.3, 2.4), M("#e8c040", 0.3))
    elif style == "gable":
        B.cone((x, y, h), w * 0.8, 0.0, 5.0, M(roof, 0.8), 4, math.pi / 4)
    elif style == "tile":
        B.cone((x, y, h), w * 0.8, 0.0, 4.0, M("#b8532f", 0.85), 4, math.pi / 4)
    B.box((x, fy + yaw_face * 0.15, 2.2), (3.2, 0.3, 4.4), M("#7a4a2c", 0.7))                # door
    B.box((x + 1.0, fy + yaw_face * 0.32, 2.2), (0.3, 0.2, 0.3), M("#e8c040", 0.3))
    for sx in (-1, 1):
        windows(B, x + sx * w * 0.28, y + yaw_face * (d / 2 - 0.1) * 1.0, w * 0.34, h, 1, 1, face=yaw_face, z0=3.4)
    B.box((x, fy + yaw_face * 1.2, 0.2), (5.0, 2.4, 0.4), M("#cfcfd6", 0.9))                  # step


def apartment(B, x, y, w=20, d=16, floors=7, rng=None, color=None, face=1):
    r = rng or random
    h = floors * 3.4 + 2
    B.box((x, y, h / 2), (w, d, h), M(color or r.choice(["#c9b8a0", "#b7c4d4", "#d9cdbf", "#a9b5a2", "#c8a89a"]), 0.9))
    for f in range(floors):
        for c in range(5):
            wx = x - w / 2 + (c + 0.5) * w / 5
            B.box((wx, y + face * d / 2, 3.2 + f * 3.4), (2.0, 0.2, 1.8), M("#8fc4ec", 0.2))
            B.box((wx, y + face * (d / 2 + 0.3), 2.2 + f * 3.4), (2.6, 1.1, 0.2), M("#555a66", 0.7))
    B.box((x, y, h + 0.4), (w + 0.6, d + 0.6, 0.8), M("#6c717d"))
    B.box((x, y + face * d / 2, 1.8), (4.0, 0.3, 3.6), M("#3d4452", 0.5))


def shop(B, x, y, w=14, d=12, h=8, rng=None, awning=None, face=1, wall=None, sign="#ffd23f"):
    r = rng or random
    B.box((x, y, h / 2), (w, d, h), M(wall or r.choice(HOUSE), 0.85))
    fy = y + face * d / 2
    B.box((x, fy + face * 0.1, 2.5), (w * 0.7, 0.3, 4.6), M("#8fc4ec", 0.15))                  # shop window
    B.box((x, fy + face * 1.6, 4.9), (w * 0.9, 3.2, 0.4), M(awning or r.choice(["#d93636", "#2f6fdb", "#2fb36b", "#e07a1f"]), 0.7), yaw=0)
    B.box((x, fy + face * 0.2, 6.6), (w * 0.6, 0.3, 1.4), M(sign, 0.6))
    B.box((x, y, h + 0.4), (w + 0.4, d + 0.4, 0.8), M("#777a85"))


def tower(B, x, y, r0=4.0, h=24.0, color="#d8c9a8", roof="#8c3b2a", sides=12, balcony_z=None, flag=False):
    B.cone((x, y, 0.0), r0, r0 * 0.78, h, M(color, 0.85), sides)
    bz = balcony_z or h * 0.78
    B.cone((x, y, bz), r0 * 1.15, r0 * 1.15, 0.8, M("#b9a98a", 0.8), sides)
    B.cone((x, y, bz + 0.8), r0 * 0.95, r0 * 0.95, 2.4, M("#e8dcc0", 0.8), sides)
    B.cone((x, y, h), r0 * 1.0, 0.0, r0 * 1.5, M(roof, 0.7), sides)
    if flag:
        B.box((x, y, h + r0 * 1.5 + 2.0), (0.2, 0.2, 4.0), M("#555a66"))
        B.box((x + 1.2, y, h + r0 * 1.5 + 3.2), (2.4, 0.15, 1.5), M("#d93636"))


def minaret(B, x, y, h=30.0, r0=1.6, color="#f3efe6", roof="#4c9a8a"):
    B.cone((x, y, 0.0), r0 * 1.3, r0, h, M(color, 0.85), 12)
    B.cone((x, y, h * 0.72), r0 * 1.7, r0 * 1.7, 0.7, M("#d9d2c0", 0.8), 12)
    B.cone((x, y, h), r0 * 1.0, 0.0, 7.0, M(roof, 0.5), 12)
    B.box((x, y, h + 7.5), (0.2, 0.2, 1.5), M("#e8c040", 0.3))


def mosque(B, x, y, w=30.0, d=26.0, h=11.0, dome="#4c9a8a", wall="#f3efe6"):
    B.box((x, y, h / 2), (w, d, h), M(wall, 0.85))
    for sx in (-1, 1):
        for k in range(3):
            B.box((x + sx * (w / 2) * 0.0 + (k - 1) * w * 0.28, y + d / 2 + 0.05, 4.2), (3.0, 0.3, 6.0), M("#2b3a4a", 0.6))
    B.cone((x, y, h), w * 0.34, w * 0.34, 1.0, M(wall, 0.8), 16)
    B.cone((x, y, h + 1.0), w * 0.34, w * 0.04, w * 0.26, M(dome, 0.35), 16)
    B.box((x, y, h + 1.0 + w * 0.26 + 1.4), (0.3, 0.3, 2.8), M("#e8c040", 0.3))
    for sx in (-1, 1):
        minaret(B, x + sx * (w / 2 + 3.0), y + d / 2 - 2, h=h * 2.7)


def arch(B, x, y, w=8.0, h=9.0, t=2.0, color="#d9c9a8", d=3.0):
    B.box((x - w / 2 - t / 2, y, h / 2), (t, d, h), M(color, 0.9))
    B.box((x + w / 2 + t / 2, y, h / 2), (t, d, h), M(color, 0.9))
    B.box((x, y, h + t / 2), (w + 2 * t, d, t), M(color, 0.9))
    B.cone((x, y, h + t), (w + 2 * t) * 0.5, 0.0, 2.6, M("#b45c3a", 0.7), 4, math.pi / 4)


def lamp(B, x, y, h=8.0, color="#334155"):
    B.box((x, y, h / 2), (0.35, 0.35, h), M(color, 0.5))
    B.box((x, y, h + 0.3), (1.2, 1.2, 0.6), M("#ffe8a3", 0.3))


def bench(B, x, y, yaw=0.0):
    B.box((x, y, 1.1), (4.0, 1.3, 0.3), M("#9a6a3c", 0.8), yaw)
    B.box((x, y - 0.5, 1.9), (4.0, 0.3, 1.2), M("#9a6a3c", 0.8), yaw)
    for sx in (-1.6, 1.6):
        B.box((x + sx, y, 0.5), (0.3, 1.0, 1.0), M("#333a46", 0.6), yaw)


def stall(B, x, y, color="#d93636", w=7.0, goods=("#e8402a", "#f2c230", "#4cb04a"), yaw=0.0):
    B.box((x, y, 1.3), (w, 3.0, 2.6), M("#8a5a3a", 0.85), yaw)
    for k in range(7):
        B.box((x - w / 2 + 0.6 + k * (w - 1.2) / 6, y + 0.4, 3.0), (0.9, 0.9, 0.6), M(goods[k % len(goods)], 0.7), yaw)
    for sx in (-1, 1):
        B.box((x + sx * (w / 2 - 0.2), y - 1.2, 3.2), (0.25, 0.25, 6.4), M("#6b4423"), yaw)
    B.box((x, y - 0.4, 6.4), (w + 0.8, 4.0, 0.3), M(color, 0.7), yaw)


def lantern_string(B, x0, x1, y, z, n=9, colors=("#ff9f43", "#ff6b6b", "#ffd32a", "#2ed573")):
    for k in range(n):
        x = x0 + (x1 - x0) * k / max(1, n - 1)
        B.box((x, y, z - 0.6 * math.sin(math.pi * k / max(1, n - 1))), (0.7, 0.7, 0.9), M(colors[k % len(colors)], 0.4))


def carpet(B, x, y, w=5.0, d=3.2, c1="#a8322d", c2="#e8c040", yaw=0.0):
    B.box((x, y, 0.08), (w, d, 0.1), M(c1, 0.9), yaw)
    B.box((x, y, 0.14), (w * 0.8, d * 0.7, 0.06), M(c2, 0.9), yaw)


# ------------------------------------------------------------------ vehicles
def car(B, x, y, yaw=0.0, color=None, rng=None):
    r = rng or random
    c = color or r.choice(CARS)
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def p(dx, dy):
        return x + dx * ca - dy * sa, y + dx * sa + dy * ca
    B.box((*p(0, 0), 1.6), (8.0, 3.6, 1.8), M(c, 0.4), yaw)
    B.box((*p(-0.4, 0), 3.0), (4.2, 3.2, 1.6), M(c, 0.4), yaw)
    B.box((*p(-0.4, 0), 3.1), (4.3, 3.3, 1.0), M("#a8d8f0", 0.1), yaw)
    for dx in (-2.6, 2.6):
        for dy in (-1.9, 1.9):
            B.box((*p(dx, dy), 0.8), (1.6, 0.5, 1.6), M("#22252b", 0.9), yaw)
    B.box((*p(4.05, 1.0), 1.7), (0.15, 0.7, 0.5), M("#fff3b0", 0.2), yaw)
    B.box((*p(4.05, -1.0), 1.7), (0.15, 0.7, 0.5), M("#fff3b0", 0.2), yaw)


def bus(B, x, y, yaw=0.0, color="#e8a317"):
    B.box((x, y, 2.6), (18.0, 4.4, 4.4), M(color, 0.5), yaw)
    B.box((x, y, 3.4), (17.4, 4.5, 1.4), M("#a8d8f0", 0.1), yaw)
    for k in range(-3, 4):
        B.box((x + k * 2.2, y, 0.9), (1.8, 4.6, 1.8), M("#22252b", 0.9), yaw) if abs(k) == 3 else None


def tram(B, x, y, color="#c0392b"):
    B.box((x, y, 3.0), (22.0, 5.0, 5.0), M(color, 0.5))
    B.box((x, y, 4.0), (21.4, 5.1, 1.6), M("#a8d8f0", 0.1))
    B.box((x, y, 7.2), (6.0, 0.4, 0.4), M("#333a46"))


def boat(B, x, y, yaw=0.0, color="#fff8ec"):
    B.box((x, y, 1.0), (14.0, 4.5, 2.0), M(color, 0.5), yaw)
    B.box((x, y, 3.0), (6.0, 3.6, 2.2), M("#e8e8ee", 0.5), yaw)
    B.cone((x + 7.5 * math.cos(math.radians(yaw)), y + 7.5 * math.sin(math.radians(yaw)), 0.0), 2.3, 0.0, 2.0, M(color, 0.5), 4, 0.0)


# ------------------------------------------------------------------ animals (blocky)
def animal(B, kind, x, y, yaw=0.0, s=1.0):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def b(dx, dy, z, sx, sy, sz, col, rough=0.9):
        B.box((x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s, z * s), (sx * s, sy * s, sz * s), M(col, rough), yaw)
    spec = {"dog": ("#b9824c", 2.6, 1.1, 1.3, 1.0), "cat": ("#8c8c96", 1.8, 0.8, 0.9, 0.7), "cow": ("#f2f2f2", 4.2, 1.8, 2.2, 1.6),
            "sheep": ("#f4f1ea", 2.8, 1.6, 1.6, 1.2), "horse": ("#8a5a3a", 4.6, 1.4, 2.6, 2.4), "camel": ("#c9a06a", 4.6, 1.6, 2.6, 3.2),
            "bird": ("#6a8ed6", 0.9, 0.7, 0.7, 0.3), "goat": ("#e8e0d0", 2.4, 1.0, 1.5, 1.2)}[kind]
    col, L, W, H, leg = spec
    b(0, 0, leg + H / 2, L, W, H, col)
    b(L / 2 + 0.3, 0, leg + H * (1.25 if kind in ("horse", "camel") else 0.85), L * 0.3, W * 0.8, H * 0.8, col)
    if kind in ("horse", "camel"):
        b(L / 2 - 0.1, 0, leg + H * 0.85, L * 0.2, W * 0.5, H * 0.9, col)
    if kind == "camel":
        b(-0.3, 0, leg + H + 0.7, L * 0.25, W * 0.8, 1.4, col)
        b(L * 0.28, 0, leg + H + 0.7, L * 0.25, W * 0.8, 1.2, col)
    for sx in (-L * 0.38, L * 0.38):
        for sy in (-W * 0.3, W * 0.3):
            b(sx, sy, leg / 2, W * 0.28, W * 0.28, leg, col)
    b(-L / 2 - 0.2, 0, leg + H * 0.8, 0.3, 0.3, H * 0.7, col)
    if kind == "cow":
        b(0.5, W * 0.6, leg + H * 0.6, 1.2, 0.2, 0.9, "#222831")
    b(L / 2 + 0.55, 0, leg + H * (1.4 if kind in ("horse", "camel") else 0.95), 0.18, W * 0.9, 0.18, "#222831", 0.5)


def monster(B, kind, x, y, yaw=0.0, s=1.0):
    ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def b(dx, dy, z, sx, sy, sz, col, rough=0.8):
        B.box((x + (dx * ca - dy * sa) * s, y + (dx * sa + dy * ca) * s, z * s), (sx * s, sy * s, sz * s), M(col, rough), yaw)
    eye = "#fff8ec"
    if kind == "slime":
        b(0, 0, 1.6, 4.6, 4.6, 3.2, "#5ad66a", 0.2); b(0, 0, 3.4, 3.4, 3.4, 1.0, "#5ad66a", 0.2)
        b(1.7, -0.9, 2.6, 0.2, 1.0, 1.0, eye); b(1.7, 0.9, 2.6, 0.2, 1.0, 1.0, eye)
    elif kind == "ogre":
        b(0, 0, 3.2, 4.4, 3.6, 5.2, "#7a9a4a"); b(0, 0, 6.9, 2.6, 2.6, 2.4, "#7a9a4a")
        b(1.4, 0, 6.8, 0.2, 2.0, 0.6, "#c0392b"); b(0, -3.0, 3.6, 1.4, 1.4, 4.4, "#7a9a4a"); b(0, 3.0, 3.6, 1.4, 1.4, 4.4, "#7a9a4a")
        b(0, -1.2, 0.9, 1.6, 1.6, 1.8, "#5a7a3a"); b(0, 1.2, 0.9, 1.6, 1.6, 1.8, "#5a7a3a")
    elif kind == "ghost":
        b(0, 0, 3.0, 3.4, 3.0, 5.6, "#f3f6ff", 0.3); b(0, 0, 6.2, 3.0, 3.0, 1.6, "#f3f6ff", 0.3)
        b(1.6, -0.8, 5.0, 0.2, 0.7, 0.9, "#222831"); b(1.6, 0.8, 5.0, 0.2, 0.7, 0.9, "#222831")
    elif kind == "dragon":
        b(0, 0, 3.0, 9.0, 3.6, 3.4, "#c0392b"); b(5.2, 0, 4.8, 3.0, 2.6, 2.6, "#c0392b"); b(-6.4, 0, 2.4, 4.0, 1.4, 1.2, "#c0392b")
        b(-0.5, -4.6, 5.6, 4.6, 5.6, 0.3, "#e8a317"); b(-0.5, 4.6, 5.6, 4.6, 5.6, 0.3, "#e8a317")
        for sx in (-3, 3):
            for sy in (-1.2, 1.2):
                b(sx, sy, 0.9, 1.1, 1.1, 1.8, "#a53226")
    elif kind == "robot":
        b(0, 0, 3.6, 3.6, 3.0, 4.4, "#8b95a8", 0.4); b(0, 0, 6.6, 2.6, 2.6, 2.2, "#aab3c4", 0.4)
        b(1.3, 0, 6.8, 0.2, 2.0, 0.6, "#ff4d4d", 0.2); b(0, -2.6, 3.8, 1.2, 1.2, 3.6, "#8b95a8"); b(0, 2.6, 3.8, 1.2, 1.2, 3.6, "#8b95a8")
        b(0, -1.0, 0.9, 1.2, 1.2, 1.8, "#6b7488"); b(0, 1.0, 0.9, 1.2, 1.2, 1.8, "#6b7488")
    elif kind == "spider":
        b(0, 0, 2.2, 3.6, 3.0, 2.2, "#2b2f3a"); b(2.4, 0, 2.4, 1.8, 1.8, 1.6, "#2b2f3a")
        for a in (-50, -20, 20, 50):
            b(0, 3.0 * math.copysign(1, a), 1.4, 0.4, 3.6, 0.4, "#2b2f3a"); b(0, -3.0 * math.copysign(1, a), 1.4, 0.4, 3.6, 0.4, "#2b2f3a")


# ------------------------------------------------------------------ landmarks
def pyramid(B, x, y, s=1.0, color="#e0bb70"):
    B.cone((x, y, 0.0), 34 * s, 0.0, 30 * s, M(color, 0.95), 4, math.pi / 4)


def sphinx(B, x, y, s=1.0, color="#d9b068"):
    B.box((x, y, 3.0 * s), (16 * s, 6 * s, 6 * s), M(color, 0.95))
    B.box((x + 7.5 * s, y, 7.5 * s), (4.2 * s, 4.2 * s, 5.0 * s), M(color, 0.95))
    B.box((x + 9.7 * s, y, 5.0 * s), (1.0 * s, 1.6 * s, 1.0 * s), M("#b88a48", 0.95))
    B.box((x + 11 * s, y, 3.0 * s), (6 * s, 3.2 * s, 2.2 * s), M(color, 0.95))


def liberty(B, x, y, s=1.0):
    B.box((x, y, 4.0 * s), (14 * s, 14 * s, 8 * s), M("#b9b3a5", 0.9))
    B.box((x, y, 11 * s), (9 * s, 9 * s, 6 * s), M("#cfc9ba", 0.9))
    B.box((x, y, 21 * s), (4.6 * s, 3.6 * s, 14 * s), M("#6fc3a8", 0.55))
    B.cone((x, y, 14 * s), 4.0 * s, 2.4 * s, 8 * s, M("#6fc3a8", 0.55), 8)
    B.box((x, y, 29.5 * s), (2.6 * s, 2.6 * s, 3.0 * s), M("#6fc3a8", 0.55))
    for k in range(7):
        a = math.radians(-70 + k * 23.3)
        B.box((x + math.sin(a) * 1.8 * s, y - 0.2, 32 * s + math.cos(a) * 1.0 * s), (0.5 * s, 0.5 * s, 2.0 * s), M("#6fc3a8", 0.55))
    B.box((x + 3.4 * s, y, 27 * s), (1.0 * s, 1.0 * s, 10 * s), M("#6fc3a8", 0.55))
    B.box((x + 3.4 * s, y, 33.5 * s), (1.6 * s, 1.6 * s, 2.4 * s), M("#ffd23f", 0.3))
    B.box((x - 3.0 * s, y, 22 * s), (1.6 * s, 2.0 * s, 6.0 * s), M("#6fc3a8", 0.55))


def eiffel(B, x, y, s=1.0, color="#6b5b4a"):
    for k, (w, h, z) in enumerate(((22, 10, 0), (14, 12, 10), (8, 14, 22), (4, 18, 36), (1.6, 12, 54))):
        B.cone((x, y, z * s), w * s * 0.8, w * s * 0.55, h * s, M(color, 0.7), 4, math.pi / 4)
    for z in (12, 24):
        B.box((x, y, z * s), ((20 - z * 0.4) * s, (20 - z * 0.4) * s, 0.8 * s), M(color, 0.7))


def skyscraper(B, x, y, w=10.0, h=60.0, color="#6e8fb4", crown=True):
    B.box((x, y, h / 2), (w, w, h), M(color, 0.25))
    for k in range(int(h // 4)):
        B.box((x, y, 3 + k * 4), (w + 0.2, w + 0.2, 0.25), M("#c9d4e2", 0.5))
    if crown:
        B.box((x, y, h + 3), (w * 0.5, w * 0.5, 6), M("#aab6c8", 0.4))
        B.box((x, y, h + 8), (0.4, 0.4, 6), M("#aab6c8", 0.4))


def burj(B, x, y, h=120.0):
    for i, (w, hh) in enumerate(((11, 0.34), (8.5, 0.28), (6, 0.22), (3.8, 0.16))):
        B.box((x, y, sum(0.5 * 0 for _ in range(1)) + h * sum(v for _, v in ((11, 0.34), (8.5, 0.28), (6, 0.22), (3.8, 0.16))[:i]) + h * hh / 2),
              (w, w, h * hh), M("#9fb6cf", 0.2))
    B.box((x, y, h + 6), (0.5, 0.5, 14), M("#c9d4e2", 0.3))


def lighthouse(B, x, y, h=20.0):
    B.cone((x, y, 0.0), 3.4, 2.2, h, M("#f2f2f2", 0.7), 10)
    for k in range(3):
        B.cone((x, y, 2 + k * 6), 3.2 - k * 0.35, 3.0 - k * 0.35, 2.4, M("#d93636", 0.7), 10)
    B.cone((x, y, h), 3.0, 3.0, 2.6, M("#fff3b0", 0.2), 10)
    B.cone((x, y, h + 2.6), 3.2, 0.0, 2.6, M("#555a66", 0.6), 10)


def bigben(B, x, y):
    B.box((x, y, 16), (6, 6, 32), M("#c9b98f", 0.9))
    B.box((x, y, 33), (7, 7, 8), M("#b9a97f", 0.9))
    for dx, dy in ((3.6, 0), (-3.6, 0), (0, 3.6), (0, -3.6)):
        B.box((x + dx, y + dy, 33), (0.3 if dx else 4.4, 0.3 if dy else 4.4, 4.4), M("#fff8ec", 0.4))
    B.cone((x, y, 37), 4.4, 0.0, 12, M("#4a5a4a", 0.7), 4, math.pi / 4)


# ------------------------------------------------------------------ interiors
def room_shell(name, W=36.0, D=24.0, H=11.0, floor="#a8683a", wall="#f3d9a4", wain="#8c3b2a", floor_rough=0.5):
    """Floor + four cutaway walls (any wall the camera is behind disappears). Returns the Batch for furniture."""
    X0, X1, Y0, Y1 = -W / 2, W / 2, -D * 0.55, D * 0.45
    plane(name + "_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, M(floor, floor_rough))
    walls = {"back": ((0, Y0), (W, 0.6), (0, Y0 + 0.3), (0, 1)), "front": ((0, Y1), (W, 0.6), (0, Y1 - 0.3), (0, -1)),
             "left": ((X0, 0), (0.6, D), (X0 + 0.3, 0), (1, 0)), "right": ((X1, 0), (0.6, D), (X1 - 0.3, 0), (-1, 0))}
    for nm, (c, sz, p, n) in walls.items():
        B = Batch(name + "_" + nm)
        B.box((c[0], c[1], 2.0), (sz[0], sz[1], 4.0), M(wain, 0.6))
        B.box((c[0], c[1], 4.0 + (H - 4.0) / 2), (sz[0], sz[1], H - 4.0), M(wall, 0.8))
        if nm == "back":
            for wx in (-W * 0.3, W * 0.3):
                B.box((wx, Y0 + 0.4, 6.4), (5.0, 0.2, 4.2), M("#fff8ec", 0.5))
                B.box((wx, Y0 + 0.52, 6.4), (4.4, 0.1, 3.6), M("#bfe3ff", 0.1))
        cutaway(B.build(), p, n)
    return Batch(name + "_furniture"), (X0, X1, Y0, Y1)


def sofa(B, x, y, w=9.0, color="#5d6b8a", face=1):
    B.box((x, y, 1.0), (w, 3.4, 2.0), M(color, 0.8))
    B.box((x, y - face * 1.4, 2.6), (w, 0.8, 2.4), M(color, 0.8))
    for sx in (-1, 1):
        B.box((x + sx * (w / 2 - 0.4), y, 1.9), (0.8, 3.4, 1.8), M(color, 0.8))


def table(B, x, y, w=8.0, d=4.0, h=2.6, color="#9a6a3c"):
    B.box((x, y, h), (w, d, 0.4), M(color, 0.6))
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + sx * (w / 2 - 0.4), y + sy * (d / 2 - 0.4), h / 2), (0.4, 0.4, h), M(color, 0.6))


def chair(B, x, y, face=1, color="#8a5a3a"):
    B.box((x, y, 1.4), (1.8, 1.8, 0.3), M(color, 0.7))
    B.box((x, y - face * 0.8, 2.4), (1.8, 0.3, 2.0), M(color, 0.7))
    for sx in (-0.7, 0.7):
        for sy in (-0.7, 0.7):
            B.box((x + sx, y + sy, 0.7), (0.25, 0.25, 1.4), M(color, 0.7))


def bed(B, x, y, color="#5d8ac9", face=1):
    B.box((x, y, 1.0), (7.0, 10.0, 1.6), M("#8a5a3a", 0.7))
    B.box((x, y, 2.0), (6.4, 9.4, 0.8), M("#fff8ec", 0.9))
    B.box((x, y + face * 1.0, 2.5), (6.4, 6.0, 0.4), M(color, 0.9))
    B.box((x, y - face * 4.0, 2.7), (4.4, 1.6, 0.8), M("#ffffff", 0.9))
    B.box((x, y - face * 5.2, 3.0), (7.0, 0.5, 4.0), M("#8a5a3a", 0.7))


def tv(B, x, y, face=1, w=7.0):
    B.box((x, y, 2.6), (w, 0.5, 4.0), M("#15181f", 0.2))
    B.box((x, y + face * 0.3, 2.6), (w - 0.6, 0.1, 3.4), M("#3a6ea5", 0.1))
    B.box((x, y, 0.7), (w + 1, 1.6, 1.4), M("#6b4423", 0.8))


def shelf(B, x, y, w=6.0, h=9.0, colors=("#d93636", "#2f6fdb", "#f2c230", "#2fb36b")):
    B.box((x, y, h / 2), (w, 1.4, h), M("#7a4a2c", 0.8))
    for k in range(4):
        for j in range(5):
            B.box((x - w / 2 + 0.8 + j * (w - 1.6) / 4, y + 0.3, 1.2 + k * 2.1), (0.7, 1.0, 1.4), M(colors[(j + k) % 4], 0.7))


def counter(B, x, y, w=10.0, color="#6b8f71", top="#efe7da"):
    B.box((x, y, 1.7), (w, 3.0, 3.4), M(color, 0.6))
    B.box((x, y, 3.5), (w + 0.2, 3.2, 0.3), M(top, 0.3))


def fridge(B, x, y, color="#e8e8ee"):
    B.box((x, y, 4.0), (3.4, 3.2, 8.0), M(color, 0.3))
    B.box((x + 1.0, y + 1.7, 5.0), (0.2, 0.2, 2.4), M("#9a9aa5", 0.3))


def desk(B, x, y, face=1, color="#9a6a3c"):
    table(B, x, y, 7.0, 3.4, 2.8, color)
    B.box((x, y - face * 0.4, 3.9), (2.6, 0.2, 1.8), M("#15181f", 0.2))
    B.box((x, y - face * 0.3, 3.9), (2.4, 0.1, 1.6), M("#3a6ea5", 0.1))
    B.box((x, y + face * 0.8, 3.1), (2.2, 0.8, 0.2), M("#333a46", 0.5))
    chair(B, x, y + face * 3.0, face)


def rug(B, x, y, w=10.0, d=7.0, c1="#a8322d", c2="#e8c040"):
    carpet(B, x, y, w, d, c1, c2)


def plant(B, x, y, s=1.0):
    B.box((x, y, 0.8 * s), (1.2 * s, 1.2 * s, 1.6 * s), M("#a8522d", 0.8))
    B.box((x, y, 2.4 * s), (2.0 * s, 2.0 * s, 1.8 * s), M("#3fa548", 0.8))


# ------------------------------------------------------------------ people-free crowd dressing helpers
def street_furniture(B, rng, x0, x1, y):
    for x in range(int(x0), int(x1), 28):
        lamp(B, x, y)
    for x in range(int(x0) + 10, int(x1), 56):
        bench(B, x, y + 2.0)
