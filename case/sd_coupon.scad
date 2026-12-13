// v0.4m microSD shield coupon (D1 mini Micro SD shield, from Björn's top / bottom photos 2026-11-16).
// Board frame: origin at the SW corner, X east 0..27.9 (card axis, card exits -X), Y north 0..26.2. Socket side UP.
// Pin rows (8 x 2.54) along the S and N edges, 1.67 in from each edge, first pin x 8.2, last x 25.98.
// Corner notch NW: x 0..4.6, y 21.45..26.2 (board 23.3 wide above 21.45 from the bottom).
use <pi_reader_case.scad>
$fn = 32;
L = 27.9;  W = 26.2;  pcb = 1.6;
fit = 0.3;  wall = 0.8;  floor_t = 1.0;
rail_h = 1.2;  z_pcb = floor_t + rail_h;  z_top = z_pcb + pcb;   // PCB 2.2..3.8
wall_top = 5.0;                                                   // = hook top (3.8 + 0.1 + 0.2 + 0.6 + 0.3)
notch_x = 4.6;  notch_y = 21.45;
pin_x = [for (i = [0 : 7]) 8.2 + 2.54 * i];  pin_y = [1.67, W - 1.67];
slot_y0 = 5.4;  slot_y1 = notch_y + fit;                          // west wall open for the socket and card
clr = 0.2;  reach = 0.6;  gap = 0.1;  tip = 0.2;
u_end = wall + fit - clr + 0.05;
// hooks: [x, y, dir, width]
hooks = [
    [L + clr, 7.0, 0, 6.0],          // east, clear of the TX / RST pins
    [L + clr, 19.0, 0, 6.0],
    [-clr, 3.0, 180, 3.6],            // SW corner, below the socket
    [6.3, W + clr, 90, 2.0]           // NW, on the north edge between the notch and the 3V3 pin
];
module box(x, y, z, dx, dy, dz) { translate([x, y, z]) cube([dx, dy, dz]); }
module walls() {
    x0 = -fit - wall;  x1 = L + fit;  y0 = -fit - wall;  y1 = W + fit;
    box(x0, y0, floor_t - 0.01, L + 2 * fit + 2 * wall, wall, wall_top - floor_t + 0.01);                 // south
    box(x0, y1, floor_t - 0.01, L + 2 * fit + 2 * wall, wall, wall_top - floor_t + 0.01);                 // north, full length (v0.4m-b: notch block dropped)
    box(x1, y0, floor_t - 0.01, wall, W + 2 * fit + 2 * wall, wall_top - floor_t + 0.01);                  // east
    box(x0, y0, floor_t - 0.01, wall, slot_y0 - y0, wall_top - floor_t + 0.01);                             // west, south of the card slot
    box(x0, slot_y1, floor_t - 0.01, wall, y1 + wall - slot_y1, wall_top - floor_t + 0.01);                 // west, north of the card slot (same wall as the SW corner)
}
module supports() {
    box(L - 1.0, 3.0, floor_t - 0.01, 1.0, W - 6.0, rail_h + 0.01);              // east edge ledge between the pin columns
    for (y = [7.0, 17.5]) box(1.0, y, floor_t - 0.01, L - 3.0, 1.5, rail_h + 0.01);   // two ribs between the pin rows
    box(0, 0.2, floor_t - 0.01, 6.0, 1.5, rail_h + 0.01);                          // SW corner pad under the west hook
}
module cuts() {
    // wire relief slots in the S and N walls at every pin, down to the PCB top
    for (x = pin_x) { box(x - 0.9, -fit - wall - 1, z_top, 1.8, wall + 2, 10); box(x - 0.9, W + fit - 1, z_top, 1.8, wall + 2, 10); }
    for (h = hooks) translate([h[0], h[1], 0]) rotate([0, 0, h[2]]) box(-0.4, -h[3] / 2 - 0.4, floor_t, u_end + 0.4, h[3] + 0.8, 20);
}
module hook(h) {
    translate([h[0], h[1], 0]) rotate([0, 0, h[2]]) {
        w = h[3];  top = z_top + gap + tip + reach + 0.3;
        box(0, -w / 2, floor_t - 0.01, 0.8, w, top - floor_t + 0.01);
        translate([0, w / 2, 0]) rotate([90, 0, 0]) linear_extrude(w)
            polygon([[0.3, z_top + gap], [-reach, z_top + gap], [-reach, z_top + gap + tip], [0.3, top]]);
    }
}
module coupon() {
    translate([fit + wall + 1, fit + wall + 1, 0]) {
        box(-fit - wall - 1, -fit - wall - 1, 0, L + 2 * fit + 2 * wall + 2, W + 2 * fit + 2 * wall + 2, floor_t);
        difference() { walls(); cuts(); }
        supports();
        for (h = hooks) hook(h);
    }
}
module board_ghost() {
    translate([fit + wall + 1, fit + wall + 1, 0]) {
        color([0.1, 0.3, 0.8, 0.6]) difference() { box(0, 0, z_pcb, L, W, pcb); box(-1, notch_y, z_pcb - 1, notch_x + 1, 10, 5); }
        color([0.75, 0.75, 0.75, 0.8]) box(-0.3, 5.6, z_top, 15.5, 15.9, 1.9);      // socket (from the photo, +-0.5)
        color([0.9, 0.8, 0.2]) for (x = pin_x, y = pin_y) translate([x, y, z_pcb - 1]) cylinder(d = 1.7, h = pcb + 2);
    }
}
part = "coupon";
if (part == "coupon") coupon();
if (part == "view") { color([0.42, 0.55, 0.68]) coupon(); board_ghost(); }
