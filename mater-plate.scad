// Mater plate — finished part solid model (edges + through-holes only)
//
// The large-scale dial plate itself: the outer perimeter profile and the four
// through-holes.  NO engraving (that is a 0.1mm surface detail, not modeled).
// Origin (0,0,0) = plate center = CNC machine X0 Y0, mid-thickness.
// +Y points toward the tab (matches the finished-part renders); Z centered on 0.
//
// Geometry provenance (true dimensions, same as the finished-part renders):
//   - Outer profile: longest #808000 outline path in dial-plate-path.svg,
//     transformed to machine coords (xy_front: centered on the plate centre,
//     +Y up), flattened and simplified to 0.04mm.  Extents 82.55 x 98.49 mm,
//     plate radius 41.275mm; area 5650.5 mm^2.
//   - Through-holes: the four registration holes from the cut files
//     (gen_back_gcode.py / fixture-plate.scad work_holes): a 3.3mm centre hole
//     and three 6.0mm tab holes at the true positions below.
//
// This is the DESIGN edge.  The as-machined part carries ~1mm (bit-radius)
// fillets in the concave corners (the 2mm cutter can't reach a sharp inside
// corner) — a machining detail, deliberately NOT baked into this source model.
//
// Thickness: brass 3/16" = 4.7625mm (the final workpiece).  Source: README
// material table + registration-pin.scad (workpiece_t default).  For the 6mm
// acrylic test piece set thickness = 6.0 (see gcode/acrylic-02-full.nc,
// ACR_T = 6.0mm).

// ----- Parameters -----

thickness = 4.7625;   // 3/16" brass (final workpiece).  Acrylic test: 6.0

// Through-holes [x, y, diameter] — true positions from the cut files
work_holes = [
    [  0.000,  0.000, 3.3],  // center — M3 clevis pin
    [  0.000, 50.864, 6.0],  // tab top center — M6 dowel pin
    [  6.350, 44.514, 6.0],  // tab right
    [ -6.350, 44.514, 6.0],  // tab left
];

// Outer perimeter profile (machine coords, mm; closed polygon, +Y toward tab)
plate_outline = [
    [-0.000, 57.214], [1.184, 57.102], [2.187, 56.825], [3.132, 56.387],
    [3.992, 55.802], [4.938, 54.856], [5.371, 54.251], [5.730, 53.600],
    [6.176, 52.339], [6.306, 51.606], [6.350, 50.864], [7.240, 50.801],
    [7.970, 50.654], [8.814, 50.366], [9.482, 50.037], [10.106, 49.633],
    [10.787, 49.056], [11.288, 48.506], [11.721, 47.901], [12.202, 46.978],
    [12.559, 45.844], [12.698, 44.662], [12.637, 43.623], [12.407, 42.608],
    [12.014, 41.644], [11.469, 40.757], [10.678, 39.868], [14.103, 38.789],
    [17.286, 37.479], [20.478, 35.835], [23.393, 34.004], [26.260, 31.842],
    [28.928, 29.439], [31.378, 26.813], [33.503, 24.106], [35.240, 21.488],
    [36.840, 18.611], [38.149, 15.754], [39.284, 12.664], [40.168, 9.493],
    [40.774, 6.410], [41.144, 3.289], [41.275, 0.000], [41.222, -2.095],
    [41.077, -4.036], [40.841, -5.968], [40.486, -8.034], [40.026, -10.079],
    [39.506, -11.955], [38.848, -13.945], [38.147, -15.761], [37.362, -17.542],
    [36.423, -19.416], [35.391, -21.240], [34.350, -22.884], [33.233, -24.478],
    [31.948, -26.134], [30.580, -27.722], [29.239, -29.133], [27.722, -30.580],
    [26.250, -31.853], [24.719, -33.055], [23.009, -34.267], [21.368, -35.313],
    [19.548, -36.353], [17.812, -37.234], [15.899, -38.090], [14.086, -38.797],
    [12.098, -39.462], [10.224, -39.989], [8.181, -40.456], [6.265, -40.797],
    [4.185, -41.062], [2.095, -41.222], [0.000, -41.275], [-2.095, -41.222],
    [-4.036, -41.077], [-5.968, -40.841], [-8.034, -40.486], [-10.079, -40.026],
    [-12.098, -39.462], [-14.086, -38.797], [-15.899, -38.090], [-17.812, -37.234],
    [-19.548, -36.353], [-21.368, -35.313], [-23.009, -34.267], [-24.719, -33.055],
    [-26.250, -31.853], [-27.833, -30.479], [-29.239, -29.133], [-30.580, -27.722],
    [-31.948, -26.134], [-33.233, -24.478], [-34.350, -22.884], [-35.468, -21.111],
    [-36.423, -19.416], [-37.362, -17.542], [-38.147, -15.761], [-38.898, -13.804],
    [-39.506, -11.955], [-40.062, -9.934], [-40.486, -8.034], [-40.819, -6.116],
    [-41.077, -4.036], [-41.229, -1.946], [-41.275, -0.000], [-41.141, 3.289],
    [-40.770, 6.409], [-40.162, 9.492], [-39.275, 12.662], [-38.139, 15.751],
    [-36.828, 18.607], [-35.303, 21.354], [-33.487, 24.100], [-31.263, 26.919],
    [-28.803, 29.534], [-26.240, 31.831], [-23.372, 33.991], [-20.456, 35.819],
    [-17.263, 37.461], [-13.939, 38.820], [-10.655, 39.846], [-11.364, 40.617],
    [-11.936, 41.495], [-12.356, 42.454], [-12.636, 43.618], [-12.698, 44.662],
    [-12.589, 45.698], [-12.258, 46.840], [-11.799, 47.774], [-11.288, 48.506],
    [-10.787, 49.056], [-10.225, 49.544], [-9.482, 50.037], [-8.677, 50.422],
    [-7.970, 50.654], [-7.093, 50.820], [-6.350, 50.864], [-6.306, 51.606],
    [-6.176, 52.339], [-5.730, 53.600], [-5.030, 54.739], [-4.542, 55.301],
    [-3.992, 55.802], [-3.132, 56.387], [-2.187, 56.825], [-1.184, 57.102]
];

// ----- Geometry -----

$fn = 64;

// punch a hole all the way through the plate at the current origin
module thru(d) {
    translate([0, 0, -(thickness / 2 + 1)])
        cylinder(d = d, h = thickness + 2);
}

difference() {
    // plate body, centered on Z = 0
    linear_extrude(height = thickness, center = true)
        polygon(points = plate_outline);

    // four through-holes
    for (h = work_holes)
        translate([h[0], h[1], 0])
            thru(h[2]);
}
