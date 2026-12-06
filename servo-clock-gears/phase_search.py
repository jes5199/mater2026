#!/usr/bin/env python3
"""Plan B: find the pinion turn on its horn that meshes with its arbor gear.

    phase_search.py [-D var=value ...]

For each servo, turns the pinion about its own axis through one tooth pitch
and reports the overlap volume with its arbor gear (manifold3d, real meshes
from stl/planB/). A good mesh has a band of zero-overlap phases; its centre
is the phase to put in servo_frame_b.scad's b_phase. If no phase is clear,
the helix hands or the centre distance are wrong.
"""
import sys, os, numpy as np
import check_frame as cf

cf.SCAD = os.path.join(cf.HERE, "servo_frame_b.scad")
defs = [a for a in sys.argv[1:] if a != "-D"]
L = cf.layout_b(defs)
b = lambda n: os.path.join(cf.HERE, "stl", "planB", n)
pitch = 360.0 / 18
for i in range(L["n"]):
    arbor = cf.to_manifold(cf.load(b(f"arbor{i}.stl"), L["arbor"][i]))
    base = cf.load(b("pinion.stl"), np.eye(4))
    rows = []
    for ph in np.arange(0, pitch, 0.5):
        m = cf.to_manifold(cf.load(b("pinion.stl"), L["pinion"][i] @ cf.Rz(ph)))
        v = (m ^ arbor).volume()
        g = m.min_gap(arbor, 2.0) if v < 1e-3 else 0.0
        rows.append((ph, v, g))
    clear = [r for r in rows if r[1] < 1e-3]
    print(f"servo {i}: " + "  ".join(f"{p:4.1f}:{v:6.2f}" for p, v, _ in rows))
    if clear:
        # centre of the longest run of clear phases (wrapping)
        ph_all = [r[0] for r in clear]
        print(f"servo {i}: {len(clear)} clear phases of {len(rows)}; "
              f"min gap at each: " + ", ".join(f"{p:.1f}->{g:.3f}" for p, _, g in clear))
    else:
        print(f"servo {i}: NO clear phase (min overlap {min(r[1] for r in rows):.3f} mm^3)")
