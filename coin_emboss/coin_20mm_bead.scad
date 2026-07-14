// 20mm POISON-OAK coin — TWINE-BEAD variant (accepted by jes 2026-07-14)
//
// Derivative of the locked definitive coin (coin_20mm_definitive.scad): same
// front heightmap, same 2.85mm stack, plus a Ø3.35 vertical through-hole so
// the coin works as a bead on a necklace.
//
// Hole placement: the hole centre sits on the STEM'S fitted implied axis
// (x = 0.1024*y - 0.162 mm, leaning 5.8 deg right of vertical — NOT the coin
// centreline), punching the stem tip. Outer edge reaches r=8.75mm: bites
// 0.65mm (half) into the 1.3mm raised border ring, keeping the outer half of
// the ring + a 1.25mm rim wall to the coin edge.
//
// Back face: the mirrored leaf drawing ROTATED -9.07 deg about the coin
// centre (heightmap_back_20mm_bead.png, baked by gen_bead.py) so the BACK
// stem's own axis also passes through the hole — the hole sits on the stem
// line on BOTH faces, and the back stem tip coincides with the front tip to
// ~1um. Leaflet clearance ~0.55mm both faces.
//
// Self-contained: renders coin_20mm_bead.stl as accepted.

diameter = 20;
total_h  = 2.85;
hmfile   = "heightmap_20mm_definitive.png";      // front = definitive, untouched
img      = 160;

back_hm    = "heightmap_back_20mm_bead.png";     // mirrored + rotated -9.07deg
back_depth = 0.40;                               // groove depth into the back

hole_dia = 3.35;
hole_cx  = 0.560;                                // on the stem axis at |c|=7.075
hole_cy  = 7.053;

flip = false;                      // true = show the underside face up

$fn = 220;

module coin() {
    difference() {
        intersection() {
            // heightfield: gray value -> Z, XY scaled so the map spans the diameter
            scale([diameter/(img-1), diameter/(img-1), total_h/255])
                surface(file = hmfile, center = true, invert = false);
            cylinder(h = total_h * 2 + 2, d = diameter, center = true);   // round trim
        }
        // engrave the rotated mirrored leaf into the bottom (z=0..back_depth)
        scale([diameter/(img-1), diameter/(img-1), back_depth/255])
            surface(file = back_hm, center = true, invert = false);
        // twine bead through-hole, on the stem axis of BOTH faces
        translate([hole_cx, hole_cy, 0])
            cylinder(h = total_h * 4, d = hole_dia, center = true, $fn = 48);
    }
}

// flip about the vertical (Y) axis to view the underside — matches turning the
// physical coin over left-to-right
if (flip) rotate([0, 180, 0]) coin();
else coin();
