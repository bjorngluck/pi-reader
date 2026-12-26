// Pi Reader DIY e-ink reader case, v0.4t (parametric), final design
// caps v2 (2026-12-08, decision 68): cap stem 10.0 x 12.0 -> 10.3 x 12.3 (gap to the lid hole 0.3 -> 0.15 per side), cap height 2.0 -> 2.4
//        (+0.4 on top, 2 layers), colour swap at 2.0 (was 1.6). Lid holes, funnel and flange unchanged. See section 11 and the cap modules.
// v0.4t: Pico only (Björn): board still FACE DOWN (parts to the floor, pad face up) but turned 180 deg about Z inside the same pocket, so the
//        micro-B USB now points UP (north, toward the top edge), matching the back view pin map. Pins 1..20 now on the +X (east) wall, 21..40 on the -X (west) wall.
//        Posts, pegs, USB end stops and hooks turn with the board (pico_rot). Comb slots are now direct exits only (every wired pin on its own side, no over-board jogs).
//        BOOTSEL pin hole and guide boss removed (software bootloader, machine.bootloader()); the floor there is plain 1.0 skin again.
//        The two hooks on the pins 1..20 side moved to unwired pins 2 and 4.5 (pins 7 and 9 now carry slots). No USB opening (as since v0.4b).
//        The harness model (section 12) still has the v0.4s routes; only the pad ends follow the board. Pocket outline, pry notch and everything else unchanged.
// v0.4s: every wire bridge replaced by a zip tie anchor (block on the floor, 4.0 x 1.8 slot under a 0.8 roof, 5 mm free at both slot ends), 12 anchors. Nothing else changed.
// v0.4r: gauge area bridges only (Björn): l_lane_s and l_cell removed, l_lane_n moved north to y 175..179. PWR plunger shaft 3.0 -> 3.4 (bore 4.0). Nothing else changed.
// v0.4q: pry notch only: 8.0 wide gap in the north end wall of the Pico pocket (x 42.7 to 50.7), down to the floor top, to lever the board out. Nothing else changed.
// v0.4p: gauge fix only: panel gauge mount turned 90 deg (both JST plugs north), PCB bottom = Amigo bottom, west fence 0.2 off the insert.
// v0.4p: Amigo (board, pocket, walls, posts, hooks, PWR boss/bore/plunger, USB-C cutout) moved 2 mm east, amg_x0 101.2 -> 103.2 (Björn).
// v0.4o: closed wire bridges (two legs + flat roof, no lip, no support), much wider (up to 16) and 7.0 high, about every 30 mm
//        along each harness lane (section 13b). Amigo PWR button = the signed off pwr_coupon.scad (D 7.5 boss, 4.0 bore, 3.0 plunger
//        with the 0.8 head, no nub, part print_amigo_pwr_plunger). HAT, SD, tact and gauge mounts unchanged (all signed off).
// v0.4n (decision 58): microSD pocket = the signed off sd_coupon.scad (real board from photos, 27.9 x 26.2, socket up on 1.2 supports,
//   walls S / N / E, short W corner walls with the card side open, wire slots at every pin, 4 clips), SD wires on the real pin rows.
// v0.4m (decision 58): HAT signed off on its coupon: flat 3.4 posts, no pegs, 6.0 wide clips with 0.6 reach.
// *** v0.4l is a DRAFT. Print the fit coupons (case/stl/print/coupons) before any full tray. ***
// v0.4l (Waveshare e-Paper Driver HAT Rev2.3 mount, decision 57):
//   1. HAT lies UPSIDE DOWN under the ribbon U bend: FPC connector, JST and slide switches face the floor, 2x20 GPIO header points up at the backer.
//   2. Pocket 30.9 x 66.3 (0.2 per side on the width, 0.5 per end on the length). Old 0.5 per side widening, old hook windows and old pins removed.
//   3. Board on 4 corner posts (d4.4, 3.2 tall = JST height) with d2.6 x 1.4 locating pegs, plus 1.5 rails (3.2 tall) on both long edges,
//      open at the JST, the FPC connector and both slide switch zones (0.5 clearance).
//   4. JST slot through the west wall, 16.9 wide, from the floor top up (full depth). The cable exits west through it.
//   5. Panel gauge hook clips (arm 0.8 x 4.0, 0.2 lip, 45 deg lead-in), lip at PCB top + 0.1, 2 per long edge near the board ends.
// v0.4k (fit test fixes after the v0.4j tray print failed):
//   1. Amigo Pro: real part is flipped component side down, so the footprint is now MIRRORED in X
//      (holes, PWR button, BAT / DEVICE JST, 5V / GND pads, divider). Length is one parameter, amigo_len (measured 35.2 x 23.0, 2026-11-15).
//   2. MAX17048: Pico Panel as-printed mount (use <gauge_mount.scad>, pocket 20.66 x 25.93, rails 1.5 at x 0.5 and 18.66,
//      corner fences, hooks on +X and +Y). Origin is the pocket corner on the floor top; features sink 0.5 into the 1.0 floor
//      (bed face stays flat). PCB bottom edge lines up with the Amigo PCB bottom edge. JST PH on both X ends, east cable
//      lane about 6.2 past the east plug, both plug ends left open.
//   3. Wire bridges are open hooks (one leg, roof, retaining lip, open side), 9 to 10 mm along the wire,
//      openings 6.5 x 5 or more where the lane allows.
//   4. HAT pocket 0.5 per side on 65.3 x 30.5, FPC cutout 8 mm longer toward the bottom (y-).
//   5. microSD: 0.3 per side, socket side fully open to the floor, ledge only on the pad side, notch kept clear.
//   6. Tact pillars: pin relief slots (9 mm span) and two snap lips over the body edge.
//   7. Snap hooks (panel profile) on Amigo, gauge, Pico, SD and HAT. Cell: no clip (pocket and pad only).
// v0.4j (this file, on top of v0.4i / v0.4h below):
//   1. MAX17048 gauge moved to the north courtyard, west of the Amigo (decision 55). PCB is the
//      Adafruit 5580 board, 25.4 x 20.32, rotated so the two JST PH battery plugs face the cell
//      (north) and the 1x6 pads face south. Both STEMMA QT sockets are desoldered (no side
//      housings). JST still sets the height at 7.18. Pico, SD, reed, HAT and Amigo stay put.
//   2. v0.4i per-wire channels (troughs, ribs, clips) are removed. Printed bridge loops (small
//      arches, 1.2 mm thick, 3 mm along the wire) sit over each harness lane every 30 to 40 mm,
//      with extras at bends and near the plugs. Opening width follows the wire count on that
//      lane, plus 0.5 mm clearance. The back still prints outside face down; the short roofs
//      are PETG bridges and need no support. Overall 138.7 x 181 x 14.0, magnet pockets sealed.
//   3. reed glass and its lead channels are unchanged; no bridge is added in the tight west
//      wall lane beside the post (the wall and the post already guide R02). Button wires still
//      fan at the 3.0 mm pillar slots.
//
// v0.4e (this file, on top of v0.4d and v0.4c below):
//   1. folio COVER (flat plate 138.7 x 181 x 4.2, no hinge modelled) rests on the lid face. 5 enclosed magnets: 4 mates + 1 trigger for the reed.
//   2. magnets: 4 on the case, 2 per edge, left and right at the SAME y (31.5 and 149.5), columns x 9.75 (left, in bezel ears) and x 130.5 (right, in the clear lid).
//      Magnets are PRINT-IN (sealed pockets): the printer pauses, the magnet goes in, the roof is bridged. No glue needed. Pause heights: see docs/print-guide.md.
//   3. reed switch moved to y 106 (between the left magnets, far from them), glass 2.3 x 14.2, R01/R02 rerouted, lead height 0.55 below the post top.
//   4. polarity scheme per edge (left face A out, right face B out, cover mates opposite), see docs/hardware-design.md section on magnets.
//      v0.4h: reed at (8.75, 91), 15 mm south of the v0.4e position. Trigger at (8.75, 79.5): its north edge is 2 mm south of the glass centre, so the 19 mm footprint stays off the middle.
//   There is NO spine plate in v0.4c and later: the lid is one flat clear part, so the right (spine) magnet pads are visible through it until the cover is on.
// Pi Reader DIY e-ink reader case, v0.4c DRAFT (parametric)
// *** v0.4c is a DRAFT, UNTESTED. DO NOT PRINT until the bench test passes. ***
// v0.4c (this file, on top of v0.4b below):
//   1. ONE flat clear front (lid) at 14.0 mm total thickness everywhere. No spine plate, no 13/14 step. The outside face is flat, the lid prints face down with no support.
//   2. glass + TPU pad + backer are 1.0 mm higher (plate underside z 12.8), the window well stays 1.2 deep, everything behind the backer gains 1.0 mm.
//   3. split line moved to the front edge: the back is a deep TRAY that carries all walls (z 0..12.8), the front is a flat LID (1.2 plate + window + bezel recess + button holes + magnet pockets).
//      Tongue (on the lid underside) and groove (in the tray wall top) keep 0.2 per side. M2 inserts sit in lid bosses that hang from the lid, screws enter from the back.
//   4. smaller case: the left strip is cropped (case x from case_x0 to case_x1 in the model frame, nothing inside moves), the left magnets and the reed sit beside the glass,
//      the spine is just the button column, the Amigo moved west (V03, L and P routes follow), the east wire strip is gone (buttons come up west of the pillars, P wires use x 138.8, 139.6).
//   v0.4b content (internal SD, no Pico USB opening, HAT stock cable soldered direct, PH2.0 battery leads, BOOTSEL pin hole) is unchanged.
// Model frame: coordinates are NOT shifted. The case outer left edge is at x = case_x0 (3.7), so docs quote model x. Case width = case_x1 - case_x0.
// Pi Reader DIY e-ink reader case, v0.4b DRAFT
// v0.4b is a DRAFT, UNTESTED. DO NOT PRINT until the bench test passes.
// v0.4b (this file, on top of the v0.4 notes below):
//   1. no microSD slot in the left wall. The shield is INTERNAL, north of the Pico (card exits toward -X, 2.5 mm tip, free space west of it for a finger).
//   2. no Pico micro-USB opening. Flashing is with the front off (SWD pads, test points and BOOTSEL pin hole stay).
//   3. HAT cable: stock Waveshare 8 wire cable, plug stays on the HAT, other end cut to length and soldered to the Pico pads (wires H01..H08, cut = routed + 20).
//   4. battery power path (24 AWG pairs, JST PH 2 pin): cell lead to gauge plug A, gauge plug B to the Amigo BAT socket, with plug bodies (comp_plugs).
//   5. harness re-routed (button trunk through the middle band, USB sense through the gauge lane, SD wires 2 to 3 cm), see docs/harness.md.
// v0.4:  bare Pico 2 W (no headers, 21 x 51 x 1.0 PCB, 3 mm of parts on top, wires soldered flush from the top) lies flat on the floor.
//        Pocket 21.4 x 51.4 (board) + 1.8 USB nose, 5.5 deep above the floor (1.0 PCB + 3.0 parts + 1.5 wire clearance), walls to z=6.7.
//        Wire gates (combs) in the Pico, HAT, gauge and SD pocket walls, wider button pillar slots, reed lead exits, and a parametric
//        harness (section 13: 3D waypoint polylines, lengths echoed as WIRE| lines for docs/harness.md, clash tested as comp_harness).
//        Access: micro-B opening through the bottom wall, floor windows under the SWD pads and the BOOTSEL / GND test points.
// v0.4b:  Pico 2 W is FLIPPED: parts face the clear back (pocket in the back inner face, 1.2 mm skin behind it, nothing on the bed face except a
//         plain 2.0 mm BOOTSEL pin hole), the flat pad face looks into the cavity and the wires are soldered there. USB micro-B, SWD pads and
//         test points stay reachable (USB through the bottom wall, SWD and TPs on the inward face with the case open).
//         MAX17048 gauge stays unflipped, rotated 180 degrees about Z, moved in v0.4d to the south band behind the Pico side: pads west (-X), both PH plugs east (+X).
// Pi Reader DIY e-ink reader case, v0.3 (parametric)
// Portrait grip, spine on the RIGHT edge, M2 heat-set inserts, front/back split.
//
// Axes: X = width (0 left .. 146 right/spine), Y = height (0 bottom .. 181 top),
//       Z = thickness (0 = outside face of the back, +Z toward the viewer).
// All dimensions in mm.
//
// Render one part:   openscad -D 'part="back"' -o back.stl pi_reader_case.scad
// v0.3:  tongue and groove joint (back tongue 0.8 wide x 1.0 tall into a 1.2 x 1.2 groove in the front, 0.2 per side) replaces the v0.2 lap joint.
//        The front wall grows inward by 0.8 (45 degree ramp, prints without support) so each side of the groove keeps 0.8 of wall.
//        The joint is broken over the SD slot, the Pico pocket, and the Amigo, USB-C and the top edge band (joint_breaks).
//        Cap faces carry a 0.3 deep spherical dish with the white symbols standing flush with the rim (cap tops stay at 14.0).
// v0.2g: separate caps are the default again (btn_style = "caps"); the one-piece strip stays as btn_style = "strip".
//        Caps redesigned for face-down printing without supports: 45 degree cone from the stem out to a 0.8 wide flange (no flat overhang).
//        The front gets a matching conical funnel on its INSIDE face around each cap hole (0.2 clearance), which is also the cap's up-stop.
// v0.2f: ONE-PIECE BUTTON STRIP (TPU 95A, black body + white inlays, same symbols as v0.2e) replaces the 4 loose caps (caps stay as non-default parts, btn_style = "caps").
//        Each cap hangs from a 45 degree conical web sheet (0.6 normal thickness) that runs out to the plate edge, so printed face down it needs no support.
//        Relief slits between the caps stop one press from moving its neighbours. A U-shaped lip on the inside of the front locates the strip (the bezel ring is the 4th side).
//        extra parts: btnstrip | print_btnstrip_black | print_btnstrip_white | coupon_btnstrip | print_coupon_btnstrip_black/white
// v0.2e: two-colour button caps: white symbol inlay 0.4 deep (2 layers of 0.2) flush in the cap face, black body, caps print FACE DOWN
//        symbols as seen from the front, reader in portrait, spine on the right: prev '<', next '>', menu 3 bars, home house (cap order bottom to top)
//        extra parts: print_caps_black | print_caps_white | caps_preview
// v0.2d: black TPU screen_pad (0.5 thick, 4 wide frame + 1.2 line grid on 8 pitch) fills the foam gap; reed switch pocket (MKA14103) replaces the hall pocket
//        screen_pad prints flat in black TPU with a 0.4 nozzle: 2 layers of 0.25 or 3 layers of 0.17 (0.5 total)
// v0.2c: 19x4.5x1.65 bar magnets (pocket 19.4x4.9x1.85, long axis along Y), 2 in the bezel lugs on the left, 2 under the spine
// v0.2b: viewing window cut through the clear front (bezel window + 0.5 per side, 0.4 chamfer outside)
// v0.2: separate black bezel (drops into an inside recess of the clear front) and black screen backer
// v0.1: 4 buttons, 8x2 magnets, SD on the left edge, PWR pin hole in the back floor, inline MAX17048
// next release (2026-12-08, decision 69): z_split 13.0 closes the 0.2 slit, lid plate 1.2 and floor 1.2 grown outward (total 14.4), spine magnet pocket top z 13.2,
//        tongue clearance 0.1, 8 wall post screws (4 per side), caps 2.6 with the colour swap at 2.2, plunger +0.2, 2 Amigo west clips (reach 0.6),
//        tact clip root rib, 15 zip anchors at 5 x 9 (rev 7 layout)
// part = assembly | interior | exploded | back | front | bezel | backer | screen_pad | battery_insert | caps
//        | print_back | print_front | print_bezel | print_cover | print_backer | print_screen_pad | print_battery_insert | print_caps
//        | coupon_corner | coupon_button_front | coupon_button_plate | print_coupon_*

part = "assembly";

// ============================ DUPONT VARIANT (mockup, 2026-12-19) ============================
// pico_dupont = true: Pico 2 W component side UP on 4 corner posts, right angle headers on both long edges, DuPont plugs.
// pico_dupont = false: identical to the rev8 base.
pico_dupont  = false;
dp_dx        = -2.0;    // Pico moved 2.0 west for balanced DuPont room (pico_in_x0 36 -> 34)
dp_post_h    = 2.0;     // post height above the floor top
dp_post_d    = 4.4;     // corner post diameter
dp_pilot_d   = 1.75;    // M2 self tapping pilot
dp_pilot_bot = 0.6;     // blind pilot bottom, 0.8 above the bed face (z -0.2), bed face stays flat
dp_stop_gap  = 0.2;     // end stop to PCB edge
dp_stop_top  = 4.6;     // end stops 0.6 above the PCB top
dp_rail_off  = 16.8;    // rail inner face, distance from the PCB long edge
dp_rail_t    = 1.6;
dp_rail_top  = 6.8;     // rail top
dp_rail_gap  = 6.0;     // wire pass gap in the middle of each rail
dp_anc_wx    = 10.7;     // west anchor centre x (block x 8.2..13.2), 2.5 off the west wall inner face 5.7
dp_anc_ex    = 78.7;    // east anchor centre x, mirror of dp_anc_wx across the Pico centre 44.7 (block x 76.2..81.2)

case_version = "v0.4s";
echo_tables = true;
za_pick = "btn_w";        // anchor shown by part="anchor_closeup"
with_guides = true;       // false: tray without wire guides (obstacle plan for tools/anchorcheck.py)
btn_style = "caps";        // "caps" = 4 separate caps (default), "strip" = one-piece TPU button strip
$fn = 40;
use <gauge_mount.scad>;   // Pico Panel as-printed MAX17048 mount (do not edit the panel-hardware original)

// ============================ 1. PRINT RULES ============================
nozzle        = 0.4;
layer         = 0.2;
fit           = 0.2;    // general fit clearance per side
wall_t        = 2.0;    // shell wall (5 x 0.4)
pocket_wall   = 1.2;    // component pocket walls (3 x 0.4)
back_floor    = 1.0;    // back floor (5 layers)
front_plate   = 1.2;    // front bezel plate / glass ledge (6 layers, next release: was 1.0 in the v0.4 lid; the plate grows OUTWARD, z_plate_in stays 13.0)
insert_od     = 3.5;    // M2 heat-set insert
insert_len    = 4.0;
insert_hole_d = 3.2;
insert_hole_depth = 6.5;
screw_clear_d = 2.4;    // M2 screw clearance
screw_cbore_d = 4.2;
screw_cbore_depth = 1.4;
// The back prints outside-face-down. A screw counterbore on that face is a recess on
// the bed face. Set false to keep the face flat (screw heads then stand 1.3 proud).
bed_cbore     = false;   // v0.4k: PETG rule, no recesses on the bed face (heads stand proud, or use M2 wafer heads)
boss_d        = insert_hole_d + 2 * 1.6;

// ============================ 2. OVERALL SIZE ============================
case_x0  = 3.7;                 // v0.4c: outer left edge in the model frame (the model is cropped, nothing inside moved)
case_x1  = 142.4;               // outer right edge: pillar wall, cap flange 139.3 + 0.3 + tray wall and ledge 2.8
case_w   = case_x1 - case_x0;   // 138.7
case_h   = 181;
corner_r = 6;
spine_x0 = 126.4;               // only classifies magnets: x >= this are the spine magnets (in the clear lid), left ones hang on the bezel
floor_ext = 0.2;                 // next release: one more floor layer, grown OUTWARD (bed face at z = -0.2, every inner z stays)
t_main   = 14.2;                // lid outer face (next release: 14.0 + 0.2 outward). Total thickness = t_main + floor_ext = 14.4
t_spine  = t_main;
z_split  = 13.0;                // joint plane: tray rim / lid underside (= z_plate_in). Next release: 12.8 -> 13.0 closes the 0.2 slit, tongue and bosses now touch the plate
z_boss   = 4.0;                 // screw boss split: tray boss below, lid boss above (tray screw head side 0..4, insert hole starts here)
// tongue and groove joint (back tongue into a groove in the front half, both on the split plane)
tongue_t = 0.8;                         // tongue width (2 perimeters)
tongue_h = 1.0;                         // tongue height (5 layers)
tongue_fit = 0.1;                       // next release: tongue / groove clearance per side (was fit = 0.2)
groove_w = tongue_t + 2 * tongue_fit;   // 1.0
groove_d = tongue_h + fit;              // 1.2, 0.2 of air above the tongue
joint_side = 0.8;                       // minimum wall each side of the groove (2 perimeters)
bez_inset = wall_t + 0.8 + fit;           // bezel body, ring and lugs stay this far from the case edge (tray ledge 0.8 + fit)
joint_out = joint_side;                 // groove outer edge, inset from the outside face
joint_wall = joint_out + tongue_t + 2 * fit + joint_side;   // 2.8 kept (the inside wall beside the groove is 1.0 now), front wall thickness along the joint
joint_ramp_dz = 0.1;                    // ledge ramp slice height (45 degrees: ramp height = ledge width)

// ============================ 3. Z LEVELS ============================
z_plate_in   = t_main - front_plate;    // 13.0 underside of the front plate
glass_pocket_d = 1.6;
z_glass_back = z_plate_in - glass_pocket_d;   // 11.4 top of the usable cavity
cavity_h     = z_glass_back - back_floor;     // 10.4 clear behind the glass pocket

// ============================ 3b. MAGNET AND GLASS-RING BASICS (used by the glass position) ============================
mag_l = 19;  mag_w = 4.5;  mag_t = 1.65;                         // bar magnet 19 x 4.5 x 1.65, long axis along Y (the edge)
mag_pocket_l = 19.4;  mag_pocket_w = 4.9;  mag_pocket_t = 1.85;  // pocket open from the inside, 0.2 per side + 0.2 depth
mag_left_x = 9.75;  lug_x0 = case_x0 + bez_inset;  lug_x1 = 12.8;   // v0.4e: 9.75 (was 9.15): the sealed pocket needs a west wall, so the pocket sits x 7.3..12.2 inside the lug x 6.7..12.8 (0.6 walls)
rim_w = 2.0;                                             // frame ring around the glass pocket

// ============================ 4. E-INK GLASS ============================
glass_w = 111.3;  glass_h = 170.8;  glass_t = 1.45;     // portrait: 111.3 wide, 170.8 tall
glass_pocket_w = 111.6;  glass_pocket_h = 171.0;
glass_x0 = 12.8;                                         // kept from v0.1 so nothing behind the glass moves
glass_y0 = (case_h - glass_pocket_h) / 2;               // 5.0
active_w = 97.92;  active_h = 163.2;
// Borders in portrait. The ribbon is on the glass long edge, so it faces the spine (right).
b_left = 3.0;  b_right_ribbon = 10.4;  b_topbot = 3.8;
win_pad = 0.25;
win_cut_extra = 0.5;      // front window is cut this much bigger per side than the bezel window, so the black bezel edge is the visible frame
win_chamfer = 0.4;        // 45 degree chamfer on the outside edge of the front window (2 layers)
glass_ox = (glass_pocket_w - glass_w) / 2;
glass_oy = (glass_pocket_h - glass_h) / 2;
win_x0 = glass_x0 + glass_ox + b_left - win_pad;
win_y0 = glass_y0 + glass_oy + b_topbot - win_pad;
win_w  = active_w + 2 * win_pad;                         // 98.42
win_h  = active_h + 2 * win_pad;                         // 163.7
glass_pocket_x1 = glass_x0 + glass_pocket_w;             // 120.6
glass_pocket_y1 = glass_y0 + glass_pocket_h;             // 176.0
glass_z0 = z_plate_in - glass_t;                         // glass pressed against the bezel / clear plate underside

// ---- bezel (black, separate, drops into a recess on the INSIDE of the clear front) and backer ----
bez_t = 0.6;                         // bezel body = recess depth, 3 layers; clear skin left outside = front_plate - bez_t
bez_skin = front_plate - bez_t;      // 0.6
foam_t = 0.5;                        // foam tape allowance between glass and backer
backer_t = 1.2;                      // 6 layers
z_backer_top = glass_z0 - foam_t;    // 11.05
z_backer_bot = z_backer_top - backer_t;   // 9.85, everything behind it must stay below this
backer_inset = 0.1;                  // backer is 0.1 smaller than the glass per side
bk_notch_w = 21;  bk_notch_d = 3;    // ribbon relief in the backer edge, set back from the glass edge

// ribbon (exits the long edge facing the spine)
ribbon_w = 15;  ribbon_len = 24;  ribbon_t = 0.3;
ribbon_from_top = 78.7;                                  // glass corner to ribbon edge, portrait top
bend_r  = 3.0;                                           // inner bend radius, minimum
ribbon_slot_w = ribbon_w + 2;
ribbon_cy = glass_y0 + glass_oy + glass_h - (ribbon_from_top + ribbon_w / 2);
ribbon_z  = glass_z0 + glass_t / 2;                      // exit height at the glass edge
bend_rc   = bend_r + ribbon_t / 2;

// ============================ 5. WAVESHARE DRIVER HAT ============================
// v0.4l: Rev2.3 board mounted UPSIDE DOWN (ribbon U bend toward the back): FPC connector, JST and slide switches face the floor (component side down),
// the 2x20 GPIO header points up at the backer. Measured (Björn): PCB 65.3 x 30.5 x 1.61, holes d3.0 at 2.6 from the ends and 2.3 from the sides,
// header 51 x 5 x 3.6, JST 16.5 wide x 3.2 high centred on the west long edge, slide switches 1.8 tall, FPC connector mid east edge.
hat_l = 65.3;  hat_w = 30.5;  hat_pcb_t = 1.61;  hat_pocket_depth = 6.2;   // walls to z 7.2
hat_fit_x = 0.2;                        // v0.4l: 0.2 per side across the width (pocket 30.9)
hat_fit_y = 0.5;                        // v0.4l: length kept at 66.3 (0.5 per end)
hat_fpc_drop = 8.0;                     // v0.4k: FPC cutout runs this much further toward y- (Björn: cutout must be lower)
hat_jst_w = 16.5;  hat_jst_h = 3.2;  hat_jst_d = 5.4;      // depth across the board ASSUMED from Björn's photo (plug rear about 0.6 inside the board edge)
hat_jst_slot_w = hat_jst_w + 0.4;       // full-depth slot in the west wall
hat_hdr_l = 51;  hat_hdr_w = 5;  hat_hdr_h = 3.6;          // header centred on the length (about 6.8 / 7.15 from each end); position across the width not needed (only its height counts)
hat_sw_h = 1.8;
// slide switch and FPC connector zones along the east (FPC) edge, v from the board's south end. Read off Björn's photo, scaled to the hole spacing.
// The model keeps both switch zones AND their mirror (v -> hat_l - v) clear, so the board can go in either end first.
hat_sw_v = [[9.3, 16.5], [44.6, 54.6]];
hat_sw_u = [3.0, 9.5];                  // switch body depth from the east edge (ghost only)
hat_fpc_v = [22.2, 40.3];  hat_fpc_d = 5.6;  hat_fpc_h = 2.0;   // FPC connector (ghost only, height ASSUMED)
hat_post_h = 3.4;                       // v0.4m: flat posts 3.4 (connector sticks out 2.9 under the PCB, 0.5 clear)
hat_post_d = 4.4;                       // corner post (stays 0.1 inside the long edge, hole at 2.3)
hat_peg_d = 2.6;  hat_peg_h = 0;        // v0.4m: pegs removed (rails and clips locate the board)
hat_rail_w = 1.5;                       // rail width under the PCB (plus the 0.2 fit gap to the wall, so it merges with the wall)
hat_keep = 0.5;                         // clearance around the JST, FPC connector and switch zones
hat_pcb_z0 = back_floor + hat_post_h;   // 4.2
hat_pcb_top = hat_pcb_z0 + hat_pcb_t;   // 5.81
hat_stack = hat_post_h + hat_pcb_t + hat_hdr_h;   // 8.41 floor top to header top
hat_hole_d = 3;  hat_hole_end = 2.6;  hat_hole_side = 2.3;
hat_conn_from_end = 32.5;                // ASSUMPTION: FPC connector centred on the long edge
hat_x1 = glass_pocket_x1 - (ribbon_len - PI * bend_rc);  // connector edge, ribbon return lands here
hat_x0 = hat_x1 - hat_w;
hat_y0 = ribbon_cy - hat_conn_from_end;

// ============================ 6. BATTERY ============================
cell_l = 80.41;  cell_w = 56.23;  cell_t = 5.05;         // PCM and leads on a short edge
ins_in_l = 82;  ins_in_w = 58;  ins_in_h = 6.5;          // insert inside size (L along Y)
ins_wall = 1.2;  ins_floor = 0.8;
ins_x0 = 10.4;
ins_w = ins_in_w + 2 * ins_wall;                         // 60.4
ins_l = ins_in_l + 2 * ins_wall;                         // 84.4
ins_y1 = 176.4;  ins_y0 = ins_y1 - ins_l;
ins_h = ins_floor + ins_in_h;                            // 7.3
lead_slot_w = 14;  lead_slot_from_left = 50;             // ASSUMPTION: PCM lead position
lead_x = ins_x0 + ins_wall + lead_slot_from_left;
lead_len = 90;
pull_slot_w = 20;  pull_slot_l = 3;
ins_loc_len = 8;  ins_loc_h = 2.0;

// ============================ 7. LIPO AMIGO PRO ============================
amigo_len = 35.2;      // measured 2026-11-15 (Björn, caliper): 35.2 x 23.0
amg_w = 23;  amg_l = amigo_len;  amg_pcb = 1.25;  amg_h = 6.9;
// v0.4k: the board is flipped (component side down), a 180 deg turn about Y. Drawing x (component side up) maps to x' = amg_w - x.
function amg_mx(x) = amg_w - x;
amg_hole_d = 2.2;  amg_hole_in = 2.5;  amg_pin_d = 1.9;  amg_pin_h = amg_pcb + 0.4;   // locating pin above each post
amg_usb_protrude = 1.0;  usb_gap = 0.2;
amg_pocket_depth = 7.3;                                  // pocket tops stay <= 8.5, under the backer (8.65)
amg_x0 = 103.2;                                          // v0.4p: +2 east (was 101.2), west wall outer 101.8, x1 126.2 (now 1.8 past the glass pocket edge 124.4); the gauge now sits in the south band, out of the way
amg_y1 = case_h - wall_t - usb_gap - amg_usb_protrude;   // 177.8
amg_y0 = amg_y1 - amg_l;
amg_usb_x = amg_mx(11.5);                                // ASSUMPTION: USB-C centred on the edge (mirror leaves it at 11.5)
amg_bat_x = amg_mx(9.4);  amg_dev_x = amg_mx(18.4);      // v0.4k mirrored: 13.6 / 4.6
amg_pwr_x = 3.3 / 2;  amg_pwr_y = amg_l - 5.5 - 4.2 / 2;   // v0.4o: 1.65 / 27.6 in the mirrored tray frame, from Björn's data (housing 3.3 x 4.2 flush with the long edge, 5.5 from the USB-C end edge), as pwr_coupon.scad
usb_cut_w = 9.5;  usb_cut_h = 3.6;
// The Amigo is mounted COMPONENT SIDE DOWN so a pin through the back floor reaches the PWR button.
// PCB sits on 4.5 mm posts at its three mounting holes, JST plugs rest on the floor.
amg_pcb_z0 = back_floor + amg_h - amg_pcb;               // 6.65, underside of the PCB
usb_z = amg_pcb_z0 - 1.6;                                // USB-C receptacle centre, hangs below the PCB (ASSUMED 3.2 high)
amg_post_d = 4.5;
usb_relief_w = 14;  usb_relief_h = 6;  relief_depth = 0.8;
// v0.4o PWR button = the signed off pwr_coupon.scad (thin head, no nub): D shaped guide boss (7.5, west flat just inside the pocket
// wall face, north flat 2.4 from the centre to clear the post at (2.5, 32.7)), 4.0 bore through the floor, 3.0 plunger with a 0.8 D head
// that sits on the boss top and a shaft that sticks 1.5 out of the bed face. Housing height not measured: ASSUMED 2.0 (as the coupon).
pwr_btn_w = 3.3;  pwr_btn_l = 4.2;  pwr_btn_h = 2.0;     // pwr_btn_h ASSUMED
pwr_hole_d = 4.0;  pwr_shaft_d = 3.4;                     // bore / shaft, 0.3 per side (v0.4r: shaft 3.0 -> 3.4, Björn)
pwr_sh_d = 7.5;  pwr_sh_t = 0.8;                          // D head / boss, head thickness (the thin one passed)
pwr_flat = -fit + 0.1;  pwr_north = 2.4;  pwr_proud = 1.5;
pwr_boss_top = back_floor + 1.45;                         // 2.45: 1.45 above the floor top, as the coupon (2.45 on its 1.0 floor)
pwr_shaft_l = pwr_boss_top + pwr_proud + floor_ext;                   // 3.95, from the bed face (z 0) of the 1.0 tray back, same as the coupon

// ============================ 8. MAX17048 (inline: cell -> gauge -> Amigo BAT) ============================
// v0.4k: Pico Panel as-printed mount (gauge_mount.scad). Adafruit 5580, measured 2026-10-24:
// PCB 20.26 along the JST PH axis x 25.53, envelope 22.19 with a plug at each X end (0.97 overhang each), 7.18 high.
// Mount origin is the pocket corner on the floor top face (z = back_floor); features sink 0.5 into the 1.0 floor, bed face flat.
// Hooks on the +X and +Y edges, rails 1.5 wide at local x 0.5 and 18.66, four corner fences. Plug ends stay open.
// Position: PCB bottom edge = Amigo PCB bottom edge. East cable lane to the Amigo wall is kept (about 6.2 past the earlier
// single-side plug figure; 7.2 past the east plug with the 0.97 overhang). West plug faces the cell insert.
// v0.4p (gauge fix, Björn): the panel mount is used unchanged but turned 90 deg (clockwise seen from the cavity) so both JST PH plugs
// sit on the NORTH edge and point up, as on his printed tray and photo (cell to the west, Amigo to the east). Panel local -X end
// (fences only) faces north, the +X hook faces south, the +Y hook faces east. Board footprint in the tray: 25.53 along X, 20.26 along Y.
// PCB bottom edge = Amigo PCB bottom edge (142.6). West fence 0.2 clear of the cell insert, which sets the largest possible east gap.
mx_pcb_x = 20.26;  mx_pcb_y = 25.53;  mx_h = 7.18;  mx_env = 22.19;   // board frame (panel): x along the plug axis, y across
mx_plug_over = (mx_env - mx_pcb_x) / 2;                    // 0.97, JST plug past its PCB edge (panel max_plug_over)
mx_clr = 0.2;  mx_bend = 6.0;
mx_pocket = [mx_pcb_x + 2 * mx_clr, mx_pcb_y + 2 * mx_clr];   // 20.66 x 25.93 (panel frame)
mx_rest = 1.2;                                            // panel rails 1.2, no extra floor sink (JST top 9.38, backer 9.85)
mx_fence_t = 1.0;  mx_fence_leg = 3.5;
mx_rot = -90;                                              // v0.4p: panel mount turned 90 deg, plugs north
mx_wx = mx_pocket[1];  mx_wy = mx_pocket[0];               // pocket in the tray frame: 25.93 (X) x 20.66 (Y)
mx_in_x0 = ins_x0 + ins_w + 0.2 + mx_fence_t;              // 72.0: west fence outer 0.2 clear of the insert (70.8)
mx_in_y0 = amg_y0 - mx_clr;                                // PCB bottom edge = Amigo PCB bottom edge
mx_in_x1 = mx_in_x0 + mx_wx;  mx_in_y1 = mx_in_y0 + mx_wy;
mx_x0 = mx_in_x0 + mx_clr;  mx_x1 = mx_x0 + mx_pcb_y;  mx_y0 = mx_in_y0 + mx_clr;  mx_y1 = mx_y0 + mx_pcb_x;
mx_pr_n = mx_y1 + mx_plug_over;                            // both plug rears, north edge
mx_plug_w = 7.0;                                           // plug body width (panel)
mx_plugA_x = mx_x0 + 7.0;  mx_plugB_x = mx_x1 - 8.0;       // A = west (cell lead), B = east (to Amigo BAT); x positions ASSUMED, clear of the 3.5 fence legs
mx_lane_x1 = amg_x0 - fit - pocket_wall;                   // Amigo west wall outer, 99.8
mx_gap = mx_lane_x1 - mx_x1;                               // gauge PCB east edge to the Amigo wall outer (4.07)
mx_pcb_z0 = back_floor + mx_rest;  mx_pcb_top = mx_pcb_z0 + 1.6;   // 2.2 / 3.8
function mx_pad_x() = mx_x0 + 2.54;
function mx_pad_y(k) = mx_y0 + mx_pcb_x / 2 + (k - 3.5) * 2.54;   // k = 1..6 VIN GND SCL SDA INT QStart, south to north (pads ASSUMED on the west edge)
mx_gap_clear = amg_x0 - fit - pocket_wall - (mx_in_x1 + mx_fence_t);   // v0.4p: clear cable space, gauge east fence / clip to the Amigo west pocket wall (2.87)
mx_gap_board = amg_x0 - mx_x1;                                          // v0.4p: gauge PCB edge to Amigo PCB edge (5.47)

// ============================ 9. PICO 2 W (v0.4b: FLIPPED, parts toward the clear back) ============================
// Bare board, 21 x 51 x 1.0 PCB, 3.0 of parts incl. the RF can on the component face. The component face looks at the back floor, the flat
// pad face looks into the cavity (wires are soldered there). The board hangs on 4 posts at the mounting holes: parts stand 0.3 off the floor.
pico_w = 21;  pico_l = 51;  pico_pcb = 1.0;  pico_parts_h = 3.0;
pico_h = pico_pcb + pico_parts_h;                         // 4.0, PCB plus parts
pico_gap = 0.3;                                           // parts to floor clearance (the board rests on the posts, not on its parts)
pico_wire_clear = 1.5;                                    // wire bend clearance above the pad face
pico_pcb_z0 = back_floor + pico_gap + pico_parts_h;       // 4.5 component face (PCB underside), sits on the posts
pico_pcb_top = pico_pcb_z0 + pico_pcb;                    // 5.5 pad face, wires are soldered here
pico_pocket_depth = pico_gap + pico_h + pico_wire_clear;  // 5.8 above the floor top, walls to z=7.0 (pocket tops must stay <= 8.5)
pico_usb_over = 1.8;
pico_hole_d = 2.1;  pico_hole_pitch_x = 11.4;  pico_hole_pitch_y = 47;  pico_hole_edge = 2.0;
pico_pin_d = 1.8;  pico_pin_h = 0.8;                      // locating peg through the PCB hole, stops 0.2 below the pad face
pico_post_d = 3.2;                                        // post shoulder under the PCB at each mounting hole
pico_in_w = pico_w + 2 * fit;                             // 21.4
pico_in_l = pico_usb_over + 2 * fit + pico_l;             // 53.2 = 1.8 USB nose + 51.4 board pocket
pico_in_x0 = 36 + (pico_dupont ? dp_dx : 0);                                          // moved off the spine into the main cavity, bottom edge
pico_in_y0 = wall_t;
pico_x0 = pico_in_x0 + fit;
pico_y0 = pico_in_y0 + fit + pico_usb_over;              // board frame: micro USB toward the bottom edge (v0.4s position, see pico_rot below)
// v0.4t: the real board is the board frame turned 180 deg about the pocket centre, so the micro USB faces the TOP edge (north).
pico_usb_up = true;
pico_cx = pico_in_x0 + pico_in_w / 2;  pico_cy = pico_in_y0 + pico_in_l / 2;   // 46.7 / 28.6, the pocket maps onto itself
module pico_rot() { if (pico_usb_up) translate([pico_cx, pico_cy, 0]) rotate([0, 0, 180]) translate([-pico_cx, -pico_cy, 0]) children(); else children(); }
function pico_rp(p) = pico_usb_up ? [2 * pico_cx - p[0], 2 * pico_cy - p[1]] : [p[0], p[1]];
// Board frame: u across (0 at the datasheet-left edge), v along (0 at the USB end). The board is turned over about the Y axis, so datasheet
// pins 1..20 (u=0 column) sit on the -X wall and pins 21..40 on the +X wall. x = pico_x0 + u, y = pico_y0 + v.
function pico_xy(u, v) = pico_rp([pico_x0 + u, pico_y0 + v]);
pico_swd_u = [11.0841, 13.6241, 16.1641];  pico_swd_v = 31.2;       // Figure 5 footprint, E (square, SWCLK), F (GND), G (SWDIO); 19.8 from the antenna end
pico_tp6_u = 8.0;  pico_tp6_v = [9.5, 12.0, 14.5];                  // three test points in one column, one of them TP6 BOOTSEL (verify against the silk)
pico_tpg = [10.5, 4.5];                                             // TP1 GND (verify against the silk)
pico_boot_u = 7.0;  pico_boot_v = 11.9;                             // BOOTSEL button centre (datasheet Figure 3), button body 3.4 x 4.5, actuator d 2.75
pico_boot_pin_d = 2.0;                                              // plain pin hole through the back skin (no counterbore, bed face stays flat)
pico_boot_boss_d = 4.0;  pico_boot_boss_top = pico_pcb_z0 - 1.5 - 0.4;   // guide boss on the inner face, 0.4 under the button (low parts are 1.5 high)
pico_slot_w = 1.6;  pico_slot_z = pico_pcb_top - 0.2;               // comb slots in the Pico walls, sill 0.2 under the pad face, 0.94 fins at 2.54 pitch
// wall slots are cut at the exit y of each wire (pin y), jog slots sit half a pitch off (west-bound SD wires)
pico_pins_px = pico_usb_up ? [21, 22, 23, 24, 25, 26, 27, 28, 29, 33, 36, 38, 39] : [39, 38, 36, 33, 29, 28, 27, 26, 23, 21, 22, 24, 25];   // +X wall slots at the y of these pins (direct exits and the four north wraps)
pico_jog_px = pico_usb_up ? [] : [6, 7, 9, 11, 12, 14, 15, 16, 17];                          // +X wall slots half a pitch below the y of these pins (over-board crossings from the -X pads)
pico_pins_mx = pico_usb_up ? [6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20] : [10, 13, 18, 19, 20];                                // -X wall slots at the y of these pins (reed, reed GND, SD GND, the two button wraps)
pico_jog_mx = pico_usb_up ? [] : [36];                                         // -X wall slots half a pitch below the y of these pins (west-bound SD wires)
// v0.4q pry notch (Björn): 8.0 gap in the NORTH end wall of the Pico pocket, centred on the board, down to the floor top (back face untouched).
// The north wall has no hooks (all four are on the long walls) and no wire slots; the PCB end over it carries no parts, the end posts sit either side.
pico_notch_l = 8.0;  pico_notch_x0 = pico_x0 + pico_w / 2 - pico_notch_l / 2;   // x 42.7 .. 50.7
pico_notch_y0 = pico_in_y0 + pico_in_l - 0.1;                                    // 55.1, cut through the 1.2 wall to 56.5
module pico_pry_notch() { translate([pico_notch_x0, pico_notch_y0, back_floor]) cube([pico_notch_l, pocket_wall + 0.2, 20]); }

// ============================ 10. D1 MINI microSD SHIELD (v0.4n: mount = the signed off sd_coupon.scad) ============================
// Real board, read from Björn's top / bottom photos (2026-11-16). Board frame: origin at the SW corner, X east 0..27.9 along the card
// axis (the card exits toward -X), Y north 0..26.2. Socket side UP on 1.2 rails. Corner notch NW x 0..4.6, y 21.45..26.2.
// Pin rows (8 x 2.54) along the S and N edges, 1.67 in from each edge, x 8.2..25.98. The card tip stays inside the case (no wall slot).
// Position: same SW corner as before, PCB x 31.8..59.7, y 63.5..89.7. The battery insert wall (y=92) is north of the N wall (outer y 90.8).
sd_l = 27.9;  sd_w = 26.2;  sd_pcb = 1.6;  sd_card_out = 2.5;
sd_fit = 0.3;  sd_wall = 0.8;  sd_rail_h = 1.2;              // as the coupon: 0.3 per side, 0.8 walls, PCB on 1.2 supports
sd_seat = back_floor + sd_rail_h;  sd_top = sd_seat + sd_pcb;   // PCB 2.2..3.8
sd_wall_top = back_floor + 4.0;                               // 5.0 (= hook top)
sd_pocket_depth = sd_wall_top - back_floor;
sd_notch_x = 4.6;  sd_notch_y = 21.45;
sd_pin_x = [for (i = [0 : 7]) 8.2 + 2.54 * i];  sd_pin_y = [1.67, sd_w - 1.67];
sd_pins_s = ["5V", "GND", "D4", "D3", "D2", "D1", "RX", "TX"];     // S row, west to east
sd_pins_n = ["3V3", "D8", "D7", "D6", "D5", "D0", "A0", "RST"];    // N row, west to east (D5 SCK, D6 MISO, D7 MOSI, D8 CS)
sd_slot_y0 = 5.4;  sd_slot_y1 = sd_notch_y + sd_fit;          // west wall open between these (socket and card)
sd_sock = [-0.3, 5.6, 15.5, 15.9];  sd_sock_h = 1.9;          // socket body on top, from the photo (+-0.5), height ASSUMED
sd_h = sd_rail_h + sd_pcb + sd_sock_h;                        // top of the socket above the floor top
sd_x0 = 31.8;
sd_y0 = 63.5;
sd_card_y = sd_y0 + 13.5;                                     // card centre, from the photo
sd_cy = sd_card_y;
sd_slot_z = sd_top + 0.75;                                    // card mid height in the socket (ASSUMED)
function sd_idx(names, n) = [for (i = [0 : len(names) - 1]) if (names[i] == n) i][0];
function sd_pin(n) = let(is = sd_idx(sd_pins_s, n), in_ = sd_idx(sd_pins_n, n))
    is != undef ? [sd_x0 + sd_pin_x[is], sd_y0 + sd_pin_y[0]] : [sd_x0 + sd_pin_x[in_], sd_y0 + sd_pin_y[1]];
function sd_bx(x0, y0, z0, x1, y1, z1) = [sd_x0 + x0, sd_y0 + y0, z0, sd_x0 + x1, sd_y0 + y1, z1];

// ============================ 11. BUTTONS ============================
btn_x = 133.5;                                           // button column centre (model frame)
btn_pitch = 16;                                          // 4 buttons, evenly spaced
btn_yc = case_h / 2;                                     // centred on the long edge (90.5)
btn_y = [for (i = [0 : 3]) btn_yc + (i - 1.5) * btn_pitch];   // 66.5 82.5 98.5 114.5: prev, next, menu, home/back
tact = 6;  tact_body_h = 3.4;  tact_plunger = 1.6;       // 5.0 total
cap_w = 10;  cap_h = 12;  cap_r = 2;
// caps v2 (2026-12-08, Björn, decision 68): the caps were loose in the lid holes. The cap stem and face grow by cap_grow per side
//        (10.0 x 12.0 -> 10.3 x 12.3), so the gap to the unchanged lid hole (10.6 x 12.6) drops from 0.3 to 0.15 per side.
//        The caps are also cap_taller higher on top (2 layers of 0.2): height 2.0 -> 2.4, the top stands 0.4 above the lid face.
//        Colour swap moves up with it: body to 2.0, last 0.4 is the icon and the edge ring. Flange, lid holes and funnel unchanged.
cap_grow = 0.05;
cap_taller = 0.4;
cap_clear = 0.3;  cap_pretravel = 0.3;
cap_flange_extra = 0.8;  cap_flange_t = 0.8;   // flange 0.8 wide past the stem, 0.8 thick, then a 45 degree cone (height = width) up to the stem
cap_fun_gap = 0.2;                                // clearance between the cap cone and the funnel in the front (horizontal and vertical at 45 degrees)
cap_protrude = 0.0;       // raise above the spine face (adds to the 14 mm)
pillar_w = 8;  pillar_seat = 1.0;
z_flange_top = z_plate_in;
z_plunger_top = z_flange_top - cap_flange_t - cap_pretravel;
cap_z0 = z_plunger_top + cap_pretravel - cap_fun_gap;   // 10.8, modelled cap underside; at rest the cone touches the funnel 0.2 higher, so real pre-travel is 0.3
z_tact_bottom = z_plunger_top - (tact_body_h + tact_plunger);
z_pillar_top  = z_tact_bottom + pillar_seat;

// ============================ 12. SCREWS, MAGNETS, HALL ============================
// M2 heat-set inserts sit in the FRONT bosses; screws enter from the back.
// v0.4c: the lid carries the bosses (they hang from the 1.2 plate down to z_boss), the tray carries the screw clearance and head side below z_boss.
// Left bosses (lpost_pts) merge with the case wall: the lid has a wall post there (flush with the outside) and the tray wall is notched for it above z_boss.
lpost_pts = [[7.6, 3.9], [7.0, 52.0], [7.0, 131.7], [6.9, 176.0]];   // next release: 8 screws, left column     // x 7.0: boss edge 10.2, 0.2 off the cell insert (10.4) and 0.6 off the glass ring (10.8)
rpost_pts = [[138.5, 3.9], [139.1, 52.0], [139.1, 131.7], [139.2, 176.0]];   // next release: right column, mirrored about the case centre, merges with the east wall like the left posts
wpost_pts = concat(lpost_pts, rpost_pts);
boss_pts = wpost_pts;
// 19 x 4.5 x 1.65 bars, pocket 19.4 x 4.9 x 1.85, SEALED (print-in: skin outside, roof inside, pause between). Left bars sit in black bezel ears (hidden), right bars in clear lid pads (visible until the cover is on).
mag_pad_m = 1.2;         // wall around each bar pocket (lug / pad)
mag_pad_l = mag_pocket_l + 2 * mag_pad_m;  mag_pad_w = mag_pocket_w + 2 * mag_pad_m;
mag_skin_left = 0.8;     // rev9: 0.6 clear lid skin + 0.2 black (pocket starts at layer 2 of the face-down bezel), pad 0.8 shorter. was 1.6
mag_skin_spine = 1.0;    // v0.4c: spine has no extra plate, 1.2 clear plate + 0.2 pad above the pocket top
mag_y1 = 31.5;  mag_y2 = 149.5;     // v0.4e: both edges use the SAME two y positions, mirrored about the case centre (y 90.5), each 31.5 from its short edge
mag_right_x = 130.5;     // v0.4e: right (spine) column, 3.0 west of the button column. Offset to the left column under an x mirror is 5.85 mm (more than a magnet width), so a cover flipped about its long axis finds no aligned pair
mag_roof = 0.8;          // v0.4e: sealed pockets, roof (inner side) above the print pause, 4 layers of 0.2
mag_pts = [[mag_left_x, mag_y1, t_main - mag_skin_left], [mag_left_x, mag_y2, t_main - mag_skin_left],
           [mag_right_x, mag_y1, t_spine - mag_skin_spine], [mag_right_x, mag_y2, t_spine - mag_skin_spine]];   // x, y, pocket top z
// Reed switch pocket (MKA14103, normally open): glass 2.0 dia x 14, axial leads. Pocket under the upper-left bar, long axis along Y.
reed_pt = [8.75, 91];    // v0.4h: 15 mm south of the v0.4e position (106). Nearly midway between L1 (y 31.5) and L2 (y 149.5), so the two ends have almost equal clearance. The SW insert locator is notched around the post (see ins_locator). The south boss at y 50 still leaves about 24 mm to the post south face (77.55).
//                            // v0.4c: pocket centre, same y as the upper-left bar (x 9.15), 0.4 west of it so the post clears the glass ring (x 10.8) and keeps a lane beside the wall
reed_pocket_l = 16.5;  reed_pocket_w = 2.6;  reed_pocket_d = 2.4;
reed_chan_w = 1;  reed_chan_l = 4;                // lead channels at both ends
reed_glass_d = 2.3;  reed_glass_l = 14.2;   // MKA-14103 maximum body
reed_mag_gap = 0.3;                               // post top to the bezel lug underside (bar pocket bottom)
reed_post_top = 10.45;   // v0.4e: fixed value (was derived from the M2 pocket in v0.4d); no case magnet is next to the reed any more   // 9.45
reed_post_w = reed_pocket_w + 2 * 0.6;   // 3.8 (v0.4c: x 6.85..10.65, 0.15 off the glass ring, 1.15 wire lane beside the left wall; the cell insert west wall is notched here)
  reed_post_l = reed_pocket_l + 2 * reed_chan_l + 2 * 1.2;
function left_mags() = [for (p = mag_pts) if (p[0] < spine_x0) p];     // carried by the bezel lugs
function spine_mags() = [for (p = mag_pts) if (p[0] >= spine_x0) p];   // pads in the clear front (visible through the clear lid until the cover is on; there is no spine plate)
bez_x1 = glass_pocket_x1 + rim_w + fit;   // bezel right edge, just past the ring (ends under the clear lid, no spine plate)

// Joint breaks (x0 y0 x1 y1): no groove and no tongue here, the walls meet flat on the split plane.
// v0.4b: no break on the left wall any more (the SD shield is internal). bottom: Pico pocket (the 0.8 front ledge would hit the pocket and the USB nose), top: Amigo pocket and USB-C slot.
joint_end_gap = 0.4;                    // the tongue stops this far before the groove ends
// v0.4c: the joint is at the front edge (z 12.8), far above every pocket and the USB-C slot, so the only breaks are the three left wall posts.
joint_breaks = concat([for (p = lpost_pts) [case_x0 - 2, p[1] - boss_d / 2 - fit, p[0] + boss_d / 2 + fit, p[1] + boss_d / 2 + fit]],
                      [for (p = rpost_pts) [p[0] - boss_d / 2 - fit, p[1] - boss_d / 2 - fit, case_x1 + 2, p[1] + boss_d / 2 + fit]]);

// v0.4d: the spare coil bay is gone. Both battery leads are now made to length (the cell lead is re-terminated), so there is no spare lead to coil.

// ============================ HELPERS ============================
module rr2d(w, h, r) { hull() for (x = [r, w - r], y = [r, h - r]) translate([x, y]) circle(r = r); }
module outline2d(inset = 0) { translate([case_x0, 0]) offset(r = -inset) rr2d(case_w, case_h, corner_r); }
module stadium2d(w, h) { hull() { translate([-(w - h) / 2, 0]) circle(d = h); translate([(w - h) / 2, 0]) circle(d = h); } }
module box(x0, y0, z0, w, l, h) { translate([x0, y0, z0]) cube([w, l, h]); }
module pocket2d() { translate([glass_x0, glass_y0]) square([glass_pocket_w, glass_pocket_h]); }
// prism along Y: stadium in XZ, from y0 going toward -Y by len
module xcut(y, z, w, h, x0, len) { translate([x0, y, z]) rotate([90, 0, 90]) linear_extrude(len) stadium2d(w, h); }
module ycut(x, z, w, h, y0, len) { translate([x, y0, z]) rotate([90, 0, 0]) linear_extrude(len) stadium2d(w, h); }
module joint_band2d(i0, i1) { difference() { outline2d(i0); outline2d(i1); } }
module joint_ok2d(grow = 0) { difference() { translate([case_x0 - 5, -5]) square([case_w + 10, case_h + 10]); for (b = joint_breaks) translate([b[0] - grow, b[1] - grow]) square([b[2] - b[0] + 2 * grow, b[3] - b[1] + 2 * grow]); } }
// v0.4c: tongue hangs from the LID underside (z 11.8 .. 12.8), centred in the 2.0 wall (inset 1.0 .. 1.8). Lid prints face down, the tongue grows up from the plate, no support.
module joint_tongue() { intersection() { translate([0, 0, z_split - tongue_h]) linear_extrude(tongue_h + 0.01) joint_band2d(joint_out + tongue_fit, joint_out + tongue_fit + tongue_t); linear_extrude(40) joint_ok2d(joint_end_gap); } }
// tray groove (inset 0.8 .. 2.0), cut down from the wall top, open to the inside above the ledge ramp
module joint_groove() { intersection() { translate([0, 0, z_split - groove_d]) linear_extrude(groove_d + 0.01) joint_band2d(joint_out, joint_out + groove_w); linear_extrude(40) joint_ok2d(0); } }
// inward ledge on the tray wall under the groove: full width over the groove depth, then a 45 degree ramp that narrows downward (tray prints outside down, no overhang)
module joint_ledge() {
    w = joint_wall - wall_t;
    n = round(w / joint_ramp_dz);
    intersection() {
        union() {
            translate([0, 0, z_split - groove_d]) linear_extrude(groove_d) joint_band2d(wall_t, joint_wall);
            for (k = [0 : n - 2]) translate([0, 0, z_split - groove_d - (k + 1) * joint_ramp_dz]) linear_extrude(joint_ramp_dz + 0.001) joint_band2d(wall_t, joint_wall - (k + 1) * joint_ramp_dz);
        }
        linear_extrude(40) joint_ok2d(-joint_end_gap);   // the ledge runs 0.4 into the break so no solid touches only along an edge
    }
}
module clip_to_case() { intersection() { children(); linear_extrude(40) outline2d(wall_t); } }   // pockets stop at the wall inner face so they never enter the front half wall

// open-top pocket walls: inner box x0,y0,w,l ; wall; height from floor
module pocket_walls(x0, y0, w, l, depth, wall = pocket_wall) {
    clip_to_case() difference() {
        translate([x0 - wall, y0 - wall, back_floor - 0.4]) cube([w + 2 * wall, l + 2 * wall, depth + 0.4]);
        translate([x0, y0, back_floor - 1]) cube([w, l, depth + 2]);
    }
}

// ============================ WALL CUTS (both halves) ============================
module wall_cuts() {
    // USB-C through the top wall, flush to the amigo, with an outside finger relief
    ycut(amg_x0 + amg_usb_x, usb_z, usb_cut_w, usb_cut_h, case_h + 1, wall_t + 4);
    ycut(amg_x0 + amg_usb_x, usb_z, usb_relief_w, usb_relief_h, case_h + 1, 1 + relief_depth);
    // v0.4b: no micro-B opening and no microSD slot any more, the USB-C of the Amigo is the only opening
}

// ============================ BACK (clear PETG, prints outside face down) ============================
// HAT pocket walls shared by the tray and the hat_full coupon: FPC cutout (east, from the floor) and the full-depth JST slot (west).
hat_jst_cy = hat_y0 + hat_l / 2;
hat_fpc_cut_y0 = ribbon_cy - ribbon_slot_w / 2 - hat_fpc_drop;  hat_fpc_cut_y1 = ribbon_cy + ribbon_slot_w / 2;
module hat_pocket_walls() {
    difference() {
        pocket_walls(hat_x0 - hat_fit_x, hat_y0 - hat_fit_y, hat_w + 2 * hat_fit_x, hat_l + 2 * hat_fit_y, hat_pocket_depth);
        // v0.4k: FPC cutout from the floor up, hat_fpc_drop longer toward y- (room for the ribbon U bend and the connector latch)
        translate([hat_x1 + hat_fit_x - 0.5, hat_fpc_cut_y0, back_floor]) cube([pocket_wall + 1.5, hat_fpc_cut_y1 - hat_fpc_cut_y0, 20]);
        // v0.4l: JST slot through the west wall, from the floor top up (the plug sits under the board, the cable leaves west)
        translate([hat_x0 - hat_fit_x - pocket_wall - 0.2, hat_jst_cy - hat_jst_slot_w / 2, back_floor]) cube([pocket_wall + 0.4, hat_jst_slot_w, 20]);
    }
}
// v0.4l keep-out bands along each long edge, [v0, v1] from the board south end (clearance included)
function hat_keep_w() = [[hat_l / 2 - hat_jst_slot_w / 2 - hat_keep, hat_l / 2 + hat_jst_slot_w / 2 + hat_keep]];
function hat_keep_e() = concat(
    [for (z = hat_sw_v) [z[0] - hat_keep, z[1] + hat_keep]],
    [for (z = hat_sw_v) [hat_l - z[1] - hat_keep, hat_l - z[0] + hat_keep]],
    [[hat_fpc_v[0] - hat_keep, hat_fpc_v[1] + hat_keep], [hat_fpc_cut_y0 - hat_y0, hat_fpc_cut_y1 - hat_y0]]);
// board supports: 4 corner posts with pegs, rails on both long edges cut at the keep-out bands. Sunk 0.4 into the floor like the walls.
module hat_supports() {
    for (hx = [hat_hole_side, hat_w - hat_hole_side], hy = [hat_hole_end, hat_l - hat_hole_end])
        translate([hat_x0 + hx, hat_y0 + hy, back_floor - 0.4]) {
            cylinder(d = hat_post_d, h = hat_post_h + 0.4);
            cylinder(d = hat_peg_d, h = hat_post_h + 0.4 + hat_peg_h);
        }
    difference() {
        union() {
            translate([hat_x0 - hat_fit_x - 0.01, hat_y0 - hat_fit_y, back_floor - 0.4]) cube([hat_fit_x + hat_rail_w + 0.01, hat_l + 2 * hat_fit_y, hat_post_h + 0.4]);
            translate([hat_x1 - hat_rail_w, hat_y0 - hat_fit_y, back_floor - 0.4]) cube([hat_fit_x + hat_rail_w + 0.01, hat_l + 2 * hat_fit_y, hat_post_h + 0.4]);
        }
        for (k = hat_keep_w()) translate([hat_x0 - 1, hat_y0 + k[0], back_floor - 0.5]) cube([hat_w / 2, k[1] - k[0], 10]);
        for (k = hat_keep_e()) translate([hat_x1 - hat_w / 2, hat_y0 + k[0], back_floor - 0.5]) cube([hat_w / 2 + 1, k[1] - k[0], 10]);
    }
}
module hat_mount() { hat_pocket_walls(); hat_supports(); }
// v0.4o PWR D shape (pwr_coupon.scad dshape, centred on the button): west flat at pwr_flat in the board frame, north flat pwr_north from the centre
module pwr_dshape(d, h) { g = (d - pwr_sh_d) / 2; intersection() { cylinder(d = d, h = h, $fn = 48); translate([pwr_flat - amg_pwr_x, -d, 0]) cube([2 * d, d + pwr_north + g, h]); } }
// plunger in place: shaft z -pwr_proud .. pwr_boss_top, 0.8 D head on the boss top, no nub, one rim notch (as plunger(0) on the coupon)
module amigo_pwr_plunger() {
    translate([amg_x0 + amg_pwr_x, amg_y0 + amg_pwr_y, 0]) difference() {
        union() {
            translate([0, 0, -pwr_proud - floor_ext]) cylinder(d = pwr_shaft_d, h = pwr_shaft_l + 0.05, $fn = 48);   // next release: +0.2 for the extra floor layer   // v0.4p: 0.05 into the head so the STL is one fused body
            translate([0, 0, pwr_boss_top]) pwr_dshape(pwr_sh_d, pwr_sh_t);
        }
        rotate([0, 0, 60]) translate([pwr_sh_d / 2 - 0.3, -0.3, pwr_boss_top + pwr_sh_t - 0.4]) cube([1, 0.6, 1]);
    }
}
module print_amigo_pwr_plunger() { translate([0, 0, pwr_boss_top + pwr_sh_t]) rotate([180, 0, 0]) translate([-(amg_x0 + amg_pwr_x), -(amg_y0 + amg_pwr_y), 0]) amigo_pwr_plunger(); }   // head flat on the bed, shaft up
module back_pockets() {
    // hat: walls, JST slot, FPC cutout, posts, pegs and rails (v0.4l)
    hat_mount();
    // amigo
    difference() {
        pocket_walls(amg_x0 - fit, amg_y0 - fit, amg_w + 2 * fit, amg_l + 2 * fit + usb_gap + 0.2, amg_pocket_depth);
        // plug window for BAT and DEVICE leads
        // v0.4k: mirrored, DEVICE is west of BAT; the window also runs east to pass V03 (x V3_x, 120.6)
        translate([amg_x0 + min(amg_bat_x, amg_dev_x) - 4, amg_y0 - fit - pocket_wall - 0.5, 0]) cube([amg_w - 1.0 - (min(amg_bat_x, amg_dev_x) - 4), pocket_wall + 1, 20]);
    }
    // posts under the PCB mounting holes (board is mounted component side down) plus locating pins
    for (p = amg_holes()) translate([amg_x0 + p[0], amg_y0 + p[1], back_floor - 0.4]) {
        cylinder(d = amg_post_d, h = amg_pcb_z0 - back_floor + 0.4);
        cylinder(d = amg_pin_d, h = amg_pcb_z0 - back_floor + 0.4 + amg_pin_h);
    }
    // v0.4o PWR D boss on the inner face of the floor (the 4.0 bore is cut in back())
    translate([amg_x0 + amg_pwr_x, amg_y0 + amg_pwr_y, back_floor - 0.4]) pwr_dshape(pwr_sh_d, pwr_boss_top - back_floor + 0.4);
    // max17048 v0.4k: see gauge_bay() (added after the floor sink in back())
    // pico (bare board, FLIPPED: parts down, pad face up). v0.4t: slots, posts and end stops are drawn in the board frame and turned by pico_rot (USB up)
    difference() {
        pocket_walls(pico_in_x0, pico_in_y0, pico_in_w, pico_in_l, pico_pocket_depth);
        pico_rot() {
            for (p = pico_pins_px) translate([pico_x0 + pico_w - 0.2, py_b(p) - pico_slot_w / 2, pico_slot_z]) cube([pocket_wall + 0.4, pico_slot_w, 20]);
            for (p = pico_jog_px) translate([pico_x0 + pico_w - 0.2, py_b(p) - h_jog - pico_slot_w / 2, pico_slot_z]) cube([pocket_wall + 0.4, pico_slot_w, 20]);
            for (p = pico_pins_mx) translate([pico_in_x0 - pocket_wall - 0.2, py_b(p) - pico_slot_w / 2, pico_slot_z]) cube([pocket_wall + 0.4, pico_slot_w, 20]);
            for (p = pico_jog_mx) translate([pico_in_x0 - pocket_wall - 0.2, py_b(p) - h_jog - pico_slot_w / 2, pico_slot_z]) cube([pocket_wall + 0.4, pico_slot_w, 20]);
        }
        pico_pry_notch();   // v0.4q: pry notch in the north end wall (world position, not turned; v0.4t: this is now the USB end)
    }
    pico_rot() {
        // four posts under the PCB at the mounting holes (shoulder to the PCB underside, peg through the hole), parts hang 0.3 above the floor
        for (hx = [-1, 1], hy = [pico_hole_edge, pico_hole_edge + pico_hole_pitch_y])
            translate([pico_x0 + pico_w / 2 + hx * pico_hole_pitch_x / 2, pico_y0 + hy, back_floor - 0.4]) {
                cylinder(d = pico_post_d, h = pico_pcb_z0 - back_floor + 0.4);
                cylinder(d = pico_pin_d, h = pico_pcb_z0 - back_floor + 0.4 + pico_pin_h);
            }
        // v0.4t: BOOTSEL guide boss removed
        // v0.4k: USB end stop, two blocks in the 1.8 USB nose beside the USB shell, up to the pad face, 0.2 off the PCB edge
        for (xb = [pico_x0, pico_x0 + pico_w - 5.0]) box(xb, pico_in_y0 - 0.1, back_floor - 0.1, 5.0, pico_y0 - 0.2 - pico_in_y0 + 0.1, pico_pcb_top - back_floor + 0.1);
    }
    // microSD shield (v0.4n, = sd_coupon.scad): walls S, N and E full length, W only the two short corner walls (card side open between
    // them), 1.8 wire relief slots at every pin in the S and N walls down to the PCB top. Supports and hooks are added in back().
    clip_to_case() difference() { sd_walls(); sd_slots(); }
    // button pillars with a seat for the 6x6 tactile
    for (y = btn_y) difference() {
        union() {
            box(btn_x - pillar_w / 2, y - pillar_w / 2, back_floor - 0.4, pillar_w, pillar_w, z_pillar_top - back_floor + 0.4);
            for (sx = [-1, 1]) tact_lip(sx, y);   // v0.4k: snap lips over the body edge on the +-X faces
            for (sx = [-1, 1]) tact_rib(sx, y);   // next release: rev 4 root rib on the outer face of each clip arm
        }
        box(btn_x - (tact + 0.4) / 2, y - (tact + 0.4) / 2, z_pillar_top - pillar_seat, tact + 0.4, tact + 0.4, pillar_seat + 1);
        box(btn_x - 1.5, y - pillar_w, z_pillar_top - pillar_seat, 3, 2 * pillar_w, pillar_seat + 1);   // wire slot, 3.0 wide in v0.4 (two wires side by side)
        // v0.4k: pin relief, legs on the -Y / +Y faces at x +-2.25, bent out to a 9 mm span: slots through the pillar along Y
        for (sx = [-1, 1]) box(btn_x + sx * tact_pin_x - tact_pin_slot / 2, y - pillar_w, z_tact_bottom - tact_pin_relief, tact_pin_slot, 2 * pillar_w, tact_pin_relief + pillar_seat + 0.5);
        // v0.4k: slits that free each lip arm from the pillar down to the seat floor
        for (sx = [-1, 1], sv = [-1, 1]) box(sx > 0 ? btn_x + (tact + 0.4) / 2 - 0.01 : btn_x - pillar_w / 2 - 0.01, y + sv * (hk_w / 2 + 0.2) - 0.2, z_tact_bottom, pillar_w / 2 - (tact + 0.4) / 2 + 0.02, 0.4, 10);
    }
    // reed switch post under the upper-left bar (pocket open upward, lead channels at both ends)
    difference() {
        box(reed_pt[0] - reed_post_w / 2, reed_pt[1] - reed_post_l / 2, back_floor - 0.4, reed_post_w, reed_post_l, reed_post_top - back_floor + 0.4);
        box(reed_pt[0] - reed_pocket_w / 2, reed_pt[1] - reed_pocket_l / 2, reed_post_top - reed_pocket_d, reed_pocket_w, reed_pocket_l, reed_pocket_d + 1);
        for (sy = [-1, 1]) box(reed_pt[0] - reed_chan_w / 2, reed_pt[1] + sy * (reed_pocket_l / 2 + reed_chan_l / 2 - 0.05) - reed_chan_l / 2, reed_post_top - reed_pocket_d, reed_chan_w, reed_chan_l + 0.1, reed_pocket_d + 1);
        for (sy = [-1, 1]) box(reed_pt[0] - 0.6, reed_pt[1] + sy * 12.85 - 0.75, reed_post_top - reed_pocket_d + 1.15, 1.2, 1.5, 3);   // v0.4 lead exits through the post end walls
    }
    // battery insert locators (open at the top right for the lead corridor)
    for (c = [[ins_x0, ins_y0, -1, -1], [ins_x0 + ins_w, ins_y0, 1, -1], [ins_x0, ins_y1, -1, 1]]) ins_locator(c);
}
function amg_holes() = [[amg_mx(amg_hole_in), amg_l - amg_hole_in], [amg_mx(amg_w - amg_hole_in), amg_l - amg_hole_in], [amg_mx(amg_hole_in), amg_hole_in]];   // v0.4k mirrored
module ins_locator(c) {
    cx = c[0]; cy = c[1]; sx = c[2]; sy = c[3]; g = fit; t = 1.2; L = ins_loc_len;
    difference() {
        union() {
            translate([min(cx + sx * g, cx + sx * (g + t)), min(cy + sy * (g + t), cy - sy * L), back_floor - 0.4])
                cube([t, abs(sy * (g + t) + sy * L), ins_loc_h + 0.4]);
            translate([min(cx + sx * (g + t), cx - sx * L), min(cy + sy * g, cy + sy * (g + t)), back_floor - 0.4])
                cube([abs(sx * (g + t) + sx * L), t, ins_loc_h + 0.4]);
        }
        // v0.4h: the SW locator is cut back around the reed post, which now extends south of the insert (y 77.55 to 104.45). The X-arm east of the post still locates the insert south edge.
        if (sx < 0 && sy < 0)
            translate([reed_pt[0] - reed_post_w / 2 - 0.3, reed_pt[1] - reed_post_l / 2 - 0.3, back_floor - 1])
                cube([reed_post_w + 0.6, reed_post_l + 0.6, ins_loc_h + 3]);
    }
}

module lpost2d(p) { union() { translate(p) circle(d = boss_d); translate([case_x0 - 1, p[1] - boss_d / 2]) square([p[0] - case_x0 + 1, boss_d]); } }
module rpost2d(p) { union() { translate(p) circle(d = boss_d); translate([p[0], p[1] - boss_d / 2]) square([case_x1 + 1 - p[0], boss_d]); } }
module post2d(p) { if (p[0] < (case_x0 + case_x1) / 2) lpost2d(p); else rpost2d(p); }

// ---- rev8 (Bjorn's rev 7 print feedback) ----
// 1. Lid post roots: the bezel recess used to cut straight through every post footprint, so each post only hung on the plate outside the recess.
//    The recess now leaves the post footprint (and the two ribs below) solid up to the plate skin, so the root is bonded over the whole footprint.
// 2. Two small triangular ribs per post run along the inside wall strip (inside only, x stays 0.2 clear of the tray ledge, 0.9 clear of the glass ring).
// 3. The black bezel is notched 0.3 per side around every post and rib footprint (all heights: body, ring, ears).
// Outside footprint, post positions, hole sizes, post bottoms (z_boss), tongue, groove and everything on the tray stay as rev 7.
rev8_clear = 0.3;            // bezel to post/rib clearance per side
rib_in = 2.5;                // rib starts this far from the post centre line (inside the post)
rib_len = 3.0;               // rib sticks out this far past the post edge (along the wall)
rib_h = 4.0;                 // rib height below the plate underside at the post
rib_xa = 6.7;  rib_xb = 9.0; // left rib x range (right posts mirror about the case centre): 0.2 clear of the tray ledge (6.5), 0.4 clear of the cell insert (10.4)
function post_is_left(p) = p[0] < (case_x0 + case_x1) / 2;
function rib_x(p) = post_is_left(p) ? [rib_xa, rib_xb] : [case_x0 + case_x1 - rib_xb, case_x0 + case_x1 - rib_xa];
function rib_sides(p) = [for (s = [-1, 1]) if (p[1] + s * (boss_d / 2 + rib_len) > 4 && p[1] + s * (boss_d / 2 + rib_len) < case_h - 4) s];
module rib_foot2d(p) { x = rib_x(p); for (s = rib_sides(p)) translate([x[0], min(p[1] + s * rib_in, p[1] + s * (boss_d / 2 + rib_len))]) square([x[1] - x[0], abs(boss_d / 2 + rib_len - rib_in)]); }
module post_keep2d(p) { post2d(p); rib_foot2d(p); }
module post_ribs(p) {
    x = rib_x(p);
    for (s = rib_sides(p)) translate([x[0], p[1], z_plate_in + 0.01]) rotate([90, 0, 90]) linear_extrude(x[1] - x[0])
        polygon([[s * rib_in, 0], [s * rib_in, -rib_h - 0.01], [s * (boss_d / 2 + rib_len), 0]]);
}
module sd_box(q) { translate([q[0], q[1], q[2]]) cube([q[3] - q[0], q[4] - q[1], q[5] - q[2]]); }
module sd_walls() {   // v0.4n microSD pocket walls, board frame as sd_coupon.scad, sunk 0.4 into the floor like the other pockets
    x0 = -sd_fit - sd_wall;  x1 = sd_l + sd_fit;  y0 = -sd_fit - sd_wall;  y1 = sd_w + sd_fit;  z0 = back_floor - 0.4;
    sd_box(sd_bx(x0, y0, z0, x1 + sd_wall, y0 + sd_wall, sd_wall_top));          // south
    sd_box(sd_bx(x0, y1, z0, x1 + sd_wall, y1 + sd_wall, sd_wall_top));          // north, full length (notch block dropped)
    sd_box(sd_bx(x1, y0, z0, x1 + sd_wall, y1 + sd_wall, sd_wall_top));          // east
    sd_box(sd_bx(x0, y0, z0, x0 + sd_wall, sd_slot_y0, sd_wall_top));             // west, south of the card slot
    sd_box(sd_bx(x0, sd_slot_y1, z0, x0 + sd_wall, y1 + sd_wall, sd_wall_top));   // west, north of the card slot
}
module sd_slots() { for (x = sd_pin_x, y = [-sd_fit - sd_wall - 1, sd_w + sd_fit - 1]) sd_box(sd_bx(x - 0.9, y, sd_top, x + 0.9, y + sd_wall + 2, sd_top + 10)); }
module sd_supports() {   // east ledge between the pin columns, two ribs between the pin rows, SW pad under the west hook (added after the hook windows, as on the coupon)
    z0 = back_floor - 0.1;
    sd_box(sd_bx(sd_l - 1.0, 3.0, z0, sd_l, sd_w - 3.0, sd_seat));
    for (y = [7.0, 17.5]) sd_box(sd_bx(1.0, y, z0, sd_l - 2.0, y + 1.5, sd_seat));
    sd_box(sd_bx(0, 0.2, z0, 6.0, 1.7, sd_seat));
}
// ---- dupont Pico bay ----
dp_pcb_z0  = back_floor + dp_post_h;          // 3.0 PCB underside
dp_pcb_top = dp_pcb_z0 + pico_pcb;            // 4.0 PCB top
dp_bx0 = pico_x0;  dp_bx1 = pico_x0 + pico_w;                 // PCB x 34.2 .. 55.2
dp_by_n = pico_in_y0 + pico_in_l - fit;                       // PCB north edge (USB end) 55.0
dp_by_s = dp_by_n - pico_l;                                   // PCB south edge 4.0
function dp_holes() = [for (hx = [-1, 1], hy = [pico_hole_edge, pico_hole_edge + pico_hole_pitch_y])
    [(dp_bx0 + dp_bx1) / 2 + hx * pico_hole_pitch_x / 2, dp_by_s + hy]];
module dp_posts() {
    for (h = dp_holes()) translate([h[0], h[1], 0]) difference() {
        translate([0, 0, back_floor - 0.4]) cylinder(d = dp_post_d, h = dp_post_h + 0.4, $fn = 48);
        translate([0, 0, dp_pilot_bot]) cylinder(d = dp_pilot_d, h = 10, $fn = 24);
    }
}
module dp_end_stops() {
    t = 1.6;
    // south end: one bar across the middle of the short edge
    translate([(dp_bx0 + dp_bx1) / 2 - 5, dp_by_s - dp_stop_gap - t, back_floor - 0.4]) cube([10, t, dp_stop_top - back_floor + 0.4]);
    // north end (micro USB): the existing north pocket end wall (y 55.2..56.4, pry notch in the middle) stays as the end stop
}
module dp_rails() {
    y0 = dp_by_s;  y1 = dp_by_n;  yc = (y0 + y1) / 2;
    for (sx = [-1, 1]) {
        xi = sx < 0 ? dp_bx0 - dp_rail_off - dp_rail_t : dp_bx1 + dp_rail_off;
        for (yy = [[y0, yc - dp_rail_gap / 2], [yc + dp_rail_gap / 2, y1]])
            translate([xi, yy[0], back_floor - 0.4]) cube([dp_rail_t, yy[1] - yy[0], dp_rail_top - back_floor + 0.4]);
    }
}
module dp_remove_old_pico() {
    // old long side walls of the Pico pocket, old posts + pegs, old south USB end stops
    for (x = [pico_in_x0 - pocket_wall - 0.01, pico_in_x0 + pico_in_w - 0.01])
        translate([x, pico_in_y0 + 0.001, back_floor + 0.001]) cube([pocket_wall + 0.02, pico_in_l - 0.002, 8.0]);   // stays inside the pocket: south wall, ledge and groove untouched
    pico_rot() {
        for (hx = [-1, 1], hy = [pico_hole_edge, pico_hole_edge + pico_hole_pitch_y])
            translate([pico_x0 + pico_w / 2 + hx * pico_hole_pitch_x / 2, pico_y0 + hy, back_floor + 0.001]) cylinder(d = pico_post_d + 0.4, h = 8.0, $fn = 48);
        for (xb = [pico_x0 - 0.1, pico_x0 + pico_w - 5.1]) translate([xb, pico_in_y0 - 0.2, back_floor + 0.001]) cube([5.2, pico_y0 - 0.2 - pico_in_y0 + 0.3, 8.0]);
    }
}
module back_dupont_base() {   // v0.4k: tray body minus hook windows, then the hooks and the panel gauge mount
    union() {
        difference() { back_body(); hook_windows(); }
        all_hooks();
        sd_supports();
        gauge_bay();
    }
}
module back() {
    if (!pico_dupont) back_dupont_base();
    else union() {
        difference() {
            back_dupont_base();
            dp_remove_old_pico();
            for (h = dp_holes()) translate([h[0], h[1], dp_pilot_bot]) cylinder(d = dp_pilot_d, h = 10, $fn = 24);   // blind pilot down to z 0.6
        }
        dp_posts();
        dp_end_stops();
        // Bjorn 2026-12-19: no retaining rails, both sides where the DuPont plugs and cables exit stay clear
    }
}
module back_body() {   // the TRAY: floor, all walls up to the joint at z_split, ledge, pockets, boss stubs below z_boss
    difference() {
        union() {
            translate([0, 0, -floor_ext]) linear_extrude(back_floor + floor_ext) outline2d();
            difference() {
                union() {
                    translate([0, 0, -floor_ext]) linear_extrude(z_split + floor_ext) difference() { outline2d(); outline2d(wall_t); }
                    joint_ledge();
                }
                for (p = wpost_pts) translate([0, 0, z_boss]) linear_extrude(40) offset(delta = fit) post2d(p);   // notch for the lid wall post
            }
            for (p = boss_pts) translate([0, 0, -floor_ext]) linear_extrude(z_boss + floor_ext) intersection() { outline2d(); translate(p) circle(d = boss_d); }   // stubs clipped to the outline (the SE / SW corners are rounded)
            back_pockets();
            if (with_guides) wire_anchors();    // v0.4s: zip tie anchors on the floor (replace the v0.4j..r bridge loops)
        }
        for (p = boss_pts) {
            translate([p[0], p[1], -1]) cylinder(d = screw_clear_d, h = z_boss + 2);
            if (bed_cbore) translate([p[0], p[1], -1]) cylinder(d = screw_cbore_d, h = screw_cbore_depth + 1);
        }
        joint_groove();
        translate([amg_x0 + amg_pwr_x, amg_y0 + amg_pwr_y, -1]) cylinder(d = pwr_hole_d, h = pwr_boss_top + 2, $fn = 48);   // v0.4o 4.0 bore for the 3.0 plunger
        // v0.4t: BOOTSEL pin hole removed (bed face under the Pico is plain floor)
        wall_cuts();
    }
}

// ============================ FRONT (CLEAR PETG, prints outer face down) ============================
// Clear plate with a through window (bezel window + 0.5 per side), chamfered outside edge, side walls, insert bosses, spine magnet pads.
// The glass ring, the left magnet lugs and the window frame live on the separate black bezel.
// bezel2d: the bezel footprint. Boss notches keep the bezel from hitting the insert bosses when it drops in.
// v0.4d: UNIFORM TRIM. The visible black frame is trim_t wide on all four sides of the window (the active area plus win_pad). The body is a rounded rectangle trim_t beyond the
// window; on the spine side it is joined by a thin rim (x glass_pocket_x1 .. bez_x1, the same footprint as before) that carries the glass locating ring, tied to the main body by two
// bridges inside the top and bottom bands. The panel border between the frame and the rim (x 120.6 .. 124.4) shows the glass and the black backer behind it (bench check).
trim_t = 6.5;                                              // limited by the lid tongue root: the recess edge must stay >= 1.8 from the case edge (window is 8.65 from the top and bottom edge)
trim_r = 3.0;
trim_x0 = win_x0 - trim_t;  trim_x1 = win_x0 + win_w + trim_t;  trim_y0 = win_y0 - trim_t;  trim_y1 = win_y0 + win_h + trim_t;
module bezel_outer2d() {
    intersection() {
        outline2d(wall_t);                                 // recess edge (this + fit) stays >= 1.8 from the case edge
        union() {
            translate([trim_x0 + trim_r, trim_y0 + trim_r]) offset(r = trim_r, $fn = 48) square([trim_x1 - trim_x0 - 2 * trim_r, trim_y1 - trim_y0 - 2 * trim_r]);
            translate([glass_pocket_x1, trim_y0]) square([bez_x1 - glass_pocket_x1, trim_y1 - trim_y0]);                 // spine side rim over the glass ring
            translate([trim_x1 - 2 * trim_r, trim_y0]) square([bez_x1 - trim_x1 + 2 * trim_r, win_y0 - trim_y0]);         // bottom bridge
            translate([trim_x1 - 2 * trim_r, win_y0 + win_h]) square([bez_x1 - trim_x1 + 2 * trim_r, trim_y1 - win_y0 - win_h]);   // top bridge
            // v0.4e: black ears under the left magnets keep the full 0.6 body, so the sealed pocket prints with a 0.8 skin on the bed (no floating lug)
            for (p = [for (q = mag_pts) if (q[0] < spine_x0) q]) intersection() { translate([lug_x0, p[1] - mag_pad_l / 2]) square([lug_x1 - lug_x0, mag_pad_l]); outline2d(bez_inset); }
        }
    }
}
module bezel2d() { difference() { bezel_outer2d(); translate([win_x0, win_y0]) square([win_w, win_h]); } }
module front() {   // the LID: flat plate with window, recess, holes, plus tongue, wall posts, bosses and spine magnet pads hanging below
    difference() {
        union() {
            translate([0, 0, z_plate_in]) linear_extrude(front_plate) outline2d();
            joint_tongue();
            for (p = wpost_pts) translate([0, 0, z_boss]) linear_extrude(z_split - z_boss + 0.01) intersection() { outline2d(); post2d(p); }
            for (p = wpost_pts) post_ribs(p);
            for (p = spine_mags()) translate([p[0], p[1], p[2] - mag_pocket_t - mag_roof]) linear_extrude(z_plate_in - (p[2] - mag_pocket_t - mag_roof) + 0.01) square([mag_pad_w, mag_pad_l], center = true);
            if (btn_style == "strip") strip_lip();
        }
        // bezel recess on the INSIDE face of the plate (open toward the back, never on the bed face)
        translate([0, 0, z_plate_in - 0.01]) linear_extrude(bez_t + 0.01) difference() { offset(delta = fit) bezel_outer2d(); for (p = wpost_pts) post_keep2d(p); }   // rev8: posts and ribs stay solid through the recess
        // viewing window cut right through the clear plate (hazy PETG must not sit in front of the screen), chamfered outside edge
        hull() {
            translate([win_x0 - win_cut_extra, win_y0 - win_cut_extra, z_plate_in - 0.02]) cube([win_w + 2 * win_cut_extra, win_h + 2 * win_cut_extra, front_plate - win_chamfer + 0.02]);
            translate([win_x0 - win_cut_extra - win_chamfer, win_y0 - win_cut_extra - win_chamfer, t_main - 0.01]) cube([win_w + 2 * (win_cut_extra + win_chamfer), win_h + 2 * (win_cut_extra + win_chamfer), 0.02]);
        }
        for (p = boss_pts) translate([p[0], p[1], z_boss - 0.01]) cylinder(d = insert_hole_d, h = insert_hole_depth + 0.01);
        for (p = spine_mags()) translate([p[0], p[1], p[2] - mag_pocket_t]) linear_extrude(mag_pocket_t) square([mag_pocket_w, mag_pocket_l], center = true);   // sealed: roof below, loaded at the print pause
        cap_holes();
        if (btn_style == "caps") cap_funnels();
    }
}

// ============================ BEZEL (BLACK PETG, prints outer face down) ============================
// 0.6 body in the recess, a ring around the glass and backer hanging down to the backer underside,
// and two lugs that carry the left cover magnets (pockets open to the inside).
module bezel() { difference() { bezel_rev7(); translate([0, 0, z_backer_bot - 1]) linear_extrude(z_plate_in + bez_t - z_backer_bot + 2) offset(delta = rev8_clear) for (p = wpost_pts) post_keep2d(p); } }   // rev8: notch around posts and ribs
module bezel_rev7() {
    difference() {
        union() {
            translate([0, 0, z_plate_in]) linear_extrude(bez_t) bezel2d();
            // glass and backer locating ring, ribbon notch cut below
            translate([0, 0, z_backer_bot]) linear_extrude(z_plate_in - z_backer_bot + 0.01) intersection() {
                // 2026-11-29 fit test (Björn): printed hole came out 110.4 wide vs cad 111.6. Keep the ring OUTSIDE
                // on the old pocket (x 10.8 to 126.4, y 3.0 to 178.0). Cut the inner hole 1.0 mm wider, all on the
                // right (x 12.8 to 125.4), and 1.0 mm taller, 0.5 top and 0.5 bottom (y 4.5 to 176.5). Left stays
                // at 12.8 so the magnet pockets (x 7.3 to 12.2) keep their 0.6 wall. Glass, window, ears, bez_x1 unchanged.
                difference() {
                    offset(delta = rim_w) pocket2d();
                    translate([glass_x0, (case_h - 172.0) / 2]) square([112.6, 172.0]);
                }
                outline2d(bez_inset);
            }
            for (p = left_mags()) translate([p[0], p[1], p[2] - mag_pocket_t - mag_roof]) linear_extrude(z_plate_in - (p[2] - mag_pocket_t - mag_roof))
                intersection() { translate([lug_x0 - p[0], -mag_pad_l / 2]) square([lug_x1 - lug_x0, mag_pad_l]); translate([-p[0], -p[1]]) outline2d(bez_inset); }
        }
        // ribbon slot through the ring and the lower body
        translate([glass_pocket_x1 - 1, ribbon_cy - ribbon_slot_w / 2, z_backer_bot - 1]) cube([rim_w + 3, ribbon_slot_w, z_plate_in - z_backer_bot + 1]);
        for (p = left_mags()) translate([p[0], p[1], p[2] - mag_pocket_t]) linear_extrude(mag_pocket_t) square([mag_pocket_w, mag_pocket_l], center = true);   // sealed
    }
}

// ============================ BACKER (BLACK PETG, flat) ============================
module backer2d() {
    difference() {
        translate([glass_x0 + glass_ox + backer_inset, glass_y0 + glass_oy + backer_inset]) square([glass_w - 2 * backer_inset, glass_h - 2 * backer_inset]);
        translate([glass_x0 + glass_ox + glass_w - bk_notch_d, ribbon_cy - bk_notch_w / 2]) square([bk_notch_d + 1, bk_notch_w]);
    }
}
module backer() { translate([0, 0, z_backer_bot]) linear_extrude(backer_t) backer2d(); }

// ============================ SCREEN PAD (BLACK TPU, flat) ============================
// Fills the foam gap between backer and glass: perimeter frame plus an open line grid, so it cushions instead of being solid.
pad_t = foam_t;  pad_inset = 0.3;  pad_frame = 4;  pad_line = 1.2;  pad_pitch = 8;
module pad2d() { offset(delta = -pad_inset) backer2d(); }     // keeps clear of the ribbon notch (notch grows by pad_inset)
module screen_pad2d() {
    bx0 = glass_x0 + glass_ox + backer_inset + pad_inset + pad_frame;  bx1 = glass_x0 + glass_ox + glass_w - backer_inset - pad_inset - pad_frame;
    by0 = glass_y0 + glass_oy + backer_inset + pad_inset + pad_frame;  by1 = glass_y0 + glass_oy + glass_h - backer_inset - pad_inset - pad_frame;
    nx = round((bx1 - bx0) / pad_pitch);  ny = round((by1 - by0) / pad_pitch);
    union() {
        difference() { pad2d(); offset(delta = -pad_frame) pad2d(); }
        intersection() {
            pad2d();
            union() {
                for (i = [1 : nx - 1]) translate([bx0 + i * (bx1 - bx0) / nx - pad_line / 2, by0 - 1]) square([pad_line, by1 - by0 + 2]);
                for (j = [1 : ny - 1]) translate([bx0 - 1, by0 + j * (by1 - by0) / ny - pad_line / 2]) square([bx1 - bx0 + 2, pad_line]);
            }
        }
    }
}
module screen_pad() { translate([0, 0, z_backer_top]) linear_extrude(pad_t) screen_pad2d(); }

module cap_holes() {
    for (y = btn_y) translate([btn_x, y, z_plate_in - 1]) linear_extrude(10) offset(delta = cap_clear) rr2d_c(cap_w, cap_h, cap_r);
}
// conical funnel on the INSIDE face of the front around each cap hole: matches the cap cone with cap_fun_gap, also the up-stop of the cap
module cap_funnels() {
    z_apex = cap_z0 + cap_flange_t + cap_flange_extra + cap_fun_gap;     // funnel cone height at the cap wall (12.6)
    d0 = z_apex - z_plate_in;                                            // funnel mouth offset at the front underside (0.8)
    for (y = btn_y) translate([btn_x, y, 0]) hull() {
        translate([0, 0, z_plate_in - 0.02]) linear_extrude(0.001) offset(r = d0 + 0.02, $fn = 48) rr2d_c(cap_w, cap_h, cap_r);
        translate([0, 0, z_apex - cap_clear]) linear_extrude(0.001) offset(r = cap_clear, $fn = 48) rr2d_c(cap_w, cap_h, cap_r);
    }
}
module rr2d_c(w, h, r) { translate([-w / 2, -h / 2]) rr2d(w, h, r); }

// ============================ BUTTON CAPS (print flange down) ============================
stem_w = cap_w + 2 * cap_grow;  stem_h = cap_h + 2 * cap_grow;  stem_r = cap_r + cap_grow;   // caps v2: cap stem and face outline (lid holes still use cap_w / cap_h)
cap_top = t_spine + cap_protrude - cap_z0 + cap_taller;   // 2.4 (caps v2, was 2.0), face height above the cap underside (v0.4c: 14.0 - 11.8)
cap_inlay_t = 0.4;  sym_line = 1.2;  sym_margin = 0.6;           // 0.4 = 2 layers of 0.2. Caps: icon + 0.8 edge ring, second colour, on top. Strip still uses this as the symbol thickness.
cap_rim_w = 0.8;                          // edge ring width on the cap face
// v0.2e dish kept in the file, not used on the caps. 2026-11-29 (Björn): no dish. Face field is body colour, 0.4 below the icon and the ring.
cap_dish_d = 0.3;
cap_dish_a = cap_w / 2 - 0.8;  cap_dish_b = cap_h / 2 - 0.8;
cap_dish_C = 3.0;
function dish_rho() = sqrt(2 * cap_dish_C * cap_dish_d - cap_dish_d * cap_dish_d) / cap_dish_C;
module cap_dish() { translate([0, 0, cap_top - cap_dish_d + cap_dish_C]) scale([cap_dish_a / dish_rho(), cap_dish_b / dish_rho(), cap_dish_C]) sphere(r = 1, $fn = 64); }
module cap_body_solid() {  // local origin: centre, flange underside at z=0
    linear_extrude(cap_flange_t) rr2d_c(cap_w + 2 * cap_flange_extra, cap_h + 2 * cap_flange_extra, cap_r + cap_flange_extra);   // flange, vertical edge
    hull() {   // cone from the flange edge up to the stem (45 degrees when cap_grow = 0). Self-supporting when printed flange down.
        translate([0, 0, cap_flange_t - 0.001]) linear_extrude(0.001) rr2d_c(cap_w + 2 * cap_flange_extra, cap_h + 2 * cap_flange_extra, cap_r + cap_flange_extra);
        translate([0, 0, cap_flange_t + cap_flange_extra]) linear_extrude(0.001) rr2d_c(stem_w, stem_h, stem_r);
    }
    linear_extrude(cap_top - cap_inlay_t) rr2d_c(stem_w, stem_h, stem_r);   // stem, stops where the icon + ring start (caps v2: 2.0, was 1.6)
}
// symbols in the cap-face frame: X right, Y up as seen from the front (reader in portrait, spine on the right)
module stroke(a, b) { hull() { translate(a) circle(d = sym_line, $fn = 24); translate(b) circle(d = sym_line, $fn = 24); } }
sym_ch_h = 3.4;  sym_ch_d = 3.2;                                   // chevron half-height and depth (centre line)
sym_bar_w = 6.4;  sym_bar_pitch = 2.8;                              // menu bars
sym_house_w = 6.4;  sym_house_wall = 3.8;  sym_house_roof = 3.4;  sym_door_w = 1.6;  sym_door_h = 2.6;   // home
module cap_symbol2d(i) {
    if (i == 0) { stroke([sym_ch_d / 2, sym_ch_h], [-sym_ch_d / 2, 0]); stroke([-sym_ch_d / 2, 0], [sym_ch_d / 2, -sym_ch_h]); }        // '<' prev
    else if (i == 1) { stroke([-sym_ch_d / 2, sym_ch_h], [sym_ch_d / 2, 0]); stroke([sym_ch_d / 2, 0], [-sym_ch_d / 2, -sym_ch_h]); }  // '>' next
    else if (i == 2) { for (k = [-1, 0, 1]) translate([-sym_bar_w / 2, k * sym_bar_pitch - sym_line / 2]) square([sym_bar_w, sym_line]); }   // menu
    else {  // home, solid house with a door
        yb = -(sym_house_wall + sym_house_roof) / 2;
        difference() {
            polygon([[-sym_house_w / 2, yb], [sym_house_w / 2, yb], [sym_house_w / 2, yb + sym_house_wall], [0, yb + sym_house_wall + sym_house_roof], [-sym_house_w / 2, yb + sym_house_wall]]);
            translate([-sym_door_w / 2, yb - 0.01]) square([sym_door_w, sym_door_h + 0.01]);
        }
    }
}
module cap_edge_ring2d() {
    difference() {
        rr2d_c(stem_w, stem_h, stem_r);
        offset(delta = -cap_rim_w) rr2d_c(stem_w, stem_h, stem_r);
    }
}
module cap_accent2d(i) { cap_edge_ring2d(); cap_symbol2d(i); }
module cap_white(i, top = cap_top) { translate([0, 0, top - cap_inlay_t]) linear_extrude(cap_inlay_t) cap_symbol2d(i); }   // TPU strip symbol only
module cap_accent(i, top = cap_top) { translate([0, 0, top - cap_inlay_t]) linear_extrude(cap_inlay_t) cap_accent2d(i); }   // caps: icon + edge ring, second colour
module cap_body() { cap_body_solid(); }   // no dish, no symbol cut. Body colour to the colour swap (caps v2: 2.0, was 1.6)
module cap_black(i) { cap_body(); }
module cap(i = 0) { union() { cap_black(i); cap_accent(i); } }   // whole cap. Colour split: cap_black = body, cap_accent = icon + ring (export name still caps_white)

// ============================ BATTERY INSERT (white or black PETG) ============================
module battery_insert() {   // world position, sits on the back floor
    translate([ins_x0, ins_y0, back_floor]) difference() {
        cube([ins_w, ins_l, ins_h]);
        translate([ins_wall, ins_wall, ins_floor]) cube([ins_in_w, ins_in_l, ins_in_h + 1]);
        // lead slot in the top (PCM) wall, from 1.2 above the floor to the rim
        translate([lead_x - ins_x0 - lead_slot_w / 2, ins_l - ins_wall - 0.5, ins_floor + 1.2]) cube([lead_slot_w, ins_wall + 1, ins_h]);
        // v0.4c: notch in the west wall for the reed post (post east face x 10.65 is inside the wall)
        translate([-1, reed_pt[1] - ins_y0 - reed_post_l / 2 - 0.2, ins_floor]) cube([ins_wall + 1.01, reed_post_l + 0.4, ins_h]);
        translate([-1, reed_pt[1] - ins_y0 - reed_post_l / 2 - 0.2, -1]) cube([reed_pt[0] + reed_post_w / 2 + 0.2 - ins_x0 + 1, reed_post_l + 0.4, ins_h]);   // and through the floor strip under the post foot
        // pull-tape slot in the floor and a finger notch in the bottom wall
        translate([ins_w / 2 - pull_slot_w / 2, ins_wall + 0.6, -1]) cube([pull_slot_w, pull_slot_l, ins_floor + 2]);
        translate([ins_w / 2 - 8, -0.5, ins_floor + 3]) cube([16, ins_wall + 1, ins_h]);
    }
}

// ============================ GHOST COMPONENTS ============================
module comp_glass() { box(glass_x0 + glass_ox, glass_y0 + glass_oy, glass_z0, glass_w, glass_h, glass_t); }
module comp_ribbon() {
    cx = glass_x0 + glass_ox + glass_w;
    translate([0, ribbon_cy + ribbon_w / 2, 0]) rotate([90, 0, 0]) linear_extrude(ribbon_w) {
        intersection() {
            translate([cx, ribbon_z - bend_rc]) difference() { circle(r = bend_rc + ribbon_t / 2); circle(r = bend_rc - ribbon_t / 2); }
            translate([cx, 0]) square([20, 40]);
        }
        translate([hat_x1, ribbon_z - 2 * bend_rc - ribbon_t / 2]) square([cx - hat_x1, ribbon_t]);
    }
}
module comp_hat() {   // v0.4l: upside down, PCB on the posts, JST / FPC / switches under it, header on top
    difference() {
        box(hat_x0, hat_y0, hat_pcb_z0, hat_w, hat_l, hat_pcb_t);
        for (hx = [hat_hole_side, hat_w - hat_hole_side], hy = [hat_hole_end, hat_l - hat_hole_end])
            translate([hat_x0 + hx, hat_y0 + hy, 0]) cylinder(d = hat_hole_d, h = 20);
    }
    box(hat_x0 + hat_w / 2 - hat_hdr_w / 2, hat_y0 + (hat_l - hat_hdr_l) / 2, hat_pcb_top, hat_hdr_w, hat_hdr_l, hat_hdr_h);   // header (across position ASSUMED centred)
    box(hat_x0 + 0.6, hat_jst_cy - hat_jst_w / 2, back_floor, hat_jst_d, hat_jst_w, hat_jst_h);                                      // JST with the plug in, rests on the floor
    box(hat_x1 - hat_fpc_d, hat_y0 + hat_fpc_v[0], hat_pcb_z0 - hat_fpc_h, hat_fpc_d, hat_fpc_v[1] - hat_fpc_v[0], hat_fpc_h);     // FPC connector
    for (z = hat_sw_v) box(hat_x1 - hat_sw_u[1], hat_y0 + z[0], hat_pcb_z0 - hat_sw_h, hat_sw_u[1] - hat_sw_u[0], z[1] - z[0], hat_sw_h);   // slide switches
}
module comp_cell() { box(ins_x0 + ins_wall + (ins_in_w - cell_w) / 2, ins_y1 - ins_wall - 0.3 - cell_l, back_floor + ins_floor, cell_w, cell_l, cell_t); }
module comp_amigo() {
    difference() {
        union() {
            box(amg_x0, amg_y0, amg_pcb_z0, amg_w, amg_l, amg_pcb);
            for (jx = [amg_bat_x, amg_dev_x]) box(amg_x0 + jx - 3.0, amg_y0 - 1.0, back_floor, 6, 6, amg_pcb_z0 - back_floor);
            ycut(amg_x0 + amg_usb_x, usb_z, 9, 3.2, amg_y1 + amg_usb_protrude, 6 + amg_usb_protrude);   // USB-C shell is a stadium
            box(amg_x0 + amg_pwr_x - pwr_btn_w / 2, amg_y0 + amg_pwr_y - pwr_btn_l / 2, amg_pcb_z0 - pwr_btn_h, pwr_btn_w, pwr_btn_l, pwr_btn_h);   // v0.4o housing 3.3 x 4.2 (height ASSUMED 2.0)
        }
        for (p = amg_holes()) translate([amg_x0 + p[0], amg_y0 + p[1], 0]) cylinder(d = amg_hole_d, h = 20);
    }
}
module comp_max() {
    // v0.4p: PCB on the panel rails (z 2.2), turned 90 deg: 25.53 along X, 20.26 along Y, both PH plugs on the north edge (0.97 overhang)
    difference() {
        box(mx_x0, mx_y0, mx_pcb_z0, mx_pcb_y, mx_pcb_x, 1.6);
        for (p = [[2.54, 2.54], [mx_pcb_y - 2.54, 2.54], [2.54, mx_pcb_x - 2.54], [mx_pcb_y - 2.54, mx_pcb_x - 2.54]]) translate([mx_x0 + p[0], mx_y0 + p[1], 0]) cylinder(d = 2.2, h = 20);
    }
    box(mx_x0 + 6.0, mx_y1 - 11.3, mx_pcb_top, mx_pcb_y - 12, 6.3, 3.0);
    for (px = [mx_plugA_x, mx_plugB_x]) mx_plug(px);
}
module mx_plug(px) { box(px - mx_plug_w / 2, mx_y1 - 3.0, mx_pcb_z0, mx_plug_w, 3.0 + mx_plug_over, mx_h); }
module comp_pico() { pico_rot() comp_pico_b(); }
module comp_pico_b() {
    // v0.4b flipped: PCB at z 4.5..5.5 on the posts, parts hang toward the back floor, pad face (z 5.5) looks into the cavity
    difference() {
        box(pico_x0, pico_y0, pico_pcb_z0, pico_w, pico_l, pico_pcb);
        for (hx = [-1, 1], hy = [pico_hole_edge, pico_hole_edge + pico_hole_pitch_y])
            translate([pico_x0 + pico_w / 2 + hx * pico_hole_pitch_x / 2, pico_y0 + hy, 0]) cylinder(d = pico_hole_d, h = 20);
    }
    // low parts (chip, flash, BOOTSEL, passives) 1.5 deep, RF can 3.0 deep (u 4.1..16.5, v 32.9..43.4), USB shell 2.6 deep
    box(pico_x0 + 2, pico_y0 + 5, pico_pcb_z0 - 1.5, pico_w - 4, pico_l - 9, 1.5);
    box(pico_x0 + 4.1, pico_y0 + 32.9, pico_pcb_z0 - pico_parts_h, 12.4, 10.5, pico_parts_h);
    box(pico_x0 + pico_w / 2 - 4, pico_y0 - pico_usb_over, pico_pcb_z0 - 2.6, 8, pico_usb_over + 5, 2.6);
}
module comp_sd() {   // v0.4n real board: PCB with the NW notch, socket on top (footprint from the photo, height ASSUMED), pin pads + solder joints
    translate([sd_x0, sd_y0, 0]) {
        difference() { box(0, 0, sd_seat, sd_l, sd_w, sd_pcb); box(-1, sd_notch_y, sd_seat - 1, sd_notch_x + 1, 10, 5); }
        box(sd_sock[0], sd_sock[1], sd_top, sd_sock[2], sd_sock[3], sd_sock_h);
        for (x = sd_pin_x, y = sd_pin_y) translate([x, y, sd_seat - 0.7]) cylinder(d = 1.7, h = sd_pcb + 1.0, $fn = 16);   // 0.7 under, 0.3 joint over
    }
    box(sd_x0 - sd_card_out, sd_card_y - 5.5, sd_slot_z - 0.5, sd_card_out + 1, 11, 1.0);   // card, tip 2.5 out of the socket
}
module comp_mags() { for (p = mag_pts) translate([p[0] - mag_w / 2, p[1] - mag_l / 2, p[2] - mag_t]) cube([mag_w, mag_l, mag_t]); }
module comp_tact(y) { box(btn_x - tact / 2, y - tact / 2, z_tact_bottom, tact, tact, tact_body_h); translate([btn_x, y, z_tact_bottom + tact_body_h]) cylinder(d = 3.5, h = tact_plunger); }
module comp_reed() {
    translate([reed_pt[0], reed_pt[1] - reed_glass_l / 2, reed_post_top - reed_pocket_d + reed_glass_d / 2]) rotate([-90, 0, 0]) cylinder(d = reed_glass_d, h = reed_glass_l, $fn = 24);
    for (sy = [0, 1]) translate([reed_pt[0], reed_pt[1] + (sy ? reed_glass_l / 2 : -reed_glass_l / 2 - reed_chan_l), reed_post_top - reed_pocket_d + reed_glass_d / 2 - 0.25]) cube([0.5, reed_chan_l, 0.5]);
}
module comp_hall() { comp_reed(); }
function plen(p) = len(p) < 2 ? 0 : norm(p[0] - p[1]) + plen([for (i = [1 : len(p) - 1]) p[i]]);
module components_solid() {
    comp_glass(); comp_ribbon(); comp_hat(); comp_cell(); comp_amigo(); comp_max(); comp_pico(); comp_sd();
    for (y = btn_y) comp_tact(y);
    comp_hall(); comp_mags();
}
module ghosts(a = 0.45) {
    color([0.55, 0.55, 0.5]) difference() { comp_glass(); translate([glass_x0 + glass_ox + 1.2, glass_y0 + glass_oy + 1.2, glass_z0 - 1]) cube([glass_w - 2.4, glass_h - 2.4, glass_t + 2]); }   // frame only, so the parts behind stay visible
    color([1, 0.5, 0, 0.8]) comp_ribbon();
    color([0, 0.6, 0.2, a + 0.15]) comp_hat();
    color([0.9, 0.8, 0.1, a + 0.15]) comp_cell();
    color([0.9, 0.1, 0.2, a + 0.15]) comp_amigo();
    color([0, 0.6, 0.7, a + 0.15]) comp_max();
    color([0.1, 0.5, 0.1, a + 0.15]) comp_pico();
    color([0.2, 0.3, 0.9, a + 0.15]) comp_sd();
    color([0.7, 0.7, 0.7, 0.9]) for (y = btn_y) comp_tact(y);
    color([0.4, 0.2, 0.6, 0.9]) comp_hall();
    color([0.3, 0.3, 0.35, 0.9]) comp_mags();
    color([0.9, 0.2, 0.2, 0.9]) comp_plugs();
    color([1, 0.55, 0.1, 0.95]) comp_harness();
}

// ============================ 13. HARNESS (v0.4b DRAFT) ============================
// Every wire is a 3D waypoint polyline (mm, case coordinates). Routed length = polyline length; the cut length adds the per wire slack in field 9.
// Wires are drawn at their real diameter. clash_test checks wires against parts, tools/wirecheck.py checks wire against wire.
// Signal wires 30 AWG silicone (OD ~0.9), power wires 26 AWG silicone (OD ~1.4), HAT cable wires (stock Waveshare 8 wire cable, ASSUMED OD 1.0),
// battery power path leads 24 AWG silicone (OD ~1.7, ASSUMED).  ASSUMED items are flagged in docs/harness.md.
h_slack = 15;  h_cab_loop = 20;  h_sig_d = 0.9;  h_pwr_d = 1.4;  h_cab_d = 1.0;  h_pl_d = 1.7;
function px_b(pin) = pin <= 20 ? pico_x0 + 1.0 : pico_x0 + pico_w - 1.0;                                   // pad tip, 1.0 in from the board edge; flipped board: pins 1..20 on the -X wall
function py_b(pin) = pico_y0 + (pin <= 20 ? 1.37 + 2.54 * (pin - 1) : 49.63 - 2.54 * (pin - 21));        // castellation pitch 2.54, pin 1 is 1.37 from the USB end; pin n and 41-n share y
pico_zp = pico_pcb_top + h_sig_d / 2;  pico_zpw = pico_pcb_top + h_pwr_d / 2;                            // 5.95 / 6.2: wire centre on the pad face
pico_zc = 6.85;  h_jog = 1.27;                                                                           // over-board crossing level (top 7.3, 1.35 under the backer) and the half pitch row offset
function px(pin) = pico_rp([px_b(pin), py_b(pin)])[0];   // v0.4t: world pad position (board turned, USB up)
function py(pin) = pico_rp([px_b(pin), py_b(pin)])[1];
function pp(pin, z = 6.0) = [px(pin), py(pin), z];
function lastp(p) = p[len(p) - 1];
hat_conn_x = hat_x0 + 0.05;                                                                                // v0.4l: JST plug rear under the board on the -X edge (opposite the FPC), pin 1 at the lowest y
hat_jst_z = back_floor + hat_jst_h / 2;                                                                    // 2.6, cable height at the plug rear
function hat_conn_y(i) = hat_y0 + hat_conn_from_end - 5.0 + 1.25 * i;
// v0.4n microSD: wires land on the real header pads (sd_pin), end 0.45 over the 0.3 solder joint. N row wires come north up the east
// lanes (x 63.4 / 66 / 67), turn west at their own row y over the east wall (top 5.0), and drop onto the pad. Rows nest (a pad further
// west has a row further from the pin row) so no run crosses another drop in plan: CLK on the pin row, MOSI / CS north of it (CS over
// the N wall slot), MISO / 3V3 south of it (3V3 at z 7.95 over the socket). GND runs west south of the S wall and enters through its slot.
sd_ze = sd_top + 0.3 + 0.5;                                                                                // 4.6, wire centre on the pad
function sd_w(pin, xl, zl, n, yr, z0 = 5.95) = let(p = sd_pin(n))
    concat([pp(pin, z0), [xl, py(pin), zl], [xl, yr, zl], [p[0], yr, zl]], abs(yr - p[1]) > 0.01 ? [[p[0], p[1], zl]] : [], [[p[0], p[1], sd_ze]]);
sd_gnd_y = sd_y0 - sd_fit - sd_wall - 0.75;                                                               // 61.65, GND run south of the S wall
function lane(k) = [72.8 + 1.1 * (k % 5), 1.7 + 1.1 * floor(k / 5)];   // v0.4k: 0.4 west (HAT pocket wall grew 0.3 toward the loom)                                       // loom lane north of the Pico between the insert and the HAT pocket (x, z)
// lane assignment, in this order: H01..H09, G01..G05, V03 (found with tools/lane_opt.py, checked by tools/wirecheck.py)
LK = [12, 16, 10, 11, 19, 7, 6, 5, 14, 4, 1, 9, 2, 0, 8];   // lane per wire H01..H09, G01..G05, V03 (tuned with tools/lane_opt.py)
function dropz(s, z) = concat(len(s) > 1 ? [for (i = [0 : len(s) - 2]) s[i]] : [], [[lastp(s)[0], lastp(s)[1], z]]);
function via_lane(s, k, yd, tail) = let(L = lane(k), s2 = dropz(s, L[1])) concat(s2, [[L[0], lastp(s2)[1], L[1]], [L[0], yd, L[1]]], tail);
function rev(p) = [for (i = [len(p) - 1 : -1 : 0]) p[i]];
// +X pad (pins 21..40) straight out through the comb slot, down outside the wall
function xd(pin, z = 6.0) = [pp(pin, z), [59.5, py(pin), z], [59.5, py(pin), 2.70]];
// -X pad (pins 1..20) over the board at z 6.85 on the row half a pitch below the pad, out through the +X comb slot, down outside the wall
function xc(pin) = [pp(pin), [38.0, py(pin) - h_jog, pico_zc], [59.5, py(pin) - h_jog, pico_zc], [59.5, py(pin) - h_jog, 2.70]];
// -X pad straight west into the corridor
function wm(pin) = [pp(pin), [34.4, py(pin), pico_zp], [33.65, py(pin), pico_zp], [33.65, py(pin), 1.75]];
// north wraps: pads at the antenna end (pins 19, 20) must not cross the 14 x 9 antenna keep-out (y 46..55), so they go round the north end of the pocket
function wn_e(pin, xw, row, xd_) = [pp(pin), [xw, py(pin), pico_zp], [xw, py(pin), pico_zc], [xw, row, pico_zc], [xd_, row, pico_zc], [xd_, row, 2.70]];
// v0.4k gauge: pads on the west edge (x 73.94), wire k rides its loom lane north to y g_ry(k), rises to g_cz(k), steps to the
// column x g_cx (between the pads and the parts), runs north at that height, then west onto its pad. Stacked in z, no crossings.
g_cx = mx_x0 + 2.6;                                  // v0.4p: column over the SW fence leg (top 4.4), west of the turned south hook (x 76.17)
function g_ry(k) = mx_in_y0 - 1.8 - (k - 1) * 1.2;
function g_cz(k) = 4.85 + (k - 1) * 1.0;   // v0.4p 4.85 .. 8.85 centres (wire bottom 4.43 over the fence top 4.4), over the PCB top 3.8 and the hook tops 4.8
function g_w(start, lk, k) = let(L = lane(lk), s2 = dropz(start, L[1]))
    concat(s2, [[L[0], lastp(s2)[1], L[1]], [L[0], g_ry(k), L[1]], [L[0], g_ry(k), g_cz(k)], [g_cx, g_ry(k), g_cz(k)], [g_cx, mx_pad_y(k), g_cz(k)], [mx_pad_x(), mx_pad_y(k), g_cz(k)], [mx_pad_x(), mx_pad_y(k), mx_pcb_top + 0.5]]);
function hat_tail(i, lk) = [[lane(lk)[0], hat_conn_y(i), 7.36], [hat_x0 - hat_fit_x - pocket_wall / 2, hat_conn_y(i), 7.36], [hat_x0 - hat_fit_x - pocket_wall / 2, hat_conn_y(i), hat_jst_z], [hat_conn_x, hat_conn_y(i), hat_jst_z]];   // v0.4l: rise up the lane over the loom, drop inside the JST slot, into the plug rear under the board
h_node = [62.4, 12.7, 2.2];                                                                                // 3V3 splice just outside the +X wall, south of every lane exit
// buttons: legs on the -Y (signal) and +Y (GND) faces of each tact, wires lie in the 3.0 wide pillar slot at z 6.25
btn_zs = z_pillar_top - pillar_seat + 0.55;  btn_zj = btn_zs + 1.1;                                             // v0.4c: wire height in the pillar slot (7.25) and the jumper hop (8.35), slot floor 6.7
btn_xs = [124.4, 126.4, 127.4, 128.4];  btn_gx = 125.4;                                                    // v0.4c WEST lanes (between the ribbon bend / glass edge and the pillars, z 1.75). Turn-off order west to east: S0, GND, S1, S2, S3, 1.0 pitch. The old east strip is gone
btn_yt = [47.75, 43.47, 40.93, 38.39];  btn_gyt = 46.01;                                                   // trunk rows in the free band under the HAT pocket (v0.4: y 8..12 under the loom). Rows are on the half pitch between the loom rows
btn_zt = 1.75;  btn_zh = 2.9;                                                                 // v0.4c: the west lanes put the end runs OVER the neighbouring risers (hop to z 2.9, gap 1.15 for OD 0.9)
                                                                                              // floor level on the east side
function btn_trunk(y, xj, zj) = [[xj, y, zj], [69.8, y, zj], [71.7, y, 6.15], [79.3, y, 6.15], [80.8, y, btn_zt]];   // over the loom lanes (top 5.45 with the 4th layer at z 5.0) at z 6.15
function btn_end(i, y) = [[btn_xs[i], y, btn_zt], [btn_xs[i], btn_y[i] - 6, btn_zt], [btn_xs[i], btn_y[i] - 6, btn_zh], [132.9, btn_y[i] - 6, btn_zh], [132.9, btn_y[i] - 4.5, btn_zs], [132.9, btn_y[i] - 3.5, btn_zs]];
function btn_jump(i) = [[133.4, btn_y[i] + 3.5, btn_zs], [133.4, btn_y[i] + 6.2, btn_zs], [128.8, btn_y[i] + 6.2, btn_zs], [128.8, btn_y[i + 1] + 4.8, btn_zs], [128.8, btn_y[i + 1] + 4.8, btn_zj], [134.5, btn_y[i + 1] + 4.8, btn_zj], [134.5, btn_y[i + 1] + 4.8, btn_zs], [134.5, btn_y[i + 1] + 3.5, btn_zs]];   // west of the tact pockets (the east side is the pillar wall, x<=137.5). Leave at x 133.4, arrive at x 134.5 over the next departure vertical (row z 7.35, 1.1 clear), 1.4 between rows
// reed (GP7 and GND) from the lead channels, via the 1.0 mm pinch beside the left boss, the west corridor and the Pico bridge
reed_zl = reed_post_top - 0.55;                    // lead height above the glass, 8.8 in v0.4b
reed_s = [reed_pt[0], reed_pt[1] - 10.8, reed_zl];  reed_n = [reed_pt[0], reed_pt[1] + 10.8, reed_zl];
reed_lane = 6.3;                                   // v0.4c: R02 passes WEST of the reed post, between the left wall (inner 5.7) and the post (6.85)
reed_common = [[8.6, reed_pt[1] - 16.0, 4.2], [8.6, 57.0, 1.75], [33.65, 57.0, 1.75]];   // v0.4h: drop in z just south of the post, then the old run to y 57 (the old y 89 / y 84 waypoints would now sit north of the south lead)
// USB-present sense (v0.4 draft): Amigo 5V pad -> 100k / 100k divider -> GP6 (pin 9, firmware assigned). The divider sits at the Amigo end so no 5 V runs in the loom.
// Divider body: two 100k 0603 in series, 3 mm heat shrink, 12 mm long, three pigtails (IN, OUT = centre tap, GND), lying loose on the floor of the Amigo pocket (glue or Kapton, no extra pocket).
// Amigo 5V and GND pads (through hole, soldered from the component side) are ASSUMED at 2.54 pitch near the JST end, west edge.
div_x = amg_x0 + amg_mx(1.6);  div_y0 = 154.5;  div_l = 12;  div_d = 3.2;  div_z = 3.0;   // v0.4k: div_x mirrored to the east side
amg_5v = [amg_x0 + amg_mx(3.8), amg_y0 + 7.2];  amg_gnd_s = [amg_x0 + amg_mx(3.8), amg_y0 + 9.74];   // v0.4k mirrored
module divider_body() { translate([div_x, div_y0, div_z]) rotate([-90, 0, 0]) cylinder(d = div_d, h = div_l, $fn = 16); }
dev_x = amg_x0 + amg_dev_x;                                                                                // v0.4k mirrored: 105.8, DEVICE JST PH2 socket centre
// battery power path: 24 AWG red / black pairs, JST PH2.0 2 pin plugs. Red over black (stacked in z) in the corridors, side by side (2.0 pitch) at the plugs.
pl_len = 2.5;                                                                                              // mated PH plug past the Amigo BAT socket mouth (ASSUMED)
bat_x = amg_x0 + amg_bat_x;  bat_rear_y = amg_y0 - 1.0 - pl_len;                                           // v0.4k mirrored BAT x 114.8, plug rear y 139.3
// v0.4p: plug cables leave the north plug rears (y mx_pr_n) at z pl_z; L03 / L04 step east into the old lane columns (under the l_lane_s shelf)
pl_z = 6.2;  pl_row_z = 7.4;                     // lane height, and the row height south of the Amigo (over P02 / P03)
lx_in = 94.725;  lx_out = 96.725;                 // lane columns, unchanged from v0.4o (l_lane_s shelf)
pl_ya = 177.7;                                    // cell corridor north of the insert (176.4) and south of the wall (179)
row_r = bat_rear_y - 1.1;  row_b = bat_rear_y - 3.3;   // L03 / L04 rows 138.2 / 136.0
// v0.4p: drop at xd (west of the l_cell bridge leg, x 80), then step east onto the pin; red steps north of black so they never meet
function pl_cell(red) = let(z = red ? 7.6 : 5.6, xp = mx_plugA_x + (red ? 1 : -1), xd = xp - 1.1, yj = red ? mx_pr_n + 4.4 : mx_pr_n + 2.8)
    [[lead_x, ins_y1 - 0.45, z], [lead_x, pl_ya, z], [xd, pl_ya, z], [xd, yj, z], [xp, yj, z], [xp, mx_pr_n + 1.0, pl_z], [xp, mx_pr_n, pl_z]];
// v0.4p: plug B pins are black (west) / red (east), the BAT socket wants red west: the pair turns east (red inner, black outer),
// then swaps columns once over the gauge east strip (red over black, 1.8 apart in z), then runs on as in v0.4o
pl_xs = mx_y0 + 13.4;   // swap point y
function pl_amg(red) = let(xl = red ? lx_out : lx_in, xu = red ? lx_in : lx_out, xp = mx_plugB_x + (red ? 1 : -1), yp = mx_pr_n + (red ? 1.5 : 3.5),
        zx = red ? 8.0 : pl_z, yr = red ? row_r : row_b, xb = red ? bat_x - 1 : bat_x + 1)
    [[xp, mx_pr_n, pl_z], [xp, yp, pl_z], [xu, yp, pl_z], [xu, pl_xs + 2, pl_z], [xu, pl_xs + 1, zx], [xl, pl_xs - 1, zx], [xl, pl_xs - 2, pl_z], [xl, yr + 2.0, pl_z], [xl, yr, pl_row_z], [xb, yr, pl_row_z], [xb, bat_rear_y - h_pl_d / 2, 4.2]];
module comp_plugs() {
    box(bat_x - 3, bat_rear_y, back_floor, 6, pl_len, amg_pcb_z0 - back_floor);                         // PH plug on the Amigo BAT socket (gauge plugs are in comp_max)
}

hc = [ for (i = [0 : 14]) lane(LK[i]) ];   // unused helper kept for echo
V3_row = 132.5;   // v0.4k: V03 runs west along y 132.5 (south of the Amigo, north of the HAT pocket)
V3_x = amg_x0 + 17.4;   // v0.4p: 120.6, follows the Amigo (+2), V03 southbound inside the pocket between the BAT socket and the SE post
P_row2 = 138.0;  P_row3 = 136.3;   // P02 / P03 rows west to the mirrored DEVICE socket
p2x = 139.6;  p3x = 138.8;      // v0.4c: P02 / P03 climb the east strip (wall inner 140.4, pillars 137.5); different z (1.9 / 3.5) so 0.8 apart is fine
y9 = py(9) - h_jog;

function idx_of(id) = [for (i = [0 : len(harness) - 1]) if (harness[i][0] == id) i][0];
harness = [
 // id, group, from, to, signal, awg, colour, od, waypoints, slack (cut = routed + slack)
 ["P01", "power", "Pico pin 36 3V3(OUT)", "3V3 node (splice, outside +X wall)", "3V3 trunk", "26", "red", h_pwr_d, [pp(36, 7.2), [60.4, py(36), 7.2], h_node], h_slack],
 ["P02", "power", "Pico pin 39 VSYS", "Amigo DEVICE plug, pin + (ASSUMED)", "VSYS", "26", "red", h_pwr_d, concat(xd(39, pico_zpw), [[60.4, 5.4, 1.9], [p2x, 5.4, 1.9], [p2x, P_row2, 1.9], [dev_x + 1, P_row2, 2.4], [dev_x + 1, amg_y0 - 1.8, 2.9]]), h_slack],
 ["P03", "power", "Pico pin 38 GND", "Amigo DEVICE plug, pin - (ASSUMED)", "GND", "26", "black", h_pwr_d, concat([pp(38, pico_zpw), [59.5, py(38), pico_zpw], [59.5, py(38), 3.5], [62.0, py(38), 3.5], [62.0, 7.0, 3.5]], [ [p3x, 7.0, 3.5], [p3x, P_row3, 3.5], [dev_x - 1, P_row3, 2.6], [dev_x - 1, amg_y0 - 1.8, 2.9]]), h_slack],
 // e-paper HAT: stock Waveshare 8 wire cable (20 cm), plug stays on the HAT, wires cut to length and soldered to the bare Pico pads (VCC GND DIN CLK CS DC RST BUSY)
 ["H01", "epaper", "Pico pin 36 3V3(OUT) (pad shared with P01)", "HAT VCC (cable grey)", "VCC 3V3", "stock", "grey", h_cab_d, via_lane(xd(36), LK[0], hat_conn_y(0), hat_tail(0, LK[0])), h_cab_loop],
 ["H02", "epaper", "Pico pin 28 GND", "HAT GND (cable brown)", "GND", "stock", "brown", h_cab_d, via_lane(xd(28), LK[1], hat_conn_y(1), hat_tail(1, LK[1])), h_cab_loop],
 ["H03", "epaper", "Pico pin 15 GP11", "HAT DIN (cable blue)", "SPI1 MOSI", "stock", "blue", h_cab_d, via_lane(xc(15), LK[2], hat_conn_y(2), hat_tail(2, LK[2])), h_cab_loop],
 ["H04", "epaper", "Pico pin 14 GP10", "HAT CLK (cable yellow)", "SPI1 SCK", "stock", "yellow", h_cab_d, via_lane(xc(14), LK[3], hat_conn_y(3), hat_tail(3, LK[3])), h_cab_loop],
 ["H05", "epaper", "Pico pin 12 GP9", "HAT CS (cable orange)", "SPI1 CS", "stock", "orange", h_cab_d, via_lane(xc(12), LK[4], hat_conn_y(4), hat_tail(4, LK[4])), h_cab_loop],
 ["H06", "epaper", "Pico pin 11 GP8", "HAT DC (cable green)", "DC", "stock", "green", h_cab_d, via_lane(xc(11), LK[5], hat_conn_y(5), hat_tail(5, LK[5])), h_cab_loop],
 ["H07", "epaper", "Pico pin 16 GP12", "HAT RST (cable white)", "RST", "stock", "white", h_cab_d, via_lane(xc(16), LK[6], hat_conn_y(6), hat_tail(6, LK[6])), h_cab_loop],
 ["H08", "epaper", "Pico pin 17 GP13", "HAT BUSY (cable purple)", "BUSY", "stock", "purple", h_cab_d, via_lane(xc(17), LK[7], hat_conn_y(7), hat_tail(7, LK[7])), h_cab_loop],
 ["H09", "epaper", "3V3 node (TBD, not in the 8 wire cable)", "HAT PWR (pad 9)", "PWR enable", "30", "red", h_sig_d, via_lane([[h_node[0], h_node[1] - 0.6, 2.2]], LK[8], hat_conn_y(8), hat_tail(8, LK[8])), h_slack],
 // MAX17048 gauge
["G01", "gauge", "3V3 node", "Gauge VIN", "VIN 3V3", "30", "red", h_sig_d, g_w([[h_node[0], h_node[1] + 0.6, 2.2]], LK[9], 1), h_slack],
 ["G02", "gauge", "Pico pin 33 GND", "Gauge GND", "GND", "30", "black", h_sig_d, g_w(xd(33), LK[10], 2), h_slack],
 ["G03", "gauge", "Pico pin 7 GP5", "Gauge SCL", "I2C0 SCL", "30", "yellow", h_sig_d, g_w(xc(7), LK[11], 3), h_slack],
 ["G04", "gauge", "Pico pin 6 GP4", "Gauge SDA (SDI)", "I2C0 SDA", "30", "green", h_sig_d, g_w(xc(6), LK[12], 4), h_slack],
 ["G05", "gauge", "Pico pin 29 GP22", "Gauge INT", "INT (optional)", "30", "white", h_sig_d, g_w(xd(29), LK[13], 5), h_slack],
 // microSD shield (SPI0), internal north of the Pico
 ["S01", "sd", "Pico pin 24 GP18", "SD CLK (N row D5)", "SPI0 SCK", "30", "yellow", h_sig_d, sd_w(24, 66.0, 6.95, "D5", sd_pin("D5")[1]), h_slack],
 ["S02", "sd", "Pico pin 21 GP16", "SD MISO (N row D6)", "SPI0 MISO", "30", "green", h_sig_d, sd_w(21, 66.0, 5.95, "D6", sd_pin("D6")[1] - 1.1), h_slack],
 ["S03", "sd", "Pico pin 25 GP19", "SD MOSI (N row D7)", "SPI0 MOSI", "30", "blue", h_sig_d, sd_w(25, 67.0, 6.95, "D7", sd_pin("D7")[1] + 1.1), h_slack],
 ["S04", "sd", "Pico pin 22 GP17", "SD CS (N row D8)", "SPI0 CS", "30", "orange", h_sig_d, sd_w(22, 67.0, 5.95, "D8", sd_pin("D8")[1] + 2.2), h_slack],
 ["S05", "sd", "3V3 node", "SD 3V3 (N row 3V3)", "3V3", "28", "red", h_sig_d,
    [[h_node[0], h_node[1], 2.2], [h_node[0], h_node[1], 7.95], [63.4, h_node[1], 7.95], [63.4, sd_pin("3V3")[1] - 2.2, 7.95], [sd_pin("3V3")[0], sd_pin("3V3")[1] - 2.2, 7.95], [sd_pin("3V3")[0], sd_pin("3V3")[1], 7.95], [sd_pin("3V3")[0], sd_pin("3V3")[1], sd_ze]], h_slack],
 ["S06", "sd", "Pico pin 23 GND (pad shared with B05)", "SD GND (S row GND)", "GND", "30", "black", h_sig_d,
    [pp(23, 6.85), [60.4, py(23), 6.85], [61.4, py(23), 5.95], [68.0, py(23), 5.95], [68.0, sd_gnd_y - 1.5, 5.95], [68.0, sd_gnd_y, sd_ze], [sd_pin("GND")[0], sd_gnd_y, sd_ze], [sd_pin("GND")[0], sd_pin("GND")[1], sd_ze]], h_slack],
 // buttons
 ["B01", "buttons", "Pico pin 19 GP14", "Button 1 prev, signal leg", "prev", "30", "blue", h_sig_d,
    concat(wn_e(19, 33.1, 59.4, 61.7), [[64.4, 59.4, btn_zt], [64.4, btn_yt[0], btn_zt]], btn_trunk(btn_yt[0], 64.4, btn_zt), btn_end(0, btn_yt[0])), h_slack],
 ["B02", "buttons", "Pico pin 20 GP15", "Button 2 next, signal leg", "next", "30", "green", h_sig_d,
    concat(wn_e(20, 34.2, 58.2, 60.6), [[63.3, 58.2, btn_zt], [63.3, btn_yt[1], btn_zt]], btn_trunk(btn_yt[1], 63.3, btn_zt), btn_end(1, btn_yt[1])), h_slack],
 ["B03", "buttons", "Pico pin 26 GP20", "Button 3 menu, signal leg", "menu", "30", "yellow", h_sig_d,
    concat(xd(26), btn_trunk(btn_yt[2], 59.5, 2.7), btn_end(2, btn_yt[2])), h_slack],
 ["B04", "buttons", "Pico pin 27 GP21", "Button 4 back, signal leg", "back", "30", "orange", h_sig_d,
    concat(xd(27), btn_trunk(btn_yt[3], 59.5, 2.7), btn_end(3, btn_yt[3])), h_slack],
 ["B05", "buttons", "Pico pin 23 GND (pad shared with S06)", "Button 1 GND leg", "GND", "30", "black", h_sig_d,
    concat([pp(23), [59.5, py(23), 5.95], [59.5, py(23), 2.8], [60.8, py(23), 2.8], [60.8, btn_gyt, 2.8]], btn_trunk(btn_gyt, 60.8, 2.8),
           [[btn_gx, btn_gyt, btn_zt], [btn_gx, btn_y[0] + 6, btn_zt], [btn_gx, btn_y[0] + 6, btn_zh], [134.5, btn_y[0] + 6, btn_zh], [134.5, btn_y[0] + 4.5, btn_zs], [134.5, btn_y[0] + 3.5, btn_zs]]), h_slack],
 ["B06", "buttons", "Button 1 GND leg", "Button 2 GND leg", "GND jumper", "30", "black", h_sig_d, btn_jump(0), h_slack],
 ["B07", "buttons", "Button 2 GND leg", "Button 3 GND leg", "GND jumper", "30", "black", h_sig_d, btn_jump(1), h_slack],
 ["B08", "buttons", "Button 3 GND leg", "Button 4 GND leg", "GND jumper", "30", "black", h_sig_d, btn_jump(2), h_slack],
 // USB-present sense: Amigo 5V -> divider -> GP6
 ["V01", "usb", "Amigo 5V pad (USB VBUS, ASSUMED position)", "Divider IN (R1 100k)", "5V to divider", "30", "pink", h_sig_d, [[amg_5v[0], amg_5v[1], 6.35], [amg_5v[0] - 1.2, amg_5v[1] + 0.8, 5.0], [amg_5v[0] - 1.2, div_y0, div_z], [div_x, div_y0, div_z]], h_slack],
 ["V02", "usb", "Divider GND (R2 100k)", "Amigo GND pad (ASSUMED position)", "GND", "30", "black", h_sig_d, [[div_x, div_y0 + div_l, div_z], [amg_gnd_s[0] + 0.6, div_y0 + div_l, div_z], [amg_gnd_s[0] + 0.6, amg_gnd_s[1] + 1.0, 4.5], [amg_gnd_s[0], amg_gnd_s[1], 6.35]], h_slack],
 // v0.4b: V03 no longer runs round the east edge. It leaves the Amigo pocket through a gate in its west wall, joins the gauge lane group and rides the loom lanes to pin 9
 ["V03", "usb", "Divider OUT (centre tap, 2.5 V)", "Pico pin 9 GP6 (USB present)", "USB sense", "30", "grey", h_sig_d,
    concat([[div_x, div_y0 + div_l / 2, 2.0], [V3_x, div_y0 + div_l / 2, 2.0], [V3_x, amg_y0 - 2.0, 2.0], [V3_x, amg_y0 - 4.5, 5.5], [V3_x, V3_row, 5.5], [lane(LK[14])[0], V3_row, 5.5], [lane(LK[14])[0], V3_row, lane(LK[14])[1]], [lane(LK[14])[0], y9, lane(LK[14])[1]], [59.5, y9, lane(LK[14])[1]], [59.5, y9, pico_zc]], [[38.0, y9, pico_zc], pp(9)]), h_slack],
 // reed switch
 ["R01", "reed", "Pico pin 10 GP7", "Reed lead (south end)", "reed to GND", "30", "green", h_sig_d,
    concat([reed_s, [reed_pt[0], reed_pt[1] - 14.0, reed_zl]], reed_common, rev(wm(10))), h_slack],
 ["R02", "reed", "Pico pin 13 GND", "Reed lead (north end)", "GND", "30", "black", h_sig_d,
    concat([reed_n, [reed_pt[0], reed_pt[1] + 14.5, reed_zl], [reed_lane, reed_pt[1] + 15.5, 3.0], [reed_lane, reed_pt[1] - reed_post_l / 2 - 1.0, 3.0], [reed_lane, reed_pt[1] - reed_post_l / 2 - 2.5, 1.75], [6.8, 55.8, 1.75], [32.5, 55.8, 1.75], [32.5, py(13), 1.75], [34.0, py(13), 5.95], pp(13)]), h_slack],
 // battery power path (24 AWG, JST PH2.0 2 pin plugs, red + / black -)
 // v0.4k: L01 / L02 are the cell lead as supplied, 90 mm measured from the PCM, NOT cut: cut field = lead_len, the spare is coiled in the lane
 ["L01", "battery", "Cell lead + (red, PH2.0 plug at the gauge)", "Gauge plug A, pin +", "cell + to gauge", "24", "red", h_pl_d, pl_cell(true), lead_len - plen(pl_cell(true))],
 ["L02", "battery", "Cell lead - (black, PH2.0 plug at the gauge)", "Gauge plug A, pin -", "cell - to gauge", "24", "black", h_pl_d, pl_cell(false), lead_len - plen(pl_cell(false))],
 ["L03", "battery", "Gauge plug B, pin +", "Amigo BAT socket, pin +", "gauge + to Amigo", "24", "red", h_pl_d, pl_amg(true), h_slack],
 ["L04", "battery", "Gauge plug B, pin -", "Amigo BAT socket, pin -", "gauge - to Amigo", "24", "black", h_pl_d, pl_amg(false), h_slack]
];

module wire_solid(pts, d) { for (i = [0 : len(pts) - 2]) hull() { translate(pts[i]) sphere(d = d, $fn = 8); translate(pts[i + 1]) sphere(d = d, $fn = 8); } }
module comp_harness(grp = "") { for (w = harness) if (grp == "" || w[1] == grp) wire_solid(w[8], w[7]); if (grp == "" || grp == "usb") divider_body(); }

// ============================ 13b. ZIP TIE ANCHORS (v0.4s, replace every wire bridge) ============================
// v0.4s (Björn): the harness is soldered and has plugs on, so closed bridge loops cannot go over it. Every wire bridge
// (closed bridges, the l_lane_n shelf and the p_ne bar) is replaced by a zip tie anchor: a low block on the floor with a
// through slot under its roof, the slot parallel to the floor and across the wire run. A tie goes in one slot end, out the
// other, round the wires lying on the block roof, and is pulled tight and trimmed.
// Slot za_slot_w along the wire (across the tie) x za_slot_h high, from the floor top up (the 1.0 floor is not cut), roof
// za_roof over it, so the block top is floor top + 2.6. Fits ties 2.5 to 3.6 wide. The tray prints outside face down, so the
// roof is a 4.0 bridge between the two block ends: no support.
// Placement (tools/anchorcheck.py): each slot end has at least za_clear free floor in front of it (a za_band wide strip
// centred on the slot, nothing from the tray or any part in it), the block is at least 0.5 off any wall, pocket, boss or part,
// and the wire bundle is at most 4.5 off the block centre line (it is pulled onto the roof by the tie).
za_slot_w = 4.0;  za_slot_h = 1.8;  za_roof = 0.8;  za_clear = 5.0;  za_band = 6.0;
za_top = back_floor + za_slot_h + za_roof;   // 3.6
// name, along (wire run axis), along centre, across centre, across width (= slot length), along length, wires it holds
za_spec = [
    // next release (rev 7 layout, Bjorn 2026-12-08): every bridge is 5 across x 9 long (loom_s size). p_s2 and p_turn are deleted.
    ["loom_s", "y",  62.5,  71.0,  5, 9, "G01..G05, H01..H09, V03"],   // unchanged
    ["loom_m", "y",  82.0,  70.3,  5, 9, "G01..G05, H01..H09, S01..S05, V03"],   // was y 76, 6 across: moved north, loom_s size
    ["g_n",    "y", 129.0,  78.5,  5, 9, "G01..G05, V03"],   // unchanged position, 9 long
    ["btn_w",  "x",  88.0,  43.05, 5, 9, "B01..B05"],   // unchanged position, 5 across (was 8)
    ["btn_m",  "x", 117.0,  43.05, 5, 9, "B01..B05"],   // unchanged position, 5 across (was 8)
    ["p_s1",   "x",  88.0,  10.7,  5, 9, "P02, P03"],   // was x 82.5, now in line with btn_w
    ["p_s3",   "x", 117.0,  10.7,  5, 9, "P02, P03"],   // was x 127, now in line with btn_m
    ["p_r",    "y",  26.9, 133.5,  5, 9, "P02, P03"],   // new: east strip between p_s3 and btn_m, runs along y, in line with the buttons
    ["v_w",    "x",  91.0, 132.2,  5, 9, "V03"],   // unchanged
    ["v_m",    "x", 110.0, 132.0,  5, 9, "V03"],   // unchanged
    ["reed_s", "y",  56.4,  20.0,  5, 9, "R01, R02"],   // turned 90 degrees: now runs along y (was along x, 8 across)
    ["pico_1", "y",  16.8,  20.0,  5, 9, "none yet (new, harness re-route)"],   // new, beside the Pico, west of the pocket under reed_s
    ["pico_2", "y",  37.4,  20.0,  5, 9, "none yet (new, harness re-route)"],   // new, beside the Pico
    ["btn_b1", "y",  66.5, 119.9,  5, 9, "none yet (new, harness re-route)"],   // new: midway between the HAT and button 1, clear of the ribbon
    ["btn_b4", "y", 114.5, 119.9,  5, 9, "none yet (new, harness re-route)"],   // new: same at button 4
];
// dropped (no spot with 5 mm in front of both slot ends): g_mid (merged into g_n), p_e1, p_e2, p_e3 and p_ne (P02 / P03 in the
// east strip, 1 to 2 from the case wall and the tact pockets), reed_w (reed pair beside the Pico pocket wall), l_lane_n (held no wire)
// footprint [x0, y0, x1, y1] of the block, and of the slot opening box
function za_fp(a) = a[1] == "x" ? [a[2] - a[5] / 2, a[3] - a[4] / 2, a[2] + a[5] / 2, a[3] + a[4] / 2]
                                : [a[3] - a[4] / 2, a[2] - a[5] / 2, a[3] + a[4] / 2, a[2] + a[5] / 2];
function za_slot(a) = a[1] == "x" ? [a[2] - za_slot_w / 2, a[3] - a[4] / 2 - 1, a[2] + za_slot_w / 2, a[3] + a[4] / 2 + 1]
                                  : [a[3] - a[4] / 2 - 1, a[2] - za_slot_w / 2, a[3] + a[4] / 2 + 1, a[2] + za_slot_w / 2];
module zip_anchor(a) {
    f = za_fp(a);  q = za_slot(a);
    difference() {
        translate([f[0], f[1], back_floor - 0.01]) cube([f[2] - f[0], f[3] - f[1], za_top - back_floor + 0.01]);
        translate([q[0], q[1], back_floor - 0.005]) cube([q[2] - q[0], q[3] - q[1], za_slot_h + 0.005]);   // the block's 0.01 root sits inside the floor, so the floor stays whole
    }
}
module wire_anchors() {
    assert(za_top + 0.1 <= z_backer_bot, "anchor top hits the backer");
    // dupont: pico_1 and pico_2 removed (in the west plug zone), reed_s moved north to y 70.0, x 15.6 (west of the SD pocket)
    for (a = za_spec) if (!(pico_dupont && (a[0] == "pico_1" || a[0] == "pico_2" || a[0] == "reed_s"))) zip_anchor(a);
    zip_anchor(pico_dupont ? ["reed_s", "y", 70.0, 15.6, 5, 9, "R01, R02"] : ["reed_s", "y", 56.4, 20.0, 5, 9, "R01, R02"]);
    // Bjorn 2026-12-19: left Pico anchors back, closer to the west wall, and the same pair mirrored on the east side
    if (pico_dupont) {
        zip_anchor(["pico_1",   "y", 16.8, dp_anc_wx, 5, 9, "west DuPont wires"]);
        zip_anchor(["pico_2",   "y", 37.4, dp_anc_wx, 5, 9, "west DuPont wires"]);
        zip_anchor(["pico_e1",  "y", 16.8, dp_anc_ex, 5, 9, "east DuPont wires"]);
        zip_anchor(["pico_e2",  "y", 37.4, dp_anc_ex, 5, 9, "east DuPont wires"]);
    }
}
module wire_bridges() { wire_anchors(); }   // old name, kept for the part switches
module comp_bridges() { wire_anchors(); }
// tie sized dummy for the close up render: a 3.0 x 1.2 tie strap (mid size, the slot takes 2.5 to 3.6) pushed straight through
// the slot, head on one side, as it is before it goes round the wires
module za_tie_dummy(a, tw = 3.0, tt = 1.2, out = 9) {
    W = a[4];  zb = back_floor + (za_slot_h - tt) / 2;
    c = a[1] == "x" ? [a[2], a[3]] : [a[3], a[2]];
    translate([c[0], c[1], 0]) rotate([0, 0, a[1] == "x" ? 0 : 90]) {
        translate([-tw / 2, -W / 2 - out, zb]) cube([tw, W + 2 * out, tt]);
        translate([-tw / 2 - 0.5, W / 2 + out, zb - 0.3]) cube([tw + 1.0, 2.2, tt + 0.6]);   // tie head
    }
}
module za_wires_dummy(a) {   // 3 wires lying on the roof, along the run
    c = a[1] == "x" ? [a[2], a[3]] : [a[3], a[2]];
    translate([c[0], c[1], 0]) rotate([0, 0, a[1] == "x" ? 0 : 90])
        for (k = [-1, 0, 1]) translate([-12, k * 1.5, za_top + 0.7]) rotate([0, 90, 0]) cylinder(d = 1.4, h = 24, $fn = 16);
}
// v0.4s zip tie anchor test coupon (no labels): one 8 wide and one 5 wide anchor on a 1.0 floor patch, printed floor down like the tray
module anchor_coupon() {
    translate([0, 0, 0]) cube([34, 16, back_floor]);
    zip_anchor(["c8", "x", 9, 8, 8, 9, ""]);
    zip_anchor(["c5", "x", 25, 8, 5, 9, ""]);
}

// ============================ 13c. SNAP HOOKS (v0.4k, Pico Panel profile) ============================
// Panel hook (handheld_back.scad gauge_bay): arm 0.8 thick, 4.0 wide, inner face 0.2 off the PCB edge, lip underside
// 0.1 over the PCB top, lip 0.2 thick reaching 0.2 over the PCB, 45 deg lead-in up to the arm top. Press the board straight down.
// Frame: u outward from the pocket (arm u 0..0.8), v along the edge, z absolute.
hk_t = 0.8;  hk_w = 4.0;  hk_clr = 0.2;  hk_hook = 0.2;  hk_gap = 0.1;  hk_tip = 0.2;
hk_reach = hk_clr + hk_hook;                   // 0.4, lip tip from the arm inner face
hk_win = 0.4;                                  // free gap around the arm in the windows (along the edge and behind it)
function hk_top(zt, gap = hk_gap, tip = hk_tip, reach = hk_reach) = zt + gap + tip + reach + 0.3;
hat_hk_w = 6.0;  hat_hk_reach = 0.6;   // v0.4m HAT clips: 6 wide, lip 0.4 over the PCB (0.2 fit gap + 0.4)
function hk_strain(zt, root, gap = hk_gap) = 1.5 * hk_t * (hk_hook + 0.05) / pow(zt + gap - root, 2);
module hk_frame(x, y, dir) { translate([x, y, 0]) rotate([0, 0, dir]) children(); }
// one hook: (x, y) is the arm inner face on the edge, dir = outward normal angle (0 +X, 90 +Y, 180 -X, 270 -Y)
module snap_hook(x, y, dir, zt, root, w = hk_w, zmax = 99, gap = hk_gap, tip = hk_tip, reach = hk_reach) {
    hk_frame(x, y, dir) intersection() {
        union() {
            translate([0, -w / 2, root]) cube([hk_t, w, hk_top(zt, gap, tip, reach) - root]);
            translate([0, w / 2, 0]) rotate([90, 0, 0]) linear_extrude(w)
                polygon([[0.3, zt + gap], [-reach, zt + gap], [-reach, zt + gap + tip], [0.3, hk_top(zt, gap, tip, reach)]]);
        }
        translate([-5, -w, root - 0.01]) cube([10, 2 * w, zmax - root + 0.01]);
    }
}
// window: frees the arm from the pocket wall (u -0.4 .. u_end, v +-(w/2 + 0.4)) from z0 up
module hook_window(x, y, dir, z0, u_end, w = hk_w) { hk_frame(x, y, dir) translate([-hk_win, -w / 2 - hk_win, z0]) cube([u_end + hk_win, w + 2 * hk_win, 30]); }
// hook table: [x, y, dir, zt, root, w, zmax, gap, tip, u_end, name]
hat_hk_v = [5.6, hat_l - 5.6];   // v0.4m: 6 wide clips near both board ends (v 2.6..8.6), clear of the JST, FPC, switch zones and the ribbon
hat_hk_root = back_floor;         // board on 3.2 posts: arm root on the floor top, arm 4.9 long to the lip
// v0.4t: Pico hooks are written in the board frame and turned with the board (w1 / w2 at unwired pins 2 and 4.5 when USB is up)
function pico_hk(h) = let(q = pico_rp([h[0], h[1]])) concat([q[0], q[1], pico_usb_up ? (h[2] + 180) % 360 : h[2]], [for (i = [3 : len(h) - 1]) h[i]]);
hk_list = [
    // Amigo, component side down: PCB top 8.1, full panel profile, top 9.1 under the backer 9.65
    // next release: two west clips (y0 + 10.0 and y0 + 21.0, 11 apart), lip reach 0.6 (was one clip at y0 + 15.2, default reach)
    [amg_x0 - fit, amg_y0 + 10.0, 180, amg_pcb_z0 + amg_pcb, back_floor, hk_w, z_backer_bot - 0.1, hk_gap, hk_tip, pocket_wall + 0.05, "amigo_w1", 0.6],
    [amg_x0 - fit, amg_y0 + 21.0, 180, amg_pcb_z0 + amg_pcb, back_floor, hk_w, z_backer_bot - 0.1, hk_gap, hk_tip, pocket_wall + 0.05, "amigo_w2", 0.6],
    [amg_x0 + amg_w + fit, amg_y0 + 23.2, 0, amg_pcb_z0 + amg_pcb, back_floor, hk_w, z_backer_bot - 0.1, hk_gap, hk_tip, pocket_wall + 0.05, "amigo_e"],
    // gauge hooks live in gauge_mount() (panel +X and +Y), not in this table
    // Pico, flipped: pad face 5.5. West hooks at unwired pins 3 and 8, east hooks 2.0 wide between the comb slots (pins 37, 31/32)
    pico_hk([pico_in_x0, pico_y0 + 1.37 + 2.54 * (pico_usb_up ? 1 : 2), 180, pico_pcb_top, back_floor, hk_w, 99, hk_gap, hk_tip, pocket_wall + 0.05, "pico_w1"]),
    pico_hk([pico_in_x0, pico_y0 + 1.37 + 2.54 * (pico_usb_up ? 3.5 : 7), 180, pico_pcb_top, back_floor, 3.0, 99, hk_gap, hk_tip, pocket_wall + 0.05, "pico_w2"]),
    pico_hk([pico_in_x0 + pico_in_w, pico_y0 + 49.63 - 2.54 * 16, 0, pico_pcb_top, back_floor, 2.0, 99, hk_gap, hk_tip, pocket_wall + 0.05, "pico_e1"]),
    pico_hk([pico_in_x0 + pico_in_w, pico_y0 + 49.63 - 2.54 * 10.5, 0, pico_pcb_top, back_floor, 2.0, 99, hk_gap, hk_tip, pocket_wall + 0.05, "pico_e2"]),
    // v0.4n microSD (= sd_coupon.scad): PCB top 3.8, 2 on the east edge clear of the TX / RST pins, 1 at the SW corner under the socket,
    // 1 (2.0 wide) on the north edge between the notch and the 3V3 pin. Lip 0.4 over the PCB, top 5.0 = wall top.
    [sd_x0 + sd_l + hk_clr, sd_y0 + 7.0, 0, sd_top, back_floor, 6.0, 99, hk_gap, hk_tip, sd_wall + sd_fit - hk_clr + 0.05, "sd_e1", 0.6],
    [sd_x0 + sd_l + hk_clr, sd_y0 + 19.0, 0, sd_top, back_floor, 6.0, 99, hk_gap, hk_tip, sd_wall + sd_fit - hk_clr + 0.05, "sd_e2", 0.6],
    [sd_x0 + -hk_clr, sd_y0 + 3.0, 180, sd_top, back_floor, 3.6, 99, hk_gap, hk_tip, sd_wall + sd_fit - hk_clr + 0.05, "sd_sw", 0.6],
    [sd_x0 + 6.3, sd_y0 + sd_w + hk_clr, 90, sd_top, back_floor, 2.0, 99, hk_gap, hk_tip, sd_wall + sd_fit - hk_clr + 0.05, "sd_nw", 0.6],
    // v0.4l HAT upside down on the posts: PCB top 5.81; arm face 0.2 off the PCB (= the 0.2 pocket face), 2 clips per long edge
    [hat_x1 + hk_clr, hat_y0 + hat_hk_v[0], 0, hat_pcb_top, hat_hk_root, hat_hk_w, 99, hk_gap, hk_tip, pocket_wall + hat_fit_x - hk_clr + 0.05, "hat_e1", hat_hk_reach],
    [hat_x1 + hk_clr, hat_y0 + hat_hk_v[1], 0, hat_pcb_top, hat_hk_root, hat_hk_w, 99, hk_gap, hk_tip, pocket_wall + hat_fit_x - hk_clr + 0.05, "hat_e2", hat_hk_reach],
    [hat_x0 - hk_clr, hat_y0 + hat_hk_v[0], 180, hat_pcb_top, hat_hk_root, hat_hk_w, 99, hk_gap, hk_tip, pocket_wall + hat_fit_x - hk_clr + 0.05, "hat_w1", hat_hk_reach],
    [hat_x0 - hk_clr, hat_y0 + hat_hk_v[1], 180, hat_pcb_top, hat_hk_root, hat_hk_w, 99, hk_gap, hk_tip, pocket_wall + hat_fit_x - hk_clr + 0.05, "hat_w2", hat_hk_reach]
];
module all_hooks() { for (h = hk_list) if (!(pico_dupont && h[10] == "pico_w1" || pico_dupont && h[10] == "pico_w2" || pico_dupont && h[10] == "pico_e1" || pico_dupont && h[10] == "pico_e2")) snap_hook(h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], h[8], len(h) > 11 ? h[11] : hk_reach); }
module hook_windows() { for (h = hk_list) if (!(pico_dupont && h[10] == "pico_w1" || pico_dupont && h[10] == "pico_w2" || pico_dupont && h[10] == "pico_e1" || pico_dupont && h[10] == "pico_e2")) hook_window(h[0], h[1], h[2], h[4], h[9], h[5]); }
// tact lips: same profile over the 6x6 body top edge on the +-X faces, arm root at the seat floor (slits cut in the pillar)
tact_pin_x = 2.25;  tact_pin_slot = 1.4;  tact_pin_relief = 0.8;   // legs at x +-2.25 on the -Y / +Y faces, bent out up to a 9 mm span
z_tact_top = z_tact_bottom + tact_body_h;
tact_rib_t = 0.6;  tact_rib_z0 = 3.0;  tact_rib_z1 = z_tact_bottom + 2.3;   // rib: 0.6 out, starts z 3.0, full at the arm root (6.9), eases to 0 at 9.2
function tact_rib_u(z) = z <= z_tact_bottom ? tact_rib_t * (1 - cos(180 * (z - tact_rib_z0) / (z_tact_bottom - tact_rib_z0))) / 2
                                            : tact_rib_t * (1 + cos(180 * (z - z_tact_bottom) / (tact_rib_z1 - z_tact_bottom))) / 2;
module tact_rib(sx, y) {   // 4 wide (arm width), on the +-X outer face of the pillar and the arm
    zs = [for (i = [0 : 12]) tact_rib_z0 + i * (z_tact_bottom - tact_rib_z0) / 12];
    ze = [for (i = [1 : 10]) z_tact_bottom + i * (tact_rib_z1 - z_tact_bottom) / 10];
    pts = concat([[-0.05, tact_rib_z0]], [for (z = concat(zs, ze)) [tact_rib_u(z), z]], [[-0.05, tact_rib_z1]]);
    translate([btn_x + sx * pillar_w / 2, y, 0]) mirror([sx > 0 ? 0 : 1, 0, 0]) rotate([90, 0, 0]) linear_extrude(hk_w, center = true) polygon(pts);
}
module tact_lip(sx, y) { snap_hook(btn_x + sx * (tact + 0.4) / 2, y, sx > 0 ? 0 : 180, z_tact_top, z_tact_bottom); }

// ============================ 13d. GAUGE BAY (v0.4k, Pico Panel gauge_mount as printed) ============================
// Origin of gauge_mount() is the pocket corner on the plate top face; features sink 0.5 into the floor (bed face stays flat).
module gauge_bay() { translate([mx_in_x0, mx_in_y1, back_floor]) rotate([0, 0, mx_rot]) gauge_mount(); }   // v0.4p: turned, plugs north

// ============================ ASSEMBLIES ============================
module caps_assembled() { for (i = [0 : len(btn_y) - 1]) translate([btn_x, btn_y[i], cap_z0]) cap(i); }
module caps_assembled_black() { for (i = [0 : len(btn_y) - 1]) translate([btn_x, btn_y[i], cap_z0]) cap_black(i); }
module caps_assembled_white() { for (i = [0 : len(btn_y) - 1]) translate([btn_x, btn_y[i], cap_z0]) cap_accent(i); }
module assembly(show_front = true, show_back = true, front_alpha = 0.3, section = false) {
    // draw order matters in the OpenSCAD preview: the translucent halves go last, or they hide the black parts behind them
    color([0.95, 0.95, 0.95]) battery_insert();
    color([0.05, 0.05, 0.05]) backer();
    color([0.22, 0.22, 0.25]) screen_pad();
    if (show_front) color([0.05, 0.05, 0.05]) bezel();
    if (show_front) color([0.82, 0.84, 0.78]) comp_glass();
    color([0.85, 0.15, 0.15]) buttons_assembled();
    if (show_back) color([0.75, 0.9, 1.0, 0.3]) back();
    if (show_front) color([0.75, 0.9, 1.0, front_alpha]) front();
}


// ============================ v0.4e: FOLIO COVER (flat plate, no hinge modelled) ============================
// Cover sits on the lid front face (z 14.0). Magnets are enclosed in the plate: pockets printed open upward with the inner face on the bed (see print_cover),
// printed outer face down (v0.4g): pause at h 2.4, magnets dropped in, the 0.6 mm skin toward the case is printed over them, 0.6 mm roof on the outside (bed side).
// v0.4f: the cover is printed in clear TPU (case parts stay PETG). Own pocket sizes, 0.1 per side more than the PETG pockets (TPU flexes and swells less predictably):
//   pocket 19.6 x 5.1 x 1.8 (magnet 19 x 4.5 x 1.65: 0.3 per side, 0.15 air gap on the inner side, depth is 9 layers of 0.2 so the pause lands on a layer boundary),
//   skin 0.6 (3 layers, the first one bridges), roof 0.6 (3 layers). v0.4g: magnets are 0.15 further from the case than in v0.4f.
cov_pocket_l = mag_pocket_l + 0.2;  cov_pocket_w = mag_pocket_w + 0.2;  cov_pocket_t = 1.8;   // 19.6 x 5.1 x 1.8
cov_t = 3.0;  cov_skin = 0.6;  cov_roof = cov_t - cov_skin - cov_pocket_t;     // 0.6
// v0.4g: the cover prints OUTER face down (textured bed), so from the bed: roof 0.6 (outer side, 3 layers), pocket z 0.6..2.4, then the 0.6 skin whose first layer (2.4..2.6) bridges the 5.1.
// The magnet rests on the outer-side floor of the pocket, so the 0.15 air gap sits on the inner (skin) side, toward the case.
cov_pause = cov_roof + cov_pocket_t;                                            // 2.4, pause after the layer that ends at this height (print height from the outer face)
cov_mag_dz = cov_pocket_t - mag_t;                                              // 0.15: the magnet sits this much further from the case than the pocket floor on the skin side
cov_z0 = t_main;                                                                 // 14.0, rests on the lid
cov_trig_clear = mag_l / 2 + 2;   // v0.4h: 11.5, magnet half-length plus 2 mm, so the magnet edge nearest the glass centre stays at least 2 mm past the centre toward the driven end (the whole 19 mm footprint stays off the middle)
cov_trig_pt = [reed_pt[0], reed_pt[1] - cov_trig_clear];   // (8.75, 79.5): south of the south glass end (y 83.9) by 4.4 mm, north edge at y 89.0 (2.0 mm south of the glass centre at 91)
cov_mag_pts = concat([for (p = mag_pts) [p[0], p[1]]], [cov_trig_pt]);   // 4 mates (same x,y as the case magnets) + the trigger (5th, no mate)

module cover_plate() {
    difference() {
        translate([0, 0, cov_z0]) linear_extrude(cov_t) outline2d(0);
        for (p = cov_mag_pts) translate([p[0] - cov_pocket_w / 2, p[1] - cov_pocket_l / 2, cov_z0 + cov_skin]) cube([cov_pocket_w, cov_pocket_l, cov_pocket_t]);
    }
}
module comp_cmags() { for (p = cov_mag_pts) translate([p[0] - mag_w / 2, p[1] - mag_l / 2, cov_z0 + cov_skin + cov_mag_dz]) cube([mag_w, mag_l, mag_t]); }   // v0.4g: magnet z 15.55..17.2 (resting on the outer side of the pocket), 0.15 further from the case than in v0.4f
module cover_open_xf() { translate([case_x1, 0, t_main]) rotate([0, cov_open_ang, 0]) translate([-case_x1, 0, -t_main]) children(); }
cov_alpha = 1;  cov_open_ang = 100;
module cover_mags_only() { color([0.55, 0.15, 0.75]) comp_cmags(); }
module cover_shell() { color([0.93, 0.80, 0.55, cov_alpha]) cover_plate(); }
module cover_set() { cover_mags_only(); cover_shell(); }
module cover_view(open = false, alpha = 0.3) {
    // opaque things first, translucent last (preview draws in order)
    color([0.4, 0.2, 0.6]) comp_mags(); color([0.85, 0.1, 0.1]) comp_reed(); color([1, 0.5, 0]) comp_harness();
    if (open) cover_open_xf() cover_mags_only(); else cover_mags_only();
    assembly(front_alpha = alpha);
    if (open) cover_open_xf() cover_shell(); else cover_shell();
}

// ============================ PRINT ORIENTATION ============================
module print_back() { translate([0, 0, floor_ext]) back(); }   // bed face (z = -floor_ext) on the bed
module print_front() { translate([0, case_h, t_main]) rotate([180, 0, 0]) front(); }
module print_cover() { translate([0, case_h, cov_z0 + cov_t]) rotate([180, 0, 0]) cover_plate(); }   // v0.4g: OUTER face on the (textured) bed, the pocket opens upward toward the skin, pause at h 2.4
// v0.4g render only: the cover in its print pose (outer face on the bed) with the magnets resting on the bed side floor of the pockets and a red plane at the pause height
module cover_print_view() {
    color([0.55, 0.15, 0.75]) translate([0, case_h, cov_z0 + cov_t]) rotate([180, 0, 0]) comp_cmags();
    color([0.85, 0.1, 0.1, 0.18]) translate([case_x0 - 2, -2, cov_pause]) cube([case_w + 4, case_h + 4, 0.05]);
    color([0.75, 0.9, 1.0, 0.3]) print_cover();
}
module print_bezel() { translate([0, case_h, z_plate_in + bez_t]) rotate([180, 0, 0]) bezel(); }
module print_backer() { translate([0, 0, -z_backer_bot]) backer(); }
module print_screen_pad() { translate([0, 0, -z_backer_top]) screen_pad(); }
module print_battery_insert() { translate([-ins_x0, -ins_y0, -back_floor]) battery_insert(); }
// caps print FLANGE DOWN: flange on the bed, face on top. House roof points +Y on the plate, same as on the face.
cap_pitch_print = cap_w + 2 * cap_flange_extra + 4;
module print_cap_place(i) { translate([cap_w / 2 + cap_flange_extra + i * cap_pitch_print, cap_h / 2 + cap_flange_extra, 0]) children(); }
module print_caps() { for (i = [0 : len(btn_y) - 1]) print_cap_place(i) cap(i); }
module print_caps_black() { for (i = [0 : len(btn_y) - 1]) print_cap_place(i) cap_black(i); }
module print_coupon_cap_black() { for (i = [0, 1]) print_cap_place(i) cap_black(i); }
module print_coupon_cap_white() { for (i = [0, 1]) print_cap_place(i) cap_accent(i); }
module print_caps_white() { for (i = [0 : len(btn_y) - 1]) print_cap_place(i) cap_accent(i); }
// ============================ ONE-PIECE BUTTON STRIP (TPU 95A, prints FACE DOWN) ============================
// Cap bodies (cap_w x cap_h, z strip_z_cap0..strip_z_top) pass through the front and spine-plate holes (0.3 per side).
// Around each cap a 45 degree conical sheet (the web, constant 0.6 normal thickness) runs outward and DOWN (toward the back) for strip_e.
// Face down that is a 45 degree overhang everywhere, so the flange needs no support. The sheets of neighbouring caps meet in a valley
// halfway between the caps. A slit in each valley (open to the left, right-hand rail intact) decouples the caps but keeps one piece.
strip_z_cap0 = z_plunger_top + cap_pretravel;           // 11.0, cap underside: plunger top 10.7 + 0.3 pre-travel
strip_z_top = t_spine + cap_protrude;                    // 14.0
strip_z_a = z_plate_in + cap_clear;                      // 12.1, sheet top at the cap wall: reaches the front underside exactly at the hole edge
strip_e = (btn_pitch - cap_h) / 2;                       // 2.0, reach of each sheet (half the gap between caps)
strip_tn = 0.6;  strip_tv = strip_tn * sqrt(2);          // normal and vertical sheet thickness (0.85)
strip_margin = 1.5;                                      // plate edge past the cap HOLE edge
strip_x0 = btn_x - cap_w / 2 - cap_clear - strip_margin; // 126.7, 0.1 clear of the bezel ring (bez_x1 126.6)
strip_x1 = btn_x + cap_w / 2 + cap_clear + strip_margin; // 140.3
strip_slit_w = 0.8;
strip_ribbon_x = glass_x0 + glass_ox + glass_w + bend_rc + ribbon_t / 2 + 0.3;   // sheet stays right of this where the ribbon passes
strip_lip_w = 0.8;  strip_lip_gap = 0.2;  strip_lip_z0 = 10.0;   // locating lip on the inside of the front
function strip_y0(ids = [0, 1, 2, 3]) = btn_y[ids[0]] - cap_h / 2 - cap_clear - strip_margin;
function strip_y1(ids = [0, 1, 2, 3]) = btn_y[ids[len(ids) - 1]] + cap_h / 2 + cap_clear + strip_margin;
module cap_outline2d() { rr2d_c(cap_w, cap_h, cap_r); }
module strip_sheet_solid() {   // solid cone-frustum of one cap, local origin at the cap centre, z absolute
    hull() {
        translate([0, 0, strip_z_a - 0.001]) linear_extrude(0.001) cap_outline2d();
        translate([0, 0, strip_z_a - strip_e - strip_tv]) linear_extrude(0.001) offset(r = strip_e + strip_tv, $fn = 48) cap_outline2d();   // cone continues one sheet thickness below the edge so the sheet keeps its full thickness
    }
}
module strip_sheet(ids) {
    intersection() {
        difference() {
            union() for (i = ids) translate([btn_x, btn_y[i], 0]) strip_sheet_solid();
            translate([0, 0, -strip_tv]) union() for (i = ids) translate([btn_x, btn_y[i], 0]) strip_sheet_solid();
        }
        translate([strip_x0, strip_y0(ids), 0]) cube([strip_x1 - strip_x0, strip_y1(ids) - strip_y0(ids), 20]);
    }
}
module btnstrip_solid(ids = [0, 1, 2, 3]) {
    difference() {
        union() {
            strip_sheet(ids);
            for (i = ids) translate([btn_x, btn_y[i], strip_z_cap0]) linear_extrude(strip_z_top - strip_z_cap0) cap_outline2d();
        }
        // relief slits in the valleys between caps, open to the left, the right-hand rail (x past the caps) keeps it one piece
        for (k = [0 : len(ids) - 2]) let (yv = (btn_y[ids[k]] + btn_y[ids[k + 1]]) / 2)
            translate([strip_x0 - 1, yv - strip_slit_w / 2, 0]) cube([(btn_x + cap_w / 2) - (strip_x0 - 1), strip_slit_w, 20]);
        // notch in the left edge where the glass ribbon bend swings past the strip (comp_ribbon apex plus 0.3)
        translate([strip_x0 - 1, ribbon_cy - ribbon_w / 2 - 0.5, 0]) cube([strip_ribbon_x - (strip_x0 - 1), ribbon_w + 1, 20]);
    }
}
module btnstrip_white(ids = [0, 1, 2, 3]) { for (i = ids) translate([btn_x, btn_y[i], strip_z_cap0]) cap_white(i, strip_z_top - strip_z_cap0); }
module btnstrip_black(ids = [0, 1, 2, 3]) {
    difference() {
        btnstrip_solid(ids);
        for (i = ids) translate([btn_x, btn_y[i], strip_z_top - cap_inlay_t]) linear_extrude(cap_inlay_t + 0.01) cap_symbol2d(i);
    }
}
module btnstrip(ids = [0, 1, 2, 3]) { btnstrip_solid(ids); }
module btnstrip_assembled() { btnstrip(); }
module buttons_assembled() { if (btn_style == "strip") btnstrip_assembled(); else caps_assembled(); }
// locating lip on the inside of the front: U shape (top, bottom, outer side) around the strip, the bezel ring closes the 4th side
module strip_lip() {
    y0 = strip_y0() - strip_lip_gap;  y1 = strip_y1() + strip_lip_gap;  x1 = strip_x1 + strip_lip_gap;
    translate([strip_x0, 0, strip_lip_z0]) {
        translate([0, y1, 0]) cube([x1 - strip_x0 + strip_lip_w, strip_lip_w, z_plate_in - strip_lip_z0 + 0.01]);
        translate([0, y0 - strip_lip_w, 0]) cube([x1 - strip_x0 + strip_lip_w, strip_lip_w, z_plate_in - strip_lip_z0 + 0.01]);
        translate([x1 - strip_x0, y0 - strip_lip_w, 0]) cube([strip_lip_w, y1 - y0 + 2 * strip_lip_w, z_plate_in - strip_lip_z0 + 0.01]);
    }
}
// print orientation: face down (rotate 180 about X), origin at the strip corner, seen through the bed the symbols read upright
module print_btnstrip_place(ids = [0, 1, 2, 3]) { translate([-strip_x0, strip_y1(ids), strip_z_top]) rotate([180, 0, 0]) children(); }
module print_btnstrip_black() { print_btnstrip_place() btnstrip_black(); }
module print_btnstrip_white() { print_btnstrip_place() btnstrip_white(); }
coupon_ids = [0, 1];
module coupon_btnstrip() { btnstrip_solid(coupon_ids); }
module print_coupon_btnstrip_black() { print_btnstrip_place(coupon_ids) btnstrip_black(coupon_ids); }
module print_coupon_btnstrip_white() { print_btnstrip_place(coupon_ids) btnstrip_white(coupon_ids); }

// test coupons: front-corner (glass pocket, insert boss, magnet pad, groove and ledge) with its back-corner twin (tongue), and the spine button patch and spine button patch
cpn_c = [case_x0, 0, case_x0 + 47, 47];          // x0 y0 x1 y1
cpn_b = [118, 56, case_x1, 126];
module coupon_box(c, h = 20) { translate([c[0], c[1], -1]) cube([c[2] - c[0], c[3] - c[1], h + 1]); }   // starts below z 0: the tray floor now reaches z -0.2
module coupon_corner() { intersection() { front(); coupon_box(cpn_c); } }
module coupon_back_corner() { intersection() { back(); coupon_box(cpn_c); } }   // matches coupon_corner: tongue meets groove
module coupon_bezel_corner() { intersection() { bezel(); coupon_box(cpn_c, 30); } }
module coupon_button_front() { intersection() { front(); coupon_box(cpn_b); } }
cpn_p = [118, 8, case_x1, 56];                   // v0.4e: lid strip with the right magnet pad R1 (sealed pocket, pause at h 3.2)
module coupon_pad() { intersection() { front(); coupon_box(cpn_p); } }
module coupon_cover_corner() { intersection() { cover_plate(); coupon_box(cpn_c, 30); } }     // v0.4e: cover corner with one mate pocket (L1)
module print_coupon_pad() { translate([-cpn_p[0], cpn_p[3], t_main]) rotate([180, 0, 0]) coupon_pad(); }
module print_coupon_cover_corner() { translate([-cpn_c[0], cpn_c[3], cov_z0 + cov_t]) rotate([180, 0, 0]) coupon_cover_corner(); }   // v0.4g: outer face on the bed, pause at h 2.4
module print_coupon_corner() { translate([-cpn_c[0], cpn_c[3], t_main]) rotate([180, 0, 0]) coupon_corner(); }
module print_coupon_back_corner() { translate([-cpn_c[0], -cpn_c[1], floor_ext]) coupon_back_corner(); }   // outside face down, no flip
module print_coupon_bezel_corner() { translate([-cpn_c[0], cpn_c[3], z_plate_in + bez_t]) rotate([180, 0, 0]) coupon_bezel_corner(); }
module print_coupon_button_front() { translate([-cpn_b[0], cpn_b[3], t_main]) rotate([180, 0, 0]) coupon_button_front(); }


// ============================ v0.4k FIT COUPONS (one per pocket, print as-is, no support, no labels) ============================
// Tray-cut coupons (amigo, sd, switch) are the real pocket from the tray, walls capped at z cp_zcap.
// The gauge coupon is a 1.0 mm plate with only gauge_mount() on it. The HAT coupon is a 1.0 mm floor with only the
// full HAT mount (walls, JST slot, FPC cutout, posts, pegs, rails, clips), no other tray features.
cp_zcap = 9.6;
cp_list = [   // name, x0, y0, x1, y1, zcap  (bbox used by the tray-cut coupons; gauge and hat_full have their own modules)
    ["amigo",  amg_x0 - fit - pocket_wall - 1.0, amg_y0 - fit - pocket_wall - 0.6, amg_x0 + amg_w + fit + pocket_wall + 1.0, case_h, cp_zcap],
    ["gauge",  0, 0, mx_pocket[0] + 6, mx_pocket[1] + 6, back_floor + 3.8],
    ["hat_full", hat_x0 - hat_fit_x - pocket_wall - 1.0, hat_y0 - hat_fit_y - pocket_wall - 1.0, hat_x1 + hat_fit_x + pocket_wall + 1.0, hat_y0 + hat_l + hat_fit_y + pocket_wall + 1.0, back_floor + hat_pocket_depth],
    ["sd",     sd_x0 - sd_fit - sd_wall - 1.0, sd_y0 - sd_fit - sd_wall - 1.0, sd_x0 + sd_l + sd_fit + sd_wall + 1.0, sd_y0 + sd_w + sd_fit + sd_wall + 1.0, cp_zcap],   // v0.4n: tray cut only, the printed coupon is sd_coupon.scad
    ["switch", btn_x - 5.0, btn_y[0] - 5.5, btn_x + 4.5, btn_y[0] + 5.5, 12]
];   // v0.4p: bridge_hook coupon dropped (open hooks replaced by closed bridges, see bridge_closed_coupon)
function cp_row(n) = [for (c = cp_list) if (c[0] == n) c][0];
module gauge_fit_coupon() {   // 1.0 mm plate, 3 mm margin, mount on the top face, no label, bed face flat
    m = 3.0;
    translate([m, m, 0]) {
        translate([-m, -m, 0]) cube([mx_pocket[0] + 2 * m, mx_pocket[1] + 2 * m, back_floor]);
        translate([0, 0, back_floor]) gauge_mount();
    }
}
function is_hat_hk(n) = len(n) > 4 && n[0] == "h" && n[1] == "a" && n[2] == "t" && n[3] == "_";
module hat_fit_coupon() {   // full HAT mount on a thin floor (same hat_mount() and clips as the tray), no other tray features, no labels
    c = cp_row("hat_full");
    translate([-c[1], -c[2], 0]) union() {
        difference() {
            union() {
                translate([c[1], c[2], 0]) cube([c[3] - c[1], c[4] - c[2], back_floor]);
                hat_mount();
            }
            for (h = hk_list) if (is_hat_hk(h[10])) hook_window(h[0], h[1], h[2], h[4], h[9], h[5]);
        }
        for (h = hk_list) if (is_hat_hk(h[10])) snap_hook(h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], h[8]);
    }
}
// colour-coded copy of the HAT coupon for the PNG only (walls grey blue, posts and pegs orange, rails yellow, clips magenta); the STL comes from hat_fit_coupon()
module hat_coupon_colour() {
    c = cp_row("hat_full");
    module wins() { for (h = hk_list) if (is_hat_hk(h[10])) hook_window(h[0], h[1], h[2], h[4], h[9], h[5]); }
    module posts(g = 0) { for (hx = [hat_hole_side, hat_w - hat_hole_side], hy = [hat_hole_end, hat_l - hat_hole_end])
        translate([hat_x0 + hx, hat_y0 + hy, back_floor - 0.4 - g]) { cylinder(d = hat_post_d + g, h = hat_post_h + 0.4 + 2 * g); cylinder(d = hat_peg_d + g, h = hat_post_h + 0.4 + hat_peg_h + 2 * g); } }
    translate([-c[1], -c[2], 0]) {
        color([0.42, 0.55, 0.68]) union() { translate([c[1], c[2], 0]) cube([c[3] - c[1], c[4] - c[2], back_floor]); difference() { hat_pocket_walls(); wins(); } }
        color([0.95, 0.5, 0.1]) difference() { posts(); wins(); }
        color([0.95, 0.85, 0.2]) difference() { hat_supports(); posts(0.02); wins(); }
        color([0.9, 0.1, 0.7]) for (h = hk_list) if (is_hat_hk(h[10])) snap_hook(h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], h[8]);
    }
}
module fit_coupon(n) {
    if (n == "gauge") gauge_fit_coupon();
    else if (n == "hat_full") hat_fit_coupon();
    else { c = cp_row(n); translate([-c[1], -c[2], floor_ext]) intersection() { back(); translate([c[1], c[2], -1]) cube([c[3] - c[1], c[4] - c[2], c[5] + 1]); } }
}

// ============================ STACK-UP TABLE ============================
function r2(v) = round(v * 100) / 100;
function r1(v) = round(v * 10) / 10;
module row(name, top, note) {
    echo(str(name, " | top of part z=", r2(top), " | clear to ", note));
}
module stack_tables() {
    echo("=== PI READER STACK-UP (z measured from the outside of the back) ===");
    echo(str("outer ", r2(case_w), " x ", case_h, " x ", t_main, " mm (W x H x T), case x ", case_x0, "..", case_x1, " in the model frame, flat one-piece front, spine (glass pocket edge ", r2(glass_pocket_x1), " to case edge) ", r2(case_x1 - glass_pocket_x1), ", left of the glass pocket ", r2(glass_x0 - case_x0)));
    echo(str("cavity behind glass pocket: floor top ", back_floor, " to glass back ", z_glass_back, " = ", r2(cavity_h), " (", r2(cavity_h + glass_pocket_d), " incl. glass pocket)"));
    echo(str("ZONE glass      : back floor ", back_floor, " + cavity ", r2(cavity_h), " + glass pocket ", glass_pocket_d, " + front plate ", front_plate, " = ", r2(back_floor + cavity_h + glass_pocket_d + front_plate), " (limit 14 in v0.4c)"));
    echo(str("front plate  : ", front_plate, " = clear skin ", r2(bez_skin), " (outside) + bezel recess ", bez_t, " (inside); through window ", r2(win_w + 2 * win_cut_extra), " x ", r2(win_h + 2 * win_cut_extra), " at (", r2(win_x0 - win_cut_extra), ",", r2(win_y0 - win_cut_extra), "), chamfer ", win_chamfer, ", skin overlaps the bezel by >= ", r2(trim_t - win_cut_extra), " around the window"));
    echo(str("glass stack  : plate/bezel underside z=", z_plate_in, ", glass z=", r2(glass_z0), "..", z_plate_in, ", foam ", foam_t, " (z ", r2(z_backer_top), "..", r2(glass_z0), "), backer ", backer_t, " (z ", r2(z_backer_bot), "..", r2(z_backer_top), ")"));
    echo(str("behind backer: insert top ", r2(back_floor + ins_h), ", gauge ", r2(mx_pcb_z0 + mx_h), ", amigo ", r2(back_floor + amg_h), ", pocket tops ", r2(back_floor + amg_pocket_depth), "/", r2(back_floor + mx_rest + 1.6 + 0.6), ", amigo pin tops ", r2(amg_pcb_z0 + amg_pin_h), "; min clearance to backer ", r2(z_backer_bot - max(back_floor + ins_h, mx_pcb_z0 + mx_h, back_floor + amg_pocket_depth, amg_pcb_z0 + amg_pin_h))));
    echo(str("bezel        : UNIFORM TRIM ", trim_t, " mm black on all four sides of the window (body x ", r2(trim_x0), "..", r2(trim_x1), ", y ", r2(trim_y0), "..", r2(trim_y1), ", corner r ", trim_r, "), spine side rim x ", r2(glass_pocket_x1), "..", r2(bez_x1), " (over the glass ring), ", bez_t, " thick + ring down to z=", r2(z_backer_bot), " (total ", r2(z_plate_in + bez_t - z_backer_bot), "), window ", r2(win_w), " x ", r2(win_h), " at (", r2(win_x0), ",", r2(win_y0), "), ring ", rim_w, " wide, 2 magnet lugs ", r2(mag_pad_w), " x ", r2(mag_pad_l), ", ring and lugs clipped ", r2(bez_inset), " from the case edge"));
    echo(str("trim check   : window to case edge L/R/B/T = ", r2(win_x0 - case_x0), "/", r2(case_x1 - win_x0 - win_w), "/", r2(win_y0), "/", r2(case_h - win_y0 - win_h), "; black body edge inset L/B/T = ", r2(trim_x0 - case_x0), "/", r2(trim_y0), "/", r2(case_h - trim_y1), ", recess edge inset (min) ", r2(min(trim_y0, case_h - trim_y1) - fit), " (tongue root needs >= 1.8), body to glass edge on the right: gap ", r2(glass_pocket_x1 - trim_x1)));
    for (p = left_mags()) echo(str("trim check   : left magnet (", p[0], ",", p[1], ") x ", r2(p[0] - mag_pocket_l * 0 - mag_w / 2), "..", r2(p[0] + mag_w / 2), " vs black body edge x ", r2(trim_x0), " (the lug carries it, black ear from x ", r2(max(p[0] - mag_pad_w / 2, case_x0 + bez_inset)), ")"));
    echo(str("trim check   : reed post x ", r2(reed_pt[0] - reed_post_w / 2), "..", r2(reed_pt[0] + reed_post_w / 2), " y ", r2(reed_pt[1] - reed_post_l / 2), "..", r2(reed_pt[1] + reed_post_l / 2), "; upper left lug covers x ", r2(max(mag_left_x - mag_pad_w / 2, case_x0 + bez_inset)), "..", r2(mag_left_x + mag_pad_w / 2), " y ", r2(140 - mag_pad_l / 2), "..", r2(140 + mag_pad_l / 2)));
    echo(str("backer       : ", r2(glass_w - 2 * backer_inset), " x ", r2(glass_h - 2 * backer_inset), " x ", backer_t, " at x ", r2(glass_x0 + glass_ox + backer_inset), ", y ", r2(glass_y0 + glass_oy + backer_inset), ", ribbon notch ", bk_notch_w, " wide x ", bk_notch_d, " deep, ribbon bend r ", bend_r, " clear"));
    echo(str("ZONE flat front: ONE thickness ", t_main, " everywhere, lid plate z ", z_plate_in, "..", t_main, " (", front_plate, "), glass pocket ", glass_pocket_d, " deep + window well ", front_plate, " - bezel/clear skins as before, joint plane z=", z_split, ", boss split z=", z_boss));
    echo(str("ZONE button cap : cap top z=", r2(cap_z0 + cap_top), " (lid face ", t_main, ", cap stands ", r2(cap_z0 + cap_top - t_main), " proud, cap height ", r2(cap_top), "), total thickness with the floor layer ", r2(t_main + floor_ext)));
    echo(str("battery  : insert top z=", r2(back_floor + ins_h), ", cell top z=", r2(back_floor + ins_floor + cell_t), ", glass back z=", r2(z_glass_back), ", gap over insert ", r2(z_glass_back - back_floor - ins_h), ", over cell ", r2(z_glass_back - back_floor - ins_floor - cell_t)));
    echo(str("cell pocket slack: ", ins_in_l - cell_l, " x ", ins_in_w - cell_w, " x ", ins_in_h - cell_t, " (L x W x T)"));
    echo(str("hat      : v0.4l upside down, posts/rails top z=", r2(hat_pcb_z0), ", PCB z=", r2(hat_pcb_z0), "..", r2(hat_pcb_top), ", header top z=", r2(back_floor + hat_stack), ", gap header to backer underside ", r2(z_backer_bot - back_floor - hat_stack), ", walls to z=", r2(back_floor + hat_pocket_depth), ", peg top z=", r2(hat_pcb_z0 + hat_peg_h), " (", r2(hat_pcb_top - hat_pcb_z0 - hat_peg_h), " under the PCB top)"));
    echo(str("hat      : rails W keep-out v ", hat_keep_w(), ", E keep-out v ", hat_keep_e(), ", JST slot y ", r2(hat_jst_cy - hat_jst_slot_w / 2), "..", r2(hat_jst_cy + hat_jst_slot_w / 2), ", clip v ", hat_hk_v));
    echo(str("amigo    : component side down, PCB z=", r2(amg_pcb_z0), "..", r2(amg_pcb_z0 + amg_pcb), " (top ", r2(back_floor + amg_h), "), pocket to z=", r2(back_floor + amg_pocket_depth), ", gap to front plate underside ", r2(z_plate_in - back_floor - amg_h), "; posts d", amg_post_d, " to z=", r2(amg_pcb_z0), ", USB-C centre z=", r2(usb_z)));
    echo(str("pwr btn  : v0.4o D boss ", pwr_sh_d, " (west flat ", pwr_flat, ", north flat ", pwr_north, ") to z=", pwr_boss_top, ", bore d", pwr_hole_d, " at (", r2(amg_x0 + amg_pwr_x), ",", r2(amg_y0 + amg_pwr_y), "), plunger shaft d", pwr_shaft_d, " x ", pwr_shaft_l, " (", pwr_proud, " out of the bed face), head ", pwr_sh_t, ", head top z=", r2(pwr_boss_top + pwr_sh_t), ", button face z=", r2(amg_pcb_z0 - pwr_btn_h), " (ASSUMED 2.0 housing), gap ", r2(amg_pcb_z0 - pwr_btn_h - pwr_boss_top - pwr_sh_t)));
    echo(str("max17048 : v0.4k panel mount, PCB x ", r2(mx_x0), "..", r2(mx_x1), ", y ", r2(mx_y0), "..", r2(mx_y1), " (bottom = Amigo PCB bottom ", r2(amg_y0), "), v0.4p turned ", mx_rot, " deg, both plugs north, rear y ", r2(mx_pr_n), ", cable gap clear (fence to Amigo wall) ", r2(mx_gap_clear), ", board to board ", r2(mx_gap_board), ", west fence to insert ", r2((mx_in_x0 - mx_fence_t) - (ins_x0 + ins_w)), ", top z=", r2(mx_pcb_z0 + mx_h), ", gap to backer ", r2(z_backer_bot - mx_pcb_z0 - mx_h), ", floor z ", back_floor, " (mount sinks 0.5, bed skin 0.5)"));
    echo(str("hat      : pocket ", r2(hat_w + 2 * hat_fit_x), " x ", r2(hat_l + 2 * hat_fit_y), " (", hat_fit_x, " per side x ", hat_fit_y, " per end on ", hat_w, " x ", hat_l, "), stack ", hat_stack, " top z=", r2(back_floor + hat_stack), "; FPC cutout y ", r2(hat_fpc_cut_y0), "..", r2(hat_fpc_cut_y1)));
    echo(str("amigo    : amigo_len=", amigo_len, " (measured 2026-11-15), board x ", r2(amg_x0), "..", r2(amg_x0 + amg_w), " y ", r2(amg_y0), "..", r2(amg_y1), ", MIRRORED: holes ", [for (p = amg_holes()) [r2(amg_x0 + p[0]), r2(amg_y0 + p[1])]], ", PWR (", r2(amg_x0 + amg_pwr_x), ",", r2(amg_y0 + amg_pwr_y), "), BAT x ", r2(bat_x), ", DEVICE x ", r2(dev_x), ", USB-C x ", r2(amg_x0 + amg_usb_x)));
    echo(str("sd       : v0.4n pocket ", r2(sd_l + 2 * sd_fit), " x ", r2(sd_w + 2 * sd_fit), " (", sd_fit, " per side, X along the card axis), walls ", sd_wall, " to z=", r2(sd_wall_top), ", PCB z=", r2(sd_seat), "..", r2(sd_top), " on 1.2 supports, socket top z=", r2(sd_top + sd_sock_h), " (ASSUMED), card slot open y ", r2(sd_y0 + sd_slot_y0), "..", r2(sd_y0 + sd_slot_y1), ", card y ", r2(sd_card_y - 5.5), "..", r2(sd_card_y + 5.5)));
    for (a = za_spec) echo(str("ANCHOR|", a[0], "|", a[1], "|", a[2], "|", a[3], "|", a[4], "|", a[5], "|", za_fp(a), "|", za_slot(a), "|", a[6]));
    echo(str("ANCHORZ|", back_floor, "|", za_slot_h, "|", za_roof, "|", za_top, "|", za_slot_w, "|", za_clear, "|", za_band));
    for (h = hk_list) echo(str("HOOK|", h[10], "|w ", h[5], "|lip z ", r2(h[3] + h[7]), "|top ", r2(min(h[6], hk_top(h[3], h[7], h[8]))), "|root z ", r2(h[4]), "|strain ", round(hk_strain(h[3], h[4], h[7]) * 1000) / 10, " %"));
    echo(str("HOOK|tact x8|w ", hk_w, "|lip z ", r2(z_tact_top + hk_gap), "|top ", r2(hk_top(z_tact_top)), "|root z ", r2(z_tact_bottom), "|strain ", round(hk_strain(z_tact_top, z_tact_bottom) * 1000) / 10, " % (cap underside at full travel ", r2(cap_z0 - cap_pretravel), ")"));
    echo(str("pico     : BARE board FLIPPED (parts to the back): parts z=", r2(pico_pcb_z0 - pico_parts_h), "..", r2(pico_pcb_z0), " (", r2(pico_pcb_z0 - pico_parts_h - back_floor), " off the floor), PCB z=", r2(pico_pcb_z0), "..", r2(pico_pcb_top), ", pocket ", pico_in_w, " x ", pico_in_l, " (", pico_in_w, " x ", r2(pico_in_l - pico_usb_over), " board + ", pico_usb_over, " USB nose), depth ", pico_pocket_depth, " above the floor (walls to z=", r2(back_floor + pico_pocket_depth), "), gap from the wall tops to the backer underside ", r2(z_backer_bot - back_floor - pico_pocket_depth), " (limit: pocket tops <= ", r2(z_backer_bot - 0.15), ", max depth ", r2(z_backer_bot - 0.15 - back_floor), "), wire top ", r2(pico_zc + h_sig_d / 2), " (crossing wires), gap to backer underside ", r2(z_backer_bot - pico_zc - h_sig_d / 2), ", HAT cable crossing top ", r2(pico_zc + h_cab_d / 2), ", P01 (26 AWG) top ", r2(7.2 + h_pwr_d / 2), " gap ", r2(z_backer_bot - 7.2 - h_pwr_d / 2), ", skin behind the pocket ", back_floor));
    echo(str("pico access: v0.4t USB UP (micro-B faces north, toward the top edge), NO micro-B opening, flash with the front off or machine.bootloader(). SWD pads at (", r2(pico_xy(pico_swd_u[0], pico_swd_v)[0]), "..", r2(pico_xy(pico_swd_u[2], pico_swd_v)[0]), ",", r2(pico_xy(pico_swd_u[1], pico_swd_v)[1]), ") on the pad face; no BOOTSEL hole (v0.4t). posts at ", [for (hx = [-1, 1], hy = [pico_hole_edge, pico_hole_edge + pico_hole_pitch_y]) pico_rp([pico_x0 + pico_w / 2 + hx * pico_hole_pitch_x / 2, pico_y0 + hy])], ", USB shell front y ", r2(pico_rp([0, pico_y0 - pico_usb_over])[1])));
    for (w = harness) echo(str("WPT|", w[0], "|", w[7], "|", w[8]));
    for (w = harness) echo(str("WIRE|", w[0], "|", w[1], "|", w[2], "|", w[3], "|", w[4], "|", w[5], "|", w[6], "|", r1(plen(w[8])), "|", r1(plen(w[8]) + w[9])));
    echo(str("microSD  : INTERNAL north of the Pico, shield x ", r2(sd_x0), "..", r2(sd_x0 + sd_l), ", y ", r2(sd_y0), "..", r2(sd_y0 + sd_w), ", walls x ", r2(sd_x0 - sd_fit - sd_wall), "..", r2(sd_x0 + sd_l + sd_fit + sd_wall), " y ", r2(sd_y0 - sd_fit - sd_wall), "..", r2(sd_y0 + sd_w + sd_fit + sd_wall), ", card centre y=", sd_card_y, ", card tip x=", r2(sd_x0 - sd_card_out), " (wall at x 2: ", r2(sd_x0 - sd_card_out - wall_t), " free), top z=", r2(back_floor + sd_h), ", card mid z=", r2(sd_slot_z), ", gap to Pico antenna end y=55: ", r2(sd_y0 - 55), ", N wall to insert wall y=", ins_y0, ": ", r2(ins_y0 - sd_y0 - sd_w - sd_fit - sd_wall)));
    for (n = concat(sd_pins_s, sd_pins_n)) echo(str("SDPIN|", n, "|", r2(sd_pin(n)[0]), "|", r2(sd_pin(n)[1])));
    echo(str("CLR|sd socket top|", r2(sd_top + sd_sock_h), "|", r2(z_backer_bot - sd_top - sd_sock_h)));
    echo(str("CLR|sd wall / hook top|", r2(sd_wall_top), "|", r2(z_backer_bot - sd_wall_top)));
    echo(str("gauge flip check (NOT applied): flipped board would put the pad face at z=", r2(back_floor + mx_h), " (1.2 skin + ", r2(mx_h - 1.6), " plug + 1.6 PCB), wire top at z=", r2(back_floor + mx_h + h_sig_d), " vs backer underside ", r2(z_backer_bot), ", short by ", r2(back_floor + mx_h + h_sig_d - z_backer_bot), " mm"));
    echo(str("button   : y=", btn_y, " x=", btn_x, " pitch ", btn_pitch, ", pillar top z=", r2(z_pillar_top), ", tact body bottom z=", r2(z_tact_bottom), ", plunger top z=", r2(z_plunger_top), ", cap (", btn_style, ") underside z=", r2(cap_z0), ", flange ", cap_flange_extra, " wide x ", cap_flange_t, " thick + 45 deg cone ", cap_flange_extra, " high, funnel gap ", cap_fun_gap, ", cap rests on the funnel, pre-travel at rest = ", cap_pretravel));
    echo(str("joint    : v0.4c at the FRONT EDGE z=", z_split, ". Tongue ", tongue_t, " wide x ", tongue_h, " tall on the LID underside (inset ", joint_out + tongue_fit, "..", joint_out + tongue_fit + tongue_t, ", z ", z_split - tongue_h, "..", z_split, "), groove ", groove_w, " x ", groove_d, " cut down into the TRAY wall top (inset ", joint_out, "..", joint_out + groove_w, "), clearance ", tongue_fit, " per side and ", r2(groove_d - tongue_h), " on top, wall each side of the groove ", joint_out, " outside / ", r2(joint_wall - joint_out - groove_w), " inside, tray wall ", joint_wall, " over the joint (inward ledge ", r2(joint_wall - wall_t), " wide z ", z_split - groove_d, "..", z_split, ", 45 deg ramp down to z=", r2(z_split - groove_d - (joint_wall - wall_t)), "), ", len(joint_breaks), " breaks (the 3 left wall posts)"));
    echo(str("lid wall post: left bosses at x ", lpost_pts[0][0], " y ", [for (p = lpost_pts) p[1]], " merge with the case wall: the lid has a post from z ", z_boss, " to ", z_split, " flush with the outside, the tray wall is notched by it (+", fit, " per side)"));
    echo(str("cap face : body to z ", r2(cap_z0 + cap_top - cap_inlay_t), ", last ", cap_inlay_t, " mm (2 layers of 0.2) is the icon and a ", cap_rim_w, " edge ring in the second colour. No dish. Print flange down. Height ", r2(cap_top)));
    echo(str("ribbon   : exits glass edge at z=", r2(ribbon_z), ", return strand z=", r2(ribbon_z - 2 * bend_rc), ", bend inner r=", bend_r, ", return strand ends at hat edge x=", r2(hat_x1), " (v0.4l connector under the PCB, mouth z ~", r2(hat_pcb_z0 - hat_fpc_h / 2), " ASSUMED)"));
    echo(str("ribbon bay apex x=", r2(glass_pocket_x1 + bend_rc + ribbon_t), ", ribbon centre y=", r2(ribbon_cy)));
    echo(str("insert   : lid boss insert hole z ", z_boss, "..", z_boss + insert_hole_depth, ", top ", z_boss + insert_hole_depth, " vs plate underside ", z_plate_in, " = ", r2(z_plate_in - z_boss - insert_hole_depth), " solid + ", front_plate, " plate over the hole, boss length ", z_split - z_boss));
    echo(str("screws   : M2 x ", z_boss + floor_ext - (bed_cbore ? screw_cbore_depth : 0) + insert_len - 0.4, " recommended (M2x6), ", len(boss_pts), " pcs"));
    echo(str("trigger  : v0.4h centre (", cov_trig_pt[0], ",", cov_trig_pt[1], "), south end y ", r2(reed_pt[1] - reed_glass_l / 2), ", north end y ", r2(reed_pt[1] + reed_glass_l / 2), ", glass centre (", reed_pt[0], ",", reed_pt[1], "), magnet y ", r2(cov_trig_pt[1] - mag_l / 2), "..", r2(cov_trig_pt[1] + mag_l / 2), ", north edge is ", r2(reed_pt[1] - (cov_trig_pt[1] + mag_l / 2)), " mm south of the glass centre (need >= 2), gap magnet bottom to glass top ", r2((cov_z0 + cov_skin + cov_mag_dz) - (reed_post_top - reed_pocket_d + reed_glass_d)), " mm"));
    echo(str("cover TPU : pocket ", cov_pocket_w, " x ", cov_pocket_l, " x ", cov_pocket_t, " (magnet ", mag_w, " x ", mag_l, " x ", mag_t, ", air gap ", r2(cov_pocket_t - mag_t), ", clearance per side ", r2((cov_pocket_w - mag_w) / 2), " x ", r2((cov_pocket_l - mag_l) / 2), "), skin ", cov_skin, ", roof ", r2(cov_roof), ", total ", cov_t, ", PRINT outer face down: roof ", r2(cov_roof), " on the bed, pocket z ", r2(cov_roof), "..", r2(cov_pause), ", skin ", cov_skin, " on top, pause at h ", r2(cov_pause), ", magnet z ", cov_z0 + cov_skin + cov_mag_dz, "..", cov_z0 + cov_skin + cov_mag_dz + mag_t, " in the model frame, gap on the inner side ", r2(cov_mag_dz)));
    for (p = mag_pts) echo(str("magnet   : (", p[0], ",", p[1], ") pocket z=", r2(p[2] - mag_pocket_t), "..", r2(p[2]), ", skin to the outside face ", r2((p[0] > spine_x0 ? t_spine : t_main) - p[2])));
    echo(str("reed     : MKA14103 pocket ", reed_pocket_l, " x ", reed_pocket_w, " x ", reed_pocket_d, " at (", reed_pt[0], ",", reed_pt[1], "), lead channels ", reed_chan_w, " x ", reed_chan_l, " each end, post top z=", r2(reed_post_top), ", glass top z=", r2(reed_post_top - reed_pocket_d + reed_glass_d), ", bar underside z=", r2(mag_pts[1][2] - mag_pocket_t), ", gap post/glass to bar ", reed_mag_gap, "/", r2(mag_pts[1][2] - mag_pocket_t - (reed_post_top - reed_pocket_d + reed_glass_d))));
    echo(str("screen_pad: z ", r2(z_backer_top), "..", r2(z_backer_top + pad_t), ", ", pad_t, " thick, size ", r2(glass_w - 2 * backer_inset - 2 * pad_inset), " x ", r2(glass_h - 2 * backer_inset - 2 * pad_inset), ", frame ", pad_frame, ", grid ", pad_line, " lines on ~", pad_pitch, " pitch"));
    echo(str("lead 1 (cell to gauge plug A) routed ", r2(plen(harness[idx_of("L01")][8])), " / ", r2(plen(harness[idx_of("L02")][8])), " mm (+ / -), cell lead as supplied ", lead_len, " mm"));
    echo(str("lead 2 (gauge plug B to Amigo BAT) routed ", r2(plen(harness[idx_of("L03")][8])), " / ", r2(plen(harness[idx_of("L04")][8])), " mm (+ / -)"));
    echo(str("front window ", r2(win_w), " x ", r2(win_h), " at (", r2(win_x0), ",", r2(win_y0), "); uniform black trim ", trim_t, " on all four sides (window to case edge: left ", r2(win_x0 - case_x0), ", right ", r2(case_x1 - win_x0 - win_w), ", bottom ", r2(win_y0), ", top ", r2(case_h - win_y0 - win_h), ")"));
    echo(str("CAP      : cap underside z=", r2(cap_z0), ", flange z ", r2(cap_z0), "..", r2(cap_z0 + cap_flange_t), ", cap height ", r2(cap_top), " (was 3.2), top z=", r2(cap_z0 + cap_top), ", funnel apex z=", r2(cap_z0 + cap_flange_t + cap_flange_extra + cap_fun_gap), ", clear ring above the funnel ", r2(t_main - (cap_z0 + cap_flange_t + cap_flange_extra + cap_fun_gap - cap_clear)), ", tact plunger top z=", r2(z_plunger_top), " pretravel ", cap_pretravel, ", pillar top z=", r2(z_pillar_top), ", pillar wire z=", r2(btn_zs), " (slot floor ", r2(z_pillar_top - pillar_seat), ")"));
    echo(str("SPINE    : cap flange x ", r2(btn_x - cap_w / 2 - cap_flange_extra), "..", r2(btn_x + cap_w / 2 + cap_flange_extra), ", tray ledge inner x ", r2(case_x1 - joint_wall), " (", r2(case_x1 - joint_wall - (btn_x + cap_w / 2 + cap_flange_extra)), " clear), ribbon bend outer x ", r2(glass_pocket_x1 + bend_rc + ribbon_t), ", pillar wall x ", r2(btn_x + pillar_w / 2), ", wall inner x ", r2(case_x1 - wall_t)));
    echo(str("CLR|insert|", r2(back_floor + ins_h), "|", r2(z_backer_bot - back_floor - ins_h)));
    echo(str("CLR|cell|", r2(back_floor + ins_floor + cell_t), "|", r2(z_backer_bot - back_floor - ins_floor - cell_t)));
    echo(str("CLR|gauge|", r2(mx_pcb_z0 + mx_h), "|", r2(z_backer_bot - mx_pcb_z0 - mx_h)));
    echo(str("CLR|amigo pocket top|", r2(back_floor + amg_pocket_depth), "|", r2(z_backer_bot - back_floor - amg_pocket_depth)));
    echo(str("CLR|amigo pin tops|", r2(amg_pcb_z0 + amg_pin_h), "|", r2(z_backer_bot - amg_pcb_z0 - amg_pin_h)));
    echo(str("CLR|hat stack|", r2(back_floor + hat_stack), "|", r2(z_backer_bot - back_floor - hat_stack)));
    echo(str("CLR|reed post top|", r2(reed_post_top), "|", r2(mag_pts[1][2] - mag_pocket_t - reed_post_top), " to the bar pocket bottom"));
    echo(str("hat pocket x ", r2(hat_x0), "..", r2(hat_x1), ", y ", r2(hat_y0), "..", r2(hat_y0 + hat_l)));
}

// ============================ DISPATCH ============================
if (echo_tables) stack_tables();
if (part == "assembly") assembly();
else if (part == "harness") { color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0, 0.25]) back(); color([0.1, 0.5, 0.1, 0.5]) comp_pico(); color([0, 0.6, 0.2, 0.4]) comp_hat(); color([0, 0.6, 0.7, 0.4]) comp_max(); color([0.2, 0.3, 0.9, 0.4]) comp_sd(); color([0.9, 0.8, 0.1, 0.3]) comp_cell(); color([0.9, 0.1, 0.2, 0.4]) comp_amigo(); color([0.7, 0.7, 0.7]) for (y = btn_y) comp_tact(y); color([0.4, 0.2, 0.6]) comp_reed(); }
else if (part == "section_pico_y") difference() { union() { color([0.75, 0.9, 1.0, 0.8]) back(); color([0.1, 0.5, 0.1]) comp_pico(); color([1, 0.5, 0]) comp_harness(); } translate([0, -1, -1]) cube([200, 30.0 + 1, 40]); }
else if (part == "section_pico_x") difference() { union() { color([0.75, 0.9, 1.0, 0.8]) back(); color([0.1, 0.5, 0.1]) comp_pico(); color([1, 0.5, 0]) comp_harness(); } translate([-1, -1, -1]) cube([46.7 + 1, 200, 40]); }
else if (part == "section_pico_sd") { slab = [47.5, -1, -1]; color([0.75, 0.9, 1.0]) intersection() { back(); translate(slab) cube([2.0, 200, 40]); } color([0.1, 0.5, 0.1]) intersection() { comp_pico(); translate(slab) cube([2.0, 200, 40]); } color([0.2, 0.3, 0.9]) intersection() { comp_sd(); translate(slab) cube([2.0, 200, 40]); } color([1, 0.5, 0]) intersection() { comp_harness(); translate(slab) cube([2.0, 200, 40]); } }   // 2 mm slab from x=47.5 across the Pico and the SD shield: back floor, Pico parts and PCB, SD shield, wire dots, gap to the backer
else if (part == "sd_area") { color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0, 0.35]) back(); color([0.2, 0.3, 0.9, 0.8]) comp_sd(); }
else if (part == "pico_sd_area") { color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0, 0.3]) back(); color([0.1, 0.5, 0.1, 0.45]) comp_pico(); color([0.2, 0.3, 0.9, 0.8]) comp_sd(); }
else if (part == "section_sd_y") difference() { union() { color([0.75, 0.9, 1.0, 0.8]) back(); color([0.2, 0.3, 0.9]) comp_sd(); } translate([-1, -1, -1]) cube([200, sd_cy + 1, 40]); }
else if (part == "amigo_area") { color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0, 0.35]) back(); %comp_amigo(); }
else if (part == "comp_harness") comp_harness();
else if (part == "tray_top") { color([0.42, 0.55, 0.68]) back(); color([0.95, 0.95, 0.2]) translate([0, 0, 0.02]) wire_bridges(); color([1, 0.1, 0.8]) translate([0, 0, 0.02]) { all_hooks(); for (y = btn_y) for (sx = [-1, 1]) tact_lip(sx, y); gauge_bay(); } color([0.95, 0.95, 0.95, 0.5]) battery_insert(); color([0, 0.6, 0.2, 0.55]) comp_hat(); color([0.9, 0.8, 0.1, 0.35]) comp_cell(); color([0.9, 0.1, 0.2, 0.55]) comp_amigo(); color([0, 0.6, 0.7, 0.6]) comp_max(); color([0.1, 0.5, 0.1, 0.55]) comp_pico(); color([0.2, 0.3, 0.9, 0.6]) comp_sd(); color([0.7, 0.7, 0.7]) for (y = btn_y) comp_tact(y); color([0.4, 0.2, 0.6]) comp_reed(); color([0.9, 0.2, 0.2]) comp_plugs(); color([1, 0.5, 0, 1]) comp_harness(); }
else if (part == "tray_only") color([0.75, 0.9, 1.0]) back();
// v0.4l HAT coupon views (png/03_hat_coupon.png): plain coupon, coupon with the board ghost, and a section through the south clips / posts
else if (part == "hat_coupon_view") hat_coupon_colour();
else if (part == "hat_coupon_ghost") { c = cp_row("hat_full"); hat_coupon_colour(); color([0, 0.6, 0.2, 0.45]) translate([-c[1], -c[2], 0]) comp_hat(); }
else if (part == "hat_coupon_section") { c = cp_row("hat_full"); cut = hat_y0 + hat_hole_end - c[2];
    difference() { union() { color([0.42, 0.55, 0.68]) fit_coupon("hat_full"); color([0, 0.6, 0.2]) translate([-c[1], -c[2], 0]) comp_hat(); } translate([-5, -5, -1]) cube([60, cut + 5, 30]); } }
else if (len(part) > 3 && part[0] == "c" && part[1] == "p" && part[2] == "_") fit_coupon([for (i = [3 : len(part) - 1]) part[i]][0] == undef ? "" : str_from(part, 3));
else if (part == "comp_channels") wire_bridges();
else if (part == "comp_bridges") wire_bridges();
else if (part == "obst_plan") {   // plan of everything above the floor top except the wire guides and the harness (tools/anchorcheck.py)
    projection() intersection() { back(); translate([-50, -50, back_floor + 0.05]) cube([400, 400, 40]); }
    projection() { battery_insert(); comp_hat(); comp_cell(); comp_amigo(); comp_max(); comp_pico(); comp_sd(); for (y = btn_y) comp_tact(y); comp_reed(); comp_plugs(); }
}
else if (part == "channels" || part == "bridges") { color([0.2, 0.45, 0.75]) wire_bridges(); color([1, 0.55, 0.1, 0.85]) comp_harness(); }
else if (part == "anchors_top") {   // floor light, everything standing on it dark, anchors yellow, harness orange
    color([0.80, 0.85, 0.90]) render() intersection() { back(); translate([-50, -50, -1]) cube([400, 400, back_floor + 1]); }
    color([0.30, 0.38, 0.50]) render() intersection() { back(); translate([-50, -50, back_floor + 0.001]) cube([400, 400, 40]); }
    color([0.95, 0.72, 0.05]) translate([0, 0, 0.02]) wire_anchors();
    color([1, 0.45, 0.05, 0.55]) comp_harness(); }
else if (part == "anchor_closeup") { a = za_spec[[for (i = [0 : len(za_spec) - 1]) if (za_spec[i][0] == za_pick) i][0]]; f = za_fp(a);
    intersection() { color([0.42, 0.55, 0.68]) back(); translate([(f[0] + f[2]) / 2 - 15, (f[1] + f[3]) / 2 - 15, -1]) cube([30, 30, 20]); }
    color([0.95, 0.75, 0.1]) zip_anchor(a); color([0.97, 0.97, 0.97]) za_tie_dummy(a); color([0.85, 0.2, 0.15]) za_wires_dummy(a); }
else if (part == "pico_area") { color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0, 0.35]) back(); color([0.1, 0.5, 0.1, 0.6]) comp_pico(); }
else if (part == "pico_back_view") { color([0.1, 0.5, 0.1]) comp_pico(); color([1, 0.5, 0, 1]) comp_harness(); color([0.75, 0.9, 1.0]) difference() { back(); translate([pico_in_x0 - 0.2, pico_y0 + 21, -1]) cube([pico_in_w + 0.4, 40, 2.4]); } }
else if (part == "sd_in_tray") intersection() { union() { color([0.42, 0.55, 0.68]) back(); color([0.25, 0.33, 0.42]) translate([0, 0, 0.02]) difference() { sd_walls(); sd_slots(); hook_windows(); } color([1, 0.1, 0.8]) translate([0, 0, 0.02]) all_hooks(); color([0.95, 0.95, 0.2]) translate([0, 0, 0.02]) sd_supports(); color([0.2, 0.3, 0.9, 0.55]) comp_sd(); color([1, 0.5, 0, 1]) comp_harness(); } translate([24, 54, -1]) cube([50, 42, 30]); }   // v0.4n close-up of the SD corner with the ghost and the SD wires
else if (part == "sd_wall_view") { color([0.2, 0.3, 0.9]) comp_sd(); color([0.75, 0.9, 1.0, 0.4]) back(); }
else if (part == "interior") { color([0.75, 0.9, 1.0, 0.45]) back(); color([0.95, 0.95, 0.95]) battery_insert(); ghosts(); color([0.05, 0.05, 0.05, 0.5]) backer(); color([0.25, 0.25, 0.3, 0.9]) screen_pad(); color([0.05, 0.05, 0.05, 0.6]) bezel(); }
else if (part == "exploded") { assembly_exploded(); }
else if (part == "section_spine") { slab = [-1, btn_y[1] - 1.0, -1]; sl = [200, 2.0, 40];
    color([0.75, 0.9, 1.0]) intersection() { back(); translate(slab) cube(sl); } color([0.75, 0.9, 1.0]) intersection() { front(); translate(slab) cube(sl); }
    color([0.05, 0.05, 0.05]) intersection() { bezel(); translate(slab) cube(sl); } color([0.05, 0.05, 0.05]) intersection() { backer(); translate(slab) cube(sl); }
    color([0.22, 0.22, 0.25]) intersection() { screen_pad(); translate(slab) cube(sl); } color([0.82, 0.84, 0.78]) intersection() { comp_glass(); translate(slab) cube(sl); }
    color([0.85, 0.15, 0.15]) intersection() { caps_assembled(); translate(slab) cube(sl); } color([0.7, 0.7, 0.7]) intersection() { comp_tact(btn_y[1]); translate(slab) cube(sl); }
    color([0.4, 0.2, 0.6]) intersection() { comp_mags(); translate(slab) cube(sl); } color([0.9, 0.8, 0.1]) intersection() { comp_ribbon(); translate(slab) cube(sl); }
    color([1, 0.5, 0]) intersection() { comp_harness(); translate(slab) cube(sl); } }
else if (part == "section_edge_x") { slab = [60.0, -1, -1]; sl = [2.0, 200, 40];   // x slab through the cell insert and the top wall: ledge, groove, tongue
    color([0.75, 0.9, 1.0]) intersection() { back(); translate(slab) cube(sl); } color([0.75, 0.9, 1.0]) intersection() { front(); translate(slab) cube(sl); }
    color([0.05, 0.05, 0.05]) intersection() { bezel(); translate(slab) cube(sl); } color([0.05, 0.05, 0.05]) intersection() { backer(); translate(slab) cube(sl); }
    color([0.82, 0.84, 0.78]) intersection() { comp_glass(); translate(slab) cube(sl); } color([0.95, 0.95, 0.95]) intersection() { battery_insert(); translate(slab) cube(sl); } }
else if (part == "section_usbc") { slab = [amg_x0 + amg_usb_x - 1.0, -1, -1]; sl = [2.0, 200, 40];   // x slab through the Amigo USB-C centre (x 125.1): tray, lid, glass stack, Amigo, harness
    color([0.75, 0.9, 1.0]) intersection() { back(); translate(slab) cube(sl); } color([0.75, 0.9, 1.0]) intersection() { front(); translate(slab) cube(sl); }
    color([0.05, 0.05, 0.05]) intersection() { bezel(); translate(slab) cube(sl); } color([0.05, 0.05, 0.05]) intersection() { backer(); translate(slab) cube(sl); }
    color([0.22, 0.22, 0.25]) intersection() { screen_pad(); translate(slab) cube(sl); } color([0.82, 0.84, 0.78]) intersection() { comp_glass(); translate(slab) cube(sl); }
    color([0.1, 0.5, 0.1]) intersection() { comp_amigo(); translate(slab) cube(sl); } color([1, 0.5, 0]) intersection() { comp_harness(); translate(slab) cube(sl); } }
else if (part == "cover_on") cover_view(false);
else if (part == "cover_open") cover_view(true);
else if (part == "cover") cover_set();
else if (part == "print_cover") print_cover();
else if (part == "cover_print_iso") cover_print_view();
else if (part == "back") back();
else if (part == "anchor_coupon") anchor_coupon();
else if (part == "amigo_pwr_plunger") amigo_pwr_plunger();
else if (part == "print_amigo_pwr_plunger") print_amigo_pwr_plunger();
else if (part == "front") front();
else if (part == "bezel") bezel();
else if (part == "backer") backer();
else if (part == "screen_pad") screen_pad();
else if (part == "print_screen_pad") print_screen_pad();
else if (part == "battery_insert") battery_insert();
else if (part == "caps") caps_assembled();
else if (part == "print_back") print_back();
else if (part == "print_front") print_front();
else if (part == "print_bezel") print_bezel();
else if (part == "print_backer") print_backer();
else if (part == "print_battery_insert") print_battery_insert();
else if (part == "print_caps") print_caps();
else if (part == "print_caps_black") print_caps_black();
else if (part == "print_caps_white") print_caps_white();
else if (part == "print_coupon_cap_black") print_coupon_cap_black();
else if (part == "print_coupon_cap_white") print_coupon_cap_white();
else if (part == "btnstrip") btnstrip();
else if (part == "btnstrip_black") btnstrip_black();
else if (part == "btnstrip_white") btnstrip_white();
else if (part == "print_btnstrip_black") print_btnstrip_black();
else if (part == "print_btnstrip_white") print_btnstrip_white();
else if (part == "coupon_btnstrip") coupon_btnstrip();
else if (part == "print_coupon_btnstrip_black") print_coupon_btnstrip_black();
else if (part == "print_coupon_btnstrip_white") print_coupon_btnstrip_white();
else if (part == "btnstrip_preview") { color([0.04, 0.04, 0.04]) btnstrip_black(); color([1, 1, 1]) btnstrip_white(); }
else if (part == "caps_preview") { color([0.04, 0.04, 0.04]) caps_assembled_black(); color([1, 1, 1]) caps_assembled_white(); }
else if (part == "coupon_corner") coupon_corner();
else if (part == "coupon_button_front") coupon_button_front();
else if (part == "coupon_bezel_corner") coupon_bezel_corner();
else if (part == "coupon_back_corner") coupon_back_corner();
else if (part == "coupon_pad") coupon_pad();
else if (part == "print_coupon_pad") print_coupon_pad();
else if (part == "coupon_cover_corner") coupon_cover_corner();
else if (part == "print_coupon_cover_corner") print_coupon_cover_corner();
else if (part == "print_coupon_back_corner") print_coupon_back_corner();
else if (part == "print_coupon_bezel_corner") print_coupon_bezel_corner();
else if (part == "print_coupon_corner") print_coupon_corner();
else if (part == "print_coupon_button_front") print_coupon_button_front();

function str_from(t, i) = i >= len(t) ? "" : str(t[i], str_from(t, i + 1));
for (c = cp_list) echo(str("COUPON|", c[0], "|", r2(c[3] - c[1]), " x ", r2(c[4] - c[2]), " x ", c[5]));
module assembly_exploded() {
    color([0.75, 0.9, 1.0, 0.4]) back();
    color([0.95, 0.95, 0.95]) translate([0, 0, 8]) battery_insert();
    color([0.05, 0.05, 0.05]) translate([0, 0, 22]) backer();
    color([0.22, 0.22, 0.25]) translate([0, 0, 26]) screen_pad();
    color([0.82, 0.84, 0.78]) translate([0, 0, 30]) comp_glass();
    color([0.05, 0.05, 0.05]) translate([0, 0, 38]) bezel();
    color([0.75, 0.9, 1.0, 0.3]) translate([0, 0, 52]) front();
    translate([0, 0, 66]) cover_set();     // v0.4e: the cover above the lid
}

// ============================ DUPONT MOCKUP GHOSTS AND VIEWS (render only, never exported) ============================
// Pico 2 W component side UP, USB north. Board y: dp_by_s .. dp_by_n. Pins 1..20 on the west edge, 21..40 on the east edge.
dp_pin_y1   = dp_by_n - 1.37;                  // pin 1 / pin 40 row
function dp_pin_y(k) = dp_pin_y1 - 2.54 * k;   // k = 0..19 from the USB end
dp_hdr_w    = 2.5;    // right angle header plastic depth across
dp_hdr_h    = 2.5;    // plastic height above PCB top
dp_pin_out  = 6.0;    // horizontal pin length past the plastic face
dp_pin_zc   = 1.27;   // pin centre above PCB top
dp_tail     = 1.2;    // trimmed solder tail under the PCB
dp_dup_l    = 14.0;   // DuPont housing length
dp_dup_h    = 2.54;
dp_dup_gap  = 0.2;    // housing mouth to header plastic
module dp_ghost_pico() {
    color([0.05, 0.45, 0.2, 0.75]) difference() {
        translate([dp_bx0, dp_by_s, dp_pcb_z0]) cube([pico_w, pico_l, pico_pcb]);
        for (h = dp_holes()) translate([h[0], h[1], -1]) cylinder(d = pico_hole_d, h = 20, $fn = 24);
    }
    // parts on top: RP2040 + flash area, RF can at the antenna (south) end, BOOTSEL, micro USB north
    color([0.12, 0.12, 0.12, 0.8]) {
        translate([(dp_bx0 + dp_bx1) / 2 - 3.5, dp_by_s + 22, dp_pcb_top]) cube([7, 7, 1.0]);
        translate([dp_bx0 + 4.1, dp_by_s + 7.6, dp_pcb_top]) cube([12.4, 10.5, 2.0]);
        translate([(dp_bx0 + dp_bx1) / 2 - 1.7, dp_by_n - 11.9 - 2.25, dp_pcb_top]) cube([3.4, 4.5, 1.6]);
    }
    color([0.75, 0.75, 0.78, 0.85]) translate([(dp_bx0 + dp_bx1) / 2 - 4.0, dp_by_n - 5.0, dp_pcb_top]) cube([8.0, 5.0 + 1.0, 2.6]);
    // M2x4 screws (head on the PCB top)
    color([0.55, 0.55, 0.58]) for (h = dp_holes()) translate([h[0], h[1], dp_pcb_top]) cylinder(d = 3.8, h = 1.3, $fn = 32);
}
module dp_ghost_headers() {
    for (sx = [-1, 1]) {
        x0 = sx < 0 ? dp_bx0 : dp_bx1 - dp_hdr_w;
        color([0.1, 0.1, 0.1, 0.85]) translate([x0, dp_pin_y(19) - 1.27, dp_pcb_top]) cube([dp_hdr_w, dp_pin_y(0) - dp_pin_y(19) + 2.54, dp_hdr_h]);
        color([0.85, 0.7, 0.2]) for (k = [0 : 19]) {
            yc = dp_pin_y(k);
            xa = sx < 0 ? dp_bx0 - dp_pin_out : dp_bx1;
            translate([xa, yc - 0.32, dp_pcb_top + dp_pin_zc - 0.32]) cube([dp_pin_out, 0.64, 0.64]);
            xp = sx < 0 ? dp_bx0 + 0.6 : dp_bx1 - 0.6 - 0.64;
            translate([xp, yc - 0.32, dp_pcb_z0 - dp_tail]) cube([0.64, 0.64, dp_tail + 0.01]);
        }
    }
}
// representative grouped housings: [side, first pin index k, pin count, colour]
dp_dups = [
    [-1, 0, 3, [0.85, 0.15, 0.15]], [-1, 3, 2, [0.1, 0.1, 0.1]], [-1, 6, 4, [0.95, 0.8, 0.1]], [-1, 11, 3, [0.15, 0.35, 0.85]], [-1, 15, 4, [0.2, 0.65, 0.25]],
    [ 1, 0, 4, [0.9, 0.45, 0.1]],  [ 1, 4, 3, [0.1, 0.1, 0.1]], [ 1, 8, 2, [0.85, 0.15, 0.15]], [ 1, 11, 4, [0.95, 0.95, 0.95]], [ 1, 16, 3, [0.15, 0.35, 0.85]]
];
module dp_ghost_duponts(wires = true) {
    for (d = dp_dups) {
        sx = d[0];  ya = dp_pin_y(d[1]) + 1.27;  yb = dp_pin_y(d[1] + d[2] - 1) - 1.27;
        xin = sx < 0 ? dp_bx0 - dp_dup_gap : dp_bx1 + dp_dup_gap;
        x0 = sx < 0 ? xin - dp_dup_l : xin;
        color([0.08, 0.08, 0.08, 0.9]) translate([x0, yb, dp_pcb_top + dp_pin_zc - dp_dup_h / 2]) cube([dp_dup_l, ya - yb, dp_dup_h]);
        if (wires) color(d[3]) for (k = [d[1] : d[1] + d[2] - 1]) {
            yc = dp_pin_y(k);
            xw = sx < 0 ? x0 - 2.2 : x0 + dp_dup_l;   // short wire stub
            translate([xw, yc, dp_pcb_top + dp_pin_zc]) rotate([0, 90, 0]) cylinder(d = 1.3, h = 2.2, $fn = 12);
        }
    }
}
module dp_ghosts() { dp_ghost_pico(); dp_ghost_headers(); dp_ghost_duponts(); }
module dp_view_overview() { color([0.62, 0.8, 0.92, 0.85]) back(); dp_ghosts(); }
module dp_view_closeup() { color([0.62, 0.8, 0.92, 0.9]) intersection() { back(); translate([2, -2, -1]) cube([86, 82, 20]); } dp_ghosts(); }
module dp_view_section() {
    // slab y 28.5 .. 30.5 across the tray, looking from the south
    intersection() { color([0.62, 0.8, 0.92]) back(); translate([0, 28.5, -1]) cube([84, 2.0, 20]); }
    intersection() { dp_ghosts(); translate([0, 28.5, -1]) cube([84, 2.0, 20]); }
    color([0.15, 0.15, 0.15, 0.35]) translate([10, 28.5, z_backer_bot]) cube([70, 2.0, backer_t]);
}
if (part == "dp_overview") dp_view_overview();
if (part == "dp_closeup") dp_view_closeup();
if (part == "dp_section") dp_view_section();
