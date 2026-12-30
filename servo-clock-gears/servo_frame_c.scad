// PLAN C (rev 2026-12-29): Plan A's layout (servos axial, 1:1 spur pair) re-solved around
// jes's PRE-CUT hand tubes: 5/32" x 54 (minute, inner) and 7/32" x 39 (hour, outer). Each tube
// stands GLUE_PROUD past its hand's top face (the hand glue joint). Both arbor gears are
// PRESS-FIT on their tubes at the printed bore fit (no grub screws: jes, "the press fit was
// quite solid"). The motor controller moves off the LED board's back onto the base plate,
// so the gap behind the LED board is just a printed spacer. No screen, no post this rev.
// Servo bodies point UP (servo_dir 90), leaving the lower half of the plate for the controller.
// Plan A (servo_frame.scad) and Plan B are untouched.
//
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
set_screw = false;          // Plan C: press-fit gears, no grub screw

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
servo_dir  = [for (i = [0:n_servos - 1]) 90];   // Plan C: bodies UP, controller below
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
// Plan C: press-fit hubs (no grub), per level. Level 1's hub is short so the bridge sits low
// enough for the 39 mm hour tube; level 0's grips the 54 mm tube below its gear.
hub_lens   = [8, 4];
min_grip   = 6;        // shortest press-fit length of tube inside its gear (face + hub)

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
pillar_top   = gear_z(0) - hub_lens[0] - axial_gap;
post_r       = 33;
post_rs      = [33, 64];   // Plan C: per post; the lower one sits below the controller, off its antenna
post_d       = 10;
// between the servos; the lower one is turned to 250 so its bridge arm stays under the
// motor controller's 12 mm-deep half, clear of the 18 mm jack/JST end
post_angles  = [90, 250];   // Plan C: the lower post sits beside, not in front of, the antenna
bridge_z     = gear_z(n_servos - 1) + face_w + hub_lens[n_servos - 1] + axial_gap;
bridge_t     = 5;
bridge_w     = 12;
boss_d       = 14;
bridge_disc_d = 36;    // carries the clock's 4 M2.5 standoffs
pcb_hole_r   = 14;     // dial/LED board standoff holes: r 14 on the diagonals (KiCad, both boards)
pcb_hole_d   = 2.7;
m3_pilot     = 2.8;    // self-tapping M3 into the post tops
m3_clear     = 3.4;
mount_holes_r = 37;    // holes to fix the base to a backboard/standoffs: beside the
mount_holes  = [70, 110];
mount_xy     = concat([for (a = mount_holes) mount_holes_r * [cos(a), sin(a)]], [[40, -50], [-40, -50]]);                              // posts, clear of every gear
                       // and the bridge, so a driver reaches them from above

// ---- the clock stack in front of the bridge (planetaryhourclock2026 hardware/) ----
// pcb_standoff: Plan C computes it below (printed spacer), from the tube solve     // bridge front -> LED board back: the controller's 12 mm + 1; its 18 mm
                       // end and J3's plug pass through notches in the bridge
led_t        = 1.6;
led_dial_gap = 3;      // "a few mm"; the LED board's through-hole pins poke 1.5 out of its front
dial_t       = 0.8;
pcb_r        = 73.06;  // both boards (KiCad Edge.Cuts)
// ---- Plan C tube solve: the dial front sits gear_off above the hour gear's teeth bottom ----
tube_len     = [54, 39];   // jes's pre-cut tubes (5/32" minute, 7/32" hour)
glue_proud   = 2.9;        // "just under 3 mm" of tube past the hand's top face
hand_clear   = 0.6;        // minute hand underside above the hour tube's end
gear_off     = 33.1;        // dial front above gear_z(1); the window is echoed as STACKC
pcb_standoff = gear_z(n_servos - 1) + gear_off - 0.8 - led_dial_gap - led_t
               - (bridge_z + bridge_t);   // the rear printed spacer (0.8 = dial_t)
pcb_bore_d   = 6.5;
ctrl_centre  = [0, -34.5];   // Plan C: motor controller flat on the BASE, components towards the dial
ctrl_size    = [65, 30];
ctrl_holes   = [58, 23];   // jes: 55 x 20 inner edge to inner edge, holes Ø3.0 (2026-12-29)
ctrl_lift    = 4;          // bosses: board underside above the plate (clears its through-hole pins)
ctrl_boss_d  = 6;
ctrl_pilot   = 2.2;        // M2.5 self-tapper
back_r       = 72;         // circular back plate radius (dial r 73.06)
post_spig_d  = 6;          // Plan C separate parts: bridge-post spigot and its plate socket
post_sock    = 2;
riser_key    = 1;          // riser key depth into the plate's locating recess
part_fit     = 0.3;        // diametral / total clearance for the spigots and the riser key
riser_screws = [[-10, 6], [-10, -6]];   // servo-local, in the solid riser, clear of the M2s and the cable window
spacer_d     = 5;          // printed spacers replace the stock standoffs (jes OK)
spacer_hole  = 2.9;        // M2.5 clearance
ctrl_depth   = 12;     // jes: "mostly 12mm tall"
ctrl_high_x  = [2.5, 35];   // "...about 18mm clearance on one side for the JST connectors": the DC
ctrl_high    = 18;          // jack + both servo JSTs half, at +x (jack towards J2, as gen_leds.py
                            // mounts it); x to 35 takes the jack's overhang past the board edge
usb_keepout  = [[-7, -19.5], [7, -8.5]];   // Plan C: USB-C on the long edge facing the arbor (jes), ASSUMED mid-edge: a right-angle plug
                                                    // (assumes the photo's up = the clock's up)
screen_d     = 46;     // AMOLED module (SCREEN_R 23)
screen_t     = 8;      // assumed
// per LEVEL (level 0 = 5/32" gold hand, level 1 = 7/32" hour hand): the outer (hour) tube is
// shorter, so the hour hand runs lowest; >= 2.5 above the dial clears the M2.5 screw heads
hand_z       = [3.0 + 1.0 + 2.9 + 0.6, 3.0];   // Plan C: minute hand above the hour tube's glue end   // hand underside above the dial face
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
// Plan C: the pads are SEPARATE prints (so the base prints flat, back face down, no supports),
// each held by M3 x 10 self-tappers from the plate's front (counterbored flush) plus glue.
// Keyhole pads grow to a 16-wide stadium that fully encloses the head pocket, with a screw
// below and above the keyhole so they can't turn; the plain pad takes one screw.
kh_pad_y     = [-12, 19.5];                    // keyhole pad extent along y, pad-local
pad_screws   = function(p) p[2] == 1 ? [[0, -8.5], [0, 16]] : [[0, 0]];
pad_cb_d     = 6.2;    // M3 head counterbore in the plate front
pad_cb_h     = 2;      // leaves 2 of plate under the head: M3 x 10 = 2 + 6 into the pad + 2 spare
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
            // Plan C: a circular back (jes), concentric with the dial and just inside it. Everything
            // the old hull covered (servo pads, controller, posts, mount holes) reached r <= 72.0,
            // so the circle only adds plate.
            translate([0, 0, -base_t]) cylinder(r = back_r, h = base_t, $fn = 180);
            // controller bosses (M2.5 self-tappers), on the ASSUMED 58 x 23 hole centres
            for (sx = [-1, 1], sy = [-1, 1]) translate(ctrl_centre + [sx * ctrl_holes[0], sy * ctrl_holes[1]] / 2)
                cylinder(d = ctrl_boss_d, h = ctrl_lift);
            // the plate keeps only SHORT features: servo 0's 8 mm pocket wall (servo 1's raised
            // pocket is the separate riser), the 4 mm controller bosses and the arbor pillar
            for (i = [0:n_servos - 1]) if (floor_z(i) == 0) at_servo(i) linear_extrude(wall_h) difference() {
                footprint2d(pocket_clear + wall);
                footprint2d(pocket_clear);
            }
            cylinder(d = pillar_d, h = pillar_top);                     // arbor pillar
        }
        // Plan C: the bridge posts and servo 1's riser are separate prints. Each post's spigot
        // drops into a socket, the riser into a 1 mm locating recess; M3s from the back hold them.
        for (k = [0:len(post_angles) - 1]) rotate(post_angles[k]) translate([post_rs[k], 0, 0]) {
            translate([0, 0, -post_sock]) cylinder(d = post_spig_d + part_fit, h = post_sock + 1);
            translate([0, 0, -base_t - 1]) cylinder(d = m3_clear, h = base_t + 2);
        }
        for (i = [0:n_servos - 1]) if (floor_z(i) > 0) at_servo(i) {
            translate([0, 0, -riser_key]) linear_extrude(riser_key + 1) footprint2d(pocket_clear + wall + part_fit / 2);
            for (q = riser_screws) translate([q[0], q[1], -base_t - 1]) cylinder(d = m3_clear, h = base_t + 2);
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
            // M2 screws up into the servo underside, heads counterbored from below (for the riser,
            // the plate gets a head-size hole and the riser carries the rest of the counterbore)
            for (h = m2_holes) translate([h[0], h[1], -base_t - 1]) {
                cylinder(d = m2_clear, h = floor_z(i) + base_t + 2);
                cylinder(d = m2_head_d, h = 1 + floor_z(i) + base_t - under_screw);
            }
        }
        for (m = mount_xy) translate([m[0], m[1], -base_t - 1])
            cylinder(d = m3_clear, h = base_t + 2);
        for (sx = [-1, 1], sy = [-1, 1]) translate(concat(ctrl_centre + [sx * ctrl_holes[0], sy * ctrl_holes[1]] / 2, [-1]))
            cylinder(d = ctrl_pilot, h = ctrl_lift + 2);
        // keyholes: head goes in the round hole, the clock drops so the shank rides up the slot
        // pad screws: clearance through the plate, heads counterbored into its front face
        for (p = wall_pads, q = pad_screws(p)) translate([p[0] + q[0], p[1] + q[1], -base_t - 1]) {
            cylinder(d = m3_clear, h = base_t + 2);
            translate([0, 0, 1 + base_t - pad_cb_h]) cylinder(d = pad_cb_d, h = pad_cb_h + 1);
        }
    }
}

// bridge post, standing on the plate top (z 0); its spigot drops into the plate's socket
module bridge_post() difference() {
    union() {
        cylinder(d = post_d, h = bridge_z);
        translate([0, 0, -post_sock + 0.2]) cylinder(d = post_spig_d, h = post_sock);   // 0.2 short: the shoulder seats
    }
    translate([0, 0, bridge_z - 12]) cylinder(d = m3_pilot, h = 13);       // bridge screw
    translate([0, 0, -post_sock - 1]) cylinder(d = m3_pilot, h = 11);     // M3 x 12 from the plate's back
}
// servo i's riser, servo-local coords (pocket floor at floor_z(i)); its key sits in the plate's recess
module riser(i) difference() {
    union() {
        translate([0, 0, -riser_key]) linear_extrude(floor_z(i) + riser_key) footprint2d(pocket_clear + wall);   // seats on the recess floor
        translate([0, 0, floor_z(i)]) linear_extrude(wall_h) difference() {
            footprint2d(pocket_clear + wall);
            footprint2d(pocket_clear);
        }
    }
    translate([cable_win[0][0], cable_win[0][1], -riser_key - 1])
        cube([cable_win[1][0] - cable_win[0][0], cable_win[1][1] - cable_win[0][1], floor_z(i) + riser_key + 2]);
    translate([s_axis_x, 0, floor_z(i) - 2]) cylinder(d = axis_relief, h = 3);
    for (h = m2_holes) translate([h[0], h[1], -riser_key - 1]) {
        cylinder(d = m2_clear, h = floor_z(i) + riser_key + 2);
        cylinder(d = m2_head_d, h = 1 + riser_key + floor_z(i) - under_screw);
    }
    for (q = riser_screws) translate([q[0], q[1], -riser_key - 1]) cylinder(d = m3_pilot, h = 1 + riser_key + floor_z(i) - 0.5);   // blind: 0.5 skin under the servo
}

module bridge() {
    difference() {
        union() {
            cylinder(d = bridge_disc_d, h = bridge_t);
            for (k = [0:len(post_angles) - 1]) hull() {
                cylinder(d = boss_d, h = bridge_t);
                rotate(post_angles[k]) translate([post_rs[k], 0, 0]) cylinder(d = bridge_w, h = bridge_t);
            }
        }
        // bushing for the OUTERMOST tube
        translate([0, 0, -1]) cylinder(d = tube_ods[n_servos - 1] + bush_clear, h = bridge_t + 2);
        // the clock's 4 M2.5 standoff holes (screws from behind into the standoffs)
        for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, -1]) cylinder(d = pcb_hole_d, h = bridge_t + 2);
        // window J3's plug and lead pass through (the controller is on the base now)
        translate([j3_box[0][0] - 0.5, j3_box[0][1] - 0.5, -1])
            cube([j3_box[1][0] - j3_box[0][0] + 1, j3_box[1][1] - j3_box[0][1] + 1, bridge_t + 2]);
        for (k = [0:len(post_angles) - 1]) rotate(post_angles[k]) translate([post_rs[k], 0, -1]) cylinder(d = m3_clear, h = bridge_t + 2);
    }
}

// one wall pad, pad-local: z 0 = the wall face, z wall_gap = the plate's back face
module wall_pad(p) difference() {
    if (p[2] == 1) hull() for (y = [kh_pad_y[0] + pad_d / 2, kh_pad_y[1] - pad_d / 2]) translate([0, y, 0]) cylinder(d = pad_d, h = wall_gap);
    else cylinder(d = pad_d, h = wall_gap);
    if (p[2] == 1) {
        translate([0, 0, -1]) cylinder(d = kh_head_d, h = kh_lip + kh_head_h + 1);
        translate([0, 0, -1]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_shank_w, h = kh_lip + 1.01);
        translate([0, 0, kh_lip]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_head_d, h = kh_head_h);
    }
    for (q = pad_screws(p)) translate([q[0], q[1], 2]) cylinder(d = m3_pilot, h = wall_gap);   // M3 pilot, blind
}

// tube spans (z from, z to): the fixed post, then each turning tube (gear end -> its hand)
post_span  = [-base_t, screen_z];
// Plan C: each tube's TOP is its hand's top face + glue_proud; its bottom is that minus its cut length
tube_top   = function(i) dial_front_z + hand_z[i] + hand_t + glue_proud;
tube_span  = [for (i = [0:n_servos - 1]) [tube_top(i) - tube_len[i], tube_top(i)]];
// windows for each tube's BOTTOM end: [lowest, highest] it may sit
//   level 0 (inner): inside gear 0's downward hub, gripped >= min_grip, above the pillar
//   level 1 (outer): above gear 0's teeth + 0.5, gripped >= min_grip in gear 1 + its upward hub
tube_win   = [[pillar_top + 0.5, gear_z(0) + face_w - min_grip],
              [gear_z(0) + face_w + 0.5, gear_z(1) + face_w + hub_lens[1] - min_grip]];
for (i = [0:n_servos - 1]) assert(tube_span[i][0] >= tube_win[i][0] - 1e-6 && tube_span[i][0] <= tube_win[i][1] + 1e-6,
    str("tube ", i, " bottom ", tube_span[i][0], " outside its window ", tube_win[i]));
assert(pcb_standoff >= j3_depth - bridge_t, str("rear spacer ", pcb_standoff, ": J3 would reach into gear 1's hub"));
echo(str("STACKC|", gear_off, "|", [for (i = [0:n_servos - 1]) gear_z(i)], "|", tube_span, "|", tube_win,
         "|", [for (i = [0:n_servos - 1]) [tube_span[i][0] - tube_win[i][0], tube_win[i][1] - tube_span[i][0]]],
         "|", bridge_z, "|", pcb_standoff, "|", led_dial_gap, "|", led_back_z, "|", dial_front_z, "|", hand_z,
         "|", [for (i = [0:n_servos - 1]) gear_z(i) + face_w + (hub_dir(i) > 0 ? hub_lens[i] : 0) - max(tube_span[i][0], gear_z(i) - (hub_dir(i) < 0 ? hub_lens[i] : 0))]));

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
    if (name == "posts") for (k = [0:len(post_angles) - 1]) rotate(post_angles[k]) translate([post_rs[k], 0, 0]) bridge_post();
    if (name == "risers") for (i = [0:n_servos - 1]) if (floor_z(i) > 0) translate([0, 0, 0]) at_servo(i) riser(i);
    if (name == "wall_pads") for (p = wall_pads) translate([p[0], p[1], wall_z]) wall_pad(p);
    if (name == "wall") translate([-120, -120, wall_z - 5]) cube([240, 240, 5]);
    if (name == "standoffs_rear") standoffs(bridge_z + bridge_t, led_back_z);
    if (name == "led_board") board(led_back_z, led_t);
    if (name == "controller") {
        translate([ctrl_centre[0] - ctrl_size[0] / 2, ctrl_centre[1] - ctrl_size[1] / 2, ctrl_lift])
            cube([ctrl_size[0], ctrl_size[1], ctrl_depth]);
        translate([ctrl_high_x[0], ctrl_centre[1] - ctrl_size[1] / 2, ctrl_lift])
            cube([ctrl_high_x[1] - ctrl_high_x[0], ctrl_size[1], ctrl_high]);
    }
    if (name == "usb_c") translate([usb_keepout[0][0], usb_keepout[0][1], ctrl_lift + 3])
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
clock_pieces = concat(["wall", "wall_pads", "posts", "risers", "standoffs_rear", "led_board", "controller", "usb_c", "j3", "standoffs_front", "dial"],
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
else if (frame_part == "posts")      // print top face down (spigot up)
    for (k = [0:len(post_angles) - 1]) translate([k * 16, 0, bridge_z]) mirror([0, 0, 1]) bridge_post();
else if (frame_part == "riser1") translate([0, 0, riser_key]) riser(1);   // key face down
else if (frame_part == "pads")       // the 3 wall pads, printed wall face down
    for (k = [0:len(wall_pads) - 1]) translate([k * 22, 0, 0]) wall_pad(wall_pads[k]);
else if (frame_part == "spacers")    // Plan C printed spacers, 4 rear + 4 front, for M2.5 x 25 screws
    for (k = [0:3]) for (f = [0, 1]) translate([k * 9, f * 9, 0]) difference() {
        cylinder(d = spacer_d, h = f == 0 ? pcb_standoff : led_dial_gap, $fn = 48);
        translate([0, 0, -1]) cylinder(d = spacer_hole, h = 50, $fn = 32);
    }
else if (frame_part == "gearB0") gear_B(tube_ods[0], hub_lens[0]);
else if (frame_part == "gearB1") gear_B(tube_ods[1], hub_lens[1]);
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
                gear_B(tube_ods[i], hub_lens[i]);
    }
}
