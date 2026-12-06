// PLAN B assembled preview: frame + lying servos + crossed helical gears from the built
// STLs (stl/planB/), placed by the same 4x4 matrices the clearance check uses, plus the
// clock's boards, controller, screen, post, tubes and hands from clock_piece().
// -D 'servo_stl="/path/sts3215_03a_v1.stl"' as for frame_scene.scad.
include <servo_frame_b.scad>
frame_part = "none";
show_clock = true;
board_alpha = 1;      // < 1: see-through dial, LED board, controller and screen
CLOCK_COLOURS = [["standoffs_rear", "silver"], ["led_board", "darkolivegreen"], ["controller", "royalblue"],
                 ["usb_c", [1, 0.3, 0.3, 0.6]], ["j3", "white"], ["standoffs_front", "silver"], ["dial", [0.08, 0.08, 0.09]],
                 ["screen", [0.05, 0.05, 0.2]], ["post", "darkgoldenrod"], ["tube0", "darkgoldenrod"],
                 ["tube1", "goldenrod"], ["hand0", "gold"], ["hand1", "whitesmoke"]];
GHOSTS = ["led_board", "dial", "standoffs_front", "wall", "controller", "usb_c", "j3", "screen"];

color("lightsteelblue") import("stl/planB/base_b.stl");
color("lightsteelblue") translate([0, 0, bridge_z]) import("stl/planB/bridge_b.stl");
for (i = [0:n_servos - 1]) {
    if (servo_stl != "") color("dimgray") multmatrix(b_M_servo(i)) scale(1000) import(servo_stl);
    color("seagreen") multmatrix(b_M_pinion(i)) import("stl/planB/pinion.stl");
    color("orange") multmatrix(b_M_arbor(i)) import(str("stl/planB/arbor", i, ".stl"));
}
if (show_clock) {
    for (c = CLOCK_COLOURS) if (search([c[0]], GHOSTS)[0] == []) color(c[1]) clock_piece(c[0]);
    for (c = CLOCK_COLOURS) if (search([c[0]], GHOSTS)[0] != []) color(c[1], board_alpha) clock_piece(c[0]);
}
