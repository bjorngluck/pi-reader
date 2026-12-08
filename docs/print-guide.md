# Pi Reader print guide v0.4p (final design)

> **2026-12-08 (caps v2, decision 68): caps tighter and 2 layers taller.** Cap stem and face 10.3 x 12.3 (was 10.0 x 12.0), lid holes unchanged at 10.6 x 12.6, so the gap drops from 0.3 to 0.15 per side. Cap height 2.4 (was 2.0), the top stands 0.4 above the lid face. Print flange down, 0.2 mm layers. Body to **2.0 mm** (was 1.6), pause at **2.0 mm = layer 10**, swap colour, last 0.4 mm (layers 11 and 12) is the icon and the 0.8 mm edge ring.

> **2026-11-29 (on main, decisions 66 and 67): bezel hole, bezel pause, caps, cover pause, lid plate.** Bezel locating hole is locked at 112.6 x 172.0 (x 12.8 to 125.4, y 4.5 to 176.5). Ring outside unchanged (x 10.8 to 126.4, y 3.0 to 178.0). Reprinted, the glass fits. Bezel magnet pause is **h 2.8** (layer 15 at 0.2 mm layers), not 2.6. The front plate is now 1.0, so the ear wells sit 0.2 higher on the bed (h 1.0 to 2.85). Caps print **flange down**, 0.2 mm layers, no dish, height 2.0. Body to 1.6 mm, pause, swap colour, last 0.4 mm is the icon and a 0.8 mm edge ring. Cover is 3.0 thick, pause **h 2.4** (the 2.8 pause was the old 4.2 cover). Lid plate is 1.0 mm. Lid magnet pause stays **h 3.2**.

> **v0.4s (2026-11-22): only the back changes.** Every wire bridge is replaced by a zip tie anchor (decision 64): a small block with a 4.0 x 1.8 slot under a 0.8 roof. Lay the finished harness, push a 2.5 to 3.6 wide tie through each slot, round the wires on the roof, pull tight, trim. Reprint only `back.stl` once it is exported.

> **v0.4p (2026-11-16): final design.** Print from `case/stl/print/` (print pose, z=0 on the bed). `case/stl/` holds the same parts in assembly pose. There are no version folders any more: older versions live in git history. Changes since v0.4j that matter for printing: the back tray has CLOSED wire bridges (two legs and a flat roof, 4 mm along the wire, about every 3 cm, no support needed, decision 59), the gauge mount is turned 90 degrees with the plugs up and the Amigo pocket is 2 mm further east (decision 60). New part: `amigo_pwr_plunger.stl` (one small PETG plunger, D head flat on the bed, no support), it drops into the PWR bore from the inside before the Amigo goes in. Fit coupons in `case/stl/print/coupons/`: `coupon_fit_bridge_closed.stl` (two closed bridges, floor down), `coupon_fit_pwr.stl` (signed off PWR boss with two plungers), `coupon_fit_gauge.stl`, `coupon_fit_amigo.stl`, `coupon_fit_hat_full.stl`, `coupon_fit_sd.stl`, `coupon_fit_switch.stl`. `coupon_fit_bridge_hook.stl` is gone (open hooks replaced by closed bridges). The cover is 3.0 thick and its magnet pause is at h 2.4 (older banners below say 2.8, that was the 4.2 cover).

> **v0.4j (2026-11-14): the MAX17048 sits in the north courtyard, west of the Amigo, board x 73.5 to 98.9, y 151.28 to 171.60 (4.0 mm south of the first courtyard pose), pads south, JST plugs north toward the cell (plug rear y 174.60, 4.40 mm to the wall inner at 179), STEMMA QT sockets desoldered (decision 55). The v0.4i full-length wire channels are removed. The back tray has 15 printed bridge loops (1.2 mm walls and roof, 3 mm along the wire) over the harness lanes. Opening width follows the wire count on each lane, plus 0.5 mm. Wires are threaded through the loops after the print, not pressed in. The back still prints outside face down, no new bed recesses, the short roofs need no support. Still a DRAFT, untested, do not print until the remaining bench items pass.**
>
> **v0.4i (2026-11-14): the back tray has additive wire channels along every harness route (decision 54). Floor troughs where the wire is low, raised 0.8 to 1.2 mm ribs with snap-in clips every 18 mm where it is high, shared troughs for the HAT loom, the button west lanes and the lead corridor. Routes and cut lengths are unchanged. The back still prints outside face down, no new bed recesses, floor not cut through. Still a DRAFT, untested, do not print until the remaining bench items pass.**
>
> **v0.4h (2026-11-14): the reed is at (8.75, 91), 15 mm south of the v0.4e position. The trigger is at (8.75, 79.5): its north edge is 2 mm south of the glass centre, so the 19 mm footprint stays off the middle. Pause still 2.8, outer face down. Still a DRAFT, untested, do not print until the remaining bench items pass.**
>
> **v0.4g (2026-11-03): the cover is clear TPU printed OUTER face down on a textured bed, pause at h 2.8 (see "Cover in clear TPU"). Still a DRAFT, untested, do not print until the bench passes.**
>
> **v0.4e (2026-11-03) is a DRAFT, untested. Do not print until the bench passes (see the bench list in `hardware-design.md`).** v0.4e adds the folio cover (new part `cover.stl`), moves the magnets to a symmetric layout and makes every magnet pocket a sealed PRINT-IN pocket: the printer is paused, the magnet is dropped in, the roof is printed over it. No glue. This guide has a new section "Magnet pauses" below, read it before slicing the lid, the bezel and the cover. The reed also moved (y 106). Print only from `case/stl/` (v0.4i trays have the old full-length channels; v0.4h and earlier trays have neither channels nor bridges).


> **v0.4d (2026-11-03) is a DRAFT, untested. Do not print until the bench passes.** v0.4d keeps the v0.4c case (138.7 x 181 x 14.0) and changes the bezel (uniform 6.5 mm black trim, new outline 119.9 x 176.7 x 3.75), the tray (Amigo pocket 12.0 mm west, gauge pocket in the south band, coil bay removed) and the harness (4012.8 mm routed, 4652.8 mm cut, 341.7 mm shorter than v0.4c). Print only from `case/stl/v04d/` (superseded by v0.4e above).

> **v0.4c (2026-11-02) was a DRAFT, untested.** v0.4c changes the case: one flat clear front (the "lid", 14.0 mm total thickness everywhere, no spine plate, no 13/14 step), a deep clear tray that carries all the walls, glass, screen pad and backer 1.0 mm higher, and a narrower case (138.7 x 181 x 14.0, v0.4b was 146 x 181 x 13/14). The 40 wire harness is re-routed (4354.5 mm routed, 4994.5 mm cut, 83.2 mm shorter than v0.4b). Internal SD next to the Pico, no Pico USB opening, HAT stock cable soldered direct, PH2.0 battery leads and the BOOTSEL 2.0 pin hole all stay. Nothing in this guide has been printed.

> Older drafts (v0.4, v0.4b) are superseded by this file. The STLs in `case/stl/` are the current set (v0.4p).

Date: 2026-11-03. Printer assumptions: 0.4 mm nozzle, 0.4 mm line width, 0.2 mm layers. No supports on any part. Never put a recess on a bed face. The only thing that opens onto the bed is the tray counterbores (M2 screw heads, d 4.2 x 1.4, flagged below). The clear lid outside face is flat and prints directly on the bed.

STLs: `case/stl/print/` is in print pose (z=0 on the bed). `case/stl/` holds the same parts in assembly pose for viewing and for clash testing. Re-export with `case/export_stl.sh`. The cap STLs `caps_black.stl` and `caps_white.stl` are already in print pose, flange on the bed, and must be loaded together so they share one origin (no auto centre per file). Do not rotate or scale them. `caps_black.stl` is the body, z 0 to 2.0 (caps v2, was 1.6). `caps_white.stl` is the icon and the 0.8 mm edge ring, z 2.0 to 2.4 (caps v2, was 1.6 to 2.0). The name still says white; the second colour does not have to be white. The `coupon_cap_*.stl` files still in the folder are the old face-down inlay. Do not print those.

## Parts

| Part | STL (print pose) | Size in print pose | Material | Orientation | Layers and walls | Supports | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tray (all walls) | `back.stl` | 138.7 x 181.0 x 12.8 | clear PETG | outside face down | 0.2, floor 1.2 (6 layers), wall 2.0 (5 perimeters) | none | groove 1.2 wide x 1.2 deep opens upward in the wall top, ledge ramp is 45 degrees, boss stubs and posts are solid. Counterbore d 4.2 x 1.4 opens onto the bed |
| Lid (flat front) | `front.stl` | 138.7 x 181.0 x 10.0 | clear PETG | **outside face down, flat** | 0.2, plate 1.0 (5 layers), skin over the bezel 0.4 (2 layers) | none | window and button holes are cut through, so the outside face is flat apart from them. Tongue 0.8 wide x 1.0 tall, bosses, wall posts and the two right magnet pads stand up from the plate. The M2 insert holes open upward (away from the bed). **v0.4e: the two right magnet pockets (x 130.5, y 31.5 and 149.5) are sealed, 1.4 skin on the bed side, PAUSE at h 3.2, roof 0.8** |
| Bezel | `bezel.stl` | 119.9 x 176.7 x 3.75 | black PETG | outer face down | 0.2, body 0.6 (3 layers), ring 2 wide | none | v0.4d: uniform 6.5 mm trim, one piece with a spine rim joined by two bridges. Total height 3.75, ring goes down to z 9.65 in the case. The two magnet ears (x 6.7 to 12.8, y 20.6 to 42.4 and 138.6 to 160.4) stand out as black ears west of x 9.2. Locating hole 112.6 x 172.0 (x 12.8 to 125.4, y 4.5 to 176.5), ring outside unchanged. v0.4e: the ears carry sealed magnet pockets (x 9.75, y 31.5 and 149.5), 1.0 skin on the bed, **PAUSE at h 2.8** (layer 15 at 0.2 mm layers), roof 0.8. The ear footprint is added to the 0.6 body so the ears are not floating in the print pose |
| Cover (folio plate) | `cover.stl` | 138.7 x 181.0 x 3.0 | **clear TPU** (v0.4f, was PETG), see the section "Cover in clear TPU" below | **v0.4g: OUTER face (the visible face) down on the textured bed, flat** | 0.2, roof 0.6 on the bed (3 layers), pocket 1.8 (9 layers, h 0.6 to 2.4), skin 0.6 on top (3 layers, the first one bridges) | none | five sealed magnet pockets 19.6 x 5.1 x 1.8 open upward, **PAUSE at h 2.4 for all five** (v0.4j cover is 3.0 thick, was 4.2 with the pause at 2.8), then the skin. The bed side (textured, reflective) is the OUTSIDE of the cover, the top face of the print is the inner face that sits on the lid. No hinge is modelled, this is the plate only |
| Backer | `backer.stl` | 111.1 x 170.6 x 1.2 | black PETG | flat | 0.2, 1.2 (6 layers) | none | underside z 9.65 in the case (v0.4b 8.65) |
| Screen pad | `screen_pad.stl` | 110.5 x 170.0 x 0.5 | black TPU | flat | 0.5 as 2 layers of 0.25 or 3 of 0.17 | none | slow, no retraction or minimal, direct drive preferred. The glass facing side is the first layer |
| Battery insert | `battery_insert.stl` | 60.4 x 84.4 x 7.3 | PETG, any colour | flat | 0.2, floor 0.8, wall 1.2 | none | the west wall and floor edge are notched for the reed post |
| Caps (4) | `caps_black.stl` + `caps_white.stl` | 58.4 x 13.6 x 2.4 (caps v2) | body PETG, second PETG colour for the icon and the ring | **flange down, face up** | **0.2** | none | Body is one colour from the bed to 2.0 mm (caps v2, was 1.6; flange 0.8, cone, then the stem). Last 0.4 mm (2 layers of 0.2) is only the icon and a 0.8 mm ring around the face edge, in the second colour. No dish. Load both STLs together. Pause at 2.0 mm (layer 10), swap colour, last two layers are the icon and the ring. One 0.4 mm nozzle. Order left to right: prev, next, menu, home. House roof points +Y on the plate, same as on the face. Caps v2: height 2.4, stem 10.3 x 12.3, gap to the lid hole 0.15 per side. |

There is no spine plate in v0.4c and later. Do not print `spine_plate.stl` from an old folder.

## Magnet pauses (v0.4e, 9 print-in magnets)

All nine magnets (19 x 4.5 x 1.65 bars, magnetised through the 1.65) are sealed into their parts at a print pause. Pocket 19.4 x 4.9 x 1.85 in the PETG parts (lid and bezel). **The cover is clear TPU since v0.4f and its pockets are 19.6 x 5.1 x 1.8 (0.1 more per side, the well is 9 layers, 0.15 air above the magnet), see the next section.** The model has a 1.85 deep well, the slicer builds it from 0.2 layers, so the well is 1.8 to 1.85 deep and the magnet (1.65) sits 0.15 to 0.2 below the top of the well. Walls around a pocket are 1.2 (0.6 on the west and east sides of the left bezel ears).

| Part | Pockets | Pocket well in print pose (height above the bed) | Roof above the well | **PAUSE at (set after the layer that tops out at)** | Loading orientation at the pause |
| --- | --- | --- | --- | --- | --- |
| Cover (clear TPU, pocket 19.6 x 5.1 x 1.8, printed OUTER face down) | 5: left mates (x 9.75, y 31.5 and 149.5), trigger (x 8.75, y 79.5, north edge 2 mm south of the glass centre, v0.4h), right mates (x 130.5, y 31.5 and 149.5) | h 0.6 to 2.4 (roof 0.6 = 3 layers on the bed, 9 layers of well) | 0.6 (3 layers, the first one 2.4 to 2.6 is the bridge) | **h 2.4** (before the layer that closes the pocket, the next layer 2.4 to 2.6 is the bridge) | UP is now the side that faces the case. Left mates and trigger: **face B UP**. Right mates: **face A UP** (v0.4f and PETG v0.4e said A and B up for the inner face down print, now swapped) |
| Lid | 2 right pads (x 130.5, y 31.5 and 149.5) | h 1.4 to 3.25 | 0.8 (4 layers) | **h 3.2** | right pads: **face B DOWN** (toward the bed) |
| Bezel | 2 left ears (x 9.75, y 31.5 and 149.5) | h 1.0 to 2.85 (skin 1.0 = 5 layers) | 0.8 (4 layers) | **h 2.8** (layer 15 at 0.2 mm layers; layer 14 ends at 2.8 and the slots are still open, layer 15 closes them) | left ears: **face A DOWN** (toward the bed) |

Face A is the face that pulls the north end of a compass needle. Mark face A with a permanent marker dot on every magnet before the print, and keep the magnets in a small tray sorted into "A up" and "B up" if you load more than one. Orientation check, per part, with the printed face as the reference: the bed side of the lid and the bezel is the OUTSIDE of the reader and the bed side of the cover (v0.4g, printed outer face down) is the OUTSIDE of the cover, so in the cover "up" at the pause is the side that faces the case. That gives the one rule: **left column face A toward the outside of the case, right column face B toward the outside, and in the cover the opposite faces toward the case.** See `hardware-design.md` section 4e for the reason and the wrong-way-round table.

Why one pause height per part: all five cover pockets have the same depth, so one pause covers all five (h 2.4 in the 3.0 TPU cover printed outer face down, 3.2 for the lid pads). The lid pads and the bezel ears are different parts, each with its own height.

How to do the pause: set it in the slicer at the height in the table (slicers differ on whether the number is the last layer before the pause or the first layer after it, check in the layer preview that the layer shown just before the pause has the open pockets and the next layer closes them). Park the head away from the part. Drop the magnets in with tweezers or a non-magnetic tool, seat them flat with a plastic stick (they are only 0.15 to 0.2 below the layer plane, so check each lies flat and does not stand on edge or on another magnet), look along the layer to see none is proud, then resume. A hardened steel nozzle is magnetic: a magnet can jump up to it, so check, or use a brass nozzle for these parts.

Print orientation check (no supports on any part): lid, bezel and (v0.4g) the cover all print outer face down, so every pocket opens upward at the pause. In the lid and the bezel the roof bridges 4.9 mm over a pocket that is mostly filled by the magnet (0.2 gap), so it is a short bridge. In the cover the first skin layer (h 2.4 to 2.6) bridges 5.1 mm, the pause is 2.4 mm from the bed and the roof (0.6) is under the magnet, on the bed. No pause layer lands on a cosmetic surface: the lid pause is 3.2 mm inside the clear pad (its outer face is flat on the bed), the bezel pause is 2.8 mm above its black outer face (hidden under the clear lid, not seen), and the cover pause is 0.6 mm below its inner face (the face against the lid), inside the body, not on a surface, and the textured outer face is clean because the bed side has no pause. A faint ring of the pause layer may show in the clear lid pad around the edge of the magnet. The cover is clear TPU, so the magnets and the pause ring are visible through it (accepted in v0.4f, decision 51).

The right pads are visible through the clear lid (there is no spine plate) and the cover hides them while it is closed, so judge the faint pause ring on the lid coupon before printing the lid.

Before the full parts, print the three magnet coupons and check the pause on them: `coupon_bezel_corner.stl` (left ear L1, pause at h 2.8), `coupon_pad.stl` (right pad R1 in a lid strip, pause at h 3.2) and `coupon_cover_corner.stl` (cover corner with one mate pocket, pause at h 2.4, 3.0 thick, **print this one in clear TPU, outer face down on the textured bed**, see the next section). Check the magnet seats flat, the roof closes cleanly, the magnet cannot be pushed out, and then do the stack test and the pull test from the bench list on the finished coupons.

Bridge loops (v0.4j): they are printed as part of the tray (inner face), small arches 1.2 mm thick and 3 mm along each wire. After the print, thread each wire through the openings along the route in `harness.md`. Do not force a wire in from above, the loops are closed (the P02/P03 east strip is a roof bar between the pillar and the wall, and the short cell pair uses a north hook). Opening width follows the wire count on that lane. The reed lead channels in the post are unchanged, and R02 still uses the west wall lane beside the post as its west wall. There is no loop in that 1.15 mm lane.

Reed switch: it is NOT printed in. The reed goes into its post in the tray after the print, see the handling in `hardware-design.md` section 4e (glass 2.3 mm max, never press it, do not bend a lead within 3 mm of the glass, solder joints at least 8 mm from the glass). Fit and test it with a meter before the tray is closed.



## Cover in clear TPU (v0.4f, printed outer face down since v0.4g, 2026-11-03, DRAFT, untested, decisions 51 and 52)

The cover is printed fully in clear TPU. The case parts stay PETG. **Print it OUTER face down (v0.4g, decision 52): the visible face lies on the patterned (textured, reflective) bed, so the textured finish is the OUTSIDE of the cover and the face that sits on the lid is the top face of the print.** Flat, no supports, with the files `cover.stl` and `coupon_cover_corner.stl` from `case/stl/print/`.

Pocket and layers (all from the model, 0.2 mm layers):

| Item | Value | Why |
| --- | --- | --- |
| Pocket | 19.6 x 5.1 x 1.8 | magnet 19 x 4.5 x 1.65 plus 0.3 per side (the PETG pockets have 0.2). TPU flexes and swells less predictably |
| Skin (pocket to the inner face, printed last) | 0.6 = 3 layers (h 2.4 to 3.0) | the first skin layer (2.4 to 2.6) is the bridge over the 5.1. The old 4.2 cover had a 1.4 skin and paused at 2.8 |
| Air gap | 0.15, on the INNER (skin, case) side | the well is 9 layers (1.8), the magnet is 1.65 and rests on the bed side floor (the roof). So the magnets are 0.15 further from the case than in v0.4f (gap to the case magnets 2.95 instead of 2.8) |
| Roof (bed side, outer face) | 0.6 = 3 layers on the bed, h 0 to 0.6 | solid, nothing bridges here, so the textured outside is a plain first layer. Total stays 3.0 |
| Bridge span | 5.1 over the short side of the pocket | the long side (19.6) is supported by the walls, orient the bridge across the 5.1 |
| **PAUSE** | **h 2.4**. The magnets go in after the layer that tops out at 2.4 and before the layer that closes the pocket. The old 4.2 cover paused at 2.8 | the pocket is open upward at 2.4, the bridge is the next layer |

Suggested slicer settings (starting points, none tested on this printer):

- Layer height 0.2, first layer 0.2. Speed 20 to 30 mm/s for everything, first layer 15 to 20 mm/s. Nozzle at the filament's low to middle range, bed per the spool.
- Direct drive extruder preferred. On a bowden setup go even slower and expect strings.
- Retraction off, or at most 0.5 to 1 mm at a slow speed. Use z hop off or small. Avoid combing across the pockets.
- Bridge fan on (part fan high for the first skin layer, the layers over it can drop back to the filament's normal fan). Bridge speed about 15 to 20 mm/s, bridge flow 90 to 100 percent, bridge angle across the 5.1.
- Pause at h 2.4 (check in the layer preview that the last layer before the pause has the open pockets and the next layer closes them). Bed: the patterned bed gives the outer face its texture. Do not use glue stick or anything on that bed that blurs the pattern, and let the part cool so it releases without tearing the textured face.
- Press the magnets in with a plastic tool, with the face marked in the table above UP (toward the skin and the case). The pocket is 0.3 per side larger, so they should drop in, then seat them flat and check none stands on edge (the 0.15 air gap is small). A magnet lies on the 0.6 roof, the skin closes over it. If a magnet sits loose, the skin still holds it, no glue is needed. If you find a magnet that rattles after the roof, check it on the coupon before printing the cover. Do not use superglue anywhere near clear TPU parts you want to stay clear.
- Re-check the nozzle after resuming: a hardened steel nozzle is magnetic, the magnets can jump up to it.

**Warning: TPU bridges sag.** The first skin layer bridges 5.1 mm and can droop into the 0.15 gap and touch the magnet, or leave strings and a rough underside. That underside is inside the pocket and the bridge is on the inner face (the face against the lid), so it is only a fit and sealing problem here (the magnet is sealed, the skin is not structural), and it does NOT touch the textured outside. Check the coupon first: look at the inner face from the top and cut the coupon open to see the bridge. If the bridge fails, the options in order are: slower bridge, higher fan, then a 2.0 well (one layer more air, the pause moves to 2.6, the roof stays 0.6, and the skin becomes 0.4 so the total stays 3.0, the magnets stay where they are because they rest on the roof), and last a thin PETG or paper sheet laid in at the pause (the paper is then the inner face).

TPU makes a flexible cover, so it hugs the lid and the magnets pull it flat, but it can also let one corner peel. Check the cover on the lid for edge lift in the bench list (item 13). A printed-on-textured-bed face can differ in sheen from a smooth lid, that is expected.

## Coupon test order

Print the small coupons before any full part. Each coupon is 1 to 3 hours or less.

1. `coupon_back_corner.stl` (47.0 x 47.0 x 12.8, tray corner) and `coupon_corner.stl` (47.0 x 47.0 x 10.0, lid corner): tongue 0.8 and groove 1.2 fit, 0.2 per side, walls 0.8, ledge ramp, the counterbore bridge and the insert hole. Close the two by hand, it should seat with light finger pressure and not rock. If it is too tight raise `fit` to 0.25, if loose lower it to 0.15 (`fit` at the top of the SCAD sets the groove width and depth and the other general fits, so re-run `clash_test.sh` after).
2. Caps: print `caps_black.stl` + `caps_white.stl` as in the parts table (flange down, 0.2 layers, pause at 2.0 mm = layer 10, swap colour). Do not print the `coupon_cap_*.stl` files still in the folder. Those are the old face-down 0.1 mm inlay (the white sits on the bed, z 0 to 0.4).
3. `coupon_button_front.stl` (24.4 x 70.0 x 2.2, lid strip with all four button funnels and the spine wall): cap travel, funnel gap 0.2, pre-travel 0.3. The caps sit flush with the flat front in the assembled stack, check this with the two caps from step 2 in the coupon. The old `coupon_button_plate` is gone.
4. `coupon_bezel_corner.stl` (bezel corner, ring and the magnet ear with its sealed pocket, pause at h 2.8): the ear fits the lid recess, the pocket pause works. Also check the 1.95 mm recess edge (tongue root) at the top and bottom.
4b. `coupon_pad.stl` (lid strip with the right magnet pad R1, sealed pocket, pause at h 3.2, 24.4 x 48.0 x 10.0 mm) and `coupon_cover_corner.stl` (cover corner with one mate pocket, clear TPU, outer face down, pause at h 2.4, 47.0 x 47.0 x 3.0 mm): the magnet pauses, see the section above. Put the two coupons together with a pair of magnets in the right polarity (a cover mate over a case pad) to feel the pull.
5. Full parts: tray, lid, bezel, cover, backer, battery insert, screen pad, caps.

Print the tray and the lid last. They are the largest and the lid plate (1.0 mm over 138.7 x 181) is the part most likely to warp.

## Assembly order

1. Fit the five M2 inserts (hole 3.2 x 6.5) into the lid bosses from the inner (open) side with a soldering iron, flush, straight. Screws enter later from the outside of the tray through the counterbore into them.
2. The magnets are already in the lid pads, the bezel ears and the cover (print-in, see the section on magnet pauses). Before closing, check the stack: with the cover on the lid, every pair pulls, the reed clicks with the cover down and releases when it is lifted (bench list). Glue the reed switch only with a dab of hot-melt or silicone on the lead at the post end (never rigid glue on the glass) and put it into its post in the tray (y 91) with the leads in the channels: do the heat-set inserts first, no soldering iron work near fitted magnets above 80 C.
3. Place the tact switches on the tray pillars, solder the button, reed and SD wiring, keep leads in the channels. The HAT stock cable is cut to length and soldered direct to the Pico pads (routed + 20 mm loop, lay it first and cut last), and the battery leads are crimped by hand (the cell lead is 208 mm routed, 223 mm cut, see `bom.md`). Lay all wires with the tray on the bench and do the continuity checks in `harness.md` before closing.
4. Seat the battery insert, cell, gauge, Amigo, Pico, SD shield (flipped, card toward the left wall, leave the 2 mm finger slack) and HAT in the tray. Keep the cell unplugged until all continuity checks pass.
5. Build the front stack in the lid, lid face down on a soft surface: seat the four caps in their funnels from the inside, then the bezel, glass (with its ribbon), TPU screen pad and backer.
6. Bring the ribbon strand to the HAT connector (the strand height is ASSUMED, bench check before the first closing, see `hardware-design.md`), then lower the tray onto the lid so the tongue enters the groove all round and close it.
7. Fit five M2 x 6 screws from the outside of the tray (counterbore side). There is no screw on the left wall between y 50 and y 167, so press that edge shut by hand and check the seam before every first use.

## Battery safety

The cell is a protected 1S LiPo (it has a protection circuit). Charge it only between 0 and 45 C and never charge it unattended. Never press on the protection board end, do not pierce or bend the pouch, and keep the cell unplugged until the harness checks pass. The pouch needs room to swell, see `hardware-design.md`.

## Failure notes

- Caps have no dish. Do not add one. If the icon or the ring does not bond, check the pause is at 1.6 mm and the body top is clean before you swap colour.
- Joint too tight or loose: change `fit`, reprint only the corner coupons first.
- Warping of the large tray or lid: brim of 3 to 5 mm on the outside edge only, no recesses on the bed face, enclosed printer for PETG if the lid lifts at the corners.
- Lid window or button hole strings on the first layer: slow the first layer and clean the nozzle, the outside face is the cosmetic face.
