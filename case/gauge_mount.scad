// MAX17048 (Adafruit #5580) mount, standalone copy of Pico Panel gauge_bay() + gauge_hook_y()
// from Pico Panel handheld_back.scad (as printed, 2026-10-29 round 2b).
// Origin: pocket corner (x0,y0) on the TOP face of your plate. Everything extends 0.5 down into the plate (ov).
// Board lies flat, components up, wire joints down on the rails. JST PH plug axis along X. +Y edge hook (vent side).
// Usage: use <gauge_mount.scad>  then  translate([...]) gauge_mount();
eps = 0.01;
max_pcb_x = 20.26; max_brd = [22.19, 25.53, 7.18];
max_clr = 0.2; max_rest = 1.2; pcb_t = 1.6;
max_fence_h = max_rest + pcb_t + 0.6;
max_pocket = [max_pcb_x + 2*max_clr, max_brd[1] + 2*max_clr];   // 20.66 x 25.93
fence_t = 1.0;
gclip_t = 0.8; gclip_w = 4.0; gclip_hook = 0.2; gclip_dy = 6.8;
gclip_arm_h = max_rest + pcb_t + 1.0;
gclip2_x0 = 4.0; gclip2_w = 4.0;
ov = 0.5;

module gauge_mount() {
    w = max_pocket[0]; h = max_pocket[1]; px0 = max_clr; zt = max_rest + pcb_t;
    // rails under the PCB ends
    for (x = [px0 + 0.3, px0 + max_pcb_x - 1.8]) translate([x, 3, -ov]) cube([1.5, h - 6, max_rest + ov + eps]);
    // corner fences
    leg = 3.5;
    for (i = [0, 1], j = [0, 1]) translate([i*w, j*h, -ov]) mirror([i, 0, 0]) mirror([0, j, 0])
        linear_extrude(max_fence_h + ov) difference() {
            translate([-fence_t, -fence_t]) square([leg + fence_t, leg + fence_t]);
            square([leg + 1, leg + 1]);
        }
    // hook 1: right X edge, gclip_dy below the centre line
    yc = h/2 - gclip_dy; xe = px0 + max_pcb_x + max_clr;
    translate([xe, yc - gclip_w/2, -ov]) cube([gclip_t, gclip_w, gclip_arm_h + ov]);
    translate([0, yc + gclip_w/2, 0]) rotate([90, 0, 0]) linear_extrude(gclip_w)
        polygon([[xe + 0.3, zt + 0.1], [xe - (max_clr + gclip_hook), zt + 0.1], [xe - (max_clr + gclip_hook), zt + 0.3],
                 [xe + 0.3, zt + 0.3 + max_clr + gclip_hook + 0.3]]);
    // hook 2: +Y edge, from x = 4.0
    ye = h; xa = gclip2_x0;
    translate([xa, ye, -ov]) cube([gclip2_w, gclip_t, gclip_arm_h + ov]);
    translate([xa, 0, 0]) rotate([90, 0, 90]) linear_extrude(gclip2_w)
        polygon([[ye + 0.3, zt + 0.1], [ye - (max_clr + gclip_hook), zt + 0.1], [ye - (max_clr + gclip_hook), zt + 0.3],
                 [ye + 0.3, zt + 0.3 + max_clr + gclip_hook + 0.3]]);
}
// demo: on a 1.2 mm test plate
gauge_mount();
%translate([-3, -3, -1.2]) cube([max_pocket[0] + 6, max_pocket[1] + 6, 1.2]);
