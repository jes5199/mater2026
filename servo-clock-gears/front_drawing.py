#!/usr/bin/env python3
"""Flat front drawing of the clock, to scale: the dial face with the mechanism behind it.

    front_drawing.py SERVO_STL OUT_BASENAME [--scad servo_frame_b.scad]   -> .svg and .png

Every outline is the true footprint (z-projection) of the same positioned part
check_frame.py tests, so the drawing cannot drift from the model. View is from
the front (+z towards the viewer), +y up, units mm.
"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch
from matplotlib.path import Path
import os, check_frame
from check_frame import build

servo_stl, out = sys.argv[1], sys.argv[2]
if "--scad" in sys.argv:
    check_frame.SCAD = os.path.join(check_frame.HERE, sys.argv[sys.argv.index("--scad") + 1])
L, P = build(servo_stl)
PLAN_B = L.get("plan") == "B"


def outline(ax, m, **kw):
    """Draw a manifold's z-projection as one compound path (holes stay holes)."""
    polys = m.project().to_polygons()
    verts, codes = [], []
    for p in polys:
        p = np.asarray(p)
        verts += list(p) + [p[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), **kw))


fig, ax = plt.subplots(figsize=(11, 11))
ax.set_aspect("equal")
# back to front, so nearer parts draw over farther ones
layers = [
    ("base",        dict(fc="#b0c4de", ec="#4a6a8a", lw=0.8, alpha=0.55)),
    ("servo0",      dict(fc="#808080", ec="#303030", lw=0.8, alpha=0.6)),
    ("servo1",      dict(fc="#808080", ec="#303030", lw=0.8, alpha=0.6)),
    ("gearA0",      dict(fc="#2e8b57", ec="#14502e", lw=0.6, alpha=0.75)),
    ("gearA1",      dict(fc="#3cb371", ec="#14502e", lw=0.6, alpha=0.75)),
    ("gearB0",      dict(fc="#ffa500", ec="#8a5a00", lw=0.6, alpha=0.75)),
    ("gearB1",      dict(fc="#ffc04d", ec="#8a5a00", lw=0.6, alpha=0.75)),
    ("bridge",      dict(fc="#b0c4de", ec="#4a6a8a", lw=0.8, alpha=0.6)),
    ("controller",  dict(fc="#4169e1", ec="#1a2f7a", lw=0.8, alpha=0.45)),
    ("usb_c",       dict(fc="#ff6b6b", ec="#a02020", lw=0.6, alpha=0.35, ls="--")),
    ("j3",          dict(fc="white",   ec="black",   lw=0.6)),
    ("led_board",   dict(fc="none",    ec="#556b2f", lw=1.0)),
]
for name, kw in layers:
    outline(ax, P[name], **kw)

# pitch circles (dash-dot), and the dial face outline on top
if PLAN_B:
    g = L["gear"]; r_p = g["rf"] + 1.25          # rp = root + 1.25 mn (mn = 1)
    for i in range(L["n"]):                       # servo output axes lie IN the drawing plane
        M = L["pinion"][i]; c, u = M[:3, 3] + M[:3, 2] * g["fp"] / 2, M[:3, 2]
        ax.plot([c[0] - 45 * u[0], c[0] + 12 * u[0]], [c[1] - 45 * u[1], c[1] + 12 * u[1]], "k-.", lw=0.7)
        ax.plot(c[0], c[1], "k+", ms=8)
else:
    r_p = L["cd"] / 2
    for i, th in enumerate(L["angles"]):
        c = (L["cd"] * np.cos(np.radians(th)), L["cd"] * np.sin(np.radians(th)))
        ax.add_patch(Circle(c, r_p, fill=False, ls="-.", lw=0.7, ec="k"))
        ax.plot(*c, "k+", ms=8)
ax.add_patch(Circle((0, 0), r_p, fill=False, ls="-.", lw=0.7, ec="k"))
ax.add_patch(Circle((0, 0), L["pcb_r"], fill=False, lw=2.0, ec="black"))
# tube stack: concentric circles
for d, lab in [(6.5, "bore Ø6.5"), (5.5563, "7/32"), (3.9688, "5/32"), (3.175, "1/8 post")]:
    ax.add_patch(Circle((0, 0), d / 2, fill=False, lw=0.6, ec="#8b4513"))

def lab(x, y, t, tx, ty, **kw):
    ax.annotate(t, (x, y), (tx, ty), fontsize=8.5, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5), **kw)

R = L["pcb_r"]
lab(R * 0.707, R * 0.707, f"dial / LED board Ø{2 * R:.0f}", 70, 85)
if PLAN_B:
    cd = 2 * r_p
    lab(cd, -4, "helical pinion on servo horn\n18T 45°, lower level", 62, -12)
    lab(-cd, -4, "helical pinion,\nupper level (nearer the dial)", -62, -12)
    lab(4, -7, f"arbor helical gears\n18T mn1 45°, PCD {2 * r_p:.1f}", -40, -28)
    lab(0, 0, "tube stack: 1/8 post,\n5/32 far hand, 7/32 near hand", 30, -6)
    lab(45, 25, "STS3215 on its side\n(axis parallel to wall)", 72, 48)
    lab(-45, 25, "STS3215 on its side", -72, 48)
    lab(20, -30.5, "motor controller 65×30\n(18 mm-deep end)", 40, -72)
else:
    lab(L["cd"], 18, f"servo gear A, lower level\n30T m1.5, PCD {2 * r_p:.0f}", 72, 40)
    lab(-L["cd"], 18, "servo gear A, upper level\n(nearer the dial)", -72, 40)
    lab(0, 19, "arbor gears B\n(hour + gold hand)", -20, 58)
    lab(0, 0, "tube stack: 1/8 post,\n5/32 far hand, 7/32 near hand", 30, -6)
    lab(L["cd"], -30, "STS3215 servo\n(behind gear)", 72, -42)
    lab(-L["cd"], -30, "STS3215 servo\n(behind gear)", -72, -42)
    lab(20, -30.5, "motor controller 65×30\n(18 mm-deep end)", 40, -72)
lab(-47, -40.5, "USB-C plug keepout", -58, -78)
lab(0, 10, "J3", 12, 20)
for x in (-21, 21):   # wall keyholes (on the back face, under the base)
    ax.add_patch(Circle((x, 25), 8, fill=False, ls="--", lw=0.8, ec="#7a4a00"))
    ax.add_patch(Circle((x, 25), 4.5, fill=False, lw=0.8, ec="#7a4a00"))
ax.add_patch(Circle((0, -33), 8, fill=False, ls="--", lw=0.8, ec="#7a4a00"))
lab(-21, 25, "wall keyhole pad (on the back)", -50, 66 if not PLAN_B else 80)
lab(21, 25, "wall keyhole pad", 45, 62 if not PLAN_B else 80)
lab(0, -33, "anti-tip pad", -20, -60)
lab(-9.9, 9.9, "LED-board standoffs\nM2.5 at r14", -32, 28 if not PLAN_B else 20)
lab(0, 33, "frame post", 18, 45 if not PLAN_B else 62)

ax.set_xlim(-95, 95); ax.set_ylim(-95, 95)
ax.set_xlabel("x (mm)"); ax.set_ylabel("y (mm), up on the wall")
ax.grid(True, lw=0.3, alpha=0.4)
if PLAN_B:
    ax.set_title("PLAN B (servos on their sides, crossed helical gears), front view to scale\n"
                 "(dash-dot = arbor pitch circle and the servo output axes, %.1f mm off the arbor)" % (2 * r_p), fontsize=10)
else:
    ax.set_title("Planetary hour clock, front view to scale: dial outline, with the frame, servos and gears behind it\n"
                 "(dash-dot = pitch circles, centre distance %.0f mm)" % L["cd"], fontsize=10)
fig.tight_layout()
fig.savefig(out + ".svg"); fig.savefig(out + ".png", dpi=150)
print("wrote", out + ".svg", out + ".png")
