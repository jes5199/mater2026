// Clean preview: imports the built STLs (no OpenCSG z-fighting).
which = "pair";
if (which == "pair") {
  color("seagreen") import("stl/gearA_sts3215_horn.stl");
  translate([45,0,0]) rotate(6) color("goldenrod") import("stl/gearB_tube_3-16in.stl");
  translate([45,0,-12]) color("darkgoldenrod") difference(){ cylinder(d=4.76,h=40,$fn=48); translate([0,0,-1]) cylinder(d=4.06,h=42,$fn=48);}
} else if (which == "A_under") {
  rotate([180,0,0]) color("seagreen") import("stl/gearA_sts3215_horn.stl");
} else if (which == "coupon") {
  color("lightsteelblue") import("stl/bore_coupon.stl");
}
