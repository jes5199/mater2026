#!/usr/bin/env python3
"""Emit SendCutSend-ready cut files of the mater plate — cut geometry only.

Two parts, each written as both SVG and EPS from the SAME parse of
mater-plate.scad (the finished-part solid model).  Nothing is converted
between formats — a converter is one more thing that can resample curves or
re-interpret units.

  mater-plate-cut-solid.{svg,eps}   outer profile + the 4 registration holes
  mater-plate-cut-pocket.{svg,eps}  outer profile + registration holes + the
                                    cavity cut as a THROUGH hole

The .scad models the cavity as a 1.6mm blind recess.  A flat-sheet cutter has
no blind pockets, so the "with pocket" file cuts the cavity all the way
through — the 2023 laser approach of stacking sheets to emulate depth (see
README).  Stack the pocket sheet on the back of the solid sheet and the cavity
depth is that sheet's thickness.

Everything is closed paths, real millimetres, no strokes, no text, no
construction geometry.  Source coords are machine coords (+Y toward the tab);
the plate is bilaterally symmetric so handedness is moot, but the two formats
disagree about Y and are handled separately:

  SVG  y grows DOWNWARD -> y_svg = ymax - y ;  units carried by width="..mm"
  EPS  y grows UPWARD   -> y_eps = y - ymin ;  units are POINTS, so every
       coordinate is multiplied by 72/25.4 here.  EPS has no notion of mm and
       an off-by-25.4 file looks perfectly fine in a viewer — the scale is
       carried by the numbers themselves and by %%BoundingBox, nothing else.
"""

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
SCAD = HERE / "mater-plate.scad"

MM_TO_PT = 72.0 / 25.4  # 2.8346456692913..., exact by definition of the point


def parse_array(name, src):
    """Pull a [[x, y], ...] or [[x, y, d], ...] literal out of the .scad."""
    m = re.search(re.escape(name) + r"\s*=\s*\[(.*?)\n\];", src, re.S)
    if not m:
        sys.exit(f"could not find {name} in {SCAD}")
    return [
        [float(v) for v in row.split(",")]
        for row in re.findall(r"\[([^\[\]]+)\]", m.group(1))
    ]


def fmt(v):
    """Trim to sub-micron resolution without exponent notation."""
    return f"{v:.4f}".rstrip("0").rstrip(".") or "0"


class Sheet:
    """Accumulates closed subpaths in machine coords, emits SVG and EPS."""

    def __init__(self, title):
        self.title = title
        self.subpaths = []  # ("poly", pts) | ("circle", cx, cy, r)

    def polygon(self, pts):
        self.subpaths.append(("poly", pts))

    def circle(self, cx, cy, d):
        self.subpaths.append(("circle", cx, cy, d / 2.0))

    def bounds(self):
        xs, ys = [], []
        for sp in self.subpaths:
            if sp[0] == "poly":
                xs += [p[0] for p in sp[1]]
                ys += [p[1] for p in sp[1]]
            else:
                _, cx, cy, r = sp
                xs += [cx - r, cx + r]
                ys += [cy - r, cy + r]
        return min(xs), min(ys), max(xs), max(ys)

    # ----- SVG -----

    def write_svg(self, path):
        x0, y0, x1, y1 = self.bounds()
        w, h = x1 - x0, y1 - y0

        def tx(x):
            return x - x0

        def ty(y):
            return y1 - y  # machine +Y up -> SVG y down

        d = []
        for sp in self.subpaths:
            if sp[0] == "poly":
                pts = sp[1]
                seg = [f"M {fmt(tx(pts[0][0]))} {fmt(ty(pts[0][1]))}"]
                seg += [f"L {fmt(tx(x))} {fmt(ty(y))}" for x, y in pts[1:]]
                seg.append("Z")
                d.append(" ".join(seg))
            else:
                _, cx, cy, r = sp
                left, right, mid = tx(cx - r), tx(cx + r), ty(cy)
                d.append(
                    f"M {fmt(left)} {fmt(mid)} "
                    f"A {fmt(r)} {fmt(r)} 0 0 1 {fmt(right)} {fmt(mid)} "
                    f"A {fmt(r)} {fmt(r)} 0 0 1 {fmt(left)} {fmt(mid)} Z"
                )

        path.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1"\n'
            f'     width="{fmt(w)}mm" height="{fmt(h)}mm"\n'
            f'     viewBox="0 0 {fmt(w)} {fmt(h)}">\n'
            f"  <!-- {self.title} -->\n"
            f"  <!-- units: mm, 1 user unit = 1 mm; extents {fmt(w)} x {fmt(h)} mm -->\n"
            f'  <path fill="#000000" fill-rule="evenodd" stroke="none"\n'
            f'        d="{" ".join(d)}"/>\n'
            "</svg>\n"
        )
        return w, h

    # ----- EPS -----

    def write_eps(self, path):
        x0, y0, x1, y1 = self.bounds()
        w_mm, h_mm = x1 - x0, y1 - y0
        w_pt, h_pt = w_mm * MM_TO_PT, h_mm * MM_TO_PT

        def tx(x):
            return (x - x0) * MM_TO_PT

        def ty(y):
            return (y - y0) * MM_TO_PT  # PostScript +Y is already up

        body = ["newpath"]
        for sp in self.subpaths:
            if sp[0] == "poly":
                pts = sp[1]
                body.append(f"{fmt(tx(pts[0][0]))} {fmt(ty(pts[0][1]))} moveto")
                body += [f"{fmt(tx(x))} {fmt(ty(y))} lineto" for x, y in pts[1:]]
                body.append("closepath")
            else:
                _, cx, cy, r = sp
                px, py, pr = tx(cx), ty(cy), r * MM_TO_PT
                # moveto the arc's own start point so `arc`'s implicit
                # connecting line is zero-length
                body.append(f"{fmt(px + pr)} {fmt(py)} moveto")
                body.append(f"{fmt(px)} {fmt(py)} {fmt(pr)} 0 360 arc")
                body.append("closepath")
        body.append("eofill")  # even-odd: holes drop out, winding irrelevant

        # %%BoundingBox must be integers and must not clip: round outward.
        # Snap first — 82.55mm lands on 234.00000000000003 pt, and a naive
        # ceil would inflate the box by a whole point (0.35mm).
        bb_w = math.ceil(round(w_pt, 6))
        bb_h = math.ceil(round(h_pt, 6))
        path.write_text(
            "%!PS-Adobe-3.0 EPSF-3.0\n"
            "%%Creator: gen_cut_files.py (from mater-plate.scad)\n"
            f"%%Title: {self.title}\n"
            f"%%BoundingBox: 0 0 {int(bb_w)} {int(bb_h)}\n"
            f"%%HiResBoundingBox: 0 0 {w_pt:.6f} {h_pt:.6f}\n"
            "%%LanguageLevel: 2\n"
            "%%Pages: 1\n"
            "%%EndComments\n"
            "% Cut geometry only.  Units are POINTS (1 pt = 1/72 in).\n"
            f"% True size {fmt(w_mm)} x {fmt(h_mm)} mm = {w_pt:.4f} x {h_pt:.4f} pt.\n"
            "%%Page: 1 1\n"
            "0 setgray\n" + "\n".join(body) + "\nshowpage\n%%EOF\n"
        )
        return w_pt, h_pt


def build():
    src = SCAD.read_text()
    outline = parse_array("plate_outline", src)
    cavity = parse_array("cavity_outline", src)
    holes = parse_array("work_holes", src)

    solid = Sheet("Mater plate - cut profile, no pocket")
    solid.polygon(outline)
    for x, y, dia in holes:
        solid.circle(x, y, dia)

    pocket = Sheet("Mater plate - cut profile with cavity as through-hole")
    pocket.polygon(outline)
    pocket.polygon(cavity)
    # the 3.3mm centre hole falls inside the cavity opening — it is gone on
    # this sheet.  The three tab holes sit outside r=35.05 and survive.
    for x, y, dia in holes:
        if (x * x + y * y) ** 0.5 > 36.0:
            pocket.circle(x, y, dia)

    return [(solid, "mater-plate-cut-solid"), (pocket, "mater-plate-cut-pocket")]


def main():
    for sheet, stem in build():
        w, h = sheet.write_svg(HERE / f"{stem}.svg")
        wp, hp = sheet.write_eps(HERE / f"{stem}.eps")
        print(f"{stem}: {len(sheet.subpaths)} closed paths")
        print(f"  .svg  {fmt(w)} x {fmt(h)} mm")
        print(f"  .eps  {wp:.4f} x {hp:.4f} pt = {wp/MM_TO_PT:.4f} x {hp/MM_TO_PT:.4f} mm")


if __name__ == "__main__":
    main()
