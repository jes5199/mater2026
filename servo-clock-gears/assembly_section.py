#!/usr/bin/env python3
"""True cross-section of the whole assembly (the same meshes check_frame.py checks).

    assembly_section.py SERVO_STL OUT.png [--y 0] [-D var=value ...]

Cuts every part with the plane y = Y (through the arbor and both servo axes
at the default), and draws the cut faces, front of the clock at the top.
"""
import argparse, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from check_frame import build

COL = {"base": "lightsteelblue", "bridge": "lightsteelblue", "servo": "dimgray", "gearA": "seagreen",
       "gearB": "orange", "post": "saddlebrown", "tube0": "darkgoldenrod", "tube1": "goldenrod",
       "led_board": "darkolivegreen", "dial": "black", "standoffs": "silver", "controller": "royalblue",
       "j3": "lightgray", "usb_c": "salmon", "screen": "midnightblue", "hand0": "gold", "hand1": "lightgray",
       "wall": "wheat"}

def colour(name):
    return next((c for k, c in COL.items() if name.startswith(k)), "red")

ap = argparse.ArgumentParser()
ap.add_argument("servo_stl"); ap.add_argument("out"); ap.add_argument("--y", type=float, default=0.0)
ap.add_argument("-D", action="append", default=[])
a = ap.parse_args()
L, parts = build(a.servo_stl, a.D)
fig, ax = plt.subplots(figsize=(16, 8))
for name, m in parts.items():
    # rotate so the cutting plane y=Y becomes z=0: (x, y, z) -> (x, -z, y)
    cs = m.translate([0, -a.y, 0]).rotate([90, 0, 0]).slice(0.0)
    polys = cs.to_polygons()
    if not polys: continue
    verts, codes = [], []
    for p in polys:
        p = np.asarray(p); xy = np.column_stack([p[:, 0], -p[:, 1]])   # back to (x, z)
        verts += list(xy) + [xy[0]]; codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 1) + [Path.CLOSEPOLY]
    ax.add_patch(PathPatch(Path(verts, codes), facecolor=colour(name), edgecolor="k", lw=0.3))
ax.set_aspect("equal"); ax.autoscale_view(); ax.grid(True, lw=0.3, alpha=0.5)
ax.set_xlabel("x (mm), looking from below the clock"); ax.set_ylabel("z (mm): back plate at 0, dial towards the top")
ax.set_title(f"Section at y = {a.y:g}: frame, servos, gears, tubes, LED board, dial, hands, screen")
plt.tight_layout(); plt.savefig(a.out, dpi=110)
print("wrote", a.out)
