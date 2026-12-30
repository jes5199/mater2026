# servo-clock-gears

1:1 spur gear pair to drive clock hands from a Waveshare **ST3215 (7.4 V version)** servo,
run from a 7.2–7.4 V servo supply (jes, 2026-12-27; earlier notes said STS3215-12V). The
ST3215 is Waveshare's STS3215: the 7.4 V and 12 V versions share the case, spline and
Ø20 horn, so none of the geometry here changes:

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
| Gear A | 7.2 thick; recess Ø20.3 × 1.2 deep; 4 × Ø3.4 on Ø14 PCD at 45° with Ø6.4 head counterbores (3.6 under the head → M3x6 machine screws reach 2.4 into the 2.5 horn's threaded holes); Ø6 centre hole for the spline screw and driver |
| Gear B | bore = tube OD + `bore_fit` (**0.30**, from jes's printed coupon: both his tubes fit the +0.3 row); 8 mm hub with a radial M3 grub screw and a captive M3 nut slot |
| Tubes | jes's hand tubes: **5/32"** (the hand farther from the dial) inside **7/32"** (the hand nearer the dial). STLs exist for 1/8, 5/32, 3/16, 7/32, 1/4" |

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

**Vendor drawing (from jes, 2026-12-07) agrees; no gear changes.** "Main shaft metal
rudder plate": Ø19.95 disc with a 2.5 flange (CAD: Ø20.0 × 2.5), and 4 × **M3 threaded**
holes on Ø14 (the CAD's Ø2.5 holes are the M3 tap drill). So the gear screws are
**M3x6 machine screws**, not self-tappers, and no longer than 6: they reach 2.4 into the
2.5 flange. The Ø9 × 2.0 boss carries the 25T spline socket, so it faces the servo and
the gear never touches it; the gear seats on the flat face around the Ø3.2 screw hole.
The Ø20.3 recess gives 0.35 clearance on Ø19.95. The same holds for Plan B's pinion,
which uses the same mount. The disc is **round** (jes confirmed on the real horns,
2026-12-07): the drawing's 12-sided outline is a drafting artefact, so the Ø20.3 recess
stands. Still to caliper:
- the height of the horn face above the case (1.7 from CAD; the drawing doesn't give it)
- the centre screw's head (the Ø6.0 hole clears up to about Ø5.8)

The "countershaft plate" is the idler horn on the servo's underside (Ø19.95, 2.1 flange,
3.1 overall). The frames' Ø23 relief under each output axis is only 2 deep: **leave the
idler horn off**, or deepen `axis_relief`'s pocket first.

## Print order

1. `stl/bore_coupon.stl` — a labelled test plate: one hole per tube size
   (columns) × fit allowance +0 / +0.1 / +0.2 / +0.3 mm (rows). Push each tube
   in, pick the row with the grip you want, and set `bore_fit` to it.
2. `stl/gearA_sts3215_horn.stl` — print recess side down.
3. `stl/gearB_tube_<size>.stl` — print teeth side down (hub up).

## Rebuild

```
openscad -D 'part="A"' -o stl/gearA_sts3215_horn.stl servo_clock_gears.scad
openscad -D 'part="B"' -D 'bore_d=5.56' -o stl/gearB_tube_7-32in.stl servo_clock_gears.scad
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

**Tubes as built (jes, 2026-12-07, from the printed coupon):** the real hand tubes are
**5/32"** (inner, the hand farther from the dial) and **7/32"** (outer, the hand nearer
the dial), not the 3/16" + 7/32" the clock repo describes. Both fit the coupon's +0.3
row, so `bore_fit = 0.30` (jes: "firm by hand"). The Plan A bridge bushing is +0.40; Plan B's
is +0.50, because firm at +0.3 leaves little real clearance at +0.4 for a tube that must spin.
The post hole in the pillar is +0.30. Two things follow, both **assumed until jes
confirms**:
- The fixed post inside a 5/32" tube can only be **1/8"** (`post_od = 3.175`; 0.08
  clearance in the 5/32"). Its bore is Ø2.46, down from Ø3.26, for the screen wires.
- 5/32" inside 7/32" does **not** telescope: there is 0.88 mm of slop (3/16" is the size
  that sits between them). The outer tube is then held only by the bridge bushing and
  its gear. Short 3/16" sleeves in the ends of the 7/32" tube would fix that.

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

## Plan B: servos on their sides (thinner)

`servo_frame_b.scad` is a parametric variant; Plan A is unchanged. It includes Plan A's file
for the clock stack and overrides only the layout. The servos lie on their sides with
their output axes **parallel to the wall**, so each one costs its 24.8 mm width in depth
instead of its 34.7 mm height plus horn and gear. Both servo bodies point up, leaving the
lower half of the clock to the motor controller. The controller now sits beside the
servos instead of in front of them, which is half of the saving.

**Right-angle drive: 45° crossed helical gears, 1:1** (18 teeth, normal module 1.0, both
gears the same hand). The servo axis passes beside the arbor, 25.5 mm off it. A 1:1 "worm"
is exactly this gear: an 18-start worm is an 18-tooth 45° helical gear. Rejected options:
- **Crown/face gear:** 1:1 is impossible, because a face gear needs many more teeth than its pinion.
- **1:1 bevels (mitres):** every pinion axis passes through the arbor axis. A pinion
  between two facing arbor bevels drives both of them, like a differential. So the pinions
  must sit on opposite faces of the two bevels, which spreads the servo axes a whole gear
  diameter plus the hubs apart in depth. That comes out about as thick as Plan A.
- **Crossed helicals:** each pinion only has to clear the *other* level's gear by its own
  curvature. The levels sit 12 mm apart, with 1.06 mm swept clearance, and the two
  servos overlap in depth.

| depth from the wall (mm) | Plan A | Plan B | saved |
|---|---|---|---|
| LED board back | 89.2 | 72.0 | 17.2 |
| dial front | 94.6 | 79.4 | 15.2 |
| screen front (overall) | 110.1 | 94.9 | 15.2 |

Plan B uses stock standoffs, 15 rear and 5 front; Plan A still has 13 and 3. With the same
standoffs, Plan B is 19.2 thinner.

Trade-offs, Plan B against Plan A:
- **Printability:** good. Crossed helicals are plain helical spur gears (27° twist on the
  arbor gear, 36° on the pinion). They print axis-vertical with no supports, unlike
  bevels (tooth tips overhang on a cone) or crown gears. The teeth are finer (mn 1.0
  against m 1.5), so print them at 0.1 mm layers.
- **Backlash:** 0.2 mm normal, as in Plan A, but it is about 1.3° at the hand against 0.5° in
  Plan A, because the gear is smaller and the backlash is transverse. Contact is a point, not
  a line, so wear opens it further. Tune `hg_bl` down after a test print, and grease the mesh.
- **Efficiency:** crossed helicals slide. Expect roughly 60% with PLA on PLA (μ ≈ 0.25),
  against about 95% for the spurs. The hands need almost no torque, so the STS3215 has
  margin to spare, but sliding wears PLA. PETG or nylon gears would last longer.
- **Axial thrust:** helical teeth push along both axes. The arbor gears push the tubes
  axially (grub screws and the bridge bushing take it), and the pinions push into the
  servo's output bearing. Both loads are tiny.
- **Servo mounting:** each servo lies in a cradle (side walls and a riser; servo 1's riser
  is 14 mm). The servo's four underside M2 tapped holes screw into an end wall at the
  servo's foot, and its connector pins face a cable window in that wall. The outer pair of
  M2 counterbores sits at r ≈ 72, at the dial edge, so the base is trimmed there and
  those heads hang about 1 mm over the edge. The inner pair is fully supported.
- **Tightest gaps:** pinion to bridge 0.32 mm (swept), pinion to servo case 0.5 mm,
  mesh clearance 0.09 mm (= backlash).

The checks are the same tool with `--scad servo_frame_b.scad`. Plan B's layout line carries
every part's 4×4 placement matrix, so the check and the renders can't drift. Because
gears turn, each tooth ring is also checked as a swept annulus against everything but
its own mate.

Result: 26 parts, 315 pairs, 0 collisions; servos reach r 71.0, base r 72.6, dial r 73.06.
`phase_search.py` turns each pinion through a tooth pitch: its clear band is about 1° wide
(the backlash), and `b_phase` sits at its centre. Shown to fail:
- mismatched helix hands: no clear phase at any angle, ≥ 11.5 mm³
- `--perturb no-phase`: 1.0 and 16.1 mm³
- `--perturb sink-servo`: 885 mm³
- `-D wall_gap=5`: 2115 mm³
- `-D b_sep=9` and `-D b_sep=10`: the static check *passes* there, because the teeth happen
  to interleave, but the swept rings collide. That is why the swept rings are in the check.

Files:
- STLs in `stl/planB/`: `pinion`, `arbor0` (5/32" tube, bore Ø4.27, hub below the teeth), `arbor1` (7/32" tube, bore Ø5.86, hub above), `base_b`, `bridge_b` (7/32" bushing Ø6.06, +0.5).
  Rebuild with `openscad -D 'frame_part="pinion"' -o stl/planB/pinion.stl servo_frame_b.scad`, etc.
- Drawings: `planB_front_drawing.{png,svg}` and `planB_side_drawing.{png,svg}`
  (`front_drawing.py` / `side_drawing.py ... --scad servo_frame_b.scad`).
- 3D see-through renders: `planB_gears_through_dial.png` and `planB_gears_through_dial_2.png`
  (`frame_scene_b.scad`, `-D board_alpha=0.25`).

### Plan B stack-up: tube lengths and standoffs

`stackup_drawing.py planB_stackup [-D var=value]` draws `planB_stackup.png` (a section through
the arbor, to scale) and prints the numbers, all from `servo_frame_b.scad`'s `STACKB` echo. With the stock standoffs
(15 rear, 5 front):

| part | in the model | any length in | cut |
|---|---|---|---|
| 5/32" tube (gold hand) | 67.9 | 66.5–69.2 | 68.0 ± 0.5 |
| 7/32" tube (hour hand) | 45.9 | 42.9–52.0 | 47.5 ± 4 |
| post (size TBD, 3/32" assumed) | 81.9 (incl. a 5 mm ground stub behind the base, to the screen back) | 79.9–84.9 | front end depends on how the screen mounts |

The gears are grub-screwed where the mesh puts them, so the tubes need not be exact. The window
for each end is set by these rules:
- 5/32" bottom: clear of the pillar, but still under the grub screw.
- 7/32" bottom: clear of the level 0 gear, but in at least half its own gear's teeth.
- Each top: flush with or past its hand. The 5/32" stops 0.5 short of the screen; the 7/32" stops
  0.4 short of the gold hand.

The 7/32" top window is only 0.6 mm, so set that end at assembly. Both tubes and the post grow
one-for-one with the standoff lengths.

Standoffs: jes chose stock sizes.
- Rear: M2.5 × 15 female-female, from the bridge to the LED board back. That is the controller's
  12 + 3; the controller then clears the bridge by 2.1. 8 goes red in the check.
- Front: M2.5 × 5 male-female, from the LED board to the dial back. The male stud passes through
  the LED board into the rear standoff, and the dial screws on from the front. 5 is the shortest
  length in the common kits. 3 mm F-F exists from catalogue makers (RAF M1250-2545-B, Harwin
  R25-3000302), but it is not in the hobby kits, and it would leave about 1.5 mm of thread for
  each screw.
- The front length is not checked: the LED pins are not modelled, so a 1 mm front set still
  passes. 5 clears the 1.5 mm pins by 3.5.

**Cut sheet:** `cut_sheet.py planB_cut_sheet.pdf` writes `planB_cut_sheet.pdf`: US letter, drawn 1:1, with 50 mm and
2 in check bars. It shows each tube, the post and both standoffs separately, each tube with its cut length and
the window it may fall in. The numbers come from `stack_numbers.py`, which `stackup_drawing.py` also uses. The
post is ground for the screen. It pokes `post_stub` = 5 mm out the back of the base so the ground lead can be
soldered to it; 3 to 8 mm is fine, and 11 mm reaches the wall (the check goes red).

**Mechanism only:** `planB_mechanism_3d.png` (labelled) and `planB_mechanism_3d_raw.png` show just the servos,
gears, tubes, hands and dial (see-through). They come from `gears_only_scene_b.scad`, rendered with:
`xvfb-run -a openscad -o out.png -D 'servo_stl="…"' -D dial_alpha=0.55 --camera=-240,-150,-40,0,-40,0 --viewall --autocenter --imgsize=1600,1300 --colorscheme=Tomorrow --projection=p gears_only_scene_b.scad`

## Plan C: axial servos, spur gears, sized to the pre-cut tubes (2026-12-29)

`servo_frame_c.scad` (scene `frame_scene_c.scad`, STLs in `stl/planC/`). This is Plan A's layout
re-solved around jes's pre-cut hand tubes, **5/32" × 54** (minute, inner) and **7/32" × 39**
(hour, outer). Plans A and B are untouched.

- Each tube stands **2.9 mm past its hand's top face** (the glue joint); hands are 1 mm thick.
  The hour hand is 3.0 above the dial, the minute hand 7.5 (it clears the hour tube's end by 0.6).
- Both arbor gears are **press-fit** at the printed `bore_fit` +0.30, with no grub screws (jes: "the
  press fit was quite solid"). Gear B0's hub points down 8, gear B1's up 4. Grip: 8 mm on the 54,
  9 mm on the 39. Each tube's bottom has ±2.0 mm of window, so cut or glue errors up to 2 mm fit
  (the `STACKC` echo; an `assert` fails the build if a tube leaves its window).
- Heights above the base top: gear teeth at 35.2 / 42.7, bridge 53.2 (5 thick), **printed rear
  spacer 12.2**, LED board back 70.4, **printed front spacer 3.0**, dial front 75.8. The tube tops
  are about 101 mm from the wall.
- Servo bodies point **up**. The **motor controller** (Waveshare servo driver, 65 × 30, Ø3 holes
  on 58 × 23) lies flat on the base below the arbor on 4 printed bosses (Ø6 × 4, M2.5
  self-tappers). Its antenna edge faces 6 o'clock with nothing in front of it, and its USB-C
  faces the arbor (12 mm clear: use a right-angle plug). The DC jack and servo JSTs are on its
  right short end. The lower bridge post moved to 250°, r 64, off the antenna.
- **Circular back plate**, r 72, concentric with the dial (r 73.06).
- No screen or post this rev; the pillar keeps its post bore for later.
- The wall pads, both bridge posts and servo 1's riser are separate prints, so the base is a flat plate
  (Plan A's pads hung off the back, so that base needed supports).
- `check_frame.py … --scad servo_frame_c.scad`: 23 parts (pads, posts and riser included), 0 collisions, all inside the dial;
  `--perturb sink-servo` fails it (1 collision), as it should.

![Plan C](planC_preview.png)

| Plan C print | Notes |
|---|---|
| `stl/planC/base.stl` (Ø144 × 31) | a flat plate, back face down, no supports. It keeps only short features: servo 0's 8 mm pocket wall, the 4 mm controller bosses and the Ø14 arbor pillar (26.7) |
| `stl/planC/posts.stl` | the 2 bridge posts (Ø10 × 53.2), top face down. Each has a Ø6 × 1.8 spigot that drops into a 2 mm socket in the plate: the spigot centres it and the flat Ø10 shoulder, pulled down by an M3 × 12 from the plate's back, holds it square. The bridge screwed to both tops ties them too |
| `stl/planC/riser1.stl` | servo 1's 7.5 riser with its pocket wall, key face down. Its whole footprint drops 1 mm into a matching recess in the plate (+0.3), so it can't shift or turn; 2 × M3 × 10 from the plate's back. Servo 1's M2 × 10s pass through the plate and riser as before |
| `stl/planC/pads.stl` | the 3 wall pads, wall face down: 2 keyhole pads (16 × 31.5 stadium enclosing the head pocket, 2 screws each so they can't turn) and the plain 6 o'clock pad (1 screw). Each held by M3 × 10 self-tappers from the plate's front (counterbored flush) plus glue |
| `stl/planC/bridge.stl` | flat; bushes the 7/32" tube, M3 self-tappers into the posts |
| `stl/planC/gearB0.stl` | 5/32" bore, hub 8; teeth side down |
| `stl/planC/gearB1.stl` | 7/32" bore, hub 4; teeth side down |
| `stl/gearA_sts3215_horn.stl` × 2 | unchanged (recess side down) |
| `stl/planC/spacers.stl` | 4 × 12.2 rear + 4 × 3.0 front, Ø5, for M2.5 × 25 screws from the dial front, nuts behind the bridge |
