#!/usr/bin/env python3
"""Plan B axial stack-up: brass tube lengths, the allowed error on each, and the
board standoffs, drawn as a section through the arbor (the x-z plane, which
holds both servo axes' centres) to scale.

    stackup_drawing.py OUT_BASENAME [-D var=value ...]     -> .svg and .png, table on stdout

All numbers come from servo_frame_b.scad (its STACKB echo), so the drawing
follows the model. The tolerance windows are rules, written out below:

  tube bottom (gear end)
    level 0, hub toward the wall: no lower than 0.2 above the pillar top (it must not
      rub on it), no higher than 1.0 below the grub-screw hole (the M3 grub must bite
      on full tube)
    level 1, hub toward the dial: no lower than 0.5 above level 0's teeth, no higher
      than half-way up its own teeth (the bore then grips the tube for at least the
      hub plus half the teeth)
  tube top (hand end): at least flush with the top of its hand (hand pressed on the end);
    level 0 at most 0.5 short of the screen back; level 1 at most 0.4 short of the
    level 0 hand (so that hand never rides on this tube's end)

Each gear is placed by its mesh and grub-screwed where it belongs; the hands sit at
their design heights. A tube length L fits if some placement puts both of its ends in
their windows, i.e. L lies in [top_lo - bot_hi, top_hi - bot_lo].
"""
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import check_frame as cf

cf.SCAD = os.path.join(cf.HERE, "servo_frame_b.scad")
out = sys.argv[1]
defs = [a for a in sys.argv[2:] if a != "-D"]
f = [eval(x) for x in cf.echo_line(defs, "STACKB")]
(gear_z, hub_len, axial_gap, pillar_top, bridge_z, bridge_t, pcb_standoff, led_back, led_t, dial_back, dial_t,
 screen_z, screen_t, hand_z, hand_t, tube_span, post_span, base_t, hg_fa, tube_ods, post_od, hg_ra, hg_cd, b_zc,
 hub_wall, bore_fit, pillar_d, wall_gap, led_dial_gap) = f
dial_front = dial_back + dial_t
hand_lo = [dial_front + h for h in hand_z]
hand_hi = [h + hand_t for h in hand_lo]
GRUB_R = 1.6

# ---- windows ----
bot = [(pillar_top + 0.2, gear_z[0] - hub_len / 2 - GRUB_R - 1.0),
       (gear_z[0] + hg_fa + 0.5, gear_z[1] + hg_fa / 2)]
top = [(hand_hi[0], screen_z - 0.5),
       (hand_hi[1], hand_lo[0] - 0.4)]
names = ['5/32" (gold hand, farther from the dial)', '7/32" (hour hand, nearer the dial)']
rows = []
for i in range(2):
    nom = tube_span[i][1] - tube_span[i][0]
    lo, hi = top[i][0] - bot[i][1], top[i][1] - bot[i][0]
    assert lo < nom < hi + 1e-9 or abs(nom - hi) < 1e-9 or abs(nom - lo) < 1e-9, (i, lo, nom, hi)
    cut = round((lo + hi) / 2 * 2) / 2
    tol = np.floor((min(cut - lo, hi - cut) - 0.3) * 2) / 2
    rows.append((nom, lo, hi, cut, tol))
    print(f"tube {i} {names[i]}: model span z {tube_span[i][0]:.1f}..{tube_span[i][1]:.1f} = {nom:.1f} mm; "
          f"fits {lo:.1f}..{hi:.1f}; cut {cut:.1f} +/- {tol:.1f}  (bottom end z {bot[i][0]:.1f}..{bot[i][1]:.1f}, "
          f"top end z {top[i][0]:.1f}..{top[i][1]:.1f})")
post_len = post_span[1] - post_span[0]
print(f"post 1/8\": z {post_span[0]:.1f}..{post_span[1]:.1f} = {post_len:.1f} mm (base back face to the screen back)")
print(f"standoffs: rear (bridge front -> LED board back) {pcb_standoff:.1f}; front (LED board -> dial back) {led_dial_gap:.1f}")
print(f"wall -> dial front {dial_front + base_t + wall_gap:.1f}; wall -> screen front {screen_z + screen_t + base_t + wall_gap:.1f}")

# ---- drawing: horizontal z (out from the base plate), vertical x (radius, both sides) ----
fig, ax = plt.subplots(figsize=(11.5, 12.5))
ax.set_aspect("equal")
def box(z0, z1, r0, r1, both=True, **kw):
    for s in ((1, -1) if both else (1,)):
        a, b = sorted((s * r0, s * r1))
        ax.add_patch(Rectangle((z0, a), z1 - z0, b - a, **kw))
R = 40           # boards drawn to here (they are Ø146)
grey = dict(fc="#b0c4de", ec="#4a6a8a", lw=0.8)
box(-base_t, 0, post_od / 2 + 0.15, R, **grey)                                   # base plate
box(0, pillar_top, post_od / 2 + 0.15, pillar_d / 2, **grey)                     # pillar
box(bridge_z, bridge_z + bridge_t, tube_ods[1] / 2 + 0.2, 17.5, **grey)          # bridge
box(-base_t - wall_gap - 2, -base_t - wall_gap, 0, R, fc="#f5deb3", ec="#8a7350", lw=0.8)    # wall
for i in range(2):                                                                # arbor gears
    bd = tube_ods[i] + bore_fit
    hub = (gear_z[i] - hub_len, gear_z[i]) if i == 0 else (gear_z[i] + hg_fa, gear_z[i] + hg_fa + hub_len)
    kw = dict(fc="#ffa500" if i == 0 else "#ffc04d", ec="#8a5a00", lw=0.7, alpha=0.85)
    box(gear_z[i], gear_z[i] + hg_fa, bd / 2, hg_ra, **kw)
    box(*hub, bd / 2, bd / 2 + hub_wall, **kw)
    gz = (hub[0] + hub[1]) / 2                                                    # grub screw
    ax.add_patch(Rectangle((gz - GRUB_R, bd / 2), 2 * GRUB_R, hub_wall, fc="white", ec="#8a5a00", lw=0.5, hatch="///"))
    s = 1 if i == 0 else -1                                                       # pinion: axis into the page
    ax.add_patch(Circle((b_zc[i], s * hg_cd), hg_ra, fc="#2e8b57", ec="#14502e", alpha=0.45, lw=0.7))
    ax.plot(b_zc[i], s * hg_cd, "k+", ms=7)
box(bridge_z + bridge_t, led_back, 13, 15, fc="silver", ec="0.4", lw=0.6)          # rear standoffs (r 14)
box(led_back, led_back + led_t, 3.25, R, fc="#556b2f", ec="#2f3d18", lw=0.6)       # LED board
box(led_back + led_t, dial_back, 13, 15, fc="silver", ec="0.4", lw=0.6)             # front standoffs
box(dial_back, dial_front, 3.25, R, fc="#151517", ec="black", lw=0.6)               # dial
box(screen_z, screen_z + screen_t, 0, 23, fc="#0d0d33", ec="black", lw=0.6)         # screen
box(hand_lo[1], hand_hi[1], tube_ods[1] / 2, 30, both=False, fc="whitesmoke", ec="0.3", lw=0.6)   # hour hand (up)
box(hand_lo[0], hand_hi[0], tube_ods[0] / 2, 34, both=False, fc="gold", ec="#7a6500", lw=0.6)     # gold hand (up)
# brass: post, then the tubes (walls only, 0.36 = K&S .014")
box(*post_span, 0, post_od / 2, both=False, fc="#b8860b", ec="#5a4005", lw=0.4)
box(*post_span, -post_od / 2, 0, both=False, fc="#b8860b", ec="#5a4005", lw=0.4)
for i in range(2):
    box(*tube_span[i], tube_ods[i] / 2 - 0.36, tube_ods[i] / 2, fc="#daa520" if i else "#cd950c", ec="#5a4005", lw=0.4)
    # windows for the ends, shaded green on the -x side just outside the tube
    for (a, b) in (bot[i], top[i]):
        ax.add_patch(Rectangle((a, -tube_ods[i] / 2 - 1.6 - 1.4 * i), b - a, 1.2, fc="#3cb371", ec="#14502e", lw=0.4, alpha=0.8))

def dim(z0, z1, y, text, dy=1.2, c="#a01010", fs=8):
    ax.annotate("", (z0, y), (z1, y), arrowprops=dict(arrowstyle="<->", lw=0.7, color=c))
    ax.text((z0 + z1) / 2, y + dy, text, ha="center", va="bottom" if dy > 0 else "top", fontsize=fs, color=c)
for z in (tube_span[0][0], tube_span[0][1], tube_span[1][0], tube_span[1][1]):
    ax.axvline(z, color="#a01010", lw=0.3, ls=":")
for i, y in ((0, -52), (1, -46)):
    nom, lo, hi, cut, tol = rows[i]
    dim(*tube_span[i], y, f'{"5/32" if i == 0 else "7/32"} tube: {nom:.1f} in the model; '
        f'anything {lo:.1f}–{hi:.1f} fits → cut {cut:.1f} ± {tol:.1f}', dy=-1.0)
dim(*post_span, -58, f'1/8 post {post_len:.1f} (base back → screen back)', dy=-1.0, c="#5a4005")
dim(bridge_z + bridge_t, led_back, 18, f"rear\nstandoffs\n{pcb_standoff:g}", dy=1.0, c="0.25")
dim(led_back + led_t, dial_back, -24, f"front\nstandoffs\n{led_dial_gap:g}", dy=-1.0, c="0.25")
dim(dial_front, hand_lo[1], 31, f"{hand_z[1]:g}", dy=0.6, c="0.25", fs=7)
dim(hand_hi[0], screen_z, 37, f"{screen_z - hand_hi[0]:g}", dy=0.6, c="0.25", fs=7)
dim(gear_z[0] + hg_fa, gear_z[1], -20, f"{gear_z[1] - gear_z[0] - hg_fa:g} between gear faces", dy=-0.8, c="0.25", fs=7)
dim(pillar_top, gear_z[0] - hub_len, 9, f"{axial_gap:g}", dy=0.6, c="0.25", fs=7)
dim(gear_z[1] + hg_fa + hub_len, bridge_z, 9, f"{axial_gap:g}", dy=0.6, c="0.25", fs=7)

def lab(x, y, t, tx, ty):
    ax.annotate(t, (x, y), (tx, ty), fontsize=8, ha="center", va="center",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="0.6", lw=0.5))
lab(-base_t / 2, 30, "base plate", -9, 47)
lab(-base_t - wall_gap - 1, 10, "wall", -16, 30)
lab(pillar_top / 2, 5, "pillar", 2, 16)
lab(b_zc[0], hg_cd + 8, "level 0 pinion (servo axis\ninto the page)", 26, 47)
lab(b_zc[1], -hg_cd - 8, "level 1 pinion", 14, -38)
lab(gear_z[0] + hg_fa / 2, 10, "level 0 arbor gear\n(hub toward the wall)", 22, 33)
lab(gear_z[1] + hg_fa / 2, -10, "level 1 arbor gear\n(hub toward the dial)", 34, -28)
lab(gear_z[0] - hub_len / 2, 4.5, "M3 grub", 10, 22)
lab(bridge_z + 2, 12, "bridge (7/32 turns\nin its bushing)", 42, 30)
lab(led_back + 0.8, 35, "LED board", 52, 46)
lab(dial_back + 0.4, 38, "dial", 60, 46)
lab(hand_lo[0], 33, "gold hand (on 5/32)", 76, 26)
lab(hand_lo[1], 29, "hour hand (on 7/32)", 76, 20)
lab(screen_z + 4, 15, "AMOLED (assumed 8 thick)", 80, 33)
lab(top[0][0], -tube_ods[0] / 2 - 1.0, "green = where each\ntube end may land", 76, -34)
ax.set_xlim(-18, 86); ax.set_ylim(-62, 52)
ax.set_xlabel("z (mm) out from the base plate's front face  (wall at %.0f)" % (-base_t - wall_gap))
ax.set_ylabel("x (mm): section through the arbor and both servo axes")
ax.grid(True, lw=0.3, alpha=0.35)
ax.set_title("PLAN B axial stack-up, to scale: brass tube lengths and the error each can take\n"
             "(boards and hands cut off at r 30–40; hands are placeholders: 1 thick, %g and %g above the dial)"
             % (hand_z[1], hand_z[0]), fontsize=10)
fig.tight_layout()
fig.savefig(out + ".svg"); fig.savefig(out + ".png", dpi=150)
print("wrote", out + ".svg", out + ".png")
