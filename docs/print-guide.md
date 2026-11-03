# Pi Reader print guide v0.4d draft

> **v0.4d (2026-11-03) is a DRAFT, untested. Do not print until the bench passes.** v0.4d keeps the v0.4c case (138.7 x 181 x 14.0) and changes the bezel (uniform 6.5 mm black trim, new outline 119.9 x 176.7 x 3.75), the tray (Amigo pocket 12.0 mm west, gauge pocket in the south band, coil bay removed) and the harness (4012.8 mm routed, 4652.8 mm cut, 341.7 mm shorter than v0.4c). Print only from `case/stl/v04d/`.

> **v0.4c (2026-11-02) was a DRAFT, untested.** v0.4c changes the case: one flat clear front (the "lid", 14.0 mm total thickness everywhere, no spine plate, no 13/14 step), a deep clear tray that carries all the walls, glass, screen pad and backer 1.0 mm higher, and a narrower case (138.7 x 181 x 14.0, v0.4b was 146 x 181 x 13/14). The 40 wire harness is re-routed (4354.5 mm routed, 4994.5 mm cut, 83.2 mm shorter than v0.4b). Internal SD next to the Pico, no Pico USB opening, HAT stock cable soldered direct, PH2.0 battery leads and the BOOTSEL 2.0 pin hole all stay. Nothing in this guide has been printed.

> Older drafts (v0.4, v0.4b) are superseded by this file. The STLs in `case/stl/` (without the `v04d` folder) are old leftovers (v0.3, v0.4b, v0.4c): print only from `case/stl/v04d/`.

Date: 2026-11-03. Printer assumptions: 0.4 mm nozzle, 0.4 mm line width, 0.2 mm layers (caps 0.1). No supports on any part. Never put a recess on a bed face. The only things that open onto the bed are the tray counterbores (M2 screw heads, d 4.2 x 1.4, flagged below) and the cap dish (flagged below). The clear lid outside face is flat and prints directly on the bed.

STLs: `case/stl/v04d/print/` is in print pose (z=0 on the bed). `case/stl/v04d/` holds the same parts in assembly pose for viewing and for clash testing. Re-export with `case/export_stl.sh`. The cap STLs `caps_black.stl` and `caps_white.stl` (also `coupon_cap_black.stl` and `coupon_cap_white.stl`) are already in print pose and must be loaded together so they share one origin (no auto centre per file).

## Parts

| Part | STL (print pose) | Size in print pose | Material | Orientation | Layers and walls | Supports | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tray (all walls) | `back.stl` | 138.7 x 181.0 x 12.8 | clear PETG | outside face down | 0.2, floor 1.2 (6 layers), wall 2.0 (5 perimeters) | none | groove 1.2 wide x 1.2 deep opens upward in the wall top, ledge ramp is 45 degrees, boss stubs and posts are solid. Counterbore d 4.2 x 1.4 opens onto the bed |
| Lid (flat front) | `front.stl` | 138.7 x 181.0 x 10.0 | clear PETG | **outside face down, flat** | 0.2, plate 1.2 (6 layers), skin over the bezel 0.6 (3 layers) | none | window and button holes are cut through, so the outside face is flat apart from them. Tongue 0.8 wide x 1.0 tall, bosses, wall posts and magnet pads stand up from the plate. The M2 insert holes and magnet pockets open upward (away from the bed) |
| Bezel | `bezel.stl` | 119.9 x 176.7 x 3.75 | black PETG | outer face down | 0.2, body 0.6 (3 layers), ring 2 wide | none | v0.4d: uniform 6.5 mm trim, one piece with a spine rim joined by two bridges. Total height 3.75, ring goes down to z 9.65 in the case. The two magnet lugs stand out as black ears (x 6.7 to 9.2) |
| Backer | `backer.stl` | 111.1 x 170.6 x 1.2 | black PETG | flat | 0.2, 1.2 (6 layers) | none | underside z 9.65 in the case (v0.4b 8.65) |
| Screen pad | `screen_pad.stl` | 110.5 x 170.0 x 0.5 | black TPU | flat | 0.5 as 2 layers of 0.25 or 3 of 0.17 | none | slow, no retraction or minimal, direct drive preferred. The glass facing side is the first layer |
| Battery insert | `battery_insert.stl` | 60.4 x 84.4 x 7.3 | PETG, any colour | flat | 0.2, floor 0.8, wall 1.2 | none | the west wall and floor edge are notched for the reed post |
| Caps (4) | `caps_black.stl` + `caps_white.stl` | 58.4 x 13.6 x 2.2 | black PETG body, white PETG symbols | face down | **0.1**, symbols are the first 0.4 (white), then black | none | dish is 0.3 deep so use 0.1 layers. Colour change after the first 0.4 mm, or two extruders. Caps are 2.2 high now (v0.4b 3.2) because the spine plate is gone |

There is no spine plate in v0.4c. Do not print `spine_plate.stl` from an old folder.

## Coupon test order

Print the small coupons before any full part. Each coupon is 1 to 3 hours or less.

1. `coupon_back_corner.stl` (47.0 x 47.0 x 12.8, tray corner) and `coupon_corner.stl` (47.0 x 47.0 x 10.0, lid corner): tongue 0.8 and groove 1.2 fit, 0.2 per side, walls 0.8, ledge ramp, the counterbore bridge and the insert hole. Close the two by hand, it should seat with light finger pressure and not rock. If it is too tight raise `fit` to 0.25, if loose lower it to 0.15 (`fit` at the top of the SCAD sets the groove width and depth and the other general fits, so re-run `clash_test.sh` after).
2. `coupon_cap_black.stl` + `coupon_cap_white.stl` (two caps, 27.2 x 13.6 x 2.2): dish bridging at 0.1 layers, symbol legibility, flush top, flange and 45 degree cone.
3. `coupon_button_front.stl` (24.4 x 70.0 x 2.2, lid strip with all four button funnels and the spine wall): cap travel, funnel gap 0.2, pre-travel 0.3. The caps sit flush with the flat front in the assembled stack, check this with the two caps from step 2 in the coupon. The old `coupon_button_plate` is gone.
4. `coupon_bezel_corner.stl` (41.5 x 44.9 x 3.75): bezel corner, ring and the lug fit in the lid recess. In v0.4d also check the 1.95 mm recess edge (tongue root) at the top and bottom.
5. Full parts: tray, lid, bezel, backer, battery insert, screen pad, caps.

Print the tray and the lid last. They are the largest and the lid plate (1.2 mm over 138.7 x 181) is the part most likely to warp.

## Assembly order

1. Fit the five M2 inserts (hole 3.2 x 6.5) into the lid bosses from the inner (open) side with a soldering iron, flush, straight. Screws enter later from the outside of the tray through the counterbore into them.
2. Press the four magnets into their lid pockets (two on the left, two on the spine side, check polarity against the cover) and glue the reed switch into its post in the tray with the leads in the channels. The reed sits 0.3 mm under the upper left bar magnet pocket when the lid is closed.
3. Place the tact switches on the tray pillars, solder the button, reed and SD wiring, keep leads in the channels. The HAT stock cable is cut to length and soldered direct to the Pico pads (routed + 20 mm loop, lay it first and cut last), and the battery leads are crimped by hand (the cell lead is 208 mm routed, 223 mm cut, see `bom.md`). Lay all wires with the tray on the bench and do the continuity checks in `harness.md` before closing.
4. Seat the battery insert, cell, gauge, Amigo, Pico, SD shield (flipped, card toward the left wall, leave the 2 mm finger slack) and HAT in the tray. Keep the cell unplugged until all continuity checks pass.
5. Build the front stack in the lid, lid face down on a soft surface: seat the four caps in their funnels from the inside, then the bezel, glass (with its ribbon), TPU screen pad and backer.
6. Bring the ribbon strand to the HAT connector (the strand height is ASSUMED, bench check before the first closing, see `hardware-design.md`), then lower the tray onto the lid so the tongue enters the groove all round and close it.
7. Fit five M2 x 6 screws from the outside of the tray (counterbore side). There is no screw on the left wall between y 50 and y 167, so press that edge shut by hand and check the seam before every first use.

## Battery safety

The cell is a protected 1S LiPo (it has a protection circuit). Charge it only between 0 and 45 C and never charge it unattended. Never press on the protection board end, do not pierce or bend the pouch, and keep the cell unplugged until the harness checks pass. The pouch needs room to swell, see `hardware-design.md`.

## Failure notes

- Dish sags or stringy: set `cap_dish_d = 0` and reprint.
- Joint too tight or loose: change `fit`, reprint only the corner coupons first.
- Warping of the large tray or lid: brim of 3 to 5 mm on the outside edge only, no recesses on the bed face, enclosed printer for PETG if the lid lifts at the corners.
- Lid window or button hole strings on the first layer: slow the first layer and clean the nozzle, the outside face is the cosmetic face.
