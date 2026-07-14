// Trifoliate-leaf emboss coin — parametric
//
// Round PLA coin with a trifoliate ("leaves of three") leaf embossed on the
// top face: the leaf silhouette is a raised plateau and the surviving veins
// are raised ridges, generated from a per-size grayscale heightmap so the
// preview honestly reflects what a 0.4mm nozzle can resolve at that diameter.
//
// Raised leaf medallion: leaf silhouette is a raised plateau, veins are
// DEBOSSED (recessed grooves) into it, and a raised border ring rings the edge.
//
// Heightmap encoding (grayscale 0..255 -> Z):
//   coin face (flat field) = 2.40 mm
//   leaf plateau           = 2.80 mm  (+0.40 raised)
//   vein grooves           = 2.50 mm  (0.30 deep into the plateau)
//   border ring            = 2.85 mm  (+0.45 raised, near the edge)
//
// Override per size on the command line, e.g.:
//   openscad -D 'diameter=20;' -D 'hmfile="heightmap_20mm.png";' \
//            -o coin_20mm.stl coin.scad

diameter = 35;                     // coin diameter (mm)
total_h  = 2.85;                   // max height encoded in the heightmap (mm)
hmfile   = "heightmap_35mm.png";   // grayscale heightmap for this size
img      = 300;                    // heightmap pixels per side

// Debossed text on the UNDERSIDE (back face). Sized per coin so the thinnest
// stem is >= ~0.5mm (DejaVu Sans Bold stem ~= 0.085 * font size). Set
// text_enable=false for coins too small to fit it (e.g. 20mm).
text_enable = true;
text_line1  = "POISON";
text_line2  = "OAK";
text_size   = 6.0;                 // font size (mm)
text_depth  = 0.35;                // groove depth into the back face

// Double-sided leaf on the BACK face. back_mode:
//   "none"   - flat back
//   "deboss" - engrave the mirrored leaf drawing (grooves) into the back
//              (prints clean face-down: flat first layer, thin groove bridges)
//   "emboss" - raise a mirrored leaf medallion on the back (both faces raised
//              => one must print against the plate; needs supports or a 2-part
//              print and loses the clean single-plate-side result)
back_mode      = "none";
back_hm        = "heightmap_back_20mm.png";      // deboss cut-depth map
back_depth     = 0.40;                           // max cut depth into the back (mm)
backemb_hm     = "heightmap_backemb_20mm.png";   // emboss relief map (bg=0)
backemb_depth  = 0.45;                           // max raised height on the back (mm)

// Twine bead: vertical through-hole punching the stem (authorized), kept
// inside the border with a safe rim wall. Centre sits on the stem's fitted
// implied axis x = 0.1024*y - 0.162 (leans 5.8deg right of vertical), NOT the
// coin centreline. NB the mirrored back motif puts the back stem at -hole_cx,
// so an off-centre hole is on-stem on the front face only.
hole_enable = false;
hole_dia    = 2.3;
hole_cx     = 0;                                 // hole centre X (on the stem axis)
hole_cy     = 6.44;                              // hole centre Y (toward the stem/top)

flip        = false;               // true = show the underside face up

$fn = 220;

module coin() {
    difference() {
        union() {
            intersection() {
                // heightfield: gray value -> Z, XY scaled so the map spans the diameter
                scale([diameter/(img-1), diameter/(img-1), total_h/255])
                    surface(file = hmfile, center = true, invert = false);
                cylinder(h = total_h * 2 + 2, d = diameter, center = true);   // round trim
            }
            // EMBOSS back: raised mirrored medallion hanging below z=0
            if (back_mode == "emboss")
                intersection() {
                    scale([diameter/(img-1), diameter/(img-1), -backemb_depth/255])
                        surface(file = backemb_hm, center = true, invert = false);
                    cylinder(h = total_h * 2 + 2, d = diameter, center = true);
                }
        }
        // DEBOSS back: engrave the mirrored leaf into the bottom (z=0..back_depth)
        if (back_mode == "deboss")
            scale([diameter/(img-1), diameter/(img-1), back_depth/255])
                surface(file = back_hm, center = true, invert = false);
        // twine bead through-hole
        if (hole_enable)
            translate([hole_cx, hole_cy, 0])
                cylinder(h = total_h * 4, d = hole_dia, center = true, $fn = 48);
        // deboss text into the bottom face (z=0..text_depth), mirrored so it
        // reads correctly when the coin is flipped over to view the back
        if (text_enable)
            mirror([1, 0, 0])
                translate([0, 0, -0.01])
                    linear_extrude(height = text_depth + 0.01) {
                        translate([0,  0.62 * text_size])
                            text(text_line1, size = text_size, font = "DejaVu Sans:style=Bold",
                                 halign = "center", valign = "center");
                        translate([0, -0.62 * text_size])
                            text(text_line2, size = text_size, font = "DejaVu Sans:style=Bold",
                                 halign = "center", valign = "center");
                    }
    }
}

// flip about the vertical (Y) axis to view the underside — matches turning the
// physical coin over left-to-right, so the (pre-mirrored) back text reads right
mat = [0.45, 0.62, 0.36];   // PLA filament colour (shows in preview/F5 render)
color(mat)
    if (flip) rotate([0, 180, 0]) coin();
    else coin();
