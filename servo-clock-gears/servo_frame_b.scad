// PLAN B: the same clock, made thinner by laying the two STS3215 servos on their sides.
// Plan A (servo_frame.scad) is untouched; this file includes it for the clock stack
// (boards, controller, screen, post, tubes, hands, wall) and overrides only the layout.
//
// The servo output axes now lie PARALLEL to the wall (tangential), so the servo's
// 24.8 mm width is its depth instead of its 34.7 mm height + horn + gear. The right-angle
// drive to the coaxial arbor is a pair of 45-degree CROSSED HELICAL gears per hand (a 1:1
// "worm" is exactly this: an 18-start worm is an 18-tooth 45-degree helical gear).
// Why not bevels or a crown gear:
//   * crown/face gear: 1:1 is impossible (a face gear needs many more teeth than its pinion);
//   * 1:1 bevels (mitres): each pinion's axis must pass through the arbor axis, and a pinion
//     sitting between two facing arbor bevels drives BOTH (it is a differential). So the two
//     pinions go on opposite faces of the two arbor bevels, which puts the servo axes a whole
//     gear diameter + hubs apart in depth: about as thick as Plan A;
//   * crossed helicals are skew (the servo axis passes BESIDE the arbor at the centre
//     distance), so each pinion only has to clear the other level's gear by its own
//     curvature: the two levels sit 12 mm apart and the servos overlap in depth.
//
//   frame_part = "base_b" | "bridge_b" | "pinion" | "arbor0" | "arbor1" | "scene_b" | "piece"
//
// Same frame conventions as Plan A: +z towards the dial, base plate top face at z = 0.

// NOTE: OpenSCAD evaluates an overridden variable at its FIRST assignment's position, so
// everything Plan A's overrides below depend on is defined before the include.

// ---- crossed helical gears (90 degree shaft angle: both 45 degrees, same hand) ----
hg_beta  = 45;         // helix angle, both gears
hg_mn    = 1.0;        // normal module
hg_z     = 18;         // teeth, both gears (1:1)
hg_pa    = 20;         // normal pressure angle
hg_bl    = 0.20;       // normal backlash, total
hg_hand  = 1;          // +1 / -1: flips both gears (they must match)
hg_fa    = 6;          // arbor gear face width (costs depth)
hg_fp    = 8;          // pinion face width (along the servo axis: costs nothing in depth)
hg_mt    = hg_mn / cos(hg_beta);
hg_pat   = atan(tan(hg_pa) / cos(hg_beta));
hg_rp    = hg_mt * hg_z / 2;             // 12.73
hg_ra    = hg_rp + hg_mn;                // 13.73 tip
hg_cd    = 2 * hg_rp;                    // 25.46 between the arbor axis and each servo axis

// transverse involute profile, addendum/dedendum on the NORMAL module
module hg_profile() {
    rp = hg_rp; rb = rp * cos(hg_pat); ra = hg_ra; rf = rp - 1.25 * hg_mn;
    blt = hg_bl / cos(hg_beta);
    psi = 90 / hg_z - (blt / (4 * rp)) * 180 / PI;
    steps = 8; r0 = max(rb, rf);
    function th(r) = psi + (inv(hg_pat) - inv(acos(min(1, rb / r)))) * 180 / PI;
    flank = [for (i = [0:steps]) let(r = r0 + (ra - r0) * i / steps) [r, th(r)]];
    pa_ = 360 / hg_z;
    polygon([for (k = [0:hg_z - 1]) let(c = k * pa_) each concat(
        [polar(rf, c - pa_ / 2)], [polar(rf, c - th(r0))],
        [for (f = flank) polar(f[0], c - f[1])],
        [for (i = [steps:-1:0]) polar(flank[i][0], c + flank[i][1])],
        [polar(rf, c + th(r0))])]);
}
// helical teeth from z=0 to w: twist = w tan(beta) / rp radians
module hg_teeth(w) linear_extrude(w, twist = hg_hand * w * tan(hg_beta) / hg_rp * 180 / PI, slices = ceil(w * 3))
    hg_profile();

// pinion on the STS3215 stock round horn (same mount as Plan A's gear A)
module pinion() difference() {
    union() { hg_teeth(hg_fp); cylinder(r = hg_rp - 1.25 * hg_mn - 0.01, h = hg_fp); }
    translate([0, 0, -0.01]) cylinder(d = horn_d + horn_fit, h = recess_depth + 0.01);
    translate([0, 0, -1]) cylinder(d = centre_clear_d, h = hg_fp + 2);
    for (a = [45:90:315]) rotate(a) translate([horn_pcd / 2, 0, 0]) {
        translate([0, 0, -1]) cylinder(d = screw_clear_d, h = hg_fp + 2);
        translate([0, 0, recess_depth + screw_grip]) cylinder(d = head_d, h = hg_fp);
    }
}

// arbor gear on a brass tube: teeth z 0..hg_fa; hub below (hub_down) or above.
// Built, never mirrored: a mirror would flip the helix hand.
module arbor_gear(tube, hub_down) {
    bd = tube + bore_fit; hub_d = bd + 2 * hub_wall;
    hz = hub_down ? -hub_len : hg_fa;
    difference() {
        union() { hg_teeth(hg_fa); cylinder(r = hg_rp - 1.25 * hg_mn - 0.01, h = hg_fa);
                  translate([0, 0, hz]) cylinder(d = hub_d, h = hub_len); }
        translate([0, 0, -hub_len - 1]) cylinder(d = bd, h = hg_fa + 2 * hub_len + 2);
        translate([0, 0, hz + hub_len / 2]) rotate([0, 90, 0]) {
            cylinder(d = 3.2, h = hub_d);
            translate([0, 0, bd / 2 + 1.0]) hull() for (dx = [0, hub_len]) translate([dx * (hub_down ? 1 : -1), 0, 0])
                cylinder(d = 6.6, h = 2.7, $fn = 6);
        }
    }
}

// ---- layout ----
b_az     = [0, 180];   // azimuth of each servo axis around the arbor (servo i drives level i)
b_u      = [[0, -1, 0], [0, -1, 0]];   // pinion axis direction (servo -> pinion): both bodies UP,
                                        // leaving the lower half for the motor controller
b_zc0    = 14.5;       // level 0 mid-face: pinion 0's lowest tooth clears the plate by 0.8
b_sep    = 12;         // level spacing: each pinion clears the other level's gear by ~1 mm
b_zc     = function(i) b_zc0 + i * b_sep;
post_stub = 5;          // the fixed post pokes out the back of the base into the wall gap, so the
                        // ground lead can be soldered to it (the post is the screen's ground)
b_phase  = [1.5, 14.5];   // pinion turn on its horn that meshes: centre of the clear band (phase_search.py)

rhat     = function(i) [cos(b_az[i]), sin(b_az[i]), 0];
b_C      = function(i) hg_cd * rhat(i) + [0, 0, b_zc(i)];      // pinion centre = contact line
// servo-local axes -> world: local +x (towards the near end) points at the arbor,
// local +z (output) along the pinion axis
b_R      = function(i) let(ex = -rhat(i), ez = b_u[i], ey = cross(ez, ex))
                       [[ex[0], ey[0], ez[0]], [ex[1], ey[1], ez[1]], [ex[2], ey[2], ez[2]]];
function m44(R, t) = [[R[0][0], R[0][1], R[0][2], t[0]], [R[1][0], R[1][1], R[1][2], t[1]],
                      [R[2][0], R[2][1], R[2][2], t[2]], [0, 0, 0, 1]];
function rz3(a) = [[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]];
include <servo_frame.scad>
frame_part = "scene_b";



horn_local = [s_axis_x, 0, 18.7];
b_M_servo  = function(i) m44(b_R(i), b_C(i) + b_u[i] * (recess_depth - hg_fp / 2) - b_R(i) * horn_local);
b_M_pinion = function(i) m44(b_R(i) * rz3(b_phase[i]), b_C(i) - b_u[i] * hg_fp / 2);
b_M_arbor  = function(i) m44(rz3(0), [0, 0, b_zc(i) - hg_fa / 2]);
b_back_z   = function(i) b_zc(i) - body_y;   // the servo's flank resting on its riser

// overrides of Plan A's derived layout (the clock stack follows from these)
gear_z     = function(i) b_zc(i) - hg_fa / 2;   // arbor gear teeth bottom, level i
b_post_pts = [[0, 33], [42 * cos(215), 42 * sin(215)]];   // top: between the servo bodies;
                       // lower left: its bridge arm passes under pinion 1, the post stays
                       // behind the motor controller and the USB-C keepout
bridge_z   = gear_z(n_servos - 1) + hg_fa + hub_len + axial_gap;
// stock M2.5 standoffs (jes: "switch to stock standoff sizes"). Rear: 15 F-F, bridge -> LED board
// back (the controller's 12 + 3). Front: 5 M-F, LED board -> dial back; its stud passes the LED
// board into the rear one. 5 is the shortest size in the common kits and clears the LED pins (1.5).
pcb_standoff = 15;
// the 7/32" hour tube RUNS in the bridge: jes found the +0.3 gear bores "firm by hand", so +0.4
// would be near zero real clearance; +0.5 lets it spin free, even past a burr from his cuts
bush_clear = 0.50;
led_dial_gap = 5;
post_span  = [-base_t - post_stub, screen_z];

// ---- base ----
b_end_t  = 4;          // end wall the servo's underside screws into
module servo_box(grow, z0 = s_under, z1 = 17.0) translate([body_x[0] - grow, -body_y - grow, z0])
    cube([body_x[1] - body_x[0] + 2 * grow, 2 * (body_y + grow), z1 - z0]);

// cradle in servo-local coords: side walls along the body, end wall at the underside
module cradle_local(i) {
    bs = b_R(i)[2][1] < 0 ? 1 : -1;          // local y sign that faces the wall
    c = pocket_clear;
    difference() {
        union() {
            // long side walls (local x ends), wall_h up from the resting flank
            for (sx = [-1, 1]) translate([sx > 0 ? body_x[1] + c : body_x[0] - c - wall, bs > 0 ? body_y - wall_h : -body_y - c, s_under - b_end_t])
                cube([wall, wall_h + c, 17.0 - s_under + b_end_t]);
            // end wall, full height so all four M2 holes (y +-10.25) land in it
            translate([body_x[0] - c - wall, -body_y - c, s_under - b_end_t])
                cube([body_x[1] - body_x[0] + 2 * (c + wall), 2 * (body_y + c), b_end_t]);
        }
        servo_box(c);
        translate([cable_win[0][0], cable_win[0][1], s_under - b_end_t - 1])
            cube([cable_win[1][0] - cable_win[0][0], cable_win[1][1] - cable_win[0][1], b_end_t + 2]);
        translate([s_axis_x, 0, s_under - 2]) cylinder(d = axis_relief, h = 3);
        for (h = m2_holes) translate([h[0], h[1], s_under - b_end_t - 1]) {
            cylinder(d = m2_clear, h = b_end_t + 2);
            cylinder(d = m2_head_d, h = 1 + b_end_t - under_screw);
        }
    }
}

module base_b() {
    difference() {
        intersection() {
            union() {
                translate([0, 0, -base_t]) linear_extrude(base_t) hull() {
                    for (i = [0:n_servos - 1]) projection() multmatrix(b_M_servo(i)) servo_box(pocket_clear + wall);
                    circle(r = 47);
                }
                for (i = [0:n_servos - 1]) {
                    // riser from the plate to the servo's resting flank
                    if (b_back_z(i) - pocket_clear > 0)
                        linear_extrude(b_back_z(i) - pocket_clear) projection() multmatrix(b_M_servo(i))
                            servo_box(pocket_clear + wall, s_under - b_end_t);
                    multmatrix(b_M_servo(i)) cradle_local(i);
                }
                for (p = wall_pads) translate([p[0], p[1], wall_z]) cylinder(d = pad_d, h = wall_gap + 0.01);
                cylinder(d = pillar_d, h = pillar_top);
                for (p = b_post_pts) translate(p) cylinder(d = post_d, h = bridge_z);
            }
            translate([0, 0, wall_z - 1]) cylinder(r = pcb_r - 0.5, h = 200, $fn = 180);   // inside the dial
        }
        // the arbor gears turn here: nothing of the base above level 0's teeth, inside their tips + 1
        translate([0, 0, gear_z(0) - axial_gap]) cylinder(r = hg_ra + 1, h = 200);
        // the servo bodies themselves (the riser must not reach into them)
        for (i = [0:n_servos - 1]) multmatrix(b_M_servo(i)) servo_box(pocket_clear);
        translate([0, 0, -base_t - 1]) cylinder(d = post_od + post_fit, h = pillar_top + base_t + 2);
        translate([0, 0, (pillar_top - base_t) / 2]) rotate([0, 90, 0]) {
            cylinder(d = 3.2, h = pillar_d);
            translate([0, 0, post_od / 2 + 1.2]) hull() for (dx = [0, pillar_d]) translate([0, dx, 0])
                rotate(30) cylinder(d = 6.6, h = 2.7, $fn = 6);
        }
        for (p = b_post_pts) translate([p[0], p[1], bridge_z - 12]) cylinder(d = m3_pilot, h = 13);
        for (p = wall_pads) if (p[2] == 1) translate([p[0], p[1], wall_z]) {
            translate([0, 0, -1]) cylinder(d = kh_head_d, h = kh_lip + kh_head_h + 1);
            translate([0, 0, -1]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_shank_w, h = kh_lip + 1.01);
            translate([0, 0, kh_lip]) hull() for (dy = [0, kh_travel]) translate([0, dy, 0]) cylinder(d = kh_head_d, h = kh_head_h);
        }
    }
}

// ---- bridge: small, so it fits between the two lying servos ----
module bridge_b() {
    difference() {
        union() {
            hull() for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, 0]) cylinder(d = 7, h = bridge_t);
            for (p = b_post_pts) hull() { cylinder(d = boss_d, h = bridge_t); translate(p) cylinder(d = bridge_w, h = bridge_t); }
        }
        translate([0, 0, -1]) cylinder(d = tube_ods[n_servos - 1] + bush_clear, h = bridge_t + 2);
        for (a = [45:90:315]) rotate(a) translate([pcb_hole_r, 0, -1]) cylinder(d = pcb_hole_d, h = bridge_t + 2);
        translate([j3_box[0][0] - 0.5, j3_box[0][1] - 0.5, -1])
            cube([j3_box[1][0] - j3_box[0][0] + 1, j3_box[1][1] - j3_box[0][1] + 1, bridge_t + 2]);
        for (p = b_post_pts) translate([p[0], p[1], -1]) cylinder(d = m3_clear, h = bridge_t + 2);
    }
}

B_TUBE_NAMES = ["5-32in", "7-32in"];
function flat(M) = [for (r = M) each r];
echo(str("LAYOUTB|", n_servos, "|", pcb_r, "|", clock_pieces, "|",
         [for (i = [0:n_servos - 1]) flat(b_M_servo(i))], "|",
         [for (i = [0:n_servos - 1]) flat(b_M_pinion(i))], "|",
         [for (i = [0:n_servos - 1]) flat(b_M_arbor(i))], "|",
         [for (i = [0:n_servos - 1]) B_TUBE_NAMES[i]], "|", b_phase, "|", bridge_z, "|", b_zc0, "|", b_sep,
         "|", [hg_ra, hg_rp - 1.25 * hg_mn, hg_fp, hg_fa]));
// the axial stack, for stackup_drawing.py (z: base plate top = 0, +z toward the dial)
echo(str("STACKB|", [for (i = [0:n_servos - 1]) gear_z(i)], "|", hub_len, "|", axial_gap, "|", pillar_top, "|",
         bridge_z, "|", bridge_t, "|", pcb_standoff, "|", led_back_z, "|", led_t, "|", dial_back_z, "|", dial_t, "|",
         screen_z, "|", screen_t, "|", hand_z, "|", hand_t, "|", tube_span, "|", post_span, "|", base_t, "|",
         hg_fa, "|", tube_ods, "|", post_od, "|", hg_ra, "|", hg_cd, "|", [for (i = [0:n_servos - 1]) b_zc(i)], "|",
         hub_wall, "|", bore_fit, "|", pillar_d, "|", wall_gap, "|", led_dial_gap, "|", post_stub));

if (frame_part == "base_b") base_b();
else if (frame_part == "bridge_b") bridge_b();
else if (frame_part == "pinion") pinion();
else if (frame_part == "arbor0") arbor_gear(tube_ods[0], true);
else if (frame_part == "arbor1") arbor_gear(tube_ods[1], false);
else if (frame_part == "scene_b") {
    color("lightsteelblue") base_b();
    color("lightsteelblue") translate([0, 0, bridge_z]) bridge_b();
    for (i = [0:n_servos - 1]) {
        if (servo_stl != "") color("dimgray") multmatrix(b_M_servo(i)) scale(1000) import(servo_stl);
        color("seagreen") multmatrix(b_M_pinion(i)) pinion();
        color("orange") multmatrix(b_M_arbor(i)) arbor_gear(tube_ods[i], i == 0);
    }
}
