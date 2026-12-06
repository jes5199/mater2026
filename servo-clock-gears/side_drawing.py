#!/usr/bin/env python3
"""Flat side elevation of the wall-mounted clock, to scale: the stack in depth.

    side_drawing.py SERVO_STL OUT_BASENAME [--scad servo_frame_b.scad]  -> .svg and .png

Each part's true silhouette seen from the clock's right side (projected along x),
from the same positioned parts check_frame.py tests. Horizontal: distance out
from the wall (mm); vertical: y, up on the wall.
"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path
import os, check_frame
from check_frame import build

servo_stl, out = sys.argv[1], sys.argv[2]
if "--scad" in sys.argv:
    check_frame.SCAD = os.path.join(check_frame.HERE, sys.argv[sys.argv.index("--scad") + 1])
L, P = build(servo_stl)
PLAN_B = L.get("plan") == "B"
WALL = P["wall"].bounding_box()[5]          # wall face z: horizontal origin


def side(m):
    """Rotate so x' = z (depth) and project along the old x."""
    return m.rotate([0, 90, 0]).translate([-WALL, 0, 0])


def outline(ax, m, **kw):
    verts, codes = [], []
    for p in side(m).project().to_polygons():
        p = np.asarray(p)
        verts += list(p) + [p[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), **kw))


def zr(name):                                # depth extent of a part, from the wall
    b = P[name].bounding_box()
    return b[2] - WALL, b[5] - WALL


fig, ax = plt.subplots(figsize=(13, 10))
ax.set_aspect("equal")
layers = [
    ("wall",            dict(fc="#f5deb3", ec="#8a7350", lw=0.8)),
    ("base",            dict(fc="#b0c4de", ec="#4a6a8a", lw=0.8, alpha=0.7)),
    ("servo0",          dict(fc="#808080", ec="#303030", lw=0.8, alpha=0.55)),
    ("servo1",          dict(fc="#808080", ec="#303030", lw=0.8, alpha=0.55)),
    ("gearB0",          dict(fc="#ffa500", ec="#8a5a00", lw=0.6, alpha=0.8)),
    ("gearB1",          dict(fc="#ffc04d", ec="#8a5a00", lw=0.6, alpha=0.8)),
    ("gearA0",          dict(fc="#2e8b57", ec="#14502e", lw=0.6, alpha=0.6)),
    ("gearA1",          dict(fc="#3cb371", ec="#14502e", lw=0.6, alpha=0.6)),
    ("bridge",          dict(fc="#b0c4de", ec="#4a6a8a", lw=0.8, alpha=0.8)),
    ("standoffs_rear",  dict(fc="silver",  ec="0.4",     lw=0.6)),
    ("controller",      dict(fc="#4169e1", ec="#1a2f7a", lw=0.8, alpha=0.5)),
    ("j3",              dict(fc="white",   ec="black",   lw=0.6)),
    ("led_board",       dict(fc="#556b2f", ec="#2f3d18", lw=0.6)),
    ("standoffs_front", dict(fc="silver",  ec="0.4",     lw=0.6)),
    ("dial",            dict(fc="#151517", ec="black",   lw=0.6)),
    ("post",            dict(fc="#b8860b", ec="#5a4005", lw=0.5)),
    ("tube0",           dict(fc="#b8860b", ec="#5a4005", lw=0.5)),
    ("tube1",           dict(fc="#daa520", ec="#5a4005", lw=0.5)),
    ("hand0",           dict(fc="gold",    ec="#7a6500", lw=0.6)),
    ("hand1",           dict(fc="whitesmoke", ec="0.3",  lw=0.6)),
    ("screen",          dict(fc="#0d0d33", ec="black",   lw=0.6)),
]
for name, kw in layers:
    outline(ax, P[name], **kw)


def lab(x, y, t, tx, ty):
    ax.annotate(t, (x, y), (tx, ty), fontsize=8.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))


def dim(z0, z1, y, text, dy=3):
    ax.annotate("", (z0, y), (z1, y), arrowprops=dict(arrowstyle="<->", lw=0.7, color="#a01010"))
    ax.text((z0 + z1) / 2, y + dy, text, ha="center", va="bottom", fontsize=8, color="#a01010")


z = {n: zr(n) for n, _ in layers}
mid = lambda n: sum(z[n]) / 2
if PLAN_B:
    for i in range(L["n"]):
        gz0 = L["arbor"][i][2, 3] - WALL; gz1 = gz0 + L["gear"]["fa"]      # teeth only, not the hub
        lab((gz0 + gz1) / 2, -11, f"level {i + 1} teeth: {gz0:.1f}–{gz1:.1f}\n"
            + ("lower (right servo)" if i == 0 else "upper (left servo)"), 18 + 24 * i, -80 + 10 * i)
    lab(mid("gearA0"), -4, "helical pinions (servo axes\nrun into the page)", 0, -50)
    lab(mid("servo1"), 30, "STS3215s on their sides\n(24.8 mm of depth each)", 40, 85)
    lab(12, -20, "base / back plate\n(+ wall pads)", 8, 62)
    lab(z["wall"][1] - 2, 55, "wall", -12, 105)
    lab(mid("bridge"), -8, "bridge", 80, -30)
else:
    for i in range(L["n"]):
        gz0, gz1 = z[f"gearA{i}"]
        lab(mid(f"gearA{i}"), -15 - 5 * i, f"gear level {i + 1}: z {gz0:.1f}–{gz1:.1f}\n"
            + ("lower (right servo)" if i == 0 else "upper (left servo)"), 28 + 36 * i, -80 - 10 * i)
    lab(30, -30, "STS3215 servos\n(two heights)", 20, -62)
    lab(12, -5, "base / back plate\n(+ wall pads)", 12, 68)
    lab(z["wall"][1] - 2, 55, "wall", -12, 80)
    lab(mid("bridge"), 30, "bridge", 72, 55)
lab(mid("controller"), -38, "motor controller\n12 mm, 18 mm at JST end", 122, -62)
lab(mid("led_board"), 60, "LED board", 95, 85)
lab(mid("dial"), -66, "dial", 110, -80)
lab(mid("screen"), 20, "AMOLED screen", 125, 45)
lab(mid("hand0"), 2, "hands on\n3/16 + 7/32 tubes", 128, -25)
lab(mid("post"), 0, "5/32 post", 105, -45)

# depth dimensions, from the wall face
ytop = 95
dim(0, 10, -95, "wall gap 10", -8)
dim(0, z["led_board"][0], ytop + 8, f"wall → LED board back {z['led_board'][0]:.1f}")
dim(0, z["dial"][1], ytop + 16, f"wall → dial front {z['dial'][1]:.1f}")
dim(0, z["screen"][1], ytop + 24, f"wall → screen front (overall depth) {z['screen'][1]:.1f}")
h0 = min(z["hand0"][0], z["hand1"][0]); h1 = max(z["hand0"][1], z["hand1"][1])
dim(z["dial"][1], h0, -95, f"dial → hand {h0 - z['dial'][1]:.1f}", -8)
dim(h1, z["screen"][0], 70, f"hand → screen {z['screen'][0] - h1:.1f}", 6)
dim(z["controller"][1] - 18, z["controller"][1], -56, "controller 18", -6)
for zz in (z["dial"][1], z["screen"][1], z["led_board"][0], 10):
    ax.axvline(zz, color="#a01010", lw=0.4, ls=":")

ax.set_xlim(-25, 145); ax.set_ylim(-105, 125)
ax.set_xlabel("distance out from the wall (mm)"); ax.set_ylabel("y (mm), up on the wall")
ax.grid(True, lw=0.3, alpha=0.4)
ax.set_title(("PLAN B (servos on their sides), " if PLAN_B else "Planetary hour clock, ")
             + "side elevation to scale (seen from the right; silhouettes)", fontsize=10)
fig.tight_layout()
fig.savefig(out + ".svg"); fig.savefig(out + ".png", dpi=150)
print("wrote", out + ".svg", out + ".png")
for n in ("base", "servo0", "servo1", "gearA0", "gearA1", "gearB0", "gearB1", "bridge", "controller",
          "led_board", "dial", "hand0", "hand1", "screen"):
    print(f"{n:12s} z {z[n][0]:6.1f} .. {z[n][1]:6.1f}")
