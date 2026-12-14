// PLAN B, mechanism only: the two lying STS3215 servos, their helical pinions, the arbor
// gears, the brass post and hand tubes, the hands and the dial (clock face). No frame, boards,
// screen or fasteners. Turned so the clock's "up" (+y) is OpenSCAD's +z.
// -D 'servo_stl="/path/sts3215_03a_v1.stl"'; dial_alpha < 1 shows the gears through the face.
include <servo_frame_b.scad>
frame_part = "none";
dial_alpha = 0.45;
rotate([90, 0, 0]) {
    for (i = [0:n_servos - 1]) {
        if (servo_stl != "") color("dimgray") multmatrix(b_M_servo(i)) scale(1000) import(servo_stl);
        color("seagreen") multmatrix(b_M_pinion(i)) import("stl/planB/pinion.stl");
        color("orange") multmatrix(b_M_arbor(i)) import(str("stl/planB/arbor", i, ".stl"));
    }
    color("darkgoldenrod") clock_piece("post");
    color("darkgoldenrod") clock_piece("tube0");
    color("goldenrod") clock_piece("tube1");
    color("gold") clock_piece("hand0");
    color("whitesmoke") clock_piece("hand1");
    color([0.08, 0.08, 0.12], dial_alpha) clock_piece("dial");   // the real dial is black
}
