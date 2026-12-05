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
