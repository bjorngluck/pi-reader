# Pi Reader print guide v0.3

> v0.4 (bare Pico, harness, USB and SWD openings) is a DRAFT, untested. Do not print the v0.4 back or front until the bench passes. The STLs and the print poses below are v0.3. The v0.4 scad changes only the back (flipped Pico pocket with posts, gates, BOOTSEL pin hole and boss, rotated gauge pocket) and the micro-B opening in both halves. The Pico pocket is in the inner face, the bed face has no recess apart from the 2.0 pin hole.

Date: 2026-11-01. Printer assumptions: 0.4 mm nozzle, 0.4 mm line width, 0.2 mm layers (caps 0.1). No supports on any part. Never put a recess on the bed face (the only exceptions are the open counterbores of the back screws and the cap dish, both flagged below).

STLs: `case/stl/print/` is in print pose (z=0 on the bed). `case/stl/` holds the same parts in assembly pose for viewing and for clash testing. Cap STLs `caps_black.stl` and `caps_white.stl` are already in print pose and must be loaded together so they share one origin (no auto-centre per file).

## Parts

| Part | STL (print pose) | Material | Orientation | Layers and walls | Supports | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Back | `stl/print/back.stl` | clear PETG | outside face down | 0.2, floor 1.2 (6 layers), wall 2.0 (5 perimeters), tongue 0.8 (2 perimeters) | none | tongue stands on the rim at z 4.0 to 5.0, boss posts are solid. Counterbore d 4.2 x 1.4 opens onto the bed |
| Front | `stl/print/front.stl` | clear PETG | outer face down | 0.2, skin 0.6 (3 layers), wall 2.0, wall at the joint 2.8 | none | window is cut through, groove 1.2 x 1.2 opens upward, ledge ramp is 45 degrees |
| Bezel | `stl/print/bezel.stl` | black PETG | outer face down | 0.2, body 0.6 (3 layers), ring 2 wide | none | total height 3.75 |
| Backer | `stl/print/backer.stl` | black PETG | flat | 0.2, 1.2 (6 layers) | none | |
| Screen pad | `stl/print/screen_pad.stl` | black TPU | flat | 0.5 as 2 layers of 0.25 or 3 of 0.17 | none | slow, no retraction or minimal, direct drive preferred. Glass-facing side is the first layer |
| Spine plate | `stl/print/spine_plate.stl` | black PETG | flat | 0.2, 1.0 (5 layers) | none | glued on the spine after the caps are fitted from the inside |
| Battery insert | `stl/print/battery_insert.stl` | PETG, any colour | flat | 0.2, floor 0.8, wall 1.2 | none | |
| Caps (4) | `stl/caps_black.stl` + `stl/caps_white.stl` | black PETG body, white PETG symbols | face down | **0.1**, symbols are the first 0.4 (white), then black | none | dish is 0.3 deep so use 0.1 layers. Colour change after the first 0.4 mm, or two extruders |

## Coupon test order

Print the small coupons before any full part. Each coupon is 1 to 3 hours or less.

1. `coupon_back_corner.stl` (47 x 47 x 6.2) and `coupon_corner.stl` (47 x 47 x 9.0): tongue 0.8 and groove 1.2 fit, 0.2 per side, walls 0.8, ledge ramp and the counterbore bridge. Close the two by hand, it should seat with light finger pressure and not rock. If it is too tight raise `fit` to 0.25, if loose lower it to 0.15 (`fit` at the top of the SCAD sets the groove width and depth and the other general fits, so re-run `clash_test.sh` after).
2. `coupon_cap_black.stl` + `coupon_cap_white.stl` (two caps, 27.2 x 13.6 x 3.2): dish bridging at 0.1 layers, symbol legibility, flush top, flange and 45 degree cone.
3. `coupon_button_front.stl` + `coupon_button_plate.stl` (28 x 70 x 9.0 and 25 x 70 x 1.0): cap travel, funnel gap 0.2, pre-travel 0.3, spine flush with the caps.
4. `coupon_bezel_corner.stl` (44.8 x 44.8 x 3.75): bezel corner, ring and the lug fit in the front recess.
5. Full parts: back, front, bezel, backer, spine plate, battery insert, screen pad, caps.

## Assembly order

1. Fit the M2 inserts into the five bosses with a soldering iron, flush, straight.
2. Press magnets into the four pockets (check polarity against the cover) and glue the reed switch into its pocket with the leads in the channels.
3. Place the tact switches on the pillars, solder the button, reed and SD wiring, keep leads in the channels.
4. Seat the battery insert, cell, gauge, Amigo, Pico, SD shield and HAT. Keep the cell unplugged until all continuity checks pass.
5. Lay the screen backer, TPU pad, glass and bezel into the front, seat the caps in the funnels from the front.
6. Close the halves along the tongue and groove, fit five M2 x 6 screws, glue the spine plate.

## Failure notes

- Dish sags or stringy: set `cap_dish_d = 0` and reprint.
- Joint too tight or loose: change `fit`, reprint only the corner coupons first.
- Warping of the large back: brim of 3 to 5 mm on the outside edge only, no recesses on the bed face.
