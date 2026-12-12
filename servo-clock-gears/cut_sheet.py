#!/usr/bin/env python3
"""Plan B cut sheet: each brass tube, the post and the standoffs drawn separately at 1:1 on US
letter, with every tube's cut length and the window it may fall in. Numbers from stack_numbers.py
(servo_frame_b.scad's STACKB echo), so the sheet follows the model.

    cut_sheet.py OUT.pdf [-D var=value ...]

Print at 100% ("actual size"), then check the 50 mm bar with a ruler.
"""
import sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
from stack_numbers import numbers

out = sys.argv[1]
N = numbers([a for a in sys.argv[2:] if a != "-D"])
W, H = 215.9, 279.4                       # letter, mm
fig = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
X0 = 22                                     # left end of every part
inch = lambda mm: f'{mm / 25.4:.2f}"'
MM = lambda mm: f"{mm:.1f} mm ({inch(mm)})"


def txt(x, y, s, **kw):
    kw.setdefault("fontsize", 8); kw.setdefault("va", "baseline")
    ax.text(x, y, s, **kw)


def ruler(y, length):
    """mm ticks under a part, 0 at its left end."""
    ax.plot([X0, X0 + length], [y, y], color="0.25", lw=0.4)
    for m in range(0, int(length) + 1):
        h = 2.6 if m % 10 == 0 else (1.8 if m % 5 == 0 else 1.0)
        ax.plot([X0 + m, X0 + m], [y, y - h], color="0.25", lw=0.3)
        if m % 10 == 0:
            txt(X0 + m, y - 5.2, str(m), fontsize=5.5, ha="center", color="0.3")


def tube(y, od, name, nom, lo, hi, cut, tol, note, fc="#daa520", note_dy=0):
    txt(X0, y + 13, name, fontsize=10, weight="bold")
    txt(X0, y + 8.5, f"CUT {MM(cut)}  ± {tol:.1f} mm (± {inch(tol)})      any length {lo:.1f}–{hi:.1f} mm "
        f"({inch(lo)}–{inch(hi)}) fits      model {nom:.1f} mm", fontsize=7.5)
    ax.add_patch(Rectangle((X0 + lo, y - od / 2 - 2.5), hi - lo, od + 5, fc="#3cb371", alpha=0.25, ec="none"))
    ax.add_patch(Rectangle((X0 + cut - tol, y - od / 2 - 2.5), 2 * tol, od + 5, fc="#3cb371", alpha=0.45, ec="none"))
    for xx, c, ls in ((lo, "#14502e", "-"), (hi, "#14502e", "-"), (cut, "#a01010", "-")):
        ax.plot([X0 + xx] * 2, [y - od / 2 - 3, y + od / 2 + 3], color=c, lw=0.6, ls=ls)
    ax.add_patch(Rectangle((X0, y - od / 2), cut, od, fc=fc, ec="#5a4005", lw=0.5))
    txt(X0 + hi + 2, y - 1 + note_dy, note, fontsize=6.5, color="0.25", va="center")
    ruler(y - od / 2 - 3.5, np.ceil(hi) + 2)


def hexpart(y, body, stud, name, lines):
    txt(X0, y + 10, name, fontsize=10, weight="bold")
    af = 5.0
    ax.add_patch(Rectangle((X0, y - af / 2), body, af, fc="#c9a227", ec="#5a4005", lw=0.5))
    for k in (-af / 4, af / 4):
        ax.plot([X0, X0 + body], [y + k, y + k], color="#5a4005", lw=0.3)
    if stud:
        ax.add_patch(Rectangle((X0 + body, y - 1.25), stud, 2.5, fc="#d8c070", ec="#5a4005", lw=0.5))
        for m in np.arange(0.45, stud, 0.45):
            ax.plot([X0 + body + m] * 2, [y - 1.25, y + 1.25], color="#5a4005", lw=0.2)
    for k, s in enumerate(lines):
        txt(X0 + 45, y + 3 - 4.2 * k, s, fontsize=7.5)
    ruler(y - af / 2 - 1.5, body + stud + 2)


txt(X0, H - 18, "Planetary hour clock, Plan B: brass cut sheet and standoffs", fontsize=13, weight="bold")
txt(X0, H - 24.5, "Drawn 1:1. Print at 100% / \"actual size\" (not \"fit to page\"), then check the bars below with a ruler.",
    fontsize=8)
# scale bars
yb = H - 36
for x, L, lab in ((X0, 50, "50 mm"), (X0 + 80, 50.8, '2 in')):
    ax.add_patch(Rectangle((x, yb), L, 2.2, fc="black"))
    for m in np.arange(0, L + 0.01, 10 if lab == "50 mm" else 25.4 / 4):
        ax.plot([x + m] * 2, [yb, yb - 1.5], color="black", lw=0.5)
    txt(x + L / 2, yb + 3.5, lab + (" (must measure exactly)" if lab == "50 mm" else ""), ha="center", fontsize=7.5)

r = N["rows"]
tube(H - 68, N["tube_ods"][0], '5/32" tube — gold hand (inner, farther from the dial)', *r[0],
     "rides on the post; its gear\ngrub-screws ~4 mm from the\nwall-side end")
tube(H - 103, N["tube_ods"][1], '7/32" tube — hour hand (outer, nearer the dial)', *r[1],
     "set the dial end FLUSH with\nthe hour hand (0.6 mm window\nthere); the gear end takes the rest")
pl, (plo, phi) = N["post_len"], N["post_win"]
ptol = np.floor((min(pl - plo, phi - pl) - 0.3) * 2) / 2
tube(H - 138, 2.381, 'Post — size TBD (3/32" assumed; measure)', pl, plo, phi, pl, ptol,
     f"fixed; is ground. Includes the {N['post_stub']:g} mm\nstub out the back of the base for the\n"
     "ground lead (stub 3–8 mm OK).\nFront end = screen back: mount TBD", fc="#b8860b", note_dy=3)

hexpart(H - 168, N["pcb_standoff"], 0, f'Rear standoffs ×4: M2.5 × {N["pcb_standoff"]:g} mm female–female',
        ["bridge front → LED board back", "screwed from behind through the bridge",
         "(M2.5 × 8 screw: 5 mm bridge + 3 mm thread)"])
hexpart(H - 193, N["led_dial_gap"], 6, f'Front standoffs ×4: M2.5 × {N["led_dial_gap"]:g} mm male–female',
        ["LED board front → dial back (5 mm body)", "stud passes the 1.6 mm LED board into the rear one",
         "dial screws on from the front (M2.5 × 4)"])

# key and notes
yk = 52
ax.add_patch(Rectangle((X0, yk), 8, 3, fc="#3cb371", alpha=0.25)); txt(X0 + 10, yk + 0.6, "any length in this band fits", fontsize=7.5)
ax.add_patch(Rectangle((X0 + 62, yk), 8, 3, fc="#3cb371", alpha=0.6)); txt(X0 + 72, yk + 0.6, "aim here: cut ± tolerance", fontsize=7.5)
ax.plot([X0 + 124, X0 + 124], [yk - 0.5, yk + 3.5], color="#a01010", lw=0.8); txt(X0 + 126, yk + 0.6, "cut length", fontsize=7.5)
notes = [
    "Tube lengths are forgiving because each gear grub-screws wherever its mesh needs it, and the hands press on.",
    "Each window comes from where the two ends may land (see planB_stackup.png):",
    "    5/32\": wall end 0.2 clear of the pillar up to 1 mm below the grub hole; dial end flush with the gold hand,",
    "            at least 0.5 short of the screen.",
    "    7/32\": gear end 0.5 above the lower gear up to half-way into its own gear; dial end flush with the hour hand,",
    "            at least 0.4 short of the gold hand.",
    "Tubes: K&S .014\" wall, one size skipped between nested tubes so burrs don't bind. Deburr both ends of each.",
    f"From servo_frame_b.scad (stack_numbers.py): stock standoffs {N['pcb_standoff']:g} + {N['led_dial_gap']:g}; "
    "the hands are placeholders 1 mm thick, 3 and 5 mm above the dial.",
]
for k, s in enumerate(notes):
    txt(X0, yk - 7 - 4.3 * k, s, fontsize=7)
fig.savefig(out)
print("wrote", out)
for name, row in (("5/32", r[0]), ("7/32", r[1])):
    print(f"{name}: cut {row[3]:.1f} +/- {row[4]:.1f}, fits {row[1]:.1f}..{row[2]:.1f}")
print(f"post: {pl:.1f} +/- {ptol:.1f}, fits {plo:.1f}..{phi:.1f}")
