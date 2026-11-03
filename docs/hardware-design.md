# Pi Reader hardware design v0.3 / v0.4 / v0.4b / v0.4c / v0.4d draft

Date: 2026-11-01 (v0.4 draft 2026-11-02). Case source: `case/pi_reader_case.scad` (OpenSCAD 2021.01). Status: v0.3 designed and clash tested in CAD, not printed yet. **v0.4 is a DRAFT, untested: do not print until the bench passes.** v0.4 changes only the Pico area, the wire harness and the access openings, see section 4a. **v0.4b (2026-11-02, this copy) is also a DRAFT, untested: do not print until the bench passes.** v0.4b removes the SD wall slot and the Pico USB opening, moves the SD shield inside next to the Pico, re-routes the harness (40 wires, 4437.7 mm routed, 5077.7 mm cut) and adds the battery power leads, see section 4b.

> **v0.4d (2026-11-03, this copy) is a DRAFT, untested. DO NOT PRINT until the bench passes.** v0.4d makes the black trim around the screen uniform (6.5 mm on all four sides), moves the Amigo 12.0 mm further west (x 101.2 to 124.2, behind the screen) and, to make that possible, moves the MAX17048 gauge to the south band. Same case outline (138.7 x 181 x 14.0). Section 4d describes it, sections 1 to 3 are updated to v0.4d, sections 4a to 4c are history.

> **v0.4c (2026-11-02) is a DRAFT, untested. DO NOT PRINT until the bench passes.** v0.4c changes the case only: flat one piece clear front, 14.0 mm thick everywhere, deep tray plus flat lid, 138.7 x 181 mm. Sections 1 to 3 and 4c describe v0.4c. Sections 4a and 4b are history (v0.4 and v0.4b) and any number in them that differs from section 1 to 4c is superseded.

Pi Reader is a DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them. The case is a portrait grip with the spine on the right edge, a clear PETG shell, a black bezel, four buttons on the spine and bar magnets for a cover.

## 1. Overview

| Item | Value |
| --- | --- |
| Outer size | 138.7 x 181 mm, 14.0 mm thick everywhere (v0.4b: 146 x 181, 13.0 mm, 14.0 mm at the spine) |
| Walls | 2.0 mm shell wall (2.8 over the joint), 1.2 mm back floor, 1.2 mm lid plate |
| Parts | tray (back, all walls, z 0 to 12.8), lid (front, 1.2 plate z 12.8 to 14.0 with tongue, bosses, magnet pads), bezel, backer, TPU pad, battery insert, four caps. No spine plate |
| Panel | Waveshare 7.5in e-Paper, 800 x 480, glass 111.3 x 170.8 x 1.45 mm, active area 97.92 x 163.2 mm |
| Window | 98.42 x 163.7 mm cut right through the clear lid (0.25 mm per side around the active area), 0.4 mm chamfer outside, window well 1.2 deep |
| Borders | left 12.0 (case edge to window), right 28.3 (spine), top and bottom 8.65 to the window (5.0 to the glass pocket). **Black trim (v0.4d): 6.5 mm on all four sides of the window**, measured from the window edge to the bezel edge |
| Brain | Raspberry Pi Pico 2 W (bare board) in a pocket in the tray, no USB opening (flash with the lid off) |
| Power | 2800 mAh 1S LiPo, MAX17048 gauge, LiPo Amigo Pro charger (USB-C, top edge at x 112.7) |
| Storage | microSD shield inside the case, next to the Pico, no wall slot |
| Input | 4 tactile buttons under dished PETG caps on the spine, reed switch for the cover magnet |
| Printer assumptions | 0.4 mm nozzle, 0.2 mm layers, walls in multiples of 0.4, floors in multiples of 0.2, PETG fit 0.2 mm per side |

Renders (v0.4d, `case/png/v04d/`): `01_iso_assembly.png`, `02_exploded.png`, `03_front_trim.png` (front view showing the trim), `04_harness_top.png`, `05_back_view.png`, `06_top_edge_usbc.png`, `07_section_pico_sd.png`, `08_section_spine_buttons.png`, `09_pico_sd_area_iso.png`, `10_gauge_leads_top.png`. Older renders are in `case/png/v04c/` and below. The older renders in `case/png/` are v0.3 and show the old split and the SD slot.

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
| Bar magnets | 19 x 4.5 x 1.65 in 19.4 x 4.9 x 1.85 pockets (z 10.75 to 12.6, 1.4 skin to the outside): (9.15,72), (9.15,140) in the bezel lugs, (133.5,14.0), (133.5,34.4) in the lid under the spine |
| Reed pocket | 16.5 x 2.6 x 2.4 at (8.75,140), lead channels 1 x 4, post 3.8 wide, post top z=10.45 |
| Buttons | x=133.5, y = 66.5, 82.5, 98.5, 114.5 (16 mm pitch), caps 10 x 12 x 2.2, radius 2 |
| SD shield | internal, x 31.8 to 58, y 63.5 to 91.4, card centre y=77.45, card tip x=29.3, 2.0 mm finger slack, no wall slot |
| Amigo | x 101.2 to 124.2 (v0.4c 113.2, v0.4b 117.6), USB-C centre x 112.7 on the top edge, pocket west wall outer x 99.8 |
| PWR pin hole | d 2.2 at (121.2,164.8) in the tray floor (v0.4c 133.6, v0.4b 137.6) |
| MAX17048 | x 86.0 to 106.26, y 10.5 to 36.03 (south band), pads -X, plugs +X to x 110.69 (v0.4c: top band, plugs toward the cell) |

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

Magnets and reed against the black:

| Item | Position | Against the black body (left edge x 9.2) |
| --- | --- | --- |
| Left magnet (9.15, 72) | x 6.9 to 11.4, y 62.5 to 81.5 | 2.3 mm of the magnet is outside the black body. The lug (black, x 6.7 to 12.8) carries it, so it shows as a black ear 2.5 mm wide and 21.8 long, the magnet itself is under the lug and hidden |
| Left magnet (9.15, 140) | x 6.9 to 11.4, y 130.5 to 149.5 | same, ear at y 129.1 to 150.9 |
| Reed post | x 6.85 to 10.65, y 126.55 to 153.45 | the reed body is under the upper lug, only the post ends (y 126.55 to 129.1 and 150.9 to 153.45) and the two lead channels are in clear view. The reed trigger geometry (post at x 8.75, 0.3 under the bar pocket) is NOT changed |
| Right magnets (133.5, 14) and (133.5, 34.4) | x 131.2 to 135.8 | in the lid under the clear spine, outside the black, visible through the clear lid (they were already outside the black in v0.4c). Not changed |

Options if the ears or the visible reed ends look bad: (1) shape the lugs to the body edge and accept that the magnets show as a rectangle under the clear, (2) move the left magnets and reed 2.5 mm east (needs the reed post and the cell insert notch re-checked, not done because it changes the reed trigger geometry), (3) cover the strip x 3.7 to 9.2 with a black strip, which makes the left black 12.0 and the trim not uniform.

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

## 5. Clash test (v0.4d result first, older runs below as history)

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
| e-ink HAT on SPI1 | GP11 DIN, GP10 CLK, GP9 CS, GP8 DC, GP12 RST, GP13 BUSY, VCC 3V3, GND |
| microSD on SPI0 | GP18 CLK, GP19 MOSI, GP16 MISO, GP17 CS, 3V3, GND |
| MAX17048 gauge (I2C, 0x36) | GP4 SDA, GP5 SCL, 3V3, GND, INT optional to GP22 |
| Buttons | prev GP14, next GP15, menu GP20, back GP21, other leg of each tact to GND |
| USB present sense | Amigo 5V pad through a 100k / 100k divider to GP6 (v0.4 draft) |
| Reed switch (MKA14103) | GP7 to GND, internal pull-up, wakes the Pico when the cover magnet moves away (GP22 is only the optional gauge INT) |

Power chain: LiPo 2800 mAh (protected cell) to the MAX17048 plug A (lead L01 and L02, 208.0 mm routed, v0.4d), gauge plug B through a JST PH2.0 lead (L03 and L04, 131.4 and 132.1 mm routed) to the Amigo Pro BAT socket, Amigo DEVICE output to the Pico supply. The gauge sits in line and measures the cell. The older bench drawing `wiring.png` still shows a TP4056 and a Schottky diode, the Amigo Pro replaces them (see decision 8).

## 8. Runtime math

From `architecture.md`: the Pico deep sleeps between page turns. Runtime in hours is the cell capacity divided by the average current.

| Average current | Runtime from 2800 mAh |
| --- | --- |
| 5 mA | 2800 / 5 = 560 h, about 23 days (about 3 weeks) |
| 1 mA | 2800 / 1 = 2800 h, about 117 days (about 4 months) |

For comparison a Pi Zero 2 W gets about 12 to 16 h from 10.4 Wh. Not included and not measured yet: Amigo Pro quiescent current, gauge current, Wi-Fi sync (state-only sync estimated under 1 mAh a day, a new book about 1 to 2 mAh), cell self discharge and the usable fraction of the cell. Treat the table as an upper bound until the bench current test (`bench/TEST_PLAN.md`) is done.

## 9. Print guide

See `print-guide.md`.

## 10. Open items to verify

1. Flipped Amigo and PWR button position: the PWR pad position (20.0, 22.0 from the board corner) is assumed, check the pin hole against the real board.
2. USB-C height: USB-C centre z=5.25 is assumed from the board drawing, check the slot against a real cable.
3. JST PH plug dimensions on the MAX17048 and the Amigo (plug size and the 6 mm width, offset 4 mm each side of the centre line are assumed).
4. SD socket centring on the shield (card centre y=77.45 assumes a centred socket), the pad edge and pad order on the shield, and that the card pops out with 2.0 mm finger slack with the front off.
5. HAT FPC connector position (assumed centred on the long edge, 32.5 mm from the end) and the ribbon return strand height (z about 3.31, assumed; in v0.4c the strand is 2.5 mm above it, bench check).
6. Reed wire routing through the 1 x 4 lead channels and out to the Pico (see `harness.md`; in v0.4c R02 runs in a 1.15 mm lane between the left wall and the reed post, the tightest spot in the harness).
7. Magnet pull test: 4 + 4 bars 19 x 4.5 x 1.65, check polarity, hold and the reed trigger distance.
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
