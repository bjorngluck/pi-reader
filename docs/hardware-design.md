# Pi Reader hardware design v0.3 / v0.4 / v0.4b / v0.4c / v0.4d / v0.4e draft

Date: 2026-11-01 (v0.4 draft 2026-11-02). Case source: `case/pi_reader_case.scad` (OpenSCAD 2021.01). Status: v0.3 designed and clash tested in CAD, not printed yet. **v0.4 is a DRAFT, untested: do not print until the bench passes.** v0.4 changes only the Pico area, the wire harness and the access openings, see section 4a. **v0.4b (2026-11-02, this copy) is also a DRAFT, untested: do not print until the bench passes.** v0.4b removes the SD wall slot and the Pico USB opening, moves the SD shield inside next to the Pico, re-routes the harness (40 wires, 4437.7 mm routed, 5077.7 mm cut) and adds the battery power leads, see section 4b.

> **v0.4p (2026-11-16, this copy) is the FINAL design.** The gauge uses the Pico Panel gauge mount turned 90 degrees with both JST plugs up (north), its bottom lined up with the Amigo, and the Amigo sits 2 mm further east (x 103.2 to 126.2). Wire bridges are closed (two legs and a flat roof, no support), 4 mm along the wire, about every 3 cm. The Amigo PWR plunger, tact switch pocket, HAT mount and microSD mount are signed off on printed coupons. Decisions 59 and 60. Print the fit coupons first, then the full set from `case/stl/print/`.

> **v0.4j (2026-11-14, this copy) is a DRAFT, untested. DO NOT PRINT until the bench passes.** v0.4j moves the MAX17048 to the north courtyard, west of the Amigo (pads south, JST north toward the cell, STEMMA QT desoldered, decision 55), removes the v0.4i wire channels, and adds 15 printed bridge loops on the inner face of the back tray. 40 wires, 4063.2 mm routed, 4703.2 mm cut. The overall size stays 138.7 x 181 x 14.0.
>
> **v0.4i (2026-11-14) is a DRAFT, untested, history. DO NOT PRINT until the bench passes.** v0.4i added additive wire channels on the inner face of the back tray along every harness route (decision 54). Those channels are removed in v0.4j. Routes and cut lengths in v0.4i were unchanged from v0.4h.
>
> **v0.4e (2026-11-03, this copy) is a DRAFT, untested. DO NOT PRINT until the bench passes.** v0.4e adds the magnetic cover as a printed part (138.7 x 181 x 4.2), spaces the magnets symmetrically on both edges (x 9.75 and 130.5, y 31.5 and 149.5), prints all magnets in sealed pockets with a pause (no epoxy), moves the reed to (8.75, 106) with a fifth trigger magnet in the cover, sets the polarity per edge, and reroutes R01 and R02. Section 4e has the details, `harness.md` section 0 the wire changes. The case size, the screen, the gauge and the Amigo positions are unchanged from v0.4d.

> **v0.4d (2026-11-03) is a DRAFT, untested, history.** DO NOT PRINT until the bench passes.** v0.4d makes the black trim around the screen uniform (6.5 mm on all four sides), moves the Amigo 12.0 mm further west (x 101.2 to 124.2, behind the screen) and, to make that possible, moves the MAX17048 gauge to the south band. Same case outline (138.7 x 181 x 14.0). Section 4d describes it, sections 1 to 3 are updated to v0.4d, sections 4a to 4c are history.

> **v0.4c (2026-11-02) is a DRAFT, untested. DO NOT PRINT until the bench passes.** v0.4c changes the case only: flat one piece clear front, 14.0 mm thick everywhere, deep tray plus flat lid, 138.7 x 181 mm. Sections 1 to 3 and 4c describe v0.4c. Sections 4a and 4b are history (v0.4 and v0.4b) and any number in them that differs from section 1 to 4c is superseded.

Pi Reader is a DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them. The case is a portrait grip with the spine on the right edge, a clear PETG shell, a black bezel, four buttons on the spine and bar magnets for a cover (nine in total, print-in).

## 1. Overview

| Item | Value |
| --- | --- |
| Outer size | 138.7 x 181 mm, 14.0 mm thick everywhere (v0.4b: 146 x 181, 13.0 mm, 14.0 mm at the spine) |
| Walls | 2.0 mm shell wall (2.8 over the joint), 1.2 mm back floor, 1.2 mm lid plate |
| Parts | tray (back, all walls, z 0 to 12.8), lid (front, 1.2 plate z 12.8 to 14.0 with tongue, bosses, magnet pads), bezel, backer, TPU pad, battery insert, four caps, **cover (v0.4e, 138.7 x 181 x 4.2, z 14.0 to 18.2)**. No spine plate |
| Panel | Waveshare 7.5in e-Paper, 800 x 480, glass 111.3 x 170.8 x 1.45 mm, active area 97.92 x 163.2 mm |
| Window | 98.42 x 163.7 mm cut right through the clear lid (0.25 mm per side around the active area), 0.4 mm chamfer outside, window well 1.2 deep |
| Borders | left 12.0 (case edge to window), right 28.3 (spine), top and bottom 8.65 to the window (5.0 to the glass pocket). **Black trim (v0.4d): 6.5 mm on all four sides of the window**, measured from the window edge to the bezel edge |
| Brain | Raspberry Pi Pico 2 W (bare board) in a pocket in the tray, no USB opening (flash with the lid off) |
| Power | 2800 mAh 1S LiPo, MAX17048 gauge, LiPo Amigo Pro charger (USB-C, top edge at x 112.7) |
| Storage | microSD shield inside the case, next to the Pico, no wall slot |
| Input | 4 tactile buttons under dished PETG caps on the spine, reed switch under a trigger magnet in the cover (closed when the cover is on) |
| Printer assumptions | 0.4 mm nozzle, 0.2 mm layers, walls in multiples of 0.4, floors in multiples of 0.2, PETG fit 0.2 mm per side |

Renders (v0.4p, final, `case/png/`): `10_exploded_iso.png`, `11_exploded_side.png`, `12_tray_assembled_top.png`, `13_gauge_amigo_gap.png`, `20_print_*.png` to `29_print_*.png` (one per printed part, print pose), `02_fit_coupons.png`. Older renders below are in git history only. Renders (v0.4j, `case/png/v04j/`: `01_tray_bridges_top.png` (whole tray with bridges and wires), `02_gauge_area.png` (gauge close-up, pads south, JST north). Renders (v0.4e, `case/png/v04e/`, `01_iso_assembly.png`, `02_exploded.png` (with the cover), `03_front_magnets.png`, `04_cover_inner_face_polarity.png`, `05_pocket_pause_sections.png`, `06_cover_on_iso.png`, `07_cover_open_iso.png`, `08_harness_top.png`, `09_flip_proof_table.png`; v0.4f adds `10_cover_tpu_pocket_section.png` (labelled section of one cover pocket, v0.4g print pose), `11_cover_tpu_iso.png` (cover in its print pose with the pause plane) and `12_reed_trigger_top.png` (v0.4h top view of the reed, the trigger and the nearest magnets)). Renders of v0.4d, `case/png/v04d/`: `01_iso_assembly.png`, `02_exploded.png`, `03_front_trim.png` (front view showing the trim), `04_harness_top.png`, `05_back_view.png`, `06_top_edge_usbc.png`, `07_section_pico_sd.png`, `08_section_spine_buttons.png`, `09_pico_sd_area_iso.png`, `10_gauge_leads_top.png`. Older renders are in `case/png/v04c/` and below. The older renders in `case/png/` are v0.3 and show the old split and the SD slot.

## 2. Axes and key dimensions

X is width. In the model frame the case runs from x=3.7 to x=142.4 (138.7 wide, the glass did not move, so the left edge is at x 3.7 and the spine on the right ends at x 142.4). Y is height (0 to 181). Z is thickness, z=0 is the outside of the tray, +Z points to the reader. The lid outside face is at z=14.0 and is flat everywhere.

| Feature | Value |
| --- | --- |
| Corner radius | 6 mm |
| Joint plane (tray to lid) | z = 12.8, at the front edge |
| Boss split (tray stub to lid boss) | z = 4.0 |
| Screw bosses | (7.0,14), (7.0,50), (7.0,167) as lid wall posts, (133.5,52), (133.5,131.7) free standing, d 6.8, M2 insert hole 3.2 x 6.5 (in the lid boss, open at z 4.0), M2 x 6 screws from the outside of the tray, 5 off |
| Glass pocket | 111.6 x 171.0 at x 12.8, y 5.0 |
| Bezel | black PETG, body 0.6 thick in a 0.6 deep recess on the inside of the lid, ring down to z=9.65 (3.75 total), window 98.42 x 163.7. v0.4d: body x 9.2 to 120.62, y 2.15 to 178.85 (6.5 beyond the window on every side, corner r 3), spine rim x 124.4 to 126.6 over the glass ring joined by two bridges, 2 magnet lugs. Print size 119.9 x 176.7 x 3.75 |
| Screen backer | 111.1 x 170.6 x 1.2 at z 9.65 to 10.85, ribbon notch 21 x 3 |
| Screen pad | black TPU 110.5 x 170 x 0.5 (z 10.85 to 11.35), 4 mm frame and a 1.2 mm line grid on about 8 mm pitch |
| Battery insert | 60.4 x 84.4 x 7.3, cell pocket 82 x 58 x 6.5, west wall notched at the reed post |
| Bar magnets | 9 off, 19 x 4.5 x 1.65 in sealed 19.4 x 4.9 x 1.85 print-in pockets: case (z 10.95 to 12.6) at (9.75, 31.5), (9.75, 149.5) in the bezel ears and (130.5, 31.5), (130.5, 149.5) in the clear lid pads; cover (z 15.55 to 17.2 since v0.4g, pockets 19.6 x 5.1 x 1.8 in clear TPU) at the same four x, y plus the trigger at (8.75, 79.5), north edge 2 mm south of the glass centre (v0.4h). See 4e |
| Reed pocket | 16.5 x 2.6 x 2.4 at (8.75, 91) (v0.4e (8.75, 106), v0.4d (8.75, 140)), lead channels 1 x 4, post 3.8 wide (y 77.55 to 104.45), post top z=10.45, reed axis z 9.2 |
| Buttons | x=133.5, y = 66.5, 82.5, 98.5, 114.5 (16 mm pitch), caps 10 x 12 x 2.2, radius 2 |
| SD shield | internal, x 31.8 to 58, y 63.5 to 91.4, card centre y=77.45, card tip x=29.3, 2.0 mm finger slack, no wall slot |
| Amigo | x 103.2 to 126.2 (v0.4p, was 101.2 in v0.4d to v0.4o, v0.4c 113.2, v0.4b 117.6), USB-C centre x 114.7 on the top edge, pocket west wall outer x 101.8 |
| PWR plunger | v0.4o / v0.4p: D boss d7.5 with a 4.0 bore at (124.85, 170.2), 3.0 plunger with a 0.8 D head, shaft 1.5 proud of the outside face (separate print `amigo_pwr_plunger.stl`). Earlier: d 2.2 pin hole (v0.4d 121.2, v0.4c 133.6, v0.4b 137.6) |
| MAX17048 | v0.4p: Pico Panel gauge mount turned 90 degrees, both JST plugs north (up), PCB x 72.2 to 97.73, y 142.6 to 162.86 (bottom = Amigo bottom), west fence 0.2 clear of the insert, clear cable gap to the Amigo wall 2.87, board to board 5.47, STEMMA QT desoldered, height 7.18 (v0.4j: north courtyard x 73.5 to 98.9, y 151.28 to 171.60; v0.4d to v0.4i: south band) |

## 3. Assembly stack (front to back, z from the outside of the tray)

| z range (mm) | Layer | Material | Note |
| --- | --- | --- | --- |
| 14.0 | Cap tops and lid outside face | clear PETG, black caps with white symbols | one flat face, caps flush, dish 0.3 deep |
| 13.4 to 14.0 | Lid skin | clear PETG | 0.6 thick, window cut through it |
| 12.8 to 13.4 | Bezel body | black PETG | sits in the 0.6 deep recess on the inside of the lid |
| 11.35 to 12.8 | e-ink glass | Waveshare panel | 1.45 thick, pressed against the bezel (glass pocket 1.6 deep) |
| 10.85 to 11.35 | Screen pad | black TPU | 0.5 thick, replaces foam |
| 9.65 to 10.85 | Backer | black PETG | 1.2 thick (v0.4b underside 8.65) |
| 8.5 | top of the tallest tray parts | | insert 8.5, MAX17048 8.38, Amigo 8.1; 1.15 clearance to the backer (v0.4b 0.15) |
| 6.85 to 8.1 | Amigo Pro PCB | | component side down, pocket to z=8.5 |
| up to 7.05 | LiPo cell | 2800 mAh | cell top 7.05, 4.15 below the glass back |
| up to 6.85 | e-ink HAT stack | | pocket to z=7.4 |
| up to 5.5 | Pico 2 W (bare board, flipped: parts z 1.5 to 4.5, PCB 4.5 to 5.5, wire pads at 6.0, crossings to 7.3) | | pocket to z=7.0, 2.65 under the backer |
| up to 4.7 | microSD shield (internal, flipped, PCB underside z 3.1) | | pocket to z=5.2 |
| 11.6 to 12.8 | Tongue and groove | | tongue on the lid z 11.8 to 12.8, groove in the tray wall top z 11.6 to 12.8 |
| 4.0 to 12.8 | Lid bosses and wall posts | | insert hole z 4.0 to 10.5, 2.3 solid above it plus the 1.2 plate |
| 1.2 to 8.5 | Battery insert | PETG | 7.3 tall |
| 0 to 1.2 | Tray floor | clear PETG | prints outside face down |

Zone checks (from the `echo()` table): glass zone 1.2 + 10 + 1.6 + 1.2 = 14.0 (limit 14), cap top 14.0 with zero protrusion (the flat lid is the 14 limit everywhere), M2 insert hole top 10.5 against a plate underside of 12.8 (2.3 solid, 1.2 plate over it, limit 1.2).

Button stack (v0.4c): tact pillar top z=7.7 (was 6.7), tact body bottom z=6.7, plunger top z=11.7, cap underside z=11.8 (flange 0.8 wide x 0.8 thick plus a 45 degree cone 0.8 high, cap 2.2 high, was 3.2). The cap rests on a lid funnel (0.2 gap), pre-travel at rest is 0.3. The clear ring above the funnel is 0.7, the pillar slot wire runs at z 7.25 (floor 6.7).

Spine, left to right (x): glass pocket edge 124.4, ribbon bend outer 127.85, cap flange 127.7 to 139.3, tray ledge inner face 139.6 (0.3 clear), tray wall inner face 140.4, outside 142.4. Pillar wall at x 137.5.

## 4. What changed in v0.3

### 4.1 Tongue and groove (v0.3 text, superseded in v0.4c: the tongue is now on the lid and the groove in the tray wall top at z 11.6 to 12.8, same sizes, see 4c and decision 29)

The v0.2 lap joint is replaced by a tongue on the back half rim that enters a groove in the front half.

| Parameter | Value |
| --- | --- |
| Tongue | 0.8 wide x 1.0 tall, inset 1.0 to 1.8 from the outside, z 4.0 to 5.0 |
| Groove | 1.2 wide x 1.2 deep, inset 0.8 to 2.0, z 4.0 to 5.2 |
| Clearance | 0.2 per side, 0.2 above the tongue |
| Wall each side of the groove | 0.8 outside, 0.8 inside (2 perimeters each, limit 0.8) |
| Front wall at the joint | 2.8 (a 0.8 wide inward ledge, 45 degree ramp from z=5.2 to z=6.0, no support) |

Why a ledge: the 2.0 shell wall cannot hold a 1.2 groove and keep two walls of 0.8. The front wall grows inward by 0.8 along the joint, with a 45 degree ramp so the front still prints face down without support.

Breaks (no tongue, no groove, the walls meet flat on the split plane): the Pico pocket on the bottom wall (x 32.8 to 60.6, y up to 12), and the lead corridor, Amigo pocket and USB-C slot on the top wall (x from 58.6 to the spine, y from 169). The tongue stops 0.4 before each break, the ledge runs 0.4 into it so no solid touches only along an edge (this keeps the STL manifold). Screw bosses need no break: the groove runs past them with the boss material as the inside wall.

Nothing is recessed on a bed face: the groove opens toward the back side of the front and the tongue stands on the back wall rim.

### 4.2 Dished caps, flush with the front (v0.3 text, the spine plate is gone in v0.4c, the caps are flush with the one piece lid)

Cap tops stay at z=14.0, flush with the front. Each cap face carries a 0.3 deep elliptical dish (8.4 x 10.4 on the 10 x 12 face, 0.8 flat rim). The white symbols stand flush with the rim (0.4 thick), up to 0.3 proud of the dish floor, so they stay readable and the white layers are the first layers on the bed when the cap prints face down.

Print risk, flagged: the dish is a shallow recess on the bed face of the cap (0.3 deep, about 7 degrees at the edge). The first black layer in the dish bridges over air between the white strokes. Print the cap coupon first. The 0.3 dish depth is not a multiple of the 0.2 layer, so print the caps at 0.1 mm layers (tiny parts, the dish then resolves exactly). If the dish sags, set `cap_dish_d = 0` (flat, flush caps, symbols unchanged).

## 4a. v0.4 draft: bare Pico, harness, access (UNTESTED, do not print until the bench passes)

- Pico pocket (v0.4b, flipped): in the inner face of the back half only, inner 21.4 x 53.2 (21.4 x 51.4 board plus a 1.8 USB nose), flat floor, depth 5.8 (walls to z=7.0). The parts face the back and hang 0.3 off the floor (parts z 1.5 to 4.5, PCB z 4.5 to 5.5, four posts), skin behind the pocket 1.2, no recess on the bed face. Wire pads at z 6.0, crossings at z 6.85 (wire top 7.3). Gap from the wall tops to the backer underside 1.65, from the wire tops 1.35, limit 8.5 for pocket tops, so the shell stays 13.0. No stack-height problem.
- Wires: 36 wires in v0.4 (v0.4b has 40, section 4b) in `harness` (scad section 13), table and diagram in `harness.md`. Comb slots, band gates and pocket wall gates are cut into the back.
- Access: (v0.4 had a micro-B opening, removed in v0.4b, section 4b). SWD pads and the test point column are on the pad face, open to the cavity with the front off (no windows in v0.4b). BOOTSEL: 2.0 pin hole through the back at (43.2, 15.9) with a 4.0 boss, a foam hold-down is a bench item (decision 20).
- microSD shield flipped (socket toward the back, top z unchanged at 4.7, see decision 16; the wall slot and finger relief of v0.4 are gone in v0.4b). The MAX17048 gauge is NOT flipped (a flip puts the wire face 0.63 mm above the backer underside, decision 17), it is rotated 180 degrees about Z so the plugs face the cell, with own lanes for the two short leads (decision 19).
- Renders: `case/png/v04/`. STLs are not regenerated for v0.4.

## 4b. v0.4b draft: SD inside, no USB opening, shorter harness, battery leads (UNTESTED, do not print until the bench passes)

Approved changes (Björn, 2026-11-02): (1) no SD slot, shield inside right next to the Pico, (2) no Pico micro-B opening, (3) shorter harness. Two later steering notes: the HAT stock cable is soldered direct to the Pico, and the two battery leads are routed.

- SD shield: internal north of the Pico, x 31.8 to 58, y 63.5 to 91.4, card centre y=77.45, flipped as before (PCB underside z 3.1, top z 4.7). The card exits toward -X, tip at x=29.3, wall at x=2, 2.0 mm finger slack around the card. 8.5 mm from the Pico antenna end (y 55), this needs a Wi-Fi bench check (section 10, item 12). Pad edge and order are ASSUMED. Decision 21.
- Pico: no micro-B opening (the wall is closed). BOOTSEL 2.0 pin hole at (43.2, 15.9), SWD and test points on the pad face stay. Flash with the front off. Decision 22.
- Harness: 40 wires, **4437.7 mm routed, 5077.7 mm cut**, against 36 wires, 4620.3 and 5160.3 in v0.4: 182.6 mm shorter routed and 82.6 mm shorter cut with four more wires. The 36 original wires alone: 4210.2 and 4790.2, so 410.1 and 370.1 mm shorter. Details and the table in `harness.md` (sections 3, 3a). Decision 23.
- HAT: the stock Waveshare 8 pin cable keeps its plug at the HAT, the other end is cut to routed + 20 mm and soldered direct to the Pico pads, no connector at the Pico. Decision 24.
- Battery leads: cell PH2.0 lead to the gauge BAT-in plug (L01, L02) and gauge BAT-out plug to the Amigo BAT socket (L03, L04), PH2.0 2 pin both ends, red and black, 24 AWG or heavier (see `bom.md` for the crimp fit caveat). The gauge is unflipped and rotated 180 degrees about Z, so both plugs face the cell. Decision 25.
- Stack clearance under the backer (underside z 8.65), worst first: pocket tops and pin tops 0.15 mm (limit z 8.5, unchanged from v0.3), SD 3V3 wire S05 0.25 mm (wire top 8.4), gauge PH plug top 0.27 mm (z 8.38), P01 0.75 mm, HAT cable tails 0.79 mm (top 7.86), power leads at least 1.3 mm. The shell stays 13.0 mm thick.
- Wire against wire: `tools/wirecheck.py` finds 0 overlapping pairs in 40 wires. Decision 26.
- Renders: `case/png/v04b/` (01 iso assembly, 02 harness top, 03 Pico and SD area iso, 04 back view, 05 section across Pico and SD). The older `case/png/` renders at the top of this file are v0.3 and show the SD slot.

## 4c. v0.4c draft: flat front, tray and lid, narrower case (UNTESTED, do not print until the bench passes)

Approved by Björn 2026-11-02. Decisions 27 to 37 in `decisions.md`.

| Request | Result |
| --- | --- |
| Flat one piece clear front, 14.0 everywhere, flat outside face | Done. Lid and caps flush at z 14.0, no spine plate, no 13 / 14 step |
| Glass, pad and backer up 1.0 mm together, window well stays 1.2 | Done. Backer underside 8.65 to 9.65, window well 1.2 (0.6 skin + 0.6 recess) |
| Back = deep tray with all walls, front = flat lid | Done. Tray z 0 to 12.8, lid 1.2 plate with window, bezel recess, button holes, magnet pockets |
| Tongue and groove 0.2 per side, M2 inserts, no recess on a bed face | Done. Tongue on the lid, groove in the tray wall top, joint at the front edge. Only the existing open counterbores and pin holes touch the bed |
| Spine about 15 to 16 | NOT reached: 18.0 from the glass pocket edge. Limited by the ribbon bend, the 11.6 cap flange, the 0.3 ledge clearance and the wall |
| Left border 6 to 7 | NOT reached: 12.0 (window) / 9.1 (glass pocket). Limited by the bar magnet pocket (4.9), the wall and ledge (3.0) and the lug wall, which cannot go under the glass because z 9.65 to 12.8 is full over the panel |
| Amigo fully behind the screen | v0.4c: NOT reached, moved 4.0 mm west. **v0.4d: done**, x 101.2 to 124.2, needed the gauge moved to the south band (section 4d) |
| Height stays | 181 |
| Outer size | **138.7 x 181 x 14.0** (v0.4b 146 x 181 x 13 / 14) |

Clearance behind the backer (underside z 9.65, all gaps grew by 1.0 mm because only the glass stack moved):

| Item | Top z | v0.4c gap to the backer | v0.4b gap |
| --- | --- | --- | --- |
| Battery insert, Amigo pocket tops, Amigo pin tops | 8.5 | 1.15 | 0.15 |
| MAX17048 gauge plug tops | 8.38 | 1.27 | 0.27 |
| SD 3V3 wire S05 | 8.4 | 1.25 | 0.25 |
| Pico pocket walls (z 7.0) | 7.0 | 2.65 | 1.65 |
| Pico crossing wires | 7.3 | 2.35 | 1.35 |
| P01 (26 AWG, z 7.2) | 7.9 | 1.75 | 0.75 |
| HAT cable tails | 7.86 | 1.79 | 0.79 |
| LiPo cell top | 7.05 | 2.6 | 1.6 |
| HAT stack top | 6.85 | 2.8 | 1.8 |
| Reed post top to the bar magnet pocket bottom (z 10.75) | 10.45 | 0.3 (unchanged, by design) | 0.3 |

Screws: five M2 x 6, from the outside of the tray through a 4.0 mm boss stub into the insert in the lid. The left row has three posts at y 14, 50 and 167 (v0.4b y 14, 90, 167). The 117 mm gap between y 50 and 167 on the left has no screw, check the seam for lift on the first fit.

Ribbon: the return strand is at z 5.78, about 2.5 mm above the ASSUMED HAT connector height (z about 3.31), because the glass stack moved up 1.0 mm. Flag for a bench check: the strand must reach the real HAT connector height without a hard bend.

Left bosses: lid wall posts merged with the case wall, the tray wall is notched there (0.2 per side). Reed post: 3.8 wide at x 8.75, notch in the west wall of the battery insert.

Harness: 40 wires, 4354.5 mm routed, 4994.5 mm cut (v0.4b 4437.7 / 5077.7, 83.2 mm shorter), wire check 0 overlaps, details in `harness.md`. (v0.4d: 4012.8 / 4652.8, section 4d.)

## 4d. v0.4d draft: uniform trim, Amigo behind the screen, gauge in the south band (UNTESTED, do not print until the bench passes)

Requested by Björn 2026-11-03 after approving v0.4c. Decisions 38 to 43 in `decisions.md`.

| Request | Result |
| --- | --- |
| Black trim the same size on all sides, about 12 mm | **Done at 6.5 mm on all four sides**, not 12. The 12 mm is the window to case edge on the left, of which only 9.0 was black in v0.4c (right 12.5, top and bottom 5.65). 6.5 is the limit set by the lid tongue root at the top and bottom (window 8.65 from the edge, recess edge at least 1.8 from the case edge). 9.0 would need a 4.7 mm taller case, 12 mm about 11 mm taller (decision 38) |
| Bezel need not follow the case outline, area past the trim stays clear | Done. Body is a rounded rectangle 6.5 beyond the window. On the spine side only a 2.2 mm rim over the glass ring (x 124.4 to 126.6) and two bridges in the top and bottom bands are kept |
| Window, recess, magnets, reed still OK | Window unchanged. Recess edge inset 1.95 (tongue root needs 1.8). Magnets and reed: see below |
| Amigo about 12 mm further west, USB-C still on the top edge | Done: x0 101.2 (was 113.2), x1 124.2 inside the glass edge (124.4). USB-C centre x 112.7, PWR pin hole (121.2, 164.8). Needed the gauge to move (decision 41) |
| Gaps behind the backer at least 1.0 | Done. Smallest 1.10 (G03 hop wire, top z 8.55), pocket tops and pin tops 1.15, gauge plugs 1.27 |
| Case size | Unchanged, **138.7 x 181 x 14.0** |

What you see from the front (`case/png/v04d/03_front_trim.png`), left to right: clear lid edge 5.5 (case edge x 3.7 to bezel edge x 9.2) showing the left wall, three wall posts and wire R02, black 6.5 (x 9.2 to 15.7) to the window, window 98.42, black 6.5 (x 114.12 to 120.62), then the panel border 3.8 (x 120.62 to 124.4: glass over the black backer, clear lid above), a 2.2 black rim (x 124.4 to 126.6), then the clear spine with the black button strip and the four caps. Top and bottom: clear 2.15, black 6.5, window.

Magnets and reed against the black (v0.4e positions, replaces the v0.4d rows):

| Item | Position | Against the black body (left edge x 9.2) |
| --- | --- | --- |
| Left magnets (9.75, 31.5) and (9.75, 149.5) | x 7.5 to 12.0, y 22.0 to 41.0 and 140.0 to 159.0 | the black ear (x 6.7 to 12.8, 21.8 long, pocket x 7.3 to 12.2, walls 0.6 on the west and east sides) carries it, so it shows as a black ear and the magnet is hidden. The bezel ears at y 31.5 and 149.5 are 31.5 mm from the short edges, so the pair is symmetric |
| Reed post | x 6.85 to 10.65, y 77.55 to 104.45 | the reed (y 91) is under the clear lid between the ears and not under a black part: the post, the reed glass and the two lead channels are in clear view. A black strip over the reed has not been added |
| Right magnets (130.5, 31.5) and (130.5, 149.5) | x 128.25 to 132.75, pads x 126.85 to 134.15, y 20.6 to 42.4 (pad 21.8 x 7.3) | in the clear lid (no spine plate), visible through the lid, hidden by the cover |

Gauge, leads and Amigo (section 3 and `harness.md`): the gauge is at x 86.0 to 106.26, y 10.5 to 36.03, pads toward the Pico, plugs toward +X. Both battery leads run in a corridor east of the HAT wall (x 114.0 and 116.2) and dip under the ribbon return strand between y 81 and 98.5. The cell lead is now 208.0 mm and has to be made to length (the supplied 90 mm lead is too short). Harness: 40 wires, **4012.8 mm routed, 4652.8 mm cut**, 341.7 mm shorter than v0.4c (gauge wires -819.0, leads +465.0, P02 and P03 +24.8, V03 -12.5).

Correction to v0.4c: that draft said v0.4d could move the Amigo 12 mm and save about 50 mm across P02, P03, L03, L04 and V03. That estimate was wrong: with the gauge in the top band the Amigo could not move at all (the gauge pocket and wire columns are in the same y range), and the Amigo move by itself makes P02 and P03 longer.

Ribbon and HAT are unchanged (return strand z 5.78, bench check as in v0.4c).

Minimum gaps (v0.4d):

| Item | Gap | Note |
| --- | --- | --- |
| Backer underside (z 9.65) to pocket tops, pin tops, battery insert | 1.15 | unchanged |
| Backer to gauge plug tops (z 8.38) | 1.27 | |
| Backer to G03 hop wire top (z 8.55) | 1.10 | smallest wire gap, new |
| Ribbon return strand (bottom z 5.63) to the red lead dip (top 4.75) | 0.88 | corridor y 81 to 98.5, bench check |
| Black lead dip bottom (z 1.25) to the tray floor (1.2) | 0.05 | bench check, the wire cannot squash further |
| Gauge pocket wall to P03 (y 7.0) / to the B04 trunk (y 38.4) | 1.4 / 0.5 | no contact |
| Lead A column (x 97.0, outer 97.85) to the Amigo pocket west wall (x 99.8) | 1.95 | |
| Recess edge to the case edge, top and bottom | 1.95 | tongue root needs 1.8 |

## 4e. Magnets, cover and reed, final scheme (v0.4e, 2026-11-03, DRAFT, untested)

Status: geometry done and clash tested in CAD, nothing printed, nothing measured. Every field and force number below is an **estimate** from a small model (a small magcalc model, ideal block magnets with surface charge, magnetised through the 1.65 mm thickness, N35 Br 1.2 T and N52 Br 1.45 T, the reed treated as a line through its axis, so expect about +/-50 percent on field and +/-40 percent on force). Grade and magnetisation direction of the bought magnets are not known: the stack test in the bench list is the first thing to do. Why this replaced the v0.4d layout: in v0.4d the reed sat 0.6 to 0.9 mm under a case magnet (about 120 mT, 100 times its closing field), so cover on and cover off looked the same to it (decision 44, superseded by decision 45).

### Layout (model frame, z from the outside of the tray)

Both edges use the same two y positions (31.5 and 149.5, mirrored about the case centre y 90.5, each 31.5 from its short edge). Nine bar magnets 19 x 4.5 x 1.65, long axis along Y, pockets 19.4 x 4.9 x 1.85, all sealed print-in pockets.

| Magnet | In | x centre | y centre | Extent (x, y) | z |
| --- | --- | --- | --- | --- | --- |
| L1 case | bezel ear (black) | 9.75 | 31.5 | 7.5 to 12.0, 22.0 to 41.0 | 10.95 to 12.6 |
| L2 case | bezel ear (black) | 9.75 | 149.5 | 7.5 to 12.0, 140.0 to 159.0 | 10.95 to 12.6 |
| R1 case | clear lid pad | 130.5 | 31.5 | 128.25 to 132.75, 22.0 to 41.0 | 10.95 to 12.6 |
| R2 case | clear lid pad | 130.5 | 149.5 | 128.25 to 132.75, 140.0 to 159.0 | 10.95 to 12.6 |
| C-L1, C-L2, C-R1, C-R2 | cover (mates of the four above) | same x, y | same | same | 15.4 to 17.05 |
| C-T trigger | cover, no mate | 8.75 | 79.5 | 6.5 to 11.0, 70.0 to 89.0 | 15.55 to 17.2 (v0.4g z, v0.4h xy) |

Total 9: 4 on the reader, 5 in the cover. The reed is at (8.75, 91), 15 mm south of the v0.4e position, glass axis z 9.2, glass 14.2 x 2.3, post top 10.45, post y 77.55 to 104.45 (decision 53). The trigger is at (8.75, 79.5), 4.4 mm south of the south glass end (y 83.9), magnet y 70 to 89, north edge 2.0 mm south of the glass centre, 5.20 mm from the magnet bottom (z 15.55) to the glass top (z 10.35). The north end is at y 98.1. A top view is in `case/png/v04e/12_reed_trigger_top.png`.

- The left column is at x 9.75 so the sealed pocket has a west wall (pocket x 7.3 to 12.2 inside the ear x 6.7 to 12.8, walls 0.6). The right column is 130.5, 3.0 mm west of the button column, so the pads (x 126.85 to 134.15) still clear the bezel spine rim (x 124.4 to 126.6). The mirror offset between the columns is therefore 5.85 mm (the left column is 6.05 from the left case edge, the right 11.9 from the right edge): a cover flipped about its long axis lands 5.85 mm out of register, more than a magnet is wide (4.5).
- The case magnet z 10.95 to 12.6 has a 1.4 mm skin to the outside face. The cover plate is 4.2 thick on the lid face (z 14.0 to 18.2): skin 1.4 (z 14.0 to 15.4), magnet z 15.4 to 17.05, roof 0.95 (z 17.25 to 18.2). The magnet to magnet gap with the cover on is 2.8 mm.
- Left magnets are hidden under the black ears. Right magnets and pads are visible through the clear lid (there is no spine plate); the cover hides them while it is closed. Nothing about the layout is visible from the outside of the cover.
- Obstacles: both rows fit every left and right obstacle window. The nearest things are listed in the distance table below. The case bosses and the right bosses at (133.5, 52) and (133.5, 131.7) are 4.8 to 7.8 mm from a magnet in plan.

### Polarity scheme (flip-proof as far as the geometry allows)

Face A is the face that pulls the north end of a compass needle. Mark face A with a permanent marker dot on every magnet before it goes into a pocket.

| Column | Case magnets: outward face | Cover magnets: face toward the case |
| --- | --- | --- |
| Left (x 9.75), L1 L2 | face A out | face B toward the case (face A up in the print pose) |
| Right (x 130.5), R1 R2 | face B out | face A toward the case (face B up in the print pose) |
| Trigger C-T | none | like the left mates: face B toward the case (face A up in the print pose) |

Opposite polarity on the two edges (per-edge scheme) plus the 5.85 mm column offset make three of the four orientations repel or not seat. Estimated total force on the cover (all pairs within 25 mm, N35 / N52), negative pulls the cover onto the case, positive pushes it off, Fx is sideways (east positive):

| Cover placement | Fz N35 / N52 | Fx N35 / N52 | Reed worst |AT| N35 / N52 | What happens |
| --- | --- | --- | --- | --- |
| Right way round | -9.7 / -14.2 N | 0 | closed, at least 70.1 / 84.7 | all 4 pairs attract, trigger over the reed |
| Turned 180 degrees in the plane | -2.3 / -3.3 N (weak pull) | +2.5 / +3.6 N | 0.6 / 0.7 | cannot align, aligned it would repel (+9.8 N), it is pushed east and hangs loose |
| Flipped about the short axis (end for end) | +11.0 / +16.0 N | 0 | 1.2 / 1.5 | all pairs line up and repel, it will not sit |
| Flipped about the long axis (left for right) | +2.7 / +3.9 N | -2.5 / -3.6 N | 1.4 / 1.7 | **the weak point**, see below |

Reed worst case in the wrong states is at most 1.7 AT, far under the 4 AT drop-out, so a wrongly placed cover never closes the reed. The trigger magnet never attracts a case magnet in any flipped or turned state: the nearest case magnet is at least 34.5 mm away from it and the force is below 0.01 N.

**Compromise: one wrong state keeps an aligned pull.** Flipping about the long axis and then about the short axis equals turning 180 degrees in the plane, so the three wrong placements cannot all repel when aligned. This scheme makes the 180 turn and the short axis flip repel when aligned and uses the 5.85 mm column offset for the third (the flip about the long axis). In that state the cover is pushed up (+2.7 N) and sideways (2.5 N), and the sideways push leads toward the clamped offset: if the cover slides about 2 mm that way the vertical force changes to a pull and it can snap onto the state 5.85 mm out of register, where it clamps at about -11 N (N35). It is a mistake the user has to make on purpose (the cover is a flat plate and the wrong face is the outside), and the reed stays open in it (1.4 / 1.7 AT). The alternative is one polarity on all magnets (every case magnet face A out, every cover magnet face B toward the case, trigger the same): simpler to build, but then the 180 degree turn is the state that can snap into an offset and the long axis flip is the weak pull. The per-edge scheme was chosen because the in-plane turn is the likelier mistake. A hinge on the spine edge, or any one-sided locating feature, removes the residual completely: with the cover hinged only a flip about the short axis is possible and that one repels hard.

### Field at the reed (estimates)

MKA-14103 normally open reed, pull-in 8 to 35 AT, drop-out at least 4 to 5 AT (datasheets: https://latifelectronics.com/wp-content/uploads/2025/09/MKA-14103.pdf and https://www.mantech.co.za/datasheets/products/MKA-14103-201007A.pdf, glass 14.2 long x 2.3 max, leads 0.55, 44.7 total). 1 AT is about 0.09 mT along a 14 mm reed, so it closes at roughly 0.7 to 3 mT and opens at about 0.4 mT.

| State | N35 | N52 | Limit |
| --- | --- | --- | --- |
| Cover off (case magnets only, L1 and L2 nearly equal and nearly cancel) | 0.01 AT nominal, 0.03 AT worst | about 0.01 / 0.04 AT | must stay under the 4 AT drop-out: margin well over 100x |
| Cover on, nominal | 97.6 AT | 117.9 AT | must be over the 35 AT pull-in |
| Cover on, worst case (position sweep) | 71.2 AT | about 86 AT | margin about 2.0x over the worst pull-in (35) |

Worst case for the closed state means reed y +/-1.2 mm in its 16.5 pocket, trigger y 8 to 10 mm north of the reed centre (nominal 9), trigger magnet bottom z 14.4 to 16.4 (nominal 15.4 in the v0.4e model, 15.55 since v0.4g, well inside the range, +/-1.0 for cover position and thickness) and trigger x 9.05 to 10.45 (nominal 9.75, +/-0.7). For the open state the same reed y range and case magnets +/-0.5 mm in their pockets. The numbers hold only for magnets magnetised through the 1.65: with the magnetisation along the 4.5 or the 19 mm the closed field falls to about 3 to 4 AT or the open field rises to 20 to 25 AT and the reed will not tell on from off. That is why the stack test comes first. The reed does not care about the sign of the field. A cover lifted 4 mm should already read open, to be confirmed on the bench (hinged opening, 5 mm, 20 mm lift).

### v0.4h reed at (8.75, 91), trigger footprint off the middle (2026-11-14, decision 53)

Bench (passed, item 2 below): a single magnet face down over one end of the MKA14103 glass, either end, at about 5 mm, closes the reed reliably. Centred over the middle it is unreliable (null zone). The reed is very sensitive, so no other magnet may sit near either end, and the trigger must never pass over the middle.

The reed moved 15 mm south from (8.75, 106) to (8.75, 91), nearly midway between L1 and L2 (the requested window was 8 to 15 mm; the next limit to the south is the left boss at y 50, still 24 mm from the post). The reed was not rotated and no closure magnet was moved. The trigger is at (8.75, 79.5): its 19 mm footprint spans y 70 to 89, and the north edge is 2.0 mm south of the glass centre, so the whole magnet stays off the middle. Magnet bottom to glass top is 5.20 mm, matching the bench distance. Pockets, pause (h 2.8) and the outer-face-down print pose are unchanged from v0.4g. The SW insert locator is notched around the post. As the cover opens about the right edge the trigger keeps the same y, so it never sweeps over the glass middle, and it lifts up and to the right.

Distance and field summary (N35, surface-charge model for AT and for |B| at each end, dipole only for the flipped-back cover magnets, about +/-50 percent). 20 percent of the trigger field, or 7 AT (20 percent of the 35 AT pull-in), is the flag level. None of the eight closure magnets reach it.

| Magnet | End | 3D centre to centre (mm) | Nearest edge (mm) | |B| at that end (mT) | AT along the glass | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| C-T trigger | south (driven) | 8.42 | 5.20 (to glass top; the end sits under the magnet) | 26.73 (By -5.92) | 97.6 | centre 4.4 mm south of this end |
| C-T trigger | north | 19.93 | 9.1 in plan to the magnet north edge | 3.10 (By -2.99) | (same 97.6) | |
| L2 case (worst stray by a little) | north | 51.47 | 41.94 | 0.11 (3.4% of trigger |B| at that end) | 0.11 | cover off |
| L1 case | south | 52.47 | 42.94 | 0.10 | 0.11 | nearly equal to L2 |
| C-L2 (cover on) | north | 51.91 | 42.38 | 0.11 | 0.31 | adds to L2 when the cover is on, together 0.4 AT |
| C-L1 (cover on) | south | 52.90 | 43.37 | 0.10 | 0.29 | |
| R1, R2 and mates | either | 132 to 139 | 127 to 133 | under 0.01 | near 0 | |
| Cover magnets, flipped back 100 degrees | either | 148 or more | 144 or more | dipole under 0.01 | (far) | they swing to the right of the case, same y |

Cover on, all nine magnets: 97.6 AT N35 (117.9 AT N52). Cover off, the four case magnets: 0.01 AT (0.03 AT worst with the reed shifted +/-1.2 mm). All stray magnets together with the cover on, trigger excluded: 0.03 AT.


### v0.4i wire channels in the back tray (2026-11-14, decision 54)

The tray now has additive PETG guides along every wire in `harness[]`, using the existing waypoints, so the routes and the cut lengths do not change (still 40 wires, 3910.6 mm routed, 4550.6 mm cut). Floor troughs take the low runs (about z 1.75 to 3.5). Raised 0.8 to 1.2 mm ribs with 45 degree snap-in lips every 18 mm take the higher runs, with the lips above the nominal wire so the model does not clash. Shared troughs cover the HAT loom (x 73.2 to 77.6), the button west lanes (x 124.4 to 128.4) and the battery lead corridor (x 114 and 116.2), because those pitches cannot take a wall between wires. One-sided ribs are used where a case wall is already the other side (R02 in the west wall lane, P02/P03 on the east and south edges, L01/L02 on the north edge). The reed glass and its lead channels are unchanged, and no channel plastic is added inside the reed post or in the 1.15 mm lane beside it. V01 and V02 stay short and loose on the Amigo pocket floor (with the divider) so they do not hit the divider body or the PCB. Channels stay out of the cell insert, the Amigo, the HAT, the SD card swipe path, the BOOTSEL boss, the antenna keep-out and the bosses, and they stay at or below z 8.5. The 1.2 mm floor is not cut through and no new recess opens onto the bed. Top views are in `case/png/v04i/`.

### v0.4j gauge move and printed bridge loops (2026-11-14, decision 55)

The MAX17048 moves from the south band to the north courtyard, west of the Amigo, on the real Adafruit 5580 board (25.4 x 20.32, height 7.18). Board x 73.5 to 98.9, y 151.28 to 171.60 (4.0 mm south of the first courtyard pose, after the 0.40 mm plug-to-wall gap proved too tight). The two JST PH plugs face the cell (north, mouth y 172.10, plug rear y 174.60, 4.40 mm to the wall inner at 179); the 1x6 pads face south. Both STEMMA QT sockets are desoldered, so there are no side housings. Clearances: 2.70 mm to the insert, 2.30 mm to the Amigo board, 0.90 mm to the Amigo west wall outer (x clearances unchanged by the move). Only a south wall and a pad-row gate are printed, and they move with the board; the east end of the south wall is open from x 97.15. Four locating pins sit in the Eagle holes. Pico, SD, reed, HAT and Amigo do not move. L01/L02 run from the cell slot along y 177.4, then south to the west face of the west JST plug at y 173.35 (21.9 mm routed each). L03/L04 leave the east face of plug B at y 173.35, go north to y 177.4, rise to mid height (z 6.4 / 4.6), run east to x 98.4 and then south, and end south of the BAT plug rear (65.4 / 63.4 mm routed). A west-lane U-turn was tried and dropped. G01 to G05 use the loom lanes again, run east south of the south wall at y 149.22, and rise at y 150.48 before the pad-row gate. V03 is unchanged: it leaves the Amigo west gate at y 148.5 (gate y 146.0 to 149.5, z 1.2 to 5.8), ducks to z 2.0 under L at x 98.4, and rises back to z 4.2 at x 96.5.

The v0.4i full-length channels are removed. In their place the tray has 15 printed bridge loops: 1.2 mm walls and roof, 3 mm along the wire, opening equal to the packed wires plus 0.5 mm. The 15-wire loom openings are 6.0 x 4.7 (centres 73.2 to 77.6 plus radii and 0.5, east leg west of the HAT at x 79.8, roof short enough to stay under the button bottoms at z 5.70). The 2.9 mm P02/P03 east strip is a roof bar only. The short cell pair uses a north hook. L03/L04 use a west hook on the mid-height southbound at x 98.4, y 174.5, in the courtyard east of plug B, north of the board (171.60) and south of the y 177.4 corridor. There is no loop in the 1.15 mm reed west lane, and none over the V03 duck under L (the hook sits well north of that crossing). Roofs stay at or under z 8.9, inside the 8.45 mm floor-to-backer budget. The back still prints outside face down; the short roofs need no support. Wires are threaded through the loops. Button wires still fan at the 3.0 mm pillar slots. Totals: 40 wires, 4063.2 mm routed, 4703.2 mm cut. Top views: `case/png/v04j/01_tray_bridges_top.png` and `02_gauge_area.png`.


### Distances to the parts that mind (minimum 3D gap between boxes, cover magnets included)

| Part | Nearest magnet | Gap | Note |
| --- | --- | --- | --- |
| Reed glass | C-T (cover on) | 5.20 mm (magnet bottom to glass top) | intended, trigger footprint off the middle. Nearest case magnets L2 and L1 are 41.94 mm and 42.94 mm (edge) from the nearer ends |
| E-ink glass panel (x 12.9) | L1 and L2 | 0.9 mm | harmless, e-ink particles are not magnetic |
| LiPo cell (top z 7.0) | L2 | 3.9 mm vertical | harmless for a pouch cell, the protection board is far from every magnet |
| **LiPo Amigo Pro** (x 101.2 to 124.2, y 141.8 to 178.8) | R2 | **5.0 mm** (8.3 mm to C-R2) | **new in v0.4e**: in v0.4d the nearest magnet was 89.8 mm away. The position of the charger inductor is not known. Bench check: charge, gauge and GP6 USB sense with the cover on and off |
| MAX17048 (x 73.5 to 98.9, y 151.28 to 171.60, v0.4j) | R2 | about 29 mm in plan (x gap to R2 west face; y ranges still overlap, so the 4 mm south move does not change it). Was 20.2 mm to R1 in the south band | |
| Waveshare HAT | R1 | 24.5 mm | |
| Pico 2 W (RP2350, antenna end y 55) | L1 | 24.8 mm (26.1 to C-L1) | nickel plated magnets detune an antenna within about 10 mm, fine, check RSSI |
| microSD shield and card tip | L1 | 29.1 mm (24.8 to the trigger) | |
| Spine tact switch 1 (cap y 60.5) | R1 | 19.5 mm | |
| M2 bosses (7, 14), (7, 50), (7, 167) | L1 4.8, L1 5.8, L2 4.8 mm in plan | | use stainless (A2) or brass M2 screws in all five bosses, zinc steel screws feel a pull |
| M2 bosses (133.5, 52), (133.5, 131.7) | R1 7.8, R2 5.1 mm in plan | | same |

Keep soldering iron and heat-set insert work (about 220 C) away from fitted magnets: N35 and N52 start to lose strength above 80 C. Do not leave the reader in a hot car. Print-in magnets also see the printer: the roof is printed 0.15 to 0.2 mm above the magnet at PETG nozzle temperature (about 230 to 250 C) and the bed is warm. Standard N grades are rated to about 80 C, so this heating is a risk that has not been checked: on a coupon compare the pull of a printed-in magnet with a loose one of the same batch (see the bench list).

### Reed handling (glass is fragile)

The MKA-14103 glass is 2.3 max diameter and the pocket gives 0.15 per side, so never press the glass, drop it in. Do not bend a lead within 3 mm of the glass (the seal cracks): hold the lead with flat pliers at the glass edge and bend beyond them. Keep the solder joint at least 8 mm from the glass, clamp the lead with a metal crocodile clip between joint and glass as a heat sink, iron at most 320 C for 3 s, no stress on the joint (30 AWG wire with a small slack loop, a dab of hot-melt or silicone on the lead at the post end, never rigid glue on the glass). Do not cut leads shorter than 5 mm from the glass, cut with the lead held, put 0.5 mm heat shrink on the leads over the first 5 mm of wire. After a strong magnet exposure a reed can keep a little magnetism, so measure pull-in again after the first bench tests. Keep the reed off the bench near the magnets until the first tests (a magnet pulls the glass).

### Print-in pockets (summary, details in `print-guide.md`)

**v0.4f and v0.4g note, cover in clear TPU (decisions 51 and 52):** the cover pockets are 19.6 x 5.1 x 1.8 (0.1 more per side than the PETG pockets), skin 1.4 (7 layers), roof 1.0 (5 layers), total 4.2, magnet positions in x, y and polarity unchanged. **v0.4g: the cover prints OUTER face down on a textured bed.** From the bed: roof 1.0, pocket h 1.0 to 2.8, skin 1.4 on top whose first layer (2.8 to 3.0) bridges the 5.1. **Pause at h 2.8** (was 3.2). The magnet rests on the roof side floor, so the 0.15 air gap is on the case side and the cover magnets sit 0.15 further from the case: z 15.55 to 17.2 (was 15.4 to 17.05), gap to the case magnet faces 2.95 (was 2.8). Loading at the pause: UP faces the case, so left mates and trigger face B UP, right mates face A UP. Estimated effect (magpylib block model, same +/-50 percent caveat): drive at the reed with the cover on about 3 to 4 percent lower (about 67 AT instead of 70, pull-in 35 AT), cover off unchanged, pull force of the four pairs about 7 percent lower (about 9.0 N N35, 13.2 N N52). The text below was written for a PETG cover (inner face down, pause 3.2, roof 0.95), read the cover numbers with this note first. Section drawing: `case/png/v04e/10_cover_tpu_pocket_section.png`, print pose iso: `case/png/v04e/11_cover_tpu_iso.png`.

Pocket well 1.85 (1.8 with 0.2 layers) for a 1.65 magnet. Pause heights in the print pose: **cover 3.2 in PETG, 2.8 in the clear TPU cover printed outer face down since v0.4g (all five pockets, one pause), lid pads 3.2, bezel ears 2.6**. The roof is 0.95 on the cover, 0.8 on the lid and the bezel, the skin to the outside 1.4 (cover and lid) and 0.8 (bezel ear, 0.6 body plus 0.2). Loading orientation at the pause: cover left mates and trigger face A up, cover right mates face B up, lid right pads face B down, bezel left ears face A down. Print orientation is flat with no supports for all three parts. No pause layer lands on a cosmetic surface (3.2 mm inside the clear pad, 2.6 mm above the black outer face of the bezel, 1.0 mm under the outer face of the cover). The pocket is sealed, so a wrong way round or a lost magnet cannot be fixed except by cutting the pocket open (see `bom.md`).

### Pull force (estimates)

Holding about 9.7 N (N35) to 14.2 N (N52) for the four pairs at 2.8 mm with the cover right way round, about 1 N per mm of sideways offset pulling it into line. Expect real values within 40 percent. Magnet grade and direction are unknown.

**Risks, ranked.** (1) Magnetisation direction of the bought magnets: if not through the 1.65 mm, the reed scheme fails (stack test first). (2) The flip about the long axis (above) keeps a self-clamping state, mitigated by the offset and by a hinge if one is added. (3) Amigo Pro is 5.0 mm from R2 (unknown inductor position), check charging with the cover on and off. (4) Reed glass breaking at a lead (2.3 mm, 0.15 clearance, solder heat). (5) Print-in: a magnet loaded the wrong way round or standing on edge cannot be fixed without cutting the roof, a hardened steel nozzle can pull a magnet up, and the roof layers heat the magnet (untested, check on a coupon). (6) Small items: stainless screws, heat near fitted magnets, RF detuning check, cosmetics of the pause ring in the clear pads.

## 5. Clash test (v0.4e result first, older runs below as history)

**v0.4e final run (2026-11-03, `case/clash_test.sh`, geometry as in the exported STLs): 0 volume clashes.** 228 runs: 13 components (now including the cover magnets, `comp_cmags`) against 8 printed parts (now including the cover), 9 contact checks of the tact switches and the harness, 28 printed part pairs, 78 component pairs and 9 tongue probes. All 17 remaining contacts have zero volume: glass on bezel, pad and front, hat, Amigo, gauge, SD and plug bodies on the tray floor, tray on bezel and lid, bezel on lid, backer on pad, glass and hat on the ribbon, Amigo and gauge on their plug bodies, and the cover on the lid face (the new one, z 14.0). `case/clash_reed.sh` (reed, harness and cover pairs) gives the same: only the cover on the lid and the three tray and lid pairs, all zero volume. The `tongue_grown` probes do not appear. `tools/wirecheck.py case/pi_reader_case.scad`: 40 wires, 0 overlapping pairs. The coupon modules (`coupon_pad`, `coupon_cover_corner`) were added to the scad while the full run was in progress; they are separate parts and do not change any assembly geometry. Exports: `case/export_stl.sh` writes 14 STLs in the assembly pose and 17 in the print pose (cover and the two new coupons included).

**v0.4f rerun (2026-11-03, TPU cover with 19.6 x 5.1 x 1.8 pockets): same result, 0 volume clashes.** `case/clash_test.sh` (full) gives the same 17 zero-volume face contacts as the v0.4e run, the cover magnets (`comp_cmags`) show no contact with the cover (0.3 per side clearance), and `case/clash_reed.sh` (targeted, includes the cover) shows only `cover x front`, `back x bezel`, `back x front` and `bezel x front` at 0.0. `tools/wirecheck.py`: 40 wires, 0 overlapping pairs (the cover change does not touch the harness).

**v0.4g rerun (2026-11-03, TPU cover printed outer face down, cover magnets 0.15 further from the case, z 15.55 to 17.2): same result, 0 volume clashes.** `case/clash_test.sh` full run: the same 17 zero-volume face contacts, no contact between the cover magnets and the cover. `case/clash_reed.sh`: only `cover x front`, `back x bezel`, `back x front`, `bezel x front` at 0.0. `tools/wirecheck.py`: 40 wires, 0 overlaps.

**v0.4h rerun (2026-11-14, reed at (8.75, 91), trigger at (8.75, 79.5), R01 and R02 rerouted): 0 volume clashes.** `case/clash_test.sh` full run: the same 17 zero-volume face contacts as v0.4e to v0.4g, no contact between the cover magnets and the cover, and no contact between the harness and the back. `case/clash_reed.sh`: only `cover x front`, `back x bezel`, `back x front`, `bezel x front` at 0.0. An earlier route still entered the moved post (harness x back, volume 13.6); R01 no longer backtracks north into the post, and R02 stays in the west wall lane until it is south of the post. `tools/wirecheck.py`: 40 wires, 0 overlapping pairs.

**v0.4j rerun (2026-11-14, gauge 4.0 mm south of the first courtyard pose, printed bridge loops, decision 55): 0 volume clashes.** `case/clash_test.sh` full run (22:54 to 23:04 Africa/Johannesburg, UTC+2): 17 zero-volume face contacts (the same 17 as v0.4e to v0.4h and the first courtyard pose: glass on bezel, pad and front, hat, Amigo, gauge, SD and plug bodies on the tray floor, tray on bezel and lid, bezel on lid, backer on pad, glass and hat on the ribbon, Amigo and gauge on their plug bodies, and the cover on the lid face). No contact between the harness and the back, the insert, the gauge, the Amigo or the plugs. `comp_max x back` is face contact only (the PCB on the floor, VOL=0.0). The `tongue_grown` probes do not appear. `tools/wirecheck.py`: 40 wires, 0 overlapping pairs. `tools/bridgecheck.py`: 15 occupied openings, 0 plastic hits. Official STLs in `case/stl/v04j/` and `case/stl/v04j/print/` (back and print/back each 1,719,598 bytes, 10,786 triangles). The official back is one connected solid with 0 non-manifold edges (OpenSCAD still prints Volumes: 2, a CGAL shell count, not a loose part).

**v0.4i rerun (2026-11-14, wire channels in the back tray, routes unchanged): 0 volume clashes.** `case/clash_test.sh` full run: 18 zero-volume face contacts (the same 17 as v0.4e to v0.4h, plus `back x battery_insert` at 0.0, the insert sitting on the tray floor). No contact between the harness and the back, and the `tongue_grown` probes do not appear. `case/clash_reed.sh`: only `cover x front`, `back x battery_insert`, `back x bezel`, `back x front` and `bezel x front` at 0.0. `tools/wirecheck.py`: 40 wires, 0 overlapping pairs. `tools/chancheck.py`: 4457 of 4457 open-floor samples sit in a trough or on a per-wire span (743 samples skipped in keep-outs, the tight west wall lane and the pillar-slot zone). A targeted `comp_harness x back` intersection is empty: the nominal wires do not meet the channel walls (the walls are set back 0.2 per side, lips sit above the wire top, and the back differences the harness grown by 0.08).

**v0.4d result (history).**


**v0.4d final run (2026-11-03, `case/clash_test.sh`, full run with the fixed plug mapping, geometry as in the exported STLs): 0 volume clashes.** 188 runs as in v0.4c. The first run found one real clash: the left magnet lugs of the bezel overlapped the lid plate by 0.01 mm over the area that is no longer inside the bezel recess (`bezel x front`, 1.0 mm3). The 0.01 overlap into the plate (a fusing tolerance) was removed, the pair now gives 0 and the other bezel pairs were rerun clean. Remaining contacts are 15 zero-volume face contacts (glass on bezel, pad and front, hat, Amigo, gauge, SD and plug bodies on the tray floor, tray on bezel and lid, backer on pad, glass and hat on the ribbon, Amigo and gauge on their plug bodies). The `tongue_grown` probes do not appear, joint clearance at least 0.19 mm. No harness wire or plug body touches any printed part or component, including the leads against the ribbon strand, the HAT wall and the new gauge pocket wall. Wire to wire check (`tools/wirecheck.py`): 40 wires, 0 overlapping pairs.

### History: v0.4c run

**v0.4c final run (2026-11-02, `case/clash_test.sh`, full clean run on the final geometry): 0 volume clashes.** 188 runs: 12 components (including the whole harness `comp_harness`, 40 wires at their ODs, and the PH2.0 plug bodies `comp_plugs`) against the 7 printed parts (84 pairs), the tact switches against the printed parts and the harness (8), printed against printed (21), component against component (66), and 9 tongue probes. Only zero-volume face contacts remain: glass on bezel and pad, hat, Amigo, gauge, SD and plug bodies on the tray floor, tray on lid at the split plane, bezel on lid, backer on pad, glass and hat on the ribbon, Amigo and gauge on their plug bodies (14 lines). The `tongue_grown` probes (the lid tongue grown by 0.19 mm on every side against the tray groove and the bezel) do not appear, so the joint clearance is at least 0.19 mm. No Pico, harness, wire or plug contact with any printed part. Wire to wire check (`tools/wirecheck.py`): 40 wires, 0 overlapping pairs.

Two real clashes were found and fixed on the way, both only visible because the v0.4b test mapping for the plug bodies was broken (decisions 36 and 37): the PH2.0 lead ends sat inside the plug housings (5.9 mm3), and the cell insert floor strip overlapped the reed post foot by 0.25 mm in x (5.4 mm3). **The v0.4b "no clashes" result is not valid for the PH2.0 plug bodies**: `clash_test.scad` mapped `comp_plugs` to a module that does not exist, which gave empty geometry. It is valid for everything else. Not modelled: insulation squash, solder blobs, bend radius.

### History: v0.3 and v0.4b runs


167 pairs: every component ghost against every printed part, tact switches against all printed parts, printed against printed, component against component, and the joint clearance probe (the tongue grown by 0.19 mm on every side against the front). Result: no volume overlap anywhere. The only contacts are zero-volume face contacts (glass on bezel and pad, back floor under the hat, Amigo, gauge, Pico and SD, back on front at the split plane, spine plate on the front, backer on the pad, glass ribbon and hat ribbon). Sensitivity check: the same probe grown by 0.21 mm touches the front (11.4 mm3), so the 0.19 pass proves at least 0.19 clearance. `case/clash_test.sh` reruns all of it.

v0.4b rerun (2026-11-02, `case/clash_test.sh`, 12 components including the whole harness `comp_harness` (40 wires at their ODs) and the PH plug bodies `comp_plugs`): **0 volume clashes**. Every pair of components against every printed part, tact switches against printed parts and harness, printed against printed, and component against component was tested. Only 12 zero-volume face contacts remain: glass on bezel and pad, hat, Amigo, gauge and SD on the back floor, back on front at the split plane, front on spine plate, bezel on front, backer on pad, glass and hat on the ribbon. No Pico, harness, wire or plug contact with any printed part. The `tongue_grown` probe against the front does not appear (at least 0.19 mm joint clearance). An earlier run found real harness clashes (B jumpers, P03, V03, G02), they were fixed before this run. Note: after the run began only comments and echo text of the scad were edited, no geometry. Not modelled: insulation squash, solder blobs, bend radius.

## 6. Component list

See `bom.md`.

## 7. Wiring summary

Pico 2 W pins (bench wiring v0, buttons and sensors are active low with internal pull-ups):

| Function | Pico pins |
| --- | --- |
| e-ink HAT on SPI1 | GP11 DIN, GP10 CLK, GP9 CS, GP8 DC, GP12 RST, GP13 BUSY, VCC 3V3, GND. GP1 is EPD_PWR, active low, and switches the HAT 3V3 rail |
| microSD on SPI0 | GP18 CLK, GP19 MOSI, GP16 MISO, GP17 CS, 3V3, GND |
| MAX17048 gauge (I2C, 0x36) | GP4 SDA, GP5 SCL, 3V3, GND. The INT pin is not connected |
| Buttons | prev GP14, next GP15 (physical pin 20), menu GP20, back GP21, other leg of each tact to GND |
| Reed switch (MKA14103) | one lead to GP7 with internal pull-up, other lead to GND, wakes the Pico when the cover magnet moves away |
| MAX17048 gauge (I2C, 0x36) | GP4 SDA, GP5 SCL, 3V3, GND, INT optional to GP22 |
| Buttons | prev GP14, next GP15, menu GP20, back GP21, other leg of each tact to GND |
| USB present sense | Amigo 5V pad through a 100k / 100k divider to GP6 (v0.4 draft) |
| Reed switch (MKA14103) | GP7 to GND, internal pull-up. With the cover on the trigger magnet closes the reed (GP7 low), with the cover off it is open (GP7 high), so the Pico wakes when the cover is opened or put back, whichever the firmware chooses (GP22 is only the optional gauge INT) |

Power chain: LiPo 2800 mAh (protected cell) to the MAX17048 plug A (lead L01 and L02, 208.0 mm routed, v0.4d), gauge plug B through a JST PH2.0 lead (L03 and L04, 131.4 and 132.1 mm routed) to the Amigo Pro BAT socket, Amigo DEVICE output to the Pico supply. The gauge sits in line and measures the cell. The older bench drawing `wiring.png` still shows a TP4056 and a Schottky diode, the Amigo Pro replaces them (see decision 8).

## 8. Runtime math

From `architecture.md`: between page turns the Pico uses timed `lightsleep`, not deep sleep. Runtime in hours is the cell capacity divided by the average current.

| Average current | Runtime from 2800 mAh |
| --- | --- |
| 5 mA | 2800 / 5 = 560 h, about 23 days (about 3 weeks) |
| 1 mA | 2800 / 1 = 2800 h, about 117 days (about 4 months) |

For comparison a Pi Zero 2 W gets about 12 to 16 h from 10.4 Wh. Not included and not measured yet: Amigo Pro quiescent current, gauge current, Wi-Fi sync (state-only sync estimated under 1 mAh a day, a new book about 1 to 2 mAh), cell self discharge and the usable fraction of the cell. Treat the table as an upper bound. Sleep current is not part of the bench.

## 9. Print guide

See `print-guide.md`.

## 10. Open items to verify

1. Flipped Amigo and PWR button position: the PWR pad position (20.0, 22.0 from the board corner) is assumed, check the pin hole against the real board.
2. USB-C height: USB-C centre z=5.25 is assumed from the board drawing, check the slot against a real cable.
3. JST PH plug dimensions on the MAX17048 and the Amigo (plug size and the 6 mm width, offset 4 mm each side of the centre line are assumed).
4. SD socket centring on the shield (card centre y=77.45 assumes a centred socket), the pad edge and pad order on the shield, and that the card pops out with 2.0 mm finger slack with the front off.
5. HAT FPC connector position (assumed centred on the long edge, 32.5 mm from the end) and the ribbon return strand height (z about 3.31, assumed; in v0.4c the strand is 2.5 mm above it, bench check).
6. Reed wire routing through the 1 x 4 lead channels and out to the Pico (see `harness.md`; v0.4h: the reed is at y 91, R01 and R02 are 89.0 / 104.0 and 115.6 / 130.6 mm routed and run in the lane west of the reed post, check the 1.15 mm lane and the heat shrink).
7. Magnets and reed (v0.4e): 9 bars 19 x 4.5 x 1.65, print-in. Do the stack test, the reed tests and the cover states in the order of the v0.4e bench list at the end of this file, before any part is printed.
8. Cap dish print test (bridging over the dish, see 4.2) and the tongue clearance coupon (0.2 per side may need 0.25 on this printer).
9. Pico firmware update path: v0.4b and v0.4c have no USB opening (v0.4 had one). Flashing is with the lid off: micro-B plug straight into the Pico. BOOTSEL is also reachable through the 2.0 pin hole in the back, SWD and the test points are open on the pad face. Unplug the Amigo DEVICE lead or the cell while flashing (VBUS back-feed unverified).
12. v0.4b Pico flip and SD shield: the SD shield is 8.5 mm from the Pico antenna end, compare RSSI with a bare Pico. Also check BOOTSEL position and height, the hold-down against the pin, the antenna keep-out (nine wires cross, five wrap round the north end, pins 17 and 24 on the edge) and Wi-Fi range need a bench check, see `harness.md`.
11. v0.4 harness: HAT PWR GPIO is TBD, HAT connector, SD shield pad, gauge pad, tact leg and Amigo DEVICE polarity positions are assumed, see `harness.md` section 5.
10. The back screw counterbores (d 4.2 x 1.4, `bed_cbore = true`, from v0.1) open onto the bed face. The step at z=1.4 is a short bridge (0.9 mm per side). Check it on the back corner coupon, else set `bed_cbore = false`.

## 11. Battery safety

- The cell must have a protection circuit (PCM on the cell, as the 2800 mAh cell has). Never press on the protection board end. The pouch needs room to swell: the pocket leaves 1.45 mm above the cell and 4.15 mm to the glass back (v0.4c, 3.15 in v0.4b).
- Charge only between 0 and 45 C. Stop and unplug if the cell or the case feels warm above 45 C.
- Charge limit 4.2 V per cell, 1S only.
- Never charge unattended. Charge in a LiPo bag the first times.
- Keep the cell unplugged while wiring, check continuity first.
- Do not puncture, bend or crush the pouch. Do not mix a different cell without checking the pinout and polarity of the PH plug first.

## 12. Decision log

See `decisions.md`. Summary (all 2026-11-01): 4 buttons, clear PETG with black bezel and backer, open screen window, TPU screen pad instead of foam, reed instead of Hall sensor, bar magnets, Pico in the cavity (v0.4: bare board with a USB opening, decisions 12 to 15; v0.4b: opening and SD slot removed, decisions 21 to 26), Amigo Pro replacing the TP4056, separate PETG caps over the TPU strip, flush dished caps, tongue and groove joint.

v0.4e additions (decisions 45 to 50, decisions 5, 6 and 44 superseded): cover as a printed part, symmetric magnet columns (x 9.75 and 130.5, y 31.5 and 149.5), sealed print-in pockets with pause heights, reed moved to y 106 with a fifth trigger magnet, per-edge polarity with the long-axis flip as the one residual weak point, R01 and R02 rerouted (harness 3939.9 mm routed, 4579.9 mm cut).

v0.4d additions (decisions 38 to 43): uniform 6.5 mm black trim, spine side rim and bridges, Amigo 12.0 mm west, gauge in the south band, lead corridor with a made-to-length cell lead, harness 341.7 mm shorter than v0.4c and the corrected estimate.

v0.4c additions (decisions 27 to 37): flat one piece 14.0 front, glass stack +1.0 mm, split moved to the front edge (tray plus lid), case narrowed to 138.7 mm, Amigo 4.0 mm west, harness re-routed (83.2 mm shorter), reed post narrowed, button stack rebuilt, left bosses as lid posts, v0.4b clash test correction, insert floor notch.

## v0.4c bench checks (new)

- Ribbon return strand: it sits about 2.5 mm above the assumed HAT connector height. Measure the real connector height with the ribbon fitted and check the bend.
- Reed post: only 0.6 mm thick each side of the reed pocket, and the reed is 0.4 mm off the bar magnet axis. Check the trigger distance with the cover on and off.
- Left edge has no screw between y 50 and y 167. Check that the seam closes flat by hand and that the magnets do not lift it.
- Cap travel and flush top with the 2.2 mm caps, pillar top 7.7, plunger top 11.7, pre-travel 0.3.
- Amigo west edge at x 101.2 (v0.4d) and the PH2.0 plug clearances against the real board.

## bench checks added 2026-11-02

- wifi rssi with the back fitted, compared to bare board. if range drops, move the pico antenna end, do not change the sync model.
- time a full sync with the back fitted.

## v0.4d bench checks (new)

- Look of the trim: print the bezel and the lid and look at it from the front. Check the 3.8 mm panel border strip (x 120.62 to 124.4) on the spine side, the black ears of the magnet lugs, and the visible left wall, posts and R02 in the 5.5 mm clear strip.
- Gauge pad order and plug positions on the real board, now in the south band (pads toward the Pico). Check the five short G wires reach the pads without crossing at the pocket gate.
- Lead corridor: measure the real ribbon return strand height and the lead OD with the PH crimp. The red lead dip has 0.88 mm under the ribbon, the black lead dip sits 0.05 mm over the floor. If the ribbon is higher or the lead thicker, shorten the dip or use 26 AWG.
- Cell lead (208 mm routed, 223 mm cut): make it to length with a new PH2.0 at the cell end, re-terminate one wire at a time, meter polarity of the cell plug, both gauge plugs and the Amigo BAT socket before the first connection. Protected 1S LiPo, charge at 0 to 45 C, never charge unattended.
- Amigo at x 101.2: USB-C centre x 112.7 on the real board and the PWR button against the pin hole (121.2, 164.8), V01 to V03 pad positions.
- Wire against pocket wall: the B04 trunk row (y 38.4) runs 0.5 mm from the gauge pocket wall.

## v0.4e magnet, cover and reed bench checks (new, supersedes the v0.4d magnet list, do these in this order before printing)

All field and force numbers in section 4e are estimates (about +/-50 percent), the bench decides.

1. **Stack test for the magnetisation direction (first).** Stack four magnets: they should snap into a 6.6 mm bar if they are magnetised through the 1.65 mm (a 4.5 or 19 mm magnetisation sticks only side by side or end to end). If this fails stop, the reed scheme does not work with these magnets. Mark face A (the face a compass needle's north end points to) with a dot on all 9 magnets. Record the grade if the seller gives it.
2. **Reed pull-in and drop-out on the bench.** **Passed (single magnet, 2026-11-14):** a single magnet face down over one end of the glass, either end, at about 5 mm, closes the reed reliably. Centred over the middle it is unreliable (null zone). The reed is very sensitive: no other magnet may sit near either end. This is why the reed moved to (8.75, 91) and the trigger to (8.75, 79.5), with its north edge 2 mm south of the glass centre (decision 53). Still to do in situ: continuity on a meter, no steel nearby, then the real geometry (case magnets about 42 mm edge from the nearer unused ends, the trigger 5.20 mm above the glass, footprint off the middle): log GP7 with the cover off (must be open), cover on (must be closed), and the trigger moved 1 mm in x and y and 1 mm in z.
3. **Cover states.** Closed, 2, 4, 6, 8 and 10 mm lift, 5 mm up, 20 mm up, hinged open 90 degrees, off: log GP7 at each. Want open from 4 mm up and closed with the cover down, same result over three assemblies.
4. **Wrong-orientation tries (with a spring scale).** Turn 180 degrees in the plane, flip about the short axis, flip about the long axis. Estimate: weak pull, repel, repel, with the long axis flip the weak point and possibly clamping 5.85 mm out of register (about -11 N N35). The reed must stay open in all of them (estimate 1.7 AT at most).
5. **Pull force.** Cover on, pull straight off with a spring scale (expect 9.7 N N35 to 14.2 N N52 for the four pairs) and about 1 N per mm of sideways offset.
6. **GP7 level** on the board with the cover on and off, with the case closed.
7. **Wi-Fi RSSI with the cover on and off** at a fixed spot (20 samples each, expect under 1 dB change, the Pico antenna end is 24.8 mm from L1).
8. **Amigo Pro against the right magnet R2 (5.0 mm, 8.3 mm to the cover mate):** charge, read the gauge and the GP6 USB sense with the cover on and off, since the charger inductor position is unknown.
9. **Print-in pause tests** (coupons `coupon_pad`, `coupon_bezel_corner`, `coupon_cover_corner`): load the magnet with the marked face as in the print guide, check that the roof closes, that the magnet keeps its pull after the roof is printed (compare with a loose magnet, the roof layers heat it, standard N grades are rated to about 80 C) and that the pause ring in the clear pad is acceptable.
10. Gauge, SD and display read normally with the cover on and off, and the reed does not click for a nearby phone or the cover of another reader.
11. Reed remanence: measure pull-in again after the magnet tests. Phone magnetometers saturate within about 50 mm of these magnets, use them only for the fringe field at 20 mm and more, a gaussmeter or Hall probe is needed for the near field.
12. M2 screws in all five bosses should be stainless or brass, no zinc steel (bosses are 4.8 to 7.8 mm from a magnet in plan).
13. **TPU cover coupon (v0.4f, outer face down on the textured bed since v0.4g, pause at h 2.8):** print `coupon_cover_corner.stl` in clear TPU on the patterned bed and check the textured face is clean (no pause or bridge marks on it), magnet retention under flex (press the corner, bend the coupon, the magnet must stay and not rattle, the roof must not split), bridge quality (the first skin layer, h 2.8 to 3.0, over the 5.1 mm pocket on the inner face: sag onto the magnet is allowed if the pocket is sealed, no strings, skin closed) and the pause ring. Then the cover edge lift on the lid (corner peel) with the cover on.
