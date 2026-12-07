// Frame that holds N STS3215 servos around one coaxial clock arbor, each at a
// different height so its gear A meshes with its own gear B in the stack.
// Built for the planetary hour clock (github jes5199/planetaryhourclock2026):
// its tube stack is a FIXED 5/32" post (holds the AMOLED, carries its wires),
// the gold hand's tube on it, the hour hand's tube outside that. The clock repo says
// 5/32" post, 3/16" and 7/32" tubes; jes's real hand tubes are 5/32" and 7/32" (see tube_ods).
// +z points to the clock FRONT (the dial); looking from the front, +y is up.
//
//   frame_part = "base"    base plate: servo pockets/risers, arbor pillar, posts
//   frame_part = "bridge"  top bridge: outer-tube bushing, screws onto the posts
//   frame_part = "scene"   frame + servos + gears + the clock's boards/screen/hands
//
// Arbor axis = the z axis.  Level 0 is the LOWEST gear (innermost tube, the
// longest, e.g. minute hand); level N-1 the highest (outermost tube, hour).
// Gear numbers come from servo_clock_gears.scad, so the two files can't drift.
//
// STS3215 geometry (SO-ARM100 CAD mesh, servo-local coords: output axis at
// x=12.5,y=0; body x -22.7..22.7, y -12.4..12.4; case top 17.0; horn face
// 18.7).  Underside: the case bottom is z=-17.7 (450 mm^2, x -14..21); only the
// connector pins hang lower (to -19.4, a 2 x 17 strip at x -2.2..-0.9) and the
// CAD's bottom idler horn screw (-18.3, at the axis).  The servo has NO mounting ears: it has 4 tapped
// holes (Ø1.5 in CAD = M2) on each face; underside ones at (-20.3, ±10.25) and
// (4.2, ±10.25), in notches 3.3 mm up from the case bottom.  The 6 Ø2.0 holes
// at x=-1.55 on the underside are the cable connectors -> a cable window.

include <servo_clock_gears.scad>
part = "none";              // silence the gear file's own top-level output

frame_part = "scene";

// ---- layout ----
n_servos   = 2;
tube_ods   = [3.9688, 5.5563];                 // turning tubes, level 0..N-1 (inner first). jes's real
                                               // tubes: 5/32" = the hand FARTHER from the dial,
                                               // 7/32" = the hand nearer the dial
post_od    = 3.175;                            // fixed post inside them all: 1/8", the only stock size
                                               // that goes inside 5/32" (ASSUMED: ask jes)
angles     = [for (i = [0:n_servos - 1]) 360 / n_servos * i];   // where each servo's axis sits
// which way each servo BODY points from its axis.  Radial-out (= angles) would reach r 83,
// past the Ø146 dial; tangential, both pointing down, keeps everything inside r 73.
servo_dir  = [for (i = [0:n_servos - 1]) 270];
cd         = module_m * teeth;                 // 45: centre distance, from the gear file
gear_gap   = 1.5;      // axial gap between neighbouring gear faces (gear A web pokes 1.2)
pitch_z    = face_w + gear_gap;                // 7.5 between levels

// servo-local reference heights (CAD)
s_under    = -17.7;    // servo case bottom (rests on the pocket floor)
s_axis_x   = 12.5;
a_under    = 18.7 - recess_depth;              // gear A underside = gear teeth bottom (17.5)

base_t     = 4;        // base plate thickness (top face is z=0)
floor_z    = function(i) i * pitch_z;          // pocket floor of servo i
servo_z    = function(i) floor_z(i) - s_under; // z shift applied to servo i's local coords
gear_z     = function(i) servo_z(i) + a_under; // teeth bottom of level i (A and B)

// gear B hubs point AWAY from the stack: level 0 hub down, top level hub up.
// (Middle levels of N>2 have no room for a hub: glue or press those, or raise gear_gap.)
hub_dir    = function(i) i == 0 ? -1 : (i == n_servos - 1 ? 1 : 0);

// ---- pockets ----
pocket_clear = 0.3;    // per side around the body
wall         = 3;
wall_h       = 8;      // pocket wall height above its floor
body_x       = [-22.7, 22.7];
body_y       = 12.4;
m2_holes     = [[-20.3, 10.25], [-20.3, -10.25], [4.2, 10.25], [4.2, -10.25]];
m2_clear     = 2.4;
m2_head_d    = 4.4;
under_screw  = 2;      // material left under the servo at each M2 hole
cable_win    = [[-5, -9.5], [2, 9.5]];    // servo-local x/y box: connector pins at x -2.2..-0.9
axis_relief  = 23;     // floor hole under the output axis: clears a bottom idler horn (Ø20)

// ---- arbor supports ----
bush_clear   = 0.40;   // diametral clearance, brass tube turning in a printed bushing: the
                       // coupon's slide fit (+0.3) plus 0.1 so it runs free
post_fit     = 0.30;   // the fixed post in the pillar: the coupon's slide fit, clamped by an M3 grub screw
pillar_d     = 14;
axial_gap    = 0.5;    // between a gear hub and a bushing face
pillar_top   = gear_z(0) - hub_len - axial_gap;
post_r       = 33;     // posts sit between the servos, outside the gear B tips (24)
post_d       = 10;
// between the servos; the lower one is turned to 250 so its bridge arm stays under the
// motor controller's 12 mm-deep half, clear of the 18 mm jack/JST end
post_angles  = [90, 250];
bridge_z     = gear_z(n_servos - 1) + face_w + hub_len + axial_gap;
bridge_t     = 5;
bridge_w     = 12;
boss_d       = 14;
bridge_disc_d = 36;    // carries the clock's 4 M2.5 standoffs
pcb_hole_r   = 14;     // dial/LED board standoff holes: r 14 on the diagonals (KiCad, both boards)
pcb_hole_d   = 2.7;
m3_pilot     = 2.8;    // self-tapping M3 into the post tops
m3_clear     = 3.4;
mount_holes_r = 37;    // holes to fix the base to a backboard/standoffs: beside the
mount_holes  = [70, 110, 230, 290];                              // posts, clear of every gear
                       // and the bridge, so a driver reaches them from above

// ---- the clock stack in front of the bridge (planetaryhourclock2026 hardware/) ----
pcb_standoff = 13;     // bridge front -> LED board back: the controller's 12 mm + 1; its 18 mm
                       // end and J3's plug pass through notches in the bridge
led_t        = 1.6;
led_dial_gap = 3;      // "a few mm"; the LED board's through-hole pins poke 1.5 out of its front
dial_t       = 0.8;
pcb_r        = 73.06;  // both boards (KiCad Edge.Cuts)
pcb_bore_d   = 6.5;
ctrl_centre  = [0, -30.5];   // motor controller (Waveshare Servo Driver w/ ESP32) on the LED back
ctrl_size    = [65, 30];
ctrl_depth   = 12;     // jes: "mostly 12mm tall"
ctrl_high_x  = [2.5, 35];   // "...about 18mm clearance on one side for the JST connectors": the DC
ctrl_high    = 18;          // jack + both servo JSTs half, at +x (jack towards J2, as gen_leds.py
                            // mounts it); x to 35 takes the jack's overhang past the board edge
usb_keepout  = [[-62.5, -45.5], [-32.5, -35.5]];   // USB-C plug at the other (-x) end, low edge
                                                    // (assumes the photo's up = the clock's up)
screen_d     = 46;     // AMOLED module (SCREEN_R 23)
screen_t     = 8;      // assumed
// per LEVEL (level 0 = 5/32" gold hand, level 1 = 7/32" hour hand): the outer (hour) tube is
// shorter, so the hour hand runs lowest; >= 2.5 above the dial clears the M2.5 screw heads
hand_z       = [5.0, 3.0];   // hand underside above the dial face
hand_len     = [64, 52];     // PLACEHOLDER hands: no geometry in the clock repo
hand_t       = 1.0;
led_back_z   = bridge_z + bridge_t + pcb_standoff;
dial_back_z  = led_back_z + led_t + led_dial_gap;
dial_front_z = dial_back_z + dial_t;
screen_z     = dial_front_z + max(hand_z) + hand_t + 1.5;   // AMOLED back face: 1.5 above the top hand
j3_box       = [[-3.75, 7.1], [3.75, 12.9]];   // J3 (JST XH 2-pin vertical) on the LED back, frame x/y
j3_depth     = 16;     // body 7 + mated plug and wire bend: assumed

// ---- wall mounting (the base is the back of the clock) ----
// Pads hold the back plate off the wall so the servo cables (out through the cable windows)
// and the post's screen wires (out the pillar) have a channel. Two keyholes at the top,
// above the centre of mass (on the arbor, slightly low); a plain pad at 6 o'clock stops tipping.
wall_gap     = 10;     // back plate -> wall
pad_d        = 16;
wall_pads    = [[-21, 25, 1], [21, 25, 1], [0, -33, 0]];   // x, y, keyhole?
kh_head_d    = 9;      // entry hole: #8 / M4 pan or round head screws
kh_shank_w   = 4.6;
kh_travel    = 8;      // the screw ends at the top of the slot
kh_lip       = 2.5;    // material between the wall and the screw head
kh_head_h    = 4.5;    // head pocket depth behind the lip
wall_z       = -base_t - wall_gap;

servo_stl  = "";       // path to the STS3215 CAD mesh (scene only; not in the repo)

// servo-local -> frame: axis to origin, turn so the body (local -x) points along
// servo_dir, then out to the centre distance at that servo's angle
module at_servo(i) {
    translate([cd * cos(angles[i]), cd * sin(angles[i]), 0])
        rotate(servo_dir[i] + 180) translate([-s_axis_x, 0, 0]) children();
}

module footprint2d(grow) {
    translate([body_x[0] - grow, -body_y - grow]) square([body_x[1] - body_x[0] + 2 * grow, 2 * (body_y + grow)]);
}

module base() {
    difference() {
        union() {
            // plate: hull of every servo pad plus the central disc under the posts
            translate([0, 0, -base_t]) linear_extrude(base_t) hull() {
                for (i = [0:n_servos - 1]) at_servo(i) footprint2d(pocket_clear + wall);
                circle(r = post_r + post_d / 2 + 4);
            }
            for (i = [0:n_servos - 1]) at_servo(i) {
                // riser up to this servo's floor, then the pocket wall
                if (floor_z(i) > 0) linear_extrude(floor_z(i)) footprint2d(pocket_clear + wall);
                translate([0, 0, floor_z(i)]) linear_extrude(wall_h) difference() {
                    footprint2d(pocket_clear + wall);
                    footprint2d(pocket_clear);
                }
            }
            for (p = wall_pads) translate([p[0], p[1], wall_z]) cylinder(d = pad_d, h = wall_gap + 0.01);
            cylinder(d = pillar_d, h = pillar_top);                     // arbor pillar
            for (a = post_angles) rotate(a) translate([post_r, 0, 0])    // bridge posts
                cylinder(d = post_d, h = bridge_z);
        }
        // the fixed post, all the way through (its wires leave out the back)
        translate([0, 0, -base_t - 1]) cylinder(d = post_od + post_fit, h = pillar_top + base_t + 2);
        // M3 grub screw + captive nut slot (open at the side) to clamp the post
        translate([0, 0, pillar_top / 2]) rotate([0, 90, 0]) {
            cylinder(d = 3.2, h = pillar_d);
            translate([0, 0, post_od / 2 + 1.2]) hull() for (dx = [0, pillar_d]) translate([0, dx, 0])
                rotate(30) cylinder(d = 6.6, h = 2.7, $fn = 6);
        }
        for (i = [0:n_servos - 1]) at_servo(i) {
            // cable window through riser and plate
            translate([cable_win[0][0], cable_win[0][1], -base_t - 1])
                cube([cable_win[1][0] - cable_win[0][0], cable_win[1][1] - cable_win[0][1], floor_z(i) + base_t + 2]);
            // relief under the output axis (idler horn turns with the output)
            translate([s_axis_x, 0, floor_z(i) - 2]) cylinder(d = axis_relief, h = 3);
            // M2 screws up into the servo underside, heads counterbored from below
            for (h = m2_holes) translate([h[0], h[1], -base_t - 1]) {
                cylinder(d = m2_clear, h = floor_z(i) + base_t + 2);
                cylinder(d = m2_head_d, h = 1 + floor_z(i) + base_t - under_screw);
            }
        }
        for (a = post_angles) rotate(a) translate([post_r, 0, bridge_z - 12])
            cylinder(d = m3_pilot, h = 13);
        for (a = mount_holes) rotate(a) translate([mount_holes_r, 0, -base_t - 1])
            cylinder(d = m3_clear, h = base_t + 2);
        // keyholes: head goes in the round hole, the clock drops so the shank rides up the slot
        for (p = wall_pads) if (p[2] == 1) translate([p[0], p[1], wall_z]) {
            translate([0, 0, -1]) cylinder(d = kh_head_d, h = kh_lip + kh_head_h + 1);
            translate([0, 0, -1]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_shank_w, h = kh_lip + 1.01);
            translate([0, 0, kh_lip]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_head_d, h = kh_head_h);
        }
    }
}

module bridge() {
    difference() {
        union() {
            cylinder(d = bridge_disc_d, h = bridge_t);
            for (a = post_angles) hull() {
                cylinder(d = boss_d, h = bridge_t);
                rotate(a) translate([post_r, 0, 0]) cylinder(d = bridge_w, h = bridge_t);
            }
        }
        // bushing for the OUTERMOST tube
        translate([0, 0, -1]) cylinder(d = tube_ods[n_servos - 1] + bush_clear, h = bridge_t + 2);
        // the clock's 4 M2.5 standoff holes (screws from behind into the standoffs)
        for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, -1]) cylinder(d = pcb_hole_d, h = bridge_t + 2);
        // notch under the controller's 18 mm end, and a window J3's plug passes through
        translate([ctrl_high_x[0] - 1, ctrl_centre[1] - ctrl_size[1] / 2 - 1, -1])
            cube([ctrl_high_x[1] - ctrl_high_x[0] + 2, ctrl_size[1] + 2, bridge_t + 2]);
        translate([j3_box[0][0] - 0.5, j3_box[0][1] - 0.5, -1])
            cube([j3_box[1][0] - j3_box[0][0] + 1, j3_box[1][1] - j3_box[0][1] + 1, bridge_t + 2]);
        for (a = post_angles) rotate(a) translate([post_r, 0, -1]) cylinder(d = m3_clear, h = bridge_t + 2);
    }
}

// tube spans (z from, z to): the fixed post, then each turning tube (gear end -> its hand)
post_span  = [-base_t, screen_z];
tube_span  = [for (i = [0:n_servos - 1])
                [gear_z(i) + (hub_dir(i) < 0 ? -hub_len : 0), dial_front_z + hand_z[i] + hand_t]];

module brass_tube(od, span) translate([0, 0, span[0]]) difference() {
    cylinder(d = od, h = span[1] - span[0], $fn = 48);
    translate([0, 0, -1]) cylinder(d = od - 2 * 0.3556, h = span[1] - span[0] + 2, $fn = 48);
}
module board(z, t) translate([0, 0, z]) difference() {
    cylinder(r = pcb_r, h = t, $fn = 180);
    translate([0, 0, -1]) cylinder(d = pcb_bore_d, h = t + 2);
    for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, -1]) cylinder(d = pcb_hole_d, h = t + 2);
}
module standoffs(z0, z1) for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, z0])
    cylinder(d = 5, h = z1 - z0, $fn = 6);
module hand(i) translate([0, 0, dial_front_z + hand_z[i]]) rotate(90 + 60 * i)
    linear_extrude(hand_t) difference() {
        hull() { circle(d = tube_ods[i] + 4); translate([hand_len[i], 0]) circle(d = 1.2); }
        circle(d = tube_ods[i], $fn = 48);       // pressed onto its own tube
    }

// the clock in front of the frame, as separate named pieces (scene + checker)
module clock_piece(name) {
    if (name == "wall") translate([-120, -120, wall_z - 5]) cube([240, 240, 5]);
    if (name == "standoffs_rear") standoffs(bridge_z + bridge_t, led_back_z);
    if (name == "led_board") board(led_back_z, led_t);
    if (name == "controller") {
        translate([ctrl_centre[0] - ctrl_size[0] / 2, ctrl_centre[1] - ctrl_size[1] / 2, led_back_z - ctrl_depth])
            cube([ctrl_size[0], ctrl_size[1], ctrl_depth]);
        translate([ctrl_high_x[0], ctrl_centre[1] - ctrl_size[1] / 2, led_back_z - ctrl_high])
            cube([ctrl_high_x[1] - ctrl_high_x[0], ctrl_size[1], ctrl_high]);
    }
    if (name == "usb_c") translate([usb_keepout[0][0], usb_keepout[0][1], led_back_z - ctrl_depth])
        cube([usb_keepout[1][0] - usb_keepout[0][0], usb_keepout[1][1] - usb_keepout[0][1], ctrl_depth - 3]);
    if (name == "j3") translate([j3_box[0][0], j3_box[0][1], led_back_z - j3_depth])
        cube([j3_box[1][0] - j3_box[0][0], j3_box[1][1] - j3_box[0][1], j3_depth]);
    if (name == "standoffs_front") standoffs(led_back_z + led_t, dial_back_z);
    if (name == "dial") board(dial_back_z, dial_t);
    if (name == "screen") translate([0, 0, screen_z]) cylinder(d = screen_d, h = screen_t, $fn = 120);
    if (name == "post") brass_tube(post_od, post_span);
    for (i = [0:n_servos - 1]) {
        if (name == str("tube", i)) brass_tube(tube_ods[i], tube_span[i]);
        if (name == str("hand", i)) hand(i);
    }
}
clock_pieces = concat(["wall", "standoffs_rear", "led_board", "controller", "usb_c", "j3", "standoffs_front", "dial", "screen", "post"],
                      [for (i = [0:n_servos - 1]) str("tube", i)], [for (i = [0:n_servos - 1]) str("hand", i)]);
piece = "";            // frame_part = "piece": export one clock piece (used by the checker)

// one line the clearance checker parses (keep it single-line)
echo(str("LAYOUT|", n_servos, "|", cd, "|", angles, "|", [for (i = [0:n_servos - 1]) servo_z(i)],
         "|", [for (i = [0:n_servos - 1]) gear_z(i)], "|", [for (i = [0:n_servos - 1]) hub_dir(i)],
         "|", tube_ods, "|", bridge_z, "|", s_axis_x, "|", 180 / teeth, "|", servo_dir, "|", pcb_r,
         "|", clock_pieces));

if (frame_part == "base") base();
else if (frame_part == "bridge") bridge();
else if (frame_part == "piece") clock_piece(piece);
else if (frame_part == "scene") {
    color("lightsteelblue") base();
    color("lightsteelblue") translate([0, 0, bridge_z]) bridge();
    for (i = [0:n_servos - 1]) {
        if (servo_stl != "") color("dimgray") translate([0, 0, servo_z(i)]) at_servo(i) scale(1000) import(servo_stl);  // CAD is in metres
        // gear A on that servo's horn
        color("seagreen") translate([cd * cos(angles[i]), cd * sin(angles[i]), gear_z(i)])
            rotate(angles[i] + 180) gear_A();
        // gear B on the arbor, phased half a tooth to mesh
        color("goldenrod") translate([0, 0, gear_z(i) + (hub_dir(i) < 0 ? face_w : 0)])
            rotate(angles[i] + 180 + 180 / teeth) mirror([0, 0, hub_dir(i) < 0 ? 1 : 0])
                gear_B(tube_ods[i]);
    }
}
