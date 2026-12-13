// v0.4m Amigo PWR plunger coupon. Tray frame: board mirrored (component side down), origin board SW corner,
// x 0..23 (width), y 0..35.2 (USB-C end at y 35.2). PWR housing 3.3 x 4.2, flush with the board edge
// (x 0 in the tray, mirrored), 5.5 from the USB end (Björn, 2026-11-16). Housing height not measured: ASSUMED 2.0.
$fn = 48;
W = 23;  Lb = 35.2;  fit = 0.2;  wall = 0.8;  floor_t = 1.0;
pcb_z0 = 6.65;                                   // PCB underside, same as the tray (posts 4.5 dia)
btn_w = 3.3;  btn_l = 4.2;  btn_h = 2.0;         // btn_h ASSUMED
bx = btn_w / 2;  by = Lb - 5.5 - btn_l / 2;      // 1.65, 27.6
btn_face = pcb_z0 - btn_h;                       // 4.65
holes = [[W - 2.5, Lb - 2.5], [2.5, Lb - 2.5], [W - 2.5, 2.5]];
post_d = 4.5;  pin_d = 1.9;  pin_h = 1.65;
shaft_d = 3.0;  bore_d = 4.0;                    // 0.5 per side (PETG swell)
sh_d = 7.5;  sh_t = 0.8;  nub_d = 2.0;
flat = -fit + 0.1;                               // D flat, just inside the pocket wall face
proud = 1.5;
zb = 2.45;                                       // boss top = shoulder seat
nubs = [0.3, 0.6, 0.9];                          // rest gap to the button face 0.6 / 0.3 / 0.0
north = 2.4;                                     // north flat keeps the larger D clear of the post at (2.5, 32.7)
module dshape(d, h) { g = (d - sh_d) / 2; intersection() { cylinder(d = d, h = h); translate([flat - bx, -d, 0]) cube([2 * d, d + north + g, h]); } }
module tray() {
    difference() {
        union() {
            translate([-fit - wall, -fit, 0]) cube([W + 2 * fit + 2 * wall, Lb + 2 * fit + wall, floor_t]);
            // low locating walls W, E, N
            translate([-fit - wall, -fit, 0]) cube([wall, Lb + 2 * fit + wall, 4]);
            translate([W + fit, -fit, 0]) cube([wall, Lb + 2 * fit + wall, 4]);
            translate([-fit - wall, Lb + fit, 0]) cube([W + 2 * fit + 2 * wall, wall, 4]);
            for (p = holes) translate([p[0], p[1], 0]) { cylinder(d = post_d, h = pcb_z0); cylinder(d = pin_d, h = pcb_z0 + pin_h); }
            translate([bx, by, 0]) dshape(sh_d, zb);                       // guide boss
        }
        translate([bx, by, -1]) cylinder(d = bore_d, h = 20);               // through hole
        translate([bx, by, zb - 0.01]) dshape(sh_d + 0.6, 10);              // nothing above the seat
        translate([11.5 - 5, Lb, 1.5]) cube([10, 5, 10]);                   // USB-C notch
    }
}
module plunger(k, t = sh_t) {
    sl = zb;                                      // shaft flush with the outside when seated
    difference() {
        union() {
            translate([0, 0, -proud]) cylinder(d = shaft_d, h = sl + proud);   // sticks out 1.5 outside (Björn)
            translate([0, 0, sl]) dshape(sh_d, t);
            // no nub (Björn)
        }
        for (i = [0 : k]) rotate([0, 0, 60 + i * 40]) translate([sh_d / 2 - 0.3, -0.3, sl + t - 0.4]) cube([1, 0.6, 1]);   // 1/2/3 rim notches
    }
}
module ghost() {
    color([0.1, 0.1, 0.1, 0.5]) translate([0, 0, pcb_z0]) cube([W, Lb, 1.25]);
    color("white") translate([0, by - btn_l / 2, btn_face]) cube([btn_w, btn_l, btn_h]);
}
part = "coupon";
if (part == "coupon") { tray(); translate([W + 6, 6, zb + sh_t]) rotate([180, 0, 0]) plunger(0); translate([W + 6, 16, zb + 2 * sh_t]) rotate([180, 0, 0]) plunger(0, 2 * sh_t); }   // second: double head (Björn)   // left button only, flipped so the plate is flat on the bed (Björn)
if (part == "view") { tray(); translate([bx, by, 0]) color("orange") plunger(1); ghost(); }
if (part == "section") intersection() { union() { tray(); translate([bx, by, 0]) color("orange") plunger(1); ghost(); } translate([-5, by, -1]) cube([20, 10, 20]); }
