// PLAN B: one meshing pair on its own. The servo's helical pinion (green) and its arbor
// gear (orange), at the real 90-degree crossed axes and the meshing phase from servo_frame_b.scad.
include <servo_frame_b.scad>
frame_part = "none";
pair = 0;             // which level
color("seagreen") multmatrix(b_M_pinion(pair)) import("stl/planB/pinion.stl");
color("orange") multmatrix(b_M_arbor(pair)) import(str("stl/planB/arbor", pair, ".stl"));
