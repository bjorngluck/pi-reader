include <../pi_reader_case.scad>
part = "none";
EXs = 45;
color([0.75,0.9,1.0,0.18]) back();
translate([0,0,1*EXs]) { color([0.95,0.8,0.1]) comp_cell(); color([0.1,0.55,0.15]) comp_pico(); color([0.2,0.3,0.9]) comp_sd(); color([0,0.65,0.75]) comp_max(); color([1,0.3,0.3]) {lead(lead1); lead(lead2);} }
translate([0,0,2*EXs]) { color([0.9,0.1,0.2]) comp_amigo(); color([0.3,0.75,0.3]) comp_hat(); }
translate([0,0,3*EXs]) color([1,0.5,0]) comp_ribbon();
translate([0,0,4*EXs]) { color([0.6,0.6,0.65]) for (y = btn_y) comp_tact(y); color([0.55,0.2,0.7]) comp_reed(); color([0.25,0.25,0.3]) comp_mags(); }
translate([0,0,5*EXs]) color([0.82,0.84,0.78]) comp_glass();
translate([0,0,6*EXs]) color([0.75,0.9,1.0,0.18]) front();
