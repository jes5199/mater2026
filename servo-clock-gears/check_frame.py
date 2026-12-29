#!/usr/bin/env python3
"""Clearance check for the assembled servo frame, on the real meshes.

Places every part exactly as frame_scene.scad does (layout read from
servo_frame.scad's LAYOUT echo, so the two cannot drift) and, for every pair,
computes the boolean intersection volume and the minimum gap with manifold3d.

    check_frame.py SERVO_STL [--scad servo_frame_b.scad] [--perturb NAME] [-D var=value ...]

--scad picks the plan: servo_frame.scad (Plan A, servos upright, spur gears; default),
servo_frame_b.scad (Plan B, servos on their sides, crossed helical gears) or
servo_frame_c.scad (Plan C: Plan A re-solved for the pre-cut tubes, STLs in stl/planC/). Plan B's
layout line carries each part's 4x4 placement matrix, so the checker and the scene
use the very same transforms.

SERVO_STL: the STS3215 CAD mesh (SO-ARM100 repo,
Simulation/SO101/assets/sts3215_03a_v1.stl; metres, scaled x1000 here).
--perturb is for proving the check can fail:
    sink-servo   drop servo 1 by 1 mm into its pocket floor
    no-phase     don't rotate gear B by half a tooth (teeth collide)
  and -D overrides (e.g. -D pcb_standoff=10) re-place the clock pieces.
Also fails if the frame, servos or gears reach outside the dial's radius.
Exit 1 if any pair overlaps by more than TOL mm^3.
Needs: numpy, trimesh, manifold3d (and networkx for trimesh).
"""
import argparse, os, re, subprocess, sys, tempfile, itertools
import numpy as np, trimesh, manifold3d as mf

TOL = 1e-3          # mm^3: coplanar resting contacts give ~0
GAP_SEARCH = 5.0    # mm: min_gap search radius
HERE = os.path.dirname(os.path.abspath(__file__))


SCAD = os.path.join(HERE, "servo_frame.scad")

def echo_line(defs, tag):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "l.echo")
        cmd = ["openscad", "-D", 'frame_part="none"'] + sum((["-D", x] for x in defs), []) + ["-o", out, SCAD]
        subprocess.run(cmd, check=True, capture_output=True)
        line = next(l for l in open(out) if tag + "|" in l)
    return line.strip().strip('"').split(tag + "|")[1].split("|")

ev = lambda s: eval(s)  # OpenSCAD vectors are python literals

def layout_b(defs):
    f = echo_line(defs, "LAYOUTB")
    M = lambda flat: np.array(flat, float).reshape(4, 4)
    return dict(plan="B", n=int(f[0]), pcb_r=float(f[1]), pieces=ev(f[2]),
                servo=[M(x) for x in ev(f[3])], pinion=[M(x) for x in ev(f[4])], arbor=[M(x) for x in ev(f[5])],
                tubes=ev(f[6]), phase=ev(f[7]), bridge_z=float(f[8]),
                gear=dict(zip(["ra", "rf", "fp", "fa"], ev(f[11]))))

def layout(defs):
    if SCAD.endswith("_b.scad"): return layout_b(defs)
    f = echo_line(defs, "LAYOUT")
    return dict(n=int(f[0]), cd=float(f[1]), angles=ev(f[2]), servo_z=ev(f[3]), gear_z=ev(f[4]),
                hub=ev(f[5]), tubes=ev(f[6]), bridge_z=float(f[7]), axis_x=float(f[8]), half_tooth=float(f[9]),
                servo_dir=ev(f[10]), pcb_r=float(f[11]), pieces=ev(f[12]))


def clock_piece(name, defs, d):
    out = os.path.join(d, name + ".stl")
    cmd = ["openscad", "-D", 'frame_part="piece"', "-D", f'piece="{name}"'] + sum((["-D", x] for x in defs), []) + ["-o", out, SCAD]
    subprocess.run(cmd, check=True, capture_output=True)
    return to_manifold(load(out, np.eye(4)))


def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = [x, y, z]; return m

def Rz(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); m = np.eye(4); m[:2, :2] = [[c, -s], [s, c]]; return m

def Mz():
    m = np.eye(4); m[2, 2] = -1; return m

def S(k):
    m = np.eye(4); m[:3, :3] *= k; return m


def load(path, M):
    t = trimesh.load(path, force="mesh")
    t.apply_transform(M)
    if t.volume < 0: t.invert()
    return t

def to_manifold(t):
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))
    if m.status() != mf.Error.NoError or m.volume() <= 0:
        raise SystemExit(f"not a valid solid: status {m.status()}")
    return m

EXEMPT = set()     # pairs that may overlap by design (a gear's swept ring and its own mate)
PHASE_EXTRA = {}   # phase_search.py: extra pinion turn (deg, about its own axis) per servo

B_STL = {3.18: "1-8in", 3.97: "5-32in", 4.76: "3-16in", 5.56: "7-32in", 6.35: "1-4in"}

def build(servo_stl, defs=(), perturb=""):
    """Every part of the assembly as a positioned manifold, keyed by name."""
    L = layout(list(defs))
    stl = lambda n: os.path.join(HERE, "stl", n)
    parts = {}
    if L.get("plan") == "B":
        b = lambda n: stl(os.path.join("planB", n))
        parts["base"] = to_manifold(load(b("base_b.stl"), np.eye(4)))
        parts["bridge"] = to_manifold(load(b("bridge_b.stl"), T(z=L["bridge_z"])))
        for i in range(L["n"]):
            dz = T(z=-1.0) if (perturb == "sink-servo" and i == 1) else np.eye(4)
            unphase = Rz(-L["phase"][i]) if perturb == "no-phase" else np.eye(4)
            parts[f"servo{i}"] = to_manifold(load(servo_stl, dz @ L["servo"][i] @ S(1000)))
            parts[f"gearA{i}"] = to_manifold(load(b("pinion.stl"), dz @ L["pinion"][i] @ unphase @ Rz(PHASE_EXTRA.get(i, 0.0))))
            parts[f"gearB{i}"] = to_manifold(load(b(f"arbor{i}.stl"), L["arbor"][i]))
        with tempfile.TemporaryDirectory() as d:
            for name in L["pieces"]:
                parts[name] = clock_piece(name, list(defs), d)
        # gears TURN: each tooth ring sweeps a full annulus (root..tip). Check those swept
        # volumes against everything but the gear's own mate, so a pinion that clears the
        # other level's gear only because the teeth happen to interleave still fails.
        g = L["gear"]
        ring = lambda h: mf.Manifold.cylinder(h, g["ra"], g["ra"], 96) - mf.Manifold.cylinder(h, g["rf"], g["rf"], 96)
        for i in range(L["n"]):
            dz = T(z=-1.0) if (perturb == "sink-servo" and i == 1) else np.eye(4)
            parts[f"sweepA{i}"] = ring(g["fp"]).transform((dz @ L["pinion"][i])[:3, :])
            parts[f"sweepB{i}"] = ring(g["fa"]).transform(L["arbor"][i][:3, :])
            # only a swept ring vs its own gear, its mate, and its mate's ring is exempt.
            # The real pinion x arbor-gear pair is NOT: that is the mesh check itself.
            for x, y in ((f"sweepA{i}", f"gearA{i}"), (f"sweepA{i}", f"gearB{i}"), (f"sweepA{i}", f"sweepB{i}"),
                         (f"sweepB{i}", f"gearB{i}"), (f"sweepB{i}", f"gearA{i}")):
                EXEMPT.add(frozenset((x, y)))
        return L, parts
    planC = SCAD.endswith("_c.scad")
    if planC:     # Plan C: own base/bridge, press-fit gear B per level (hub lengths differ)
        parts["base"] = to_manifold(load(stl("planC/base.stl"), np.eye(4)))
        parts["bridge"] = to_manifold(load(stl("planC/bridge.stl"), T(z=L["bridge_z"])))
    else:
        parts["base"] = to_manifold(load(stl("frame_base.stl"), np.eye(4)))
        parts["bridge"] = to_manifold(load(stl("frame_bridge.stl"), T(z=L["bridge_z"])))
    for i in range(L["n"]):
        th = L["angles"][i]; cx, cy = L["cd"] * np.cos(np.radians(th)), L["cd"] * np.sin(np.radians(th))
        dz = -1.0 if (perturb == "sink-servo" and i == 1) else 0.0
        at = T(cx, cy, L["servo_z"][i] + dz) @ Rz(L["servo_dir"][i] + 180) @ T(-L["axis_x"])
        parts[f"servo{i}"] = to_manifold(load(servo_stl, at @ S(1000)))
        parts[f"gearA{i}"] = to_manifold(load(stl("gearA_sts3215_horn.stl"), T(cx, cy, L["gear_z"][i] + dz) @ Rz(th + 180)))
        phase = 0 if perturb == "no-phase" else L["half_tooth"]
        down = L["hub"][i] < 0
        M = T(z=L["gear_z"][i] + (6 if down else 0)) @ Rz(th + 180 + phase) @ (Mz() if down else np.eye(4))
        gb = stl(f"planC/gearB{i}.stl") if planC else stl(f"gearB_tube_{B_STL[round(L['tubes'][i], 2)]}.stl")
        parts[f"gearB{i}"] = to_manifold(load(gb, M))
    # the clock in front: boards, standoffs, motor controller, J3, screen, post, tubes, hands
    with tempfile.TemporaryDirectory() as d:
        for name in L["pieces"]:
            parts[name] = clock_piece(name, list(defs), d)
    return L, parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("servo_stl"); ap.add_argument("--perturb", default="")
    ap.add_argument("-D", action="append", default=[])
    ap.add_argument("--scad", default="servo_frame.scad")
    a = ap.parse_args()
    global SCAD
    SCAD = os.path.join(HERE, a.scad)
    L, parts = build(a.servo_stl, a.D, a.perturb)

    # everything behind the dial must stay inside its outline (else it shows from the front)
    out_bad = []
    for name, m in parts.items():
        if name.startswith(("base", "bridge", "servo", "gearA", "gearB")):
            v = np.asarray(m.to_mesh().vert_properties)[:, :2]
            r = np.hypot(v[:, 0], v[:, 1]).max()
            print(f"outline  {name:10s} reaches r {r:6.2f} (dial r {L['pcb_r']})" + ("  OUTSIDE" if r > L["pcb_r"] else ""))
            if r > L["pcb_r"]: out_bad.append(name)

    bad = 0
    rows = []
    for (na, ma), (nb, mb) in itertools.combinations(parts.items(), 2):
        if frozenset((na, nb)) in EXEMPT: continue
        v = (ma ^ mb).volume()
        if v > TOL:
            bad += 1; rows.append((0.0, f"COLLIDE  {na:10s} x {nb:10s}  overlap {v:9.3f} mm^3"))
        else:
            g = ma.min_gap(mb, GAP_SEARCH)
            if g < GAP_SEARCH:
                rows.append((g, f"ok       {na:10s} x {nb:10s}  gap {g:6.3f} mm" + ("  (resting contact)" if g < 1e-3 else "")))
    for _, r in sorted(rows):
        print(r)
    pairs = len(parts) * (len(parts) - 1) // 2 - len([1 for x in EXEMPT if len(x) == 2 and x <= set(parts)])
    print(f"{len(parts)} parts, {pairs} pairs checked; {pairs - len(rows)} pairs > {GAP_SEARCH} mm apart; {bad} collisions"
          + (f"  [perturb={a.perturb}]" if a.perturb else ""))
    if out_bad: print(f"OUTSIDE THE DIAL: {out_bad}")
    sys.exit(1 if (bad or out_bad) else 0)

if __name__ == "__main__":
    main()
