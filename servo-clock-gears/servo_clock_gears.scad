// 1:1 spur gear pair: STS3215 servo (via its stock Ø20 disc horn) -> brass tube
// arbor, to drive clock hands.
//
//   part = "A"       gear A: bolts to the STS3215 stock round horn
//   part = "B"       gear B: bores onto a brass tube (set bore_d to the tube OD)
//   part = "coupon"  bore test-fit ring: one hole per tube size x fit offset
//   part = "pair"    both gears meshed at the centre distance (preview only)
//
// Horn geometry measured from the SO-ARM100 STS3215 CAD mesh
// (Simulation/SO101/assets/sts3215_03a_v1.stl minus ..._no_horn_v1.stl):
//   disc Ø20.0 x 2.5 thick (CAD z 16.2..18.7); 4 x Ø2.5 holes at (±4.95, ±4.95)
//   = Ø14.0 PCD, square pattern (stock M3x6 self-tapping horn screws); centre
//   Ø5.4 counterbore with the spline screw head standing 1.5 proud of the face.
//   The servo case top is at z 17.0 out to the gear's full radius, i.e. the
//   horn face stands only 1.7 above the case: the recess must be < 1.7 deep.
//   ** Check against a real horn with calipers before printing a batch. **

part = "pair";

// ---- gear teeth (identical on both gears: 1:1) ----
module_m  = 1.5;    // mm per tooth (pitch dia = module * teeth)
teeth     = 30;     // pitch dia 45, centre distance 45
pa        = 20;     // pressure angle, degrees
backlash  = 0.20;   // total, at pitch circle (mm); split between the two gears
face_w    = 6;      // tooth face width
$fn       = 96;

// ---- gear A: horn mount ----
horn_d        = 20.0;  // disc OD
horn_fit      = 0.30;  // diametral clearance on the centring recess
recess_depth  = 1.2;   // horn face is 1.7 above the case top: leaves 0.5 clearance
horn_pcd      = 14.0;  // screw hole pitch-circle dia (holes at 45/135/225/315 deg)
screw_clear_d = 3.4;   // M3 clearance
screw_grip    = 3.6;   // material under the screw head: M3x6 = 3.6 + 2.4 into the 2.5 horn
head_d        = 6.4;   // counterbore for the stock M3 pan heads
centre_clear_d = 6.0;  // clears the spline screw head (<= Ø5.4), gives driver access;
                       // leaves a 0.8 wall to the screw-head counterbores
a_thick       = recess_depth + screw_grip + 2.4;   // 7.2: head pocket 2.4 deep

// ---- gear B: tube bore ----
bore_d      = 5.56;   // brass tube OD (7/32" default); set per tube
bore_fit    = 0.30;   // diametral allowance added to the tube OD. From jes's printed coupon
                      // (2026-12-07): both his tubes, 5/32" and 7/32", fit the +0.3 row
hub_len     = 8;      // hub length beyond the gear web
hub_wall    = 5;      // hub wall around the bore
set_screw   = true;   // radial M3 grub screw + captive M3 nut slot in the hub
b_web       = face_w;

// ---- coupon ----
coupon_tubes   = [3.175, 3.97, 4.76, 5.56, 6.35];   // 1/8 5/32 3/16 7/32 1/4 in
coupon_offsets = [0.0, 0.10, 0.20, 0.30];

// ===================== involute tooth profile =====================
function inv(a) = tan(a) - a * PI / 180;           // involute fn, a in degrees
function polar(r, t) = [r * cos(t), r * sin(t)];

module spur(m, z, w, bl) {
    rp = m * z / 2;
    rb = rp * cos(pa);
    ra = rp + m;
    rf = rp - 1.25 * m;
    // half tooth angle at pitch circle (deg), thinned by half the backlash
    // tooth thickness at pitch = pi*m/2 - bl/2  ->  half-angle = that / (2*rp)
    psi = 90 / z - (bl / (4 * rp)) * 180 / PI;
    steps = 8;
    r0 = max(rb, rf);
    // flank half-angle at radius r
    function th(r) = psi + (inv(pa) - inv(acos(min(1, rb / r)))) * 180 / PI;
    flank = [for (i = [0:steps]) let(r = r0 + (ra - r0) * i / steps) [r, th(r)]];
    pitch_ang = 360 / z;
    pts = [for (k = [0:z-1]) let(c = k * pitch_ang) each concat(
        [polar(rf, c - pitch_ang / 2)],                          // root, mid-gap
        [polar(rf, c - th(r0))],                                 // radial to base
        [for (f = flank) polar(f[0], c - f[1])],                 // rising flank
        [for (i = [steps:-1:0]) polar(flank[i][0], c + flank[i][1])]  // falling flank
        , [polar(rf, c + th(r0))]
    )];
    linear_extrude(w) polygon(pts);
}

// ===================== parts =====================
module gear_A() {
    difference() {
        union() {
            spur(module_m, teeth, face_w, backlash);
            cylinder(d = module_m * teeth - 2.5 * module_m - 0.01, h = a_thick);  // solid web
        }
        // centring recess for the horn disc (underside)
        translate([0, 0, -0.01]) cylinder(d = horn_d + horn_fit, h = recess_depth + 0.01);
        // centre clearance: spline screw head + driver access
        translate([0, 0, -1]) cylinder(d = centre_clear_d, h = a_thick + 2);
        // 4 screw holes on the horn PCD, with head counterbores from the top
        for (a = [45:90:315]) rotate(a) translate([horn_pcd / 2, 0, 0]) {
            translate([0, 0, -1]) cylinder(d = screw_clear_d, h = a_thick + 2);
            translate([0, 0, recess_depth + screw_grip]) cylinder(d = head_d, h = a_thick);
        }
    }
}

module gear_B(tube = bore_d, hl = hub_len) {   // tube: OD of the brass tube it goes on; hl: hub length
    bd = tube + bore_fit;
    hub_d = bd + 2 * hub_wall;
    difference() {
        union() {
            spur(module_m, teeth, b_web, backlash);
            cylinder(d = hub_d, h = b_web + hl);
        }
        translate([0, 0, -1]) cylinder(d = bd, h = b_web + hl + 2);
        if (set_screw) translate([0, 0, b_web + hl / 2]) rotate([0, 90, 0]) {
            cylinder(d = 3.2, h = hub_d);                       // M3 grub screw
            // captive M3 nut slot (5.7 AF, 2.6 thick), open to the top
            translate([0, 0, bd / 2 + 1.0])
                hull() for (dx = [0, hl]) translate([-dx, 0, 0])
                    cylinder(d = 6.6, h = 2.7, $fn = 6);   // 5.7 AF
        }
    }
}

// Columns = tube sizes (labelled along the top with the tube OD),
// rows = fit allowance in mm added to that OD (labelled down the left, "+0.1" etc.).
// Pick the cell that slides on with the grip you want; set bore_fit to its row.
coupon_labels = ["1/8", "5/32", "3/16", "7/32", "1/4"];
module coupon() {
    pitch = 10;
    n = len(coupon_offsets);
    m = len(coupon_tubes);
    lbl = 4.5;      // label margins (top, left)
    th = 4;
    difference() {
        translate([-pitch / 2 - lbl, -pitch / 2, 0])
            cube([pitch * m + lbl, pitch * n + lbl, th]);
        for (i = [0:m - 1], j = [0:n - 1])
            translate([i * pitch, j * pitch, -1])
                cylinder(d = coupon_tubes[i] + coupon_offsets[j], h = th + 2);
        // debossed labels, 0.6 deep (3 x 0.2 layers)
        translate([0, 0, th - 0.6]) linear_extrude(1) {
            for (i = [0:m - 1])
                translate([i * pitch, (n - 0.5) * pitch + lbl / 2])
                    text(coupon_labels[i], size = 2.3, halign = "center", valign = "center",
                         font = "DejaVu Sans:style=Bold");
            for (j = [0:n - 1])
                translate([-pitch / 2 - lbl / 2, j * pitch]) rotate(90)
                    text(str("+", coupon_offsets[j]), size = 2.2,
                         halign = "center", valign = "center",
                         font = "DejaVu Sans:style=Bold");
        }
    }
}

if (part == "A") gear_A();
else if (part == "B") gear_B();
else if (part == "coupon") coupon();
else if (part == "pair") {
    color("seagreen") gear_A();
    // mesh: rotate B half a tooth so a tooth meets a gap
    translate([module_m * teeth, 0, 0]) rotate(180 / teeth) color("goldenrod") gear_B();
    // brass tube stub for context
    translate([module_m * teeth, 0, -10]) color("darkgoldenrod")
        difference() { cylinder(d = bore_d, h = 35); translate([0,0,-1]) cylinder(d = bore_d - 0.7, h = 37); }
    // the horn disc, for context
    translate([0, 0, recess_depth - 2.4]) color("gray", 0.6)
        difference() {
            cylinder(d = horn_d, h = 2.4);
            for (a = [45:90:315]) rotate(a) translate([horn_pcd / 2, 0, -1]) cylinder(d = 2.5, h = 5);
        }
}
