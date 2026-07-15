# Trifoliate "POISON OAK" leaf coin — previews + printables

Round PLA coin, trifoliate ("leaves of three") poison-oak leaf. Target print:
PLA, 0.4 mm nozzle, 0.2 mm layers, Prusa. Coin **2.85 mm thick**.

## ★ DEFINITIVE — accepted by jes (2026-07-14)
Canonical, locked set (don't clobber): `coin_20mm_definitive.stl` +
`coin_20mm_definitive.scad` (self-contained, reproduces the STL) +
`heightmap_20mm_definitive.png` / `heightmap_back_20mm_definitive.png` +
`coin_20mm_definitive_params.json` + `source_leaf.jpg`. Previews:
`coin_20mm_definitive_front.png`, `_back.png`, `_feasibility.png`, and the flat
emblem `coin_20mm_definitive_emblem_front.png` / `_back.png`.

Accepted "what-prints" presentation render (jes-approved): flat 2D in the
reference **green/gray** palette (sage leaf, gray ring, dark-green veins), with
**print-head-resolution** veins (size-adaptively **thickened to ~0.5 mm** = what
actually prints at the 0.4 mm nozzle — the thickened treatment, not the
fine-veins-drop-out variant). Files: `coin_20mm_definitive_whatprints_front.png`
/ `_back.png` (generator: `whatprints.py`).

Accepted parameters: **Ø20 × 2.85 mm**, PLA / 0.4 mm nozzle / 0.2 mm layers.
Front: raised leaf plateau **+0.40 mm**, veins **debossed 0.30 mm**, raised
**border +0.45 mm** (1.3 mm wide, 0.6 mm from edge). Back: **deboss** — mirrored
leaf drawing + border engraved **0.40 mm** into a flat face. Veins
**size-adaptively thickened to ~0.5 mm**. Centering: **halfway** (interpolation
= 0.5, bbox↔centroid), both faces. **Print back-face DOWN, no supports.**

## ★ BEAD VARIANT — accepted by jes (2026-07-14)
Twine-bead derivative of the definitive coin: `coin_20mm_bead.stl` +
`coin_20mm_bead.scad` (self-contained) + `heightmap_back_20mm_bead.png` +
`gen_bead.py` (re-derives everything from `source_leaf.jpg`). Previews:
`coin_20mm_bead_whatprints_front.png` / `_back.png` (green/gray, hole drawn),
`coin_20mm_bead_front3d.png` / `_back3d.png`, review graphic
`coin_20mm_bead_stemline2.png`.

**Ø3.35 mm vertical through-hole ON THE STEM'S FITTED AXIS**, not the coin
centreline: the petiole traces to x = 0.1024·y − 0.162 mm (leans **5.8° right**
of vertical); hole centre **(+0.56, 7.05) mm**, punching the stem tip. Outer
edge reaches r = 8.75 mm — bites **0.65 mm (half) into the 1.3 mm border
ring**, keeping the ring's outer half and a **1.25 mm rim wall** (kid-tug
strength). Leaflet clearance ~0.55 mm both faces.

**Back motif rotated −9.07°** (mirror alone put the back stem 1.12 mm off the
hole): the rotation, solved numerically (rotate → re-trace → fit → optimise),
puts the BACK stem's own axis through the hole centre to 0 µm, with the back
stem tip coinciding with the front tip to ~1 µm — the hole sits on the stem
line on **both faces**. No ring clash (motif max r 7.56 vs rim inner 8.10 mm).
Front face + definitive files untouched.

## ★ BEAD v3 "STEM-IN" — accepted by jes (2026-07-15)
Third artifact: `coin_20mm_bead_v3_stemin.stl` + `coin_20mm_bead_v3_stemin.scad`
(self-contained) + `heightmap[_back]_20mm_bead_v3_stemin.png` + `gen_bead_v3.py`
(re-derives everything from `source_leaf.jpg`; byte-reproduces the maps).
Previews: `coin_20mm_bead_v3_stemin_whatprints_front/_back.png`,
`_top3d/_front3d/_back3d.png`.

Changes vs the original bead: **border pushed to the coin edge** — front raised
ring **8.7→10.0 mm** (flat lip eliminated); back engraved ring **8.7→9.6 mm**
with a **0.4 mm flat land** at the rim (keeps the clean back-face-down print;
a groove reaching the rim would leave a 0.4 mm undercut lip). Hole is
**Ø2.50 mm on the stem's fitted axis**, centre **(+0.598, 7.426)**, **tangent**
to the border's inner edge (touches, zero bite) — held by the full-height
1.3 mm border ring. **Stem-in**: stem runs into the hole (tip's last ~0.23 mm
swallowed, pendant-loop look); back motif mirror rotated **−9.22°** so the back
stem's axis also passes through the hole (0 µm). Leaflets clear 1.29 mm both
faces. A **trimmed** sub-variant (stem stops 0.21 mm of baked relief short of
the hole; set `STEM_TRIM=0.30` in `gen_bead_v3.py` — 0.30 design shrinks
~0.1 mm in the 160 px bilinear resample) was previewed but not adopted.

## ★ BEAD v3 STEM-IN **BOLD** — print-legibility fix (accepted 2026-07-15)
jes's first 20 mm print came out illegible: 0.5 mm vein grooves ≈ one nozzle
line (slicers need ~2 lines ≈ 0.85 mm to form a clean slot) and 0.30 mm depth
= 1.5 layers → ~1 visible layer. Fix (option B, tested ceiling): veins
**0.62 mm wide / 0.60 mm deep** (= exactly 3 layers at 0.2 mm), back drawing
widened to 0.62 mm (0.40 deep — plate-side grooves fail by width/squish, not
depth). Geometry identical to v3 stem-in. NB 0.9–1.0 mm strokes and
"bold-ribs-only" simplification both blob at 20 mm (tested) — 0.62 is the
structural ceiling. Files: `coin_20mm_bead_v3_stemin_bold.{scad,stl}`,
`heightmap[_back]_20mm_bead_v3_stemin_bold.png` (bake: `gen_bead_v3.py`,
`BOLD=True`), `coin_20mm_bead_v3_stemin_bold_whatprints_front/_back.png`,
comparison `coin_20mm_bead_v3_stemin_bold_preview.png` +
`coin_20mm_boldveins_options.png`. Slicer side (jes): 0.1 mm layers (or
variable), Arachne, ext. perimeter width 0.40–0.42, slow outer perims,
ironing OFF, seam rear.

## ★ 40 MM COIN — accepted by jes (2026-07-15)
Fourth artifact: the bead-v3 stem-in design **scaled 2× to Ø40 mm**, twine hole
**NOT scaled**. Files: `coin_40mm_stemin.stl` + `coin_40mm_stemin.scad`
(self-contained) + `heightmap[_back]_40mm_stemin.png` (320 px = same mm/px
relief sampling as the 20 mm coins' 160 px maps) + `gen_coin40.py`
(byte-reproduces the maps from `source_leaf.jpg`). Previews:
`coin_40mm_stemin_whatprints_front/_back.png`, `_preview.png` (annotated),
`_top3d/_front3d/_back3d.png`.

Scaled 2×: motif, border (front raised ring **17.4→20.0 mm** to the rim, now
2.6 mm wide; back engraved ring **17.4→19.6 mm** + the 0.4 mm flat land).
Kept fixed: relief depths (2.85 mm coin, +0.40 leaf, −0.30 veins, +0.45
border, 0.40 back grooves) and the twine hole size. Hole **Ø3.00 mm** on the
stem's fitted axis at the **midpoint of stem-tip → border-inner-edge**
(jes's placement): centre **(+1.218, 15.074)**, symmetric float — 0.77 mm gap
to the stem tip, 0.78 mm to the border wall, leaflets 3.78 mm, fully clean
both faces; back motif rotated **−9.24°** so the back stem's axis also passes
through the hole. Web to the rim: 0.78 mm face + 2.6 mm full-height border.
**BOLD veins** (committed treatment, same legibility fix as the 20 mm bold):
grooves **0.77 mm wide / 0.60 mm deep**, back drawing 0.77 mm — full stroke
separation at 40 mm. (The original size-adaptive ~0.5/0.30 treatment —
per-stroke as marginal as the failed 20 mm print — was previewed but never
committed; `VEIN_RB=1, GROOVE_D=0.30` in `gen_coin40.py` restores it.)

## KEEPER: double-sided leaf, 20 mm
- **FRONT** = raised leaf medallion: leaf silhouette a raised plateau (+0.40 mm),
  veins **debossed** (engraved grooves 0.30 mm into the plateau), and a raised
  **border ring** (+0.45 mm) near the edge.
- **BACK** = the same leaf **mirrored**, drawn as **engraved line-art grooves**
  (outline + veins, ~0.5 mm wide, 0.40 mm deep) into a **flat** back face, plus
  an **engraved border groove** matching the front rim.
- Leaf placement is **halfway** between the original bbox-centred position and
  the centroid (mass-centre) position — 50% interpolation of the two offsets —
  applied to both faces. (`coin_20mm_feasibility.png` = color-coded print view.)
- **Border can be deboss OR emboss** — a border does not force emboss. Keeping
  the back debossed (border engraved) preserves the clean single-plate-side
  print; embossing the back makes both faces raised (one fights the plate).
  See `coin_20mm_back_deboss_vs_emboss.png`. `back_mode` = none/deboss/emboss.
- Files: `coin_20mm_doublesided.stl` (manifold), `coin_20mm_top.png` (front),
  `coin_20mm_leafback.png` (back).
- **Prints flat, no supports:** orient the BACK face DOWN on the plate — the
  engraved grooves give clean gaps in a crisp flat first layer; the raised
  front medallion prints face-up (additive, no overhang). NB: engraved *line*
  grooves bridge cleanly — a filled *silhouette* recess would be a wide sagging
  bridge, which is why the back is line-art, not a solid recess.

## Approach (heightmap)
Extracted the **line art** from the source photo via black-hat morphology
(outline + midribs + veins, dropped the green shading). Baked to grayscale
heightmaps → OpenSCAD `surface()` trimmed to a cylinder; back engraved via a
second (mirrored) heightmap differenced from the bottom.

**Size-adaptive vein thickening:** veins are widened to a printable ~0.5 mm at
the real coin size (+0.20/+0.10/+0.05 mm per side at 20/35/50 mm) so they print
and read at every size — bold at 20 mm, delicate at 50 mm — instead of dropping
below the 0.4 mm nozzle.

## POISON OAK text (earlier variant — NOT in the keeper)
Debossed "POISON / OAK" on the back is available (`text_enable`) but **does not
fit printably at 20 mm**: at a 0.5 mm printable stem, "POISON" is ~26 mm wide in
any bold/condensed font — wider than a 20 mm coin. **Min clean size ≈ 30 mm**;
prints fine at 35 mm (stem 0.51 mm) and 50 mm. The double-sided leaf replaced it
as the 20 mm solution.

## Files
- `coin.scad` — parametric model. Key params: `diameter`, `hmfile`, `img`,
  `back_emboss`+`back_hm` (double-sided), `text_enable`+`text_size` (back text),
  `flip` (view/print underside up).
- `heightmap_{20,35,50}mm.png` (front), `heightmap_back_{20,35,50}mm.png` (back),
  `*_lo.png` (160 px, fast CGAL for iterative previews).
- `printview_{20,35,50}mm.png` — clean top-down "what prints" per size.
- `coin_20mm*.png` — 3/4 + top-down + back renders of the keeper.
- `build_coins.py`, `params.json`, `source_leaf.jpg`.

Note: high-res heightmap→OpenSCAD 3D renders are slow (minutes, ~13 MB mesh);
for iteration, generate the STL first and use the 160 px `*_lo` heightmaps +
small `--imgsize` for quick previews.
