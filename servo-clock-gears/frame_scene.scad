// Assembled preview of the whole clock: frame + servos + gears from the built
// STLs, and the clock's boards, controller, screen, post, tubes and hands from
// servo_frame.scad's clock_piece() (the same pieces the clearance check uses).
// Needs the STS3215 CAD mesh for the servos: -D 'servo_stl="/path/sts3215_03a_v1.stl"'
// (SO-ARM100 repo, Simulation/SO101/assets/sts3215_03a_v1.stl).
include <servo_frame.scad>
frame_part = "none";
show_clock = true;    // false: frame, servos and gears only
B_NAMES = ["1-8in", "5-32in", "3-16in", "7-32in", "1-4in"];
B_ODS = [3.18, 3.97, 4.76, 5.56, 6.35];
CLOCK_COLOURS = [["standoffs_rear", "silver"], ["led_board", "darkolivegreen"], ["controller", "royalblue"],
                 ["usb_c", [1, 0.3, 0.3, 0.6]], ["j3", "white"], ["standoffs_front", "silver"], ["dial", [0.08, 0.08, 0.09]],
                 ["screen", [0.05, 0.05, 0.2]], ["post", "darkgoldenrod"], ["tube0", "darkgoldenrod"],
                 ["tube1", "goldenrod"], ["hand0", "gold"], ["hand1", "whitesmoke"]];

color("lightsteelblue") import("stl/frame_base.stl");
color("lightsteelblue") translate([0, 0, bridge_z]) import("stl/frame_bridge.stl");
for (i = [0:n_servos - 1]) {
    if (servo_stl != "") color("dimgray") translate([0, 0, servo_z(i)]) at_servo(i) scale(1000) import(servo_stl);
    color("seagreen") translate([cd * cos(angles[i]), cd * sin(angles[i]), gear_z(i)])
        rotate(angles[i] + 180) import("stl/gearA_sts3215_horn.stl");
    color("orange") translate([0, 0, gear_z(i) + (hub_dir(i) < 0 ? face_w : 0)])
        rotate(angles[i] + 180 + 180 / teeth) mirror([0, 0, hub_dir(i) < 0 ? 1 : 0])
            import(str("stl/gearB_tube_", B_NAMES[search([round(tube_ods[i] * 100) / 100], B_ODS)[0]], ".stl"));
}
board_alpha = 1;      // < 1: see-through dial and LED board, to show the gears behind the face
GHOSTS = ["led_board", "dial", "standoffs_front", "wall", "controller", "usb_c", "j3", "screen"];
if (show_clock) {
    // opaque pieces first, see-through boards last (OpenCSG blends in draw order)
    for (c = CLOCK_COLOURS) if (search([c[0]], GHOSTS)[0] == []) color(c[1]) clock_piece(c[0]);
    for (c = CLOCK_COLOURS) if (search([c[0]], GHOSTS)[0] != []) color(c[1], board_alpha) clock_piece(c[0]);
}
