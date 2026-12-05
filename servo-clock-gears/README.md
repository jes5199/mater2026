# servo-clock-gears

1:1 spur gear pair to drive clock hands from a Feetech **STS3215-12V** servo:

- **Gear A** bolts onto the servo's stock **Ø20 round disc horn** through its
  four screw holes, centred on the disc by a shallow recess.
- **Gear B** bores onto a **brass tube** (one gear per tube size), so nested
  tubes can carry separate hands.

Everything comes from one parametric OpenSCAD file, `servo_clock_gears.scad`
(`part = "A" | "B" | "coupon" | "pair"`).

## Defaults (open questions are marked ?)

| | |
|---|---|
| Teeth | module 1.5, 30 teeth, 20° pressure angle, pitch Ø45, OD Ø48 |
| Centre distance | **45.0 mm** (? fixed by the clock layout) |
| Backlash | 0.20 mm total (about 0.5° of hand slop) — FDM-friendly |
| Face width | 6 mm |
| Gear A | 7.2 thick; recess Ø20.3 × 1.2 deep; 4 × Ø3.4 on Ø14 PCD at 45° with Ø6.4 head counterbores (3.6 under the head → stock M3x6 screws reach 2.4 into the 2.5 horn); Ø6 centre hole for the spline screw and driver |
| Gear B | bore = tube OD + `bore_fit` (0.10 until the coupon says otherwise); 8 mm hub with a radial M3 grub screw and a captive M3 nut slot |
| Tubes | K&S telescoping 1/8, 5/32, 3/16, 7/32, 1/4" (? which ones jes has) |

## The horn, and why the recess is only 1.2 deep

The horn dimensions are **measured from CAD, not from a physical part**: the
SO-ARM100 project's servo mesh with and without the horn
(`Simulation/SO101/assets/sts3215_03a_v1.stl` vs `..._no_horn_v1.stl`).
Measured: disc Ø20.0 × 2.5 thick, four Ø2.5 holes at (±4.95, ±4.95), so a
Ø14.0 PCD square pattern; centre Ø5.4 counterbore, spline screw head 1.5 proud.

The horn face is only **1.7 mm above the servo case top**, and gear A
overhangs the whole case. A 2.0 deep recess would sink the gear 0.3 mm into
the case; 1.2 leaves 0.5 mm clearance (checked against the CAD mesh).
**Caliper the real horn before printing a batch:** disc OD, hole spacing,
and how far its face stands above the case.

## Print order

1. `stl/bore_coupon.stl` — a labelled test plate: one hole per tube size
   (columns) × fit allowance +0 / +0.1 / +0.2 / +0.3 mm (rows). Push each tube
   in, pick the row with the grip you want, and set `bore_fit` to it.
2. `stl/gearA_sts3215_horn.stl` — print recess side down.
3. `stl/gearB_tube_<size>.stl` — print teeth side down (hub up).

## Rebuild

```
openscad -D 'part="A"' -o stl/gearA_sts3215_horn.stl servo_clock_gears.scad
openscad -D 'part="B"' -D 'bore_d=4.76' -o stl/gearB_tube_3-16in.stl servo_clock_gears.scad
openscad -D 'part="coupon"' -o stl/bore_coupon.stl servo_clock_gears.scad
```

Previews: `render_*.png` are rendered from the STLs via `preview_scene.scad`.

## Checks done

- Tooth profile: the 2D involute was exported and inspected (it tapers
  root → tip).
- Mesh: the 2D intersection of the two gears at 12 rotations across one tooth
  pitch is **empty** at the 45.0 centre distance. Overlap first appears when
  the centre distance is cut by about 0.3 mm (radial play ≈ backlash / (2·tan 20°) = 0.27).
  The same check reports overlap at −0.3, so it can fail.
- Case clearance: gear A's underside vs the highest servo point under the
  overhang: −0.30 at a 2.0 recess (fails), +0.50 at 1.2 (chosen).

---

# Servo frame (for the planetary hour clock)

`servo_frame.scad` holds the servos at the right heights so each gear A meshes
with its own gear B on the coaxial arbor, and mounts the clock's PCB stack
([planetaryhourclock2026](https://github.com/jes5199/planetaryhourclock2026),
`hardware/`). +z points to the clock's front; looking from the front, +y is up.

**Arbor** (from the clock's hardware README): a fixed 5/32" post (holds the
AMOLED, carries its wires) → the gold hand's 3/16" tube → the hour hand's 7/32"
tube. Level 0 (lower gear, hub down) is the gold hand; level 1 (upper gear, hub
up) is the hour hand. Gear levels are 7.5 apart (6 face + 1.5 gap).

| Part | Defaults |
|---|---|
| `stl/frame_base.stl` (167 × 80 × 61, prints flat) | servo pockets (8 walls, 0.3 clearance; the upper servo on a 7.5 riser), 4 × M2 per servo up into its underside holes (M2x10, counterbored from below), a cable window under each connector, a Ø23 relief under each output axis (bottom idler horn), a Ø14 pillar that clamps the fixed post with an M3 grub screw (its wires leave out the back), 2 posts for the bridge, 4 × M3 mounting holes beside the posts |
| `stl/frame_bridge.stl` (prints flat) | screws to the posts (M3 self-tappers), bushes the 7/32" tube, and carries the 4 M2.5 standoffs (r 14, diagonals) to the LED board; notched under the motor controller's deep end, with a window J3's plug passes through |

Servos sit at 3 and 9 o'clock with their bodies pointing **down** (tangential):
pointing radially outward they'd reach r 83, outside the Ø146 dial. Everything
behind the dial stays inside r 72.

**Motor controller** (jes's photo): mostly 12 mm deep behind the LED board, 18 mm over
the DC-jack end where both servo JSTs are. Mounted as `gen_leds.py` assumes (parts
facing back, DC jack towards J2), that end is at +x (right, seen from the front);
the USB-C is at the −x end, with a plug keepout that nothing enters. Servo
leads: from the JST end, back past the bridge's notch, then to each servo's
connector through the cable window channel behind the base.

**Clock stack in the model** (`clock_piece()`): 13 mm standoffs from the bridge to the
LED board (the controller's 12 + 1; its 18 mm end sits in the bridge's notch, and J3
with its plug, assumed 16, passes through the window), LED board 1.6, 3 gap, dial 0.8 (KiCad outlines and holes), hour hand
3 above the dial, gold hand 5 above it, AMOLED (Ø46 × 8 assumed). Hands are
placeholders: the clock repo has no hand geometry. Depth from the back plate to the
screen front is about 100 mm, plus 10 off the wall.

## Wall mounting

The base is the back of the clock. Three Ø16 pads hold it **10 mm off the wall**, leaving a
channel for the servo cables (out through the cable windows, then round the bottom
edge to the motor controller) and the screen wires (out the back of the post).
The two top pads, at (±21, +25), have **keyhole slots** for #8 / M4 pan-head
screws: the head goes in the Ø9 hole, then the clock drops 8 mm so the shank rides
to the top of the 4.6 slot. The lip is 2.5 thick, with a 4.5 deep head pocket behind
it. The plain pad at 6 o'clock (0, −33) stops the clock tipping. Power: the DC jack is
on the LED board at 6 o'clock, mouth pointing down, so the cord drops straight down the wall.

Estimated mass is about 334 g (servo and board weights typical; PLA at about 40% of
solid). The centre of mass is about 32 mm below the keyholes and 66 mm out from the
wall, so the screws carry roughly 3.8 N of pull-out from the tipping moment.

## Checks (`check_frame.py`, `assembly_section.py`)

```
python check_frame.py /path/to/sts3215_03a_v1.stl          # exit 1 on any collision
python assembly_section.py /path/to/sts3215_03a_v1.stl section.png
```

Needs numpy, trimesh, networkx, manifold3d (and matplotlib for the section). The servo mesh
is the SO-ARM100 project's `Simulation/SO101/assets/sts3215_03a_v1.stl` (not copied here).

The checker places every part as the scene does (the layout comes from
`servo_frame.scad`'s LAYOUT echo) and, for all 190 pairs of the 20 parts, computes
the boolean intersection volume and the minimum gap with manifold3d. It also fails
if the frame, servos or gears reach outside the dial's radius. A wall plane is one of
the parts, so nothing may poke through the back. Current result (21 parts, 210 pairs):
**0 collisions** (22 parts, 231 pairs, with the controller's two depths and the USB-C keepout); tightest gaps are the nested tubes (0.04) and the gear mesh (0.10).
It has been seen to fail: a servo sunk 1 mm (201 mm³), gears out of phase (65 mm³ per
pair), a 10 mm standoff (motor controller into the bridge, 1351 mm³), radial
servos (outside the dial, r 80.9), a 5 mm wall gap (the pads into the wall, 2115 mm³), an 11 mm
standoff (the controller into the bridge, 256 mm³), and the 18 mm zone moved off the notch (750 mm³).

## Renders

`assembly_front_iso.png`, `assembly_back_iso.png` (shows the wall pads and keyholes; OpenSCAD preview of `frame_scene.scad`),
`assembly_section.png` (true cut at y = 0 through the arbor and both servo axes),
`assembly_section_y-30.png` (through the motor controller),
`frame_only_iso.png`.
