# Pi Reader design decisions

Entries 1 to 11 dated 2026-11-01 (design sessions v0.1 to v0.3), entries 12 to 20 are the v0.4 draft, entries 21 to 26 are v0.4b and entries 27 to 37 are v0.4c (2026-11-02) and entries 38 to 44 are v0.4d (2026-11-03) and entries 45 to 50 are v0.4e (2026-11-03). All of v0.4b, v0.4c, v0.4d and v0.4e are DRAFT, untested: do not print until the bench passes. Entries 27 to 37 sit before entries 13 to 26 in the file, search by number. Status of every entry is Accepted unless stated. Format: context, decision, why, consequences.

## 1. Four buttons (prev, next, menu, back)

- Context: a reader needs page turns and a way out of a book. More buttons mean more holes and more pins.
- Decision: 4 tactile 6 x 6 buttons on the spine at x=133.5, pitch 16 mm (y = 66.5, 82.5, 98.5, 114.5). Pins prev GP14, next GP26 (physical pin 31), menu GP20, back GP21. Next moved off GP15 after that pin read high with the pull-up on while shorted to GND. GP22 is taken, so next is GP26.
- Why: thumb reach along the grip, four wake pins on the Pico are enough for page turn, menu and back, internal pull-ups need no extra parts.
- Consequences: caps are 10 x 12, symbols are chevrons, menu bars and a house.
- Update: next is GP15, physical pin 20. GP26 was used because GP15 read stuck high on the bench Pico. The spare uses GP15.

## 2. Clear PETG shell with a black bezel and backer

- Context: wanted to see the internals, but a hazy front in front of the panel hurts the picture and light leaks behind the glass.
- Decision: back and front in clear PETG, black PETG bezel in a front recess, black PETG backer behind the glass.
- Why: a clear case shows the build, the black bezel gives a clean frame around the active area and hides the glass edge and ribbon, the black backer blocks stray light and keeps the stack flat.
- Consequences: two extra thin parts (bezel 3.75 high, backer 1.2) and a recess in the front.

## 3. Open screen window

- Context: the clear PETG skin over the panel is hazy and dulls the contrast.
- Decision: cut the window right through the front, 98.42 x 163.7 (0.25 mm per side around the active area), 0.4 mm chamfer outside. The bezel window is 0.5 per side smaller so the bezel is the visible frame.
- Why: no print haze in front of the panel, the bezel edge defines the visible frame so the front cut tolerance does not show.
- Consequences: dust can reach the glass front edge, the bezel overlap is at least 5.95 mm around the window.

## 4. TPU screen pad instead of foam

- Context: the glass needs a soft, even back support in the 0.5 mm gap between the backer and the glass.
- Decision: black TPU pad, 110.5 x 170 x 0.5, 4 mm frame and a 1.2 mm line grid on about 8 mm pitch.
- Why: printable on the same printer, repeatable thickness, no foam sourcing, no foam creep, the grid keeps the glass supported without a hard surface.
- Consequences: needs a slow TPU print, 2 layers of 0.25 or 3 of 0.17.

## 5. Reed switch instead of a Hall sensor (reed position superseded by decision 47 at (8.75, 106), then decision 53 at (8.75, 91))

- Context: the cover magnet must wake the Pico, battery life is the key goal.
- Decision: MKA14103 reed switch, one lead to a GPIO with pull-up, one to GND, in a 16.5 x 2.6 x 2.4 pocket at (6.9,140).
- Why: a reed draws no current at rest and needs no supply pin, a Hall sensor draws power all the time.
- Consequences: glass body is fragile, lead channels 1 x 4 protect the leads, the trigger distance needs a magnet test.

## 6. Bar magnets 19 x 4.5 x 1.65 (4 + 4) (positions, count and glue superseded by decisions 45, 46 and 48: 9 magnets, symmetric columns, print-in)

- Context: v0.1 had 8 x 2 round magnets for the cover.
- Decision: bar magnets with the long axis along the edge: 2 in the bezel lugs (6.9,72) and (6.9,140), 2 under the spine (133.5,12.3) and (133.5,32.7), 4 more in the cover. Pockets 19.4 x 4.9 x 1.85.
- Why: larger contact area, better alignment along the edge, simple rectangular pockets, thicker skin (1.4 to 1.6) than the discs allowed.
- Consequences: polarity must be checked, pull and reed trigger test is an open item.

## 7. Pico in the cavity, no USB exposed

- Context: the case needs one charging port, a Pico USB opening would be a second hole in the wall.
- Decision: Pico 2 W in a pocket in the cavity (top z=5.2), no USB opening. Charging is through the Amigo USB-C only.
- Why: fewer openings, cleaner look, the wall stays closed.
- Consequences: firmware must be flashed before closing or updated over Wi-Fi (open item).

## 8. LiPo Amigo Pro replaces the TP4056

- Context: the bench wiring used a TP4056 USB-C board with a Schottky diode toward VSYS.
- Decision: use the LiPo Amigo Pro, 23 x 35, component side down, USB-C at the top edge, PWR button reached through a d 2.2 hole in the back floor, BAT and DEVICE JST sockets.
- Why: one board for charging, a power button and battery and device sockets, no diode hack, fits the pocket layout.
- Consequences: PWR position and USB-C height are assumed from the board drawing (open items), bench wiring drawing is outdated.

## 9. Separate PETG caps over the TPU strip

- Context: v0.2f used a one-piece TPU strip with white inlays.
- Decision: four separate PETG caps (black body, white symbols) seated in funnels in the front, `btn_style = "caps"` is the default. The strip stays as an option (`"strip"`).
- Why: the owner asked for separate caps. They are rigid, one cap can be reprinted alone, and each has a clear funnel stop. The strip needed cones, a thin sheet and colour inlays in TPU.
- Consequences: four small prints, caps need a coupon test.

## 10. Flush dished caps

- Context: caps must not raise the 14.0 total thickness or snag in a pocket.
- Decision: cap tops at z=14.0, flush with the spine plate, with a 0.3 deep elliptical dish (8.4 x 10.4, 0.8 flat rim). White symbols are flush with the rim.
- Why: flush keeps the grip smooth and the thickness at 14, the dish gives a fingertip location, symbols stay readable and print as the first layers.
- Consequences: the dish is a shallow recess on the bed face and 0.3 is not a multiple of 0.2, so print the caps at 0.1 mm layers and test the cap coupon first.
- Superseded in part by decision 27: there is no spine plate in v0.4c, the caps are flush with the one piece front (z 14.0) and are 2.2 high (was 3.2).

## 11. Tongue and groove joint

- Context: the lap joint of v0.2 gave little alignment and no stiffness.
- Decision: tongue 0.8 x 1.0 on the back rim (inset 1.0 to 1.8, z 4.0 to 5.0) into a groove 1.2 x 1.2 in the front (0.2 per side, 0.2 above), full perimeter with breaks at the SD slot, Pico pocket and the lead corridor. Front wall thickened to 2.8 along the joint with a 45 degree ramp.
- Why: aligns the halves, stiffens the seam, blocks light, and keeps 0.8 mm (2 perimeters) of wall each side of the groove with no supports and no bed-face recess.
- Consequences: one more fit to tune (`fit`), the clash probe proves at least 0.19 clearance, the tongue stops 0.4 before a break.
- Superseded in part by decision 29: the tongue and the groove swapped halves and moved to the front edge in v0.4c. The sizes (0.8 x 1.0 tongue, 1.2 x 1.2 groove, 0.2 per side) are unchanged.


## 27. Flat one piece clear front, 14.0 mm everywhere (v0.4c)

- Context: v0.4b had a 13.0 front with a 1.0 spine plate glued on top at the spine, so the case was 13 mm thick over the glass and 14 mm at the spine, and the plate was a separate part with a glue joint.
- Decision: the front (lid) is one clear PETG part and the case is 14.0 mm thick everywhere. The outside face is fully flat. No spine plate, no 13 / 14 step.
- Why: one part less, no glue, a flat face that prints on the bed with no supports, and a simpler section through the buttons. 14.0 is the same thickness the spine had, so the caps keep their top at z 14.0.
- Consequences: the case is 1.0 mm thicker over the glass than v0.4b (13 to 14), the same at the spine. Spine plate, its print pose and its coupon are removed. The caps are 1.0 mm shorter (2.2 high, 11.8 to 14.0) because the funnel they sit on moved up with the stack (decision 34).

## 28. Glass, screen pad and backer raised 1.0 mm together (v0.4c)

- Context: with a 14.0 front the window well in the clear skin would be 2.2 deep if the glass stayed where it was. It must stay 1.2 deep (0.6 clear skin outside, 0.6 bezel recess inside) so the active area is close under the skin and the bezel recess stays as designed.
- Decision: glass, TPU pad and backer move up 1.0 mm as a stack. Backer underside z 8.65 to 9.65, backer 9.65 to 10.85, pad 10.85 to 11.35, glass 11.35 to 12.8, plate and bezel underside 12.8. The window well stays 1.2 deep.
- Why: everything behind the glass keeps its z, so all the clearances to the backer grow by 1.0 mm. The 0.27 mm gap over the gauge plugs, the tightest in v0.4b, becomes 1.27 mm.
- Consequences: min clearance behind the backer 1.15 mm (insert top, pocket tops, Amigo pin tops at 8.5), gauge top 8.38 to 1.27, hat stack 6.85 to 2.8. The cavity behind the glass keeps its depth (1.2 floor to 11.2 glass back, 10 mm). See `hardware-design.md` for the full table.

## 29. Split line moved to the front edge: deep tray and flat lid (v0.4c)

- Context: with a flat 14.0 front, the old split (back 4 to 5 mm deep, front 8 to 9 mm deep with the walls) would put a thick part with a 1.2 plate on the bed. The request was a deep back carrying all walls and a flat lid.
- Decision: the back is a tray with floor and every wall up to z 12.8. The front is a lid, a 1.2 plate (z 12.8 to 14.0) with the window, the bezel recess on the inside, the button funnels, the magnet pockets and the bosses. The tongue (0.8 x 1.0, inset 1.0 to 1.8) hangs from the lid underside and the groove (1.2 x 1.2, inset 0.8 to 2.0) is cut down into the tray wall top, 0.2 per side. The tray wall over the joint is 2.8 with a 0.8 wide inward ledge and a 45 degree ramp under it. M2 inserts (3.2 x 6.5 hole) sit in the lid bosses and the screws come in from the outside of the tray.
- Why: the walls print as one tall tray with the outside face on the bed, the lid prints plate down with nothing overhanging (tongue and bosses stand up on it), no recess on any bed face other than the existing open counterbores and pin holes.
- Consequences: the groove is cut into the tray wall top (1.2 wide x 1.2 deep, 0.8 of wall each side). The tongue is 1.0 high and hangs from a 1.2 mm lid plate. Every component now sits in the tray and the lid comes off as one piece, which is also how the Pico is flashed. The v0.4b clash probe was updated to the new halves (tongue grown 0.19 against the tray and the bezel).

## 30. Narrower case, 138.7 x 181 x 14.0 (v0.4c)

- Context: v0.4b was 146 x 181 with a 13.0 / 14.0 step. The request was a spine of about 15 to 16 mm, a left border of 6 to 7 mm and the Amigo fully behind the screen, with the 5 mm top and bottom borders kept.
- Decision: width 138.7 (case x 3.7 to 142.4 in the model frame, glass unchanged), height 181 (unchanged), thickness 14.0. Left border (case edge to window) 12.0, spine from the glass pocket edge 18.0.
- Why: the tray wall and ledge (3.0) and the lug wall beside the bezel ring cannot go under the glass because the glass, backer and pad occupy z 9.65 to 12.8 over the whole panel area, and the bar magnet pocket (4.9) must sit beside it. The spine is limited by the ribbon bend (outer extent x 127.85), the 11.6 wide cap flange, the 0.3 clearance to the tray ledge (x 139.6) and the wall.
- Consequences: the 6 to 7 mm left border and the 15 to 16 mm spine were NOT reached. The saving is 7.3 mm in width (146 to 138.7), 3.7 mm on the left and 3.6 mm on the right. A narrower left border needs the bar magnets and the reed moved under the glass, but glass, pad and backer fill z 9.65 to 12.8 over the whole panel area, so there is no depth left for them. Only five screws fit (the left gap y 50 to 167 has no room for a boss between the lugs).

## 31. Amigo moved 4.0 mm west, not fully behind the screen (v0.4c, superseded by 40)

- Context: the request was the Amigo fully behind the glass (x up to 124.4) with USB-C still on the top edge and the PWR pin hole moved.
- Decision: the Amigo x0 moves from 117.6 to 113.6 (x1 136.6), USB-C centre x 125.1 on the top edge, PWR pin hole at (133.6, 164.8). It stays partly under the spine.
- Why: the pocket west wall (outer x 112.2) cannot go further west without crossing the V03 corridor at x 111.4 and the gauge wire columns (x 105.4 to 109.4) and the gauge pocket east wall at x 104.4. It could go about 12 mm further (x0 about 101.4) only if the gauge wires and the gauge were re-laid.
- Consequences: a v0.4d option. P02, P03, L03, L04, V03 get 3 to 4 mm shorter each now and would get about 12 mm more each then (estimate, not routed).  SUPERSEDED by decision 40 (v0.4d): the Amigo is now at x0 101.2, and the estimate above was wrong (the gauge had to move first).

## 32. Harness re-routed for v0.4c (v0.4c)

- Context: the east wire strip beside the buttons is gone with the narrower case, the Amigo moved, the stack is 1.0 mm higher.
- Decision: the buttons are fed from WEST lanes at x 124.4 (S0), 125.4 (GND), 126.4, 127.4, 128.4 (z 1.75, 1.0 pitch), the end runs hop over the neighbouring risers at z 2.9, the pillar slot wire is at z 7.25 and the jumpers hop at z 8.35 (was 6.25 and 7.35). P02 and P03 climb at x 139.6 and 138.8, L03 and L04 turn at x 111.0, R02 runs at x 6.3. The lane layers and the loom crossings are unchanged.
- Why: the lanes are the only free corridor between the ribbon bend and the pillars. The pillar slot wire moves with the pillar top (6.7 to 7.7).
- Consequences: 40 wires, 4354.5 mm routed, 4994.5 mm cut, 83.2 mm shorter than v0.4b (4437.7 / 5077.7), wire check 0 overlaps. The first lane order crossed itself, the end runs now hop over each other.

## 33. Reed post moved and narrowed, cell insert notched (v0.4c)

- Context: the reed must stay parallel to the upper-left bar magnet with a 0.3 gap. The bar pocket bottom is now z 10.75, the post top 10.45, but the glass ring is at x 10.8 and z 9.65 and up, so the old 4.2 wide post at x 7.05 to 11.25 would hit the ring.
- Decision: the reed centre moves to x 8.75 (0.4 west of the bar at 9.15), the post is 3.8 wide (x 6.85 to 10.65, 0.15 off the ring) and the west wall of the cell insert is notched where the post passes. The wire lane beside the left wall is 1.15 wide.
- Why: keeps the 0.3 gap to the bar and the 0.7 gap of the glass body below the bar.
- Consequences: the post is 0.6 thick each side of the pocket, one perimeter plus fill. Check it on the first print. 0.4 mm of offset against the bar may change the reed trigger distance, which is a bench item.

## 34. Button stack for the new front (v0.4c)

- Context: the buttons live in the lid plate funnels at z 12.8 to 14.0, so the tact stack follows the front, not the back.
- Decision: pillars 1.0 taller (top z 7.7, tact body bottom 6.7, plunger top 11.7), caps 2.2 high (underside 11.8, flange 11.8 to 12.6, face at 14.0 with the 0.3 dish), funnel gap 0.2 and pre-travel 0.3 as before.
- Why: the funnel moves up 1.0 with the plate, so the tact and the cap keep their relation to it.
- Consequences: caps are shorter, still 10 x 12. The cap coupon (`coupon_cap_*.stl`) is 2.2 high. The bed face of a cap is the 0.3 dish as before.

## 35. Left bosses as lid posts, left wall notched (v0.4c)

- Context: a boss hanging from the lid cannot be inside a tray wall, and the left border (3.7 to 12) is too narrow for a free boss with its own wall.
- Decision: the three left bosses (x 7.0, y 14, 50, 167) are lid posts that merge with the lid underside and take the place of the tray wall where they are (the tray wall is notched, 0.2 clearance per side). The right bosses (x 133.5, y 52 and 131.7) stand free in the cavity. The tray carries a 4.0 mm boss stub under each screw, the lid carries the rest of the boss and the insert.
- Why: keeps the case 3.7 mm narrower on the left, keeps the screws on the outside of the tray.
- Consequences: five screws, same as v0.4b, but the left bosses are at y 14, 50 and 167 (the middle one moved from y 90 to 50, to keep the reed lane at the wall clear). The left gap between y 50 and 167 has no screw (117 mm), check for a gap in the seam.

## 36. v0.4b clash test correction, comp_plugs tested empty geometry (v0.4c)

- Context: in v0.4c work it turned out that `clash_test.scad` mapped `comp_plugs` to a module `comp_leads()` that does not exist in the scad. OpenSCAD gives a warning and returns empty geometry, so the v0.4b pairs for the plug bodies against every printed part and every component printed no contact and could not fail.
- Decision: the mapping now points at the real `comp_plugs` module. The v0.4c clash run covers these pairs.
- Why: a clash test that tests nothing must not count as a pass.
- Consequences: the v0.4b "no clashes" result is valid for everything except the PH2.0 plug bodies, which are checked from v0.4c on (result in `hardware-design.md`).
- Result: the first v0.4c run with the fixed mapping found two real clashes that v0.4b could not have shown. (1) The PH2.0 lead end points sat inside the plug housings (5.9 mm3, wire end caps entering the plug body). The end points now stop one wire radius (0.85 mm) short of the housing face, which is where a crimped plug would start anyway. The L01 to L04 lengths are 0.8 to 1.7 mm shorter. (2) The cell insert floor strip under the reed post foot overlapped the post by 0.25 mm in x (5.4 mm3), see decision 37.


## 37. Cell insert notch runs through the floor under the reed post (v0.4c)

- Context: the corrected clash run showed the insert floor (z 1.2 to 2.0, x from 10.4) overlapping the reed post foot (east face x 10.65) by 0.25 mm in x over the post length.
- Decision: the notch for the post in the insert west wall now also cuts through the floor, from the west edge to 0.2 mm past the post east face (x 10.85), over the post length plus 0.4.
- Why: the post and the insert both need that strip, the post wins, it carries the reed.
- Consequences: the insert floor loses a 0.45 mm wide strip along its west edge over about 27 mm. The cell still rests on the rest of the floor. 0 volume clashes in the full run.

---

# v0.4 entries (DRAFT, untested, do not print until the bench passes)

Date: 2026-11-02. Everything below is a draft from the model only. No v0.4 part has been printed and no STL is delivered. The v0.3 decisions above stay valid unless an entry below says it replaces one.

## 12. Bare Pico 2 W soldered flat, flipped (components toward the clear back) (replaces the header board in 7 and the stack numbers of v0.3)

- Context: the production build uses a bare Pico 2 W (no headers, DIYElectronics order, PC2SC) with silicone wires soldered flush onto the castellated pads. Björn asked for the board to be flipped (v0.4b): the components face the clear back, the flat underside (pad face) faces inward so the wires solder there.
- Decision: pocket in the inner face of the back half only, inner 21.4 x 53.2 (21.4 x 51.4 board plus a 1.8 nose at the USB end), flat floor, depth 5.8 above the floor (walls to z=7.0). The parts hang 0.3 above the floor: parts z 1.5 to 4.5 (RF can 3.0 deep, low parts 1.5 deep, USB shell 2.6 deep), PCB z 4.5 to 5.5. The board sits on four posts at the mounting holes (shoulder d 3.2 up to z 4.5, peg d 1.8 up to z 5.3, 0.1 under the PCB top). Skin behind the pocket 1.2 (`back_floor`), so the bed face has no recess. Wires leave through 1.6 wide comb slots (floor z 5.3) in the long walls. Wires solder on the pad face at z 5.95 (power 6.2), crossings run at z 6.85.
- Why: the board is soldered from the cavity side and the parts are protected by the clear back. Walls to z=7.0 leave a 1.65 gap to the backer underside (8.65), inside the 8.5 limit for pocket tops (the maximum possible depth is 7.3). Wire tops are at 7.3, 1.35 under the backer. The shell stays 13.0.
- Consequences: the wires set the fit, not the board. Pad tolerance and solder blob height (about 0.5) are unverified. The USB opening and the micro-B shell (z 1.9 to 4.5) stay inside the unchanged 12.5 x 7.7 opening. The previous unflipped layout (walls to 6.7, gap 1.95) is superseded.

## 13. Harness routed in the model

- Context: with soldered wires the harness needs real channels or the build gets stuffed in on assembly.
- Decision: `harness` in the scad lists 33 wires as 3D waypoints (36 with the USB sense line of decision 18) (see `harness.md`). Channels: comb slots at the Pico (plus half pitch slots for the crossing rows), gates in the HAT, gauge and SD pocket walls, a wider slot in the button pillars, notches in the reed post end walls, a lane north of the Pico at x 73.2 to 77.6, a power trunk along the east edge. With the flipped board (decision 12) nine signals cross over the board at z 6.85 (pins 6, 7, 9, 11, 12, 14, 15, 16, 17), five at the antenna end (pins 19, 20, 21, 22, 24) wrap around the north end of the pocket, and GND pins are picked on the side the group leaves from. The clash test has the component `comp_harness`.
- Why: every wire has a measured length and a path that is clash-free against all printed parts.
- Consequences: wire against wire overlap is not modelled. The pinch at the left boss (1.0 mm) is the tightest spot. Several pad positions are ASSUMED (see `harness.md`). Total 4620 mm routed, 5160 mm cut (was 4069 and 4609 before the flip and the gauge rotation). v0.4b numbers are in decision 23.

## 14. Access: USB micro-B opening, SWD and test points from the cavity, BOOTSEL pin hole

> v0.4b: the micro-B opening is removed, see decision 22. The SWD, test point and BOOTSEL parts of this entry stand.

- Context: flashing the Pico had no path in v0.3 (decision 7), and the bare board changes the geometry.
- Decision: a 12.5 x 7.7 micro-B opening through the bottom (low Y) wall, in both halves, under the Pico USB nose. With the flipped board (decision 12) the SWD pads and the test point column are on the pad face, which looks into the cavity: they are reachable with the front half off, so the v0.4 floor windows are removed. BOOTSEL is now on the back side: a 2.0 pin hole through the back at the button, with a 4.0 boss on the inner face (top z 2.6, 0.4 under the button underside). Details in decision 20. The normal flashing route is still software: `machine.bootloader()` (or `mpremote bootloader`) over USB. For an unresponsive board, press BOOTSEL through the pin hole while plugging in, or use the SWD pads with the case open.
- Why: the USB opening costs one 12.5 mm gap in the wall of a clear case. SWD (probe on the three pads) is the recovery path, and the pad face is open anyway.
- Consequences: this supersedes decision 7 (no USB opening). The Amigo is still the only charging port. While flashing over USB the board VBUS may back-feed the Amigo DEVICE output (unverified): unplug the DEVICE lead or the cell first. SWD and TP are not reachable with the case closed. The antenna keep-out (14 x 9 at the antenna end) has no wire in it, but pin 17 and pin 24 sit on its edge (see `harness.md`).

## 15. No power switch for the SD shield or the HAT in this draft

- Context: the brief allowed a P-FET switch for the SD shield if the docs have one.
- Decision: none. The repo docs and firmware define no such switch, so none is drawn. HAT PWR (Rev2.3 pin 9) has no GPIO either and is marked TBD.
- Consequences: needs a firmware and schematic decision before the first bench build.

## 16. microSD shield flipped, socket toward the clear back (draft, `sd_flip = true`)

> v0.4b: the flip stands, the left wall slot and the left-edge position are removed, see decision 21.

- Context: Björn approved flipping the shield and the gauge so the components face the clear back. Constraint from the room: the card must stay swappable with the case closed through the left-edge wall slot with finger relief.
- Decision: the shield is turned over. The microSD socket (assumed 14.5 x 12.4 x 1.9, flush with the -X edge) hangs into the pocket toward the back with the 1.2 floor skin behind it. The PCB underside rests on a 1.6 wide ledge ring at z=3.1 that is open at the socket. The pad face looks into the cavity, so the SD wires solder on the inward side. The top stays at z=4.7, the same as before (1.2 skin + 1.9 socket + 1.6 PCB), so there is no stack-height change and no change to the harness lengths. The card mid-height mirrors about the PCB: slot centre z=2.3 (was 3.6), the 12 x 1.6 slot spans z 1.5 to 3.1. The finger relief is 15 wide and runs z 0.6 to 4.6: 1.5 above the slot, 0.9 below it, which leaves a 0.6 skin (3 layers) on the bed face instead of opening the relief to the outside face. The card still protrudes 2.5 and ends 0.4 from the inner wall face.
- Why: it meets the "swap with the case closed" rule and the 1.2 skin rule with no height cost.
- Consequences: the relief is 0.6 mm less deep below the slot than the 1.5 mm above it. The ledge, socket size and socket position on the shield are ASSUMED, check on the real shield. `sd_flip = false` returns to the v0.3 layout. The slot and the card pass the clash test (see `hardware-design.md` section 5).

## 17. MAX17048 gauge NOT flipped (stack height), rotated instead (closed in decision 19)

- Context: Björn asked to flip the gauge the same way, with the connector edge toward the battery cell and the gauge to Amigo lead in its own channel, and to keep it unflipped if the flip causes a stack-height problem.
- Finding: the Adafruit board has the chip and both JST PH plugs on the same side, so flipping puts the 5.58 high plugs toward the back. With the 1.2 skin behind them the board underside is at z=6.78 and the pad face at z=8.38 (1.2 + 5.58 + 1.6). A 0.9 wire on top reaches z=9.28, the backer underside is at z=8.65, short by 0.63 mm. Even a bare solder bump (0.3) lands at 8.68. Printed in the model as `gauge flip check` in `stack_tables()`.
- Decision: keep the gauge unflipped. The open question of the plug edge was closed by decision 19 (rotation by 180 degrees about Z, no height cost).
- What it would take to flip: either a window or relief in the backer over the pad row (a v0.3 printed part, 1.2 thick, not touched here), or 0.7 mm more height.

## 18. USB-present sense line on GP6

- Context: the firmware needs to know whether USB power is present (charging). The Pico VBUS is not wired to the Amigo, and `WL_GPIO2` only reads the Pico own VBUS.
- Decision: Amigo 5V pad to a 100k / 100k divider (2.5 V at 5 V in) to GP6 (pin 9, assigned in firmware, next to the reed on GP7). The divider is a small heat-shrunk inline body at the Amigo end (wires V01 to V03 in `harness.md`), lying on the Amigo pocket floor, so the long wire carries 2.5 V and not 5 V. The one long wire runs in the east trunk at x 140.8 (own layer z 2.7) and has its own comb slot at the Pico.
- Why: the Pico must not see 5 V, and keeping 5 V out of the loom avoids a short risk.
- Consequences: the Amigo 5V and GND pad positions are ASSUMED (check on the board). The wire is the longest signal wire, 266 mm routed after the flip (the pin 9 pad is now on the -X wall, so it crosses the board).

## 19. Gauge rotated 180 degrees about Z, plugs toward the cell (closes the open decision of 17) (v0.4d: position superseded by 41)

- Context: the gauge stays unflipped (decision 17), but Björn wants the two JST PH plugs (cell in, out to the Amigo BAT socket) to face the cell, with the two short leads in their own lane.
- Decision: the gauge is turned 180 degrees about Z. The plugs are now on the -X edge (plug face at x 80.81, clear to the cell pocket wall 10.01, minimum 10), the pad row on the +X edge. The pocket west wall is open at the plugs, the east wall has a gate for the wires from z 1.8. Lead 1 (cell to plug A) runs out of the cell insert slot, east along y 177.4 and down its own lane at x 76.8: 31.9 mm of the 90 mm lead. Lead 2 (plug B to the Amigo BAT socket) leaves the plug to the west, runs down its own lane at x 79.3, along y 144.5, to x 114, then y 139 to the BAT socket: 68.2 mm path (was 46), the 200 mm jumper still fits. The five gauge signal wires G01 to G05 now fan out in their own rows (y 140.9 to 144.9) and columns (x 105.4 to 109.4) east of the pocket and enter through the +X gate at z 3.3, so they are 180 to 224 mm routed (were 159 to 226 mm).
- Why: no height change (the unflipped gauge top stays at 8.38, 0.27 under the backer), the plugs face the cell and the leads are short and separate from the signal lanes.  v0.4d: the gauge moved to the south band with the plugs on the +X edge (decision 41), the plug face is no longer at x 80.81.
- Consequences: the pad order after the rotation (VIN at the highest y) and the plug positions (4 mm each side of the centre line) are ASSUMED, check on the real board. No wire to wire overlap check for the lead lanes (they are at z 4.5 to 6.0, the gauge wires at z 1.7 to 3.3, the clash test has the new component `comp_leads`).

## 20. BOOTSEL pin hole and Pico hold-down

- Context: with the Pico flipped (decision 12) the BOOTSEL button is on the component face toward the back, so it can be pressed through the back.
- Decision: a 2.0 plain hole through the back skin at the button (x 43.2, y 15.9), with a 4.0 boss on the inner face, top z 2.6, so a pin stops 0.4 under the button underside (z 3.0, button assumed 1.5 high). No recess on the bed face (the hole is only 1.2 deep through the skin plus the boss).
- Why: the unresponsive-board recovery needs the button without opening the case, and the hole does not weaken the back skin.
- Consequences: a pin pushing the button pushes the board away from the pin, so the board needs a hold-down. Not modelled: a strip of foam (about 1 mm, compressed) on the backer underside above the board, a bench item (added to `bom.md`). The BOOTSEL position comes from the datasheet drawing (about 0.3 mm tolerance), the 2.0 pin is smaller than the 2.75 actuator, so a 0.3 position error still presses the button, check with the real board.

## 21. microSD shield internal, right next to the Pico, no wall slot (v0.4b)

- Context: Björn asked whether the card needs to be reachable with the case closed. In real terms it does not (card swaps are rare, the front half comes off with five M2 screws), and the long SPI runs from the Pico to the left edge were the worst of the long wires. He also did not want the card at the bottom.
- Decision: the 12 x 1.6 slot, the finger relief and the shield pocket break in the left wall are removed. The shield (26.2 x 27.9) moves inside, directly north of the Pico (x 31.8 to 58, y 63.5 to 91.4, card centre y 77.45), and stays flipped (socket and components toward the clear back, PCB underside z 3.1, top z 4.7, so no stack change). The card exits toward -X with 2.0 mm of finger slack around the card outline (the tip is at x 29.3, the wall at x 2, 27 mm free), so with the front off a fingernail pops the card out. The left wall joint no longer has an SD break. The shield sits 8.5 mm from the Pico antenna end (y 55).
- Why: shortest SPI runs the layout allows and no hole in the wall. The four SPI wires (pins 21, 22, 24, 25) drop from 62 to 82 mm to 34 to 50 mm.
- Consequences: card changes need the front half off. The shield is close to the Pico antenna end: not RF tested, a bench RSSI check against a bare Pico is needed. If it hurts range, move the shield 10 to 15 mm north (the insert wall limits it) or put it back to the left edge. The SPI pins stay GP16 to GP19 (fixed by the SPI0 pin function, GP0 to GP3 would need firmware sign-off). Shield pad edge and order are ASSUMED.

## 22. No micro-B opening for the Pico (v0.4b, supersedes the opening in decision 14)

- Context: Björn: flashing is done with the front off, an opening in a clear case is not worth it.
- Decision: the 12.5 x 7.7 micro-B opening is removed from the bottom wall in both halves, the wall is closed again (this restores decision 7 for the Pico). The BOOTSEL 2.0 pin hole and the SWD and test point access from the cavity stay as in decisions 14 and 20.
- Why: one hole less in the wall of the clear case, the Amigo USB-C stays the only port.
- Consequences: flashing needs the front half off, every firmware update opens the case. Check what else is powering the Pico (Amigo DEVICE lead, cell) before plugging a USB cable into it, this has not been verified.

## 23. Harness re-routed to cut length (v0.4b)

- Context: Björn found a lot of long wires. Some length is real (the east trunk and the gauge wires cross the whole case) but the button trunk, the SD wires and V03 were avoidable.
- Decision: the buttons now cross the loom lanes at z 6.15 in a free band under the HAT pocket (rows y 38.4 to 47.8) and reach the east lanes at x 138 to 142 directly, the SD wires follow decision 21, V03 comes through the Amigo west gate and the corridor south of the gauge pocket. Totals: **40 wires, 4437.7 mm routed, 5077.7 mm cut** against v0.4 36 wires, 4620.3 routed, 5160.3 cut. That is 182.6 mm shorter routed and 82.6 mm shorter cut with the four L leads added. Like for like (the 36 original wires): 4210.2 routed, 4790.2 cut, that is 410.1 and 370.1 mm shorter. By group routed: buttons -320.8, SD -72.0, USB sense -42.9, HAT +16.5 (cut +56.5 with the 20 mm loop), gauge +7.3, reed +3.4, power -1.6.
- Why: the savings are real but limited. An earlier estimate in the session was too high, these are the measured numbers from the model.
- Consequences: the visible runs sit in channels in the clear back half. The Pico being in the south-west corner is what keeps most wires long: moving it east (v0.4c) would help more, but it moves the posts, keep-out and the wire plan and is not done. Wire lengths are still model numbers, check against a real build.

## 24. HAT wired with the stock Waveshare cable, soldered direct to the Pico (v0.4b)

- Context: the Waveshare 8 pin cable (20 cm) comes with the HAT. v0.4 modelled 30 AWG wires from a connector.
- Decision: keep the stock cable, its plug stays on the HAT. The other end is cut to length and soldered directly onto the bare Pico pads as one neat bundle. Cut length is routed + 20 mm service loop (longest H06 135.8 mm, cable 200 mm). No dupont, no header, no connector at the Pico. H09 (PWR) is a separate wire, its Pico end is TBD.
- Why: no new part (the cable is reused, see `bom.md`), no connector height at the Pico, the HAT end stays plug and play for service.
- Consequences: the cable cannot be unplugged at the Pico end, service is at the HAT plug. The cable wire OD (1.0) and colour order are ASSUMED. Cutting is permanent, lay the cable first and cut last.

## 25. Battery power path leads routed (v0.4b)

- Context: the cell goes to the MAX17048 gauge BAT-in plug and the gauge BAT-out plug goes to the Amigo BAT socket. v0.4 drew them as gauge leads outside the wire table.
- Decision: both leads are now wires in the table (L01 and L02 cell lead + and -, 31.1 mm routed each, L03 and L04 gauge to Amigo, 83.4 and 81.9 mm routed), PH2.0 2 pin at both ends, 24 AWG or heavier silicone, red and black. The gauge stays unflipped and rotated 180 degrees about Z so both PH plugs face the cell (plug top 8.38, 0.27 under the backer). The leads share one lane at x 74.8 (cell leads north, Amigo leads south), red at z 6.5 and black at z 4.7, the Amigo lead then runs along y 145.3 under the gauge pocket and south to the BAT socket. The plug bodies are in the clash test (`comp_plugs`).  v0.4d: lengths and routing superseded by decision 42 (208.0 and 131.4 / 132.1 mm routed).
- Why: shortest neat route, no new lane, nothing crosses the signal wires.
- Consequences: Björn crimps the two leads (PiShop has a 200 mm A-A PH2.0 jumper at R10.90, no pigtail, details in `bom.md`). PH2.0 crimp terminals may not take 24 AWG, check before buying wire, 26 AWG is the fallback. Plug polarity on the cell, gauge and Amigo is NOT verified, meter every plug before the first connection. The battery is a protected 1S LiPo, charge only between 0 and 45 C, never unattended.

## 26. Lane layers, lane optimiser and a wire to wire check (v0.4b)

- Context: v0.4 said wire against wire overlap was not checked. A check shows it had real overlaps (reed leads, power trunk, button jumpers, V03 against the L lane, H09 against S05).
- Decision: a fourth lane layer at z 5.0 (lanes k 15 to 19), `tools/wirecheck.py` (3D centre-line distance for every pair of wires, shared pads, splice nodes and bunching points whitelisted, a pair is flagged below the sum of the radii minus 0.05 mm) and `tools/lane_opt.py` (local search over the lane vector `LK`). Fixes found by the check and the clash test: P03 to z 3.5 and x 142.4 (clear of P02 and of the front wall tongue at z 4.0), button jumpers round the west side of the tact pockets (x 128.8, arrival row z 7.35), V03 down to z 2.8 west of the gauge at row y 146.4, the lead pair y 145.3, G02 hop at z 3.9.
- Why: stiff centre lines at their nominal OD must not touch, and no wire may touch a printed part.
- Consequences: result 40 wires, 0 overlapping pairs. The check does not model insulation squash, solder blobs or bend radius. The lane map is `LK = [12, 16, 10, 11, 19, 7, 6, 5, 14, 4, 1, 9, 2, 0, 8]` (H01 to H09, G01 to G05, V03). Tightest clearances under the backer (underside z 8.65): pocket tops and pin tops 0.15, SD 3V3 wire S05 0.25, gauge plug top 0.27, P01 0.75, HAT cable tails 0.79. The clash test result is in `hardware-design.md` section 5.

## 38. Uniform black trim, 6.5 mm on all four sides (v0.4d)

- Context: Björn asked for the black trim around the screen to be the same size on the left and the right. In v0.4c the visible black was 9.0 on the left (window to the bezel edge at x 6.7), 12.5 on the right (to x 126.6, then the black button strip) and 5.65 at the top and bottom (to the bezel edge, 3.0 from the case edge). The 12 mm in the request is the window to case edge distance on the left, of which only 9.0 was black.
- Decision: the bezel body is now a rounded rectangle (corner r 3) 6.5 mm beyond the window on every side: x 9.2 to 120.62, y 2.15 to 178.85. `trim_t = 6.5` in the scad. Window unchanged (98.42 x 163.7 at 15.7, 8.65).
- Why 6.5, not 12: the limit is at the top and bottom, where the window is 8.65 from the case edge (5.0 to the glass pocket plus the 3.65 glass border). The bezel body sits in a recess on the inside of the lid, and the lid tongue root (inset 1.0 to 1.8) needs solid plate above it, so the recess edge must stay at least 1.8 from the case edge: bezel edge at inset 2.0 or more, trim 6.65 at most. 9.0 mm on all sides would need the case 4.7 mm taller and 12 mm would need about 11 mm taller (191.7 mm), which moves every top-referenced part (insert, Amigo, glass pocket) and was not done.
- Consequences: the left black is 2.4 mm narrower than in v0.4c and the top and bottom 0.85 mm wider. Left of the black the lid is clear for 5.5 mm (case edge to x 9.2) and shows the left wall, the three lid wall posts and wire R02 (they were hidden under the bezel in v0.4c). The two magnet lugs stay and stick out as black ears from x 6.7 to 9.2 (2.5 mm of each 4.9 mm magnet pocket, the magnet itself x 6.9 to 11.4, is outside the black body). The reed post (x 6.85 to 10.65) stays under the upper lug in x and y except the lead ends, the reed trigger geometry is unchanged. The lug top overlap of 0.01 mm into the lid plate, harmless in v0.4c, became a real 1.0 mm3 overlap outside the recess and was removed (found by the clash test, `bezel x front`, fixed).

## 39. Spine side of the bezel: rim over the glass ring, bridges, panel border visible (v0.4d)

- Context: the glass locating ring (x 124.4 to 126.4) sits on the spine side and hangs from the bezel body, which in v0.4c ran from the window to x 126.6 as one black block.
- Decision: the black frame on the spine side stops 6.5 mm from the window (x 120.62). A rim x 124.4 to 126.6 over the glass ring is kept and joined to the main body by two bridges inside the top and bottom bands (so the bezel stays one printed part). The strip between (x 120.62 to 124.4, 3.8 mm) is clear lid over the panel border and the black backer behind it. The ribbon slot stays under the rim.
- Why: a uniform black frame on the spine side is only possible if the 3.8 mm panel border is not covered. The ring and the rim cannot be dropped without losing the glass retention on that side (the glass would only be held by the TPU pad).
- Consequences: from the front you see window, 6.5 black, 3.8 of panel border (glass over the black backer, probably looks dark but may show the glass edge), a 2.2 black line (the rim), then the clear spine with the black button strip. Bench check: judge the look on a print. Alternatives: (1) fill the border strip with black again (right black 12.5, not uniform), (2) a black printed or painted strip on the outside of the lid over the border, (3) drop the rim and hold the glass by the pad and a pair of tabs.

## 40. Amigo moved 12.0 mm further west, x 101.2 to 124.2 (v0.4d, supersedes decision 31)

- Context: Björn wanted the Amigo behind the screen, with USB-C still on the top edge.
- Decision: the Amigo x0 goes from 113.2 to 101.2 (x1 124.2, inside the glass edge at 124.4). The pocket west wall outer is x 99.8. USB-C centre x 112.7 on the top edge, PWR pin hole at (121.2, 164.8), DEVICE socket x 118.6 to 120.6 (plug), divider at x 102.8. Clearance under the backer unchanged (pocket tops 8.5, gap 1.15).
- Why it needed the gauge to move: decision 31 said it would work if the gauge wire columns were re-laid. In fact the gauge pocket (x 83 to 104.4 in the top band) is in the same y range as the Amigo, so the Amigo could not go west with the gauge there. See 41.
- Consequences: P02 and P03 are 12.4 mm longer (they come back along y 138 and y 136.3), V03 is 12.5 mm shorter. The earlier estimate of a saving of about 50 mm across P02, P03, L03, L04 and V03 was wrong, the measured result is in 43.

## 41. MAX17048 gauge moved to the south band (v0.4d, supersedes the position in decisions 19 and 25)

- Context: see 40.
- Decision: the gauge is at x 86.0 to 106.26, y 10.5 to 36.03 (east of the Pico, south of the HAT), still unflipped and rotated 180 degrees about Z. The 7 pads are on the -X edge toward the Pico, both PH plugs on the +X edge (plug face x 108.19, rear 110.69). The pocket has a wire gate on the pad side (z 3.3) and is open on the plug side. The coil bay for the spare cell lead is removed.
- Why: puts the five gauge wires right next to the Pico pins they come from (32.6 to 61.9 mm instead of 181 to 223 mm), clears the top band for the Amigo, and the gauge plugs (z top 8.38, 1.27 under the backer) are as before.
- Consequences: the plugs now face away from the cell, the cell lead is long (42). The gauge pad order after the 180 degree rotation and the plug positions are still ASSUMED. The gauge pocket wall (outer y 9.1 and 37.43) is 1.4 mm from P03 (y 7.0) and 0.5 mm from the B04 trunk row (y 38.4), clash tested, no contact.

## 42. Battery leads through a lead corridor east of the HAT, cell lead made to length (v0.4d)

- Context: with plugs on the east side of the gauge, the cell lead (x 61.6, y 176) has to reach plug A (x 111, y 27) and plug B has to reach the Amigo BAT socket.
- Decision: the cell lead runs along the top band (y 177.4 to x 97.0), south along x 97.0 to y 128.5, east to x 114.0 and south down the corridor to plug A. Lead B uses the corridor at x 116.2 and goes north to y 134.4, then west to the BAT socket. Red at z 6.5 and black at z 4.7 in the corridor, dipping to z 3.9 and 2.1 between y 81 and 98.5 to pass under the ribbon return strand (z 5.78), 8 mm ramps (a 4 mm ramp gave a wire to wire overlap in the slope).
- Why: the east side of the HAT wall is the only free north to south path that does not cross the loom lanes or the HAT.
- Consequences: L01 and L02 are 208.0 mm routed (223 mm cut), L03 and L04 131.4 and 132.1 mm (146.4 and 147.1 cut). The supplied 90 mm cell lead is too short, the cell end has to be re-terminated (one wire at a time) and all four leads are crimped by hand. The PiShop 200 mm PH2.0 jumper only covers lead (b), not lead (a). The red lead dip is 0.9 mm under the ribbon and the black lead 0.05 mm over the floor, bench check with real parts. Battery safety unchanged: protected 1S LiPo, charge at 0 to 45 C, never charge unattended.

## 43. Harness totals for v0.4d and a correction (v0.4d)

- Context: v0.4c predicted about 50 mm saving from moving the Amigo.
- Decision: re-route the 12 affected wires (G01 to G05, L01 to L04, P02, P03, V03) and report the measured totals: **40 wires, 4012.8 mm routed, 4652.8 mm cut**, 341.7 mm shorter than v0.4c (4354.5 / 4994.5) and 424.9 mm shorter than v0.4b (4437.7 / 5077.7). Gauge signals -819.0 mm, battery leads +465.0 mm, P02 and P03 +24.8 mm, V03 -12.5 mm.
- Why: the saving is real but it comes from the gauge move, not from the Amigo move, and it is paid for with two much longer 24 AWG leads.
- Consequences: wirecheck 0 overlaps, clash test 0 volume clashes, minimum gap behind the backer 1.10 (wire G03 hop at z 8.1) and 1.15 (pocket tops). The Amigo move alone made the wires longer, not shorter.

## 44. Magnet and reed review: reed as placed is unproven, polarity rule set (v0.4d, 2026-11-03, analysis only) (superseded by decisions 45 to 50: the proposed fix is now applied, the polarity rule and the epoxy advice are replaced)

- Context: Björn asked whether the magnets, the cover and the reed are handled safely.
- Decision: no geometry changed. Polarity rule fixed in `hardware-design.md` section 4e (face A of every case magnet outward, face A of every cover magnet away from the case, mark and test before gluing, slip fit plus clear two-part epoxy, no superglue). Screws in the bosses to be stainless or brass.
- Why: the reed sits 0.9 mm under M2 (0.6 mm with the real 2.3 mm glass), about 120 mT (N35) at the reed, 100 times its closing field. A stacked attracting cover adds to the field and cannot reverse it, so the reed cannot tell cover on from cover off. This corrects decision 5 (reed at (6.9, 140), now (8.75, 140)) and decision 6 (spine magnets now at y 14.0 and 34.4).
- Consequences: proposed, not applied: reed to y 105 with a fifth trigger magnet in the cover 9 mm north of it (calculated open at most 1.2 AT, closed at least 72 AT for through-thickness magnets), reed model to 14.2 x 2.3. Magnet grade and magnetisation direction must be checked first. The bench list in section 4e decides.

## 45. Symmetric magnet columns on both edges, nine magnets (v0.4e, supersedes the layout of decision 6)

- Context: Björn asked for the magnets to be spaced the same on both sides and to use print-in magnets in the case, the lid and the cover.
- Decision: two columns, left x 9.75 (bezel ears) and right x 130.5 (clear lid pads), each with magnets at y 31.5 and 149.5 (31.5 from the short edges, mirrored about the centre y 90.5). The cover has the four mates at the same x, y, plus a fifth trigger magnet (position now (8.75, 98.9), decision 53, was (9.75, 115) in v0.4e). Total 9 bars 19 x 4.5 x 1.65.
- Why: symmetric look and pull, no magnet near the buttons (the spine tact switch is 19.5 mm from R1), the left column at 9.75 gives the sealed ear a west wall, the right column at 130.5 keeps the pads clear of the bezel spine rim.
- Consequences: the columns are 5.85 mm out of mirror (used in decision 49), R2 is 5.0 mm from the Amigo (new bench check), the cover is a new printed part of 4.2 mm (decision 48).

## 46. Print-in sealed magnet pockets with a pause, no epoxy (v0.4e, supersedes the slip fit plus epoxy in decision 44)

- Context: decision 44 assumed pockets open to the inside and magnets glued after printing, and the first notes said a print pause does not work. With the magnets in sealed pockets under a roof the pause does work.
- Decision: every magnet sits in a sealed pocket 19.4 x 4.9 x 1.85 and is dropped in at a pause. Pause heights in the print pose: cover 3.2 (all five pockets), lid pads 3.2, bezel ears 2.6. Roofs 0.95 (cover) and 0.8 (lid, bezel), skins 1.4 (cover, lid) and 0.8 (bezel). Loading: cover left mates and trigger face A up, cover right mates face B up, lid right pads face B down, bezel left ears face A down.
- Why: no glue, no haze on the clear lid, nothing can fall out or be pushed out by a repelling cover.
- Consequences: a wrongly loaded magnet is lost unless the roof is cut open, a hardened nozzle can pull the magnet up, the roof layers heat the magnet (untested, bench item), two coupons (`coupon_pad`, `coupon_cover_corner`) added next to `coupon_bezel_corner`. Spare magnets are in the BOM (buy 12).

## 47. Reed moved to (8.75, 106) with a trigger magnet in the cover (v0.4e, supersedes decision 5 position and applies the fix proposed in decision 44) (trigger position and later the reed y superseded by decision 53: reed at (8.75, 91), trigger at (8.75, 79.5))

- Context: the reed was 0.6 to 0.9 mm under a case magnet, so it could not tell the cover on from off.
- Decision: reed at (8.75, 106), post y 92.55 to 119.45, glass 14.2 x 2.3, axis z 9.2, post top 10.45. The trigger magnet in the cover is at (9.75, 115), 9 mm north of the reed centre and 5.1 mm above the glass with the cover on. The nearest case magnet is 22.9 mm away.
- Why (estimates from a small model, about +/-50 percent, ideal block magnets through the thickness): cover on at least 70 AT (N35) or 85 AT (N52) against a 35 AT worst pull-in, cover off at most 0.6 AT against a 4 AT drop-out.
- Consequences: only valid if the magnets are magnetised through the 1.65 mm, so the stack test is the first bench item. GP7 is low with the cover on. R01 and R02 are rerouted (decision 50).

## 48. Cover as a printed part (v0.4e) (material and pocket superseded by decision 51: clear TPU, 19.6 x 5.1 x 1.8 pockets, roof 1.0)

- Context: the cover was only a drawing until now.
- Decision: a flat plate 138.7 x 181 x 4.2 on the lid face (z 14.0 to 18.2), skin 1.4, magnet z 15.4 to 17.05, roof 0.95, five sealed pockets. Printed inner face down (`print_cover`), exported in the assembly and print lists, included in the clash test and in the exploded view. Use an opaque colour for the cover so the magnets do not show.
- Why: needed to place the trigger magnet and to test the polarity and fit before printing.
- Consequences: the cover has no hinge in the model, a hinge or a locating feature would remove the residual flip (decision 49).

## 49. Per-edge polarity, and the flip about the long axis as the one residual weak point (v0.4e, supersedes the polarity rule of decision 44)

- Context: a cover put on the wrong way should repel or at least not close the reed.
- Decision: face A is the face that pulls a compass needle's north end. Left case column face A out, right column face B out. Cover mates opposite to the case, trigger like the left mates (face B toward the case). Estimated forces (N35 / N52, negative is attraction): right way round -9.7 / -14.2 N, reed closed at least 70 / 85 AT. Turned 180 degrees in the plane -2.3 / -3.3 N (weak pull) with reed 0.6 / 0.7 AT. Flipped about the short axis +11.0 / +16.0 N (repels), 1.2 / 1.5 AT. Flipped about the long axis +2.7 / +3.9 N, sideways 2.5 / 3.6 N, 1.4 / 1.7 AT.
- Why: a single polarity on all magnets makes the in-plane turn the state that can snap in out of register and moves the weak point there. Per-edge polarity with the 5.85 mm column offset leaves only the long axis flip, which can clamp 5.85 mm out of register (about -11 N N35). The reed stays open in every wrong state (at most 1.7 AT).
- Consequences: documented as a compromise, a hinge or a one-sided locating feature removes it. Wrong-orientation tries are item 4 of the bench list.

## 50. R01 and R02 rerouted, harness totals for v0.4e (v0.4e)

- Context: the reed moved from y 140 to y 106.
- Decision: R01 103.3 mm routed / 118.3 cut (34.2 mm shorter routed than v0.4d), R02 130.6 / 145.6 (38.7 mm shorter routed). Totals 40 wires, 3939.9 mm routed, 4579.9 mm cut. The lead height of the reed wires follows the post top (9.9).
- Why: shorter wires, the reed is nearer the Pico.
- Consequences: wirecheck 0 overlaps on the v0.4e model, see `harness.md`. The 1.15 mm lane west of the post is still the tightest spot.

## 51. Cover printed fully in clear TPU, pockets and roof reworked (v0.4f, 2026-11-03, supersedes the PETG cover material in decision 48) (print orientation, pause height and magnet z refined by decision 52)

- Context: Bjorn decided the magnetic cover is fully clear TPU. The case parts stay PETG. He is fine with a small air gap above the magnet and a bridged roof over it.
- Decision: cover pockets 19.6 x 5.1 x 1.8 (0.1 more per side than the PETG pockets, 0.3 per side around the magnet), skin 1.4 (unchanged, so the magnet positions, the magnet to magnet distances and the polarity do not change), 0.15 air gap above the magnet (the well is 9 layers), roof 1.0 (the first layer 3.2 to 3.4 bridges the 5.1, then 4 solid layers), total 4.2 unchanged, **pause height 3.2 unchanged**. The pockets stay sealed, magnets are pressed in at the pause, no glue if snug. The print pose of the cover and of `coupon_cover_corner` is fixed: v0.4e exported them flipped (outer face on the bed), which contradicted the print guide, v0.4f exports them inner face down as documented.
- Why: the 1.4 skin sets the magnet to magnet distance (pull force) and the trigger to reed distance, so it is kept. The thickness is kept by the roof: 1.4 + 1.8 + 1.0 = 4.2, and the pause stays at 3.2. A roof of only 2 to 3 layers (0.4 to 0.6) would need a thinner 3.8 to 4.0 cover or a thicker skin (weaker pull), so the roof is 5 layers with the first as the bridge. TPU swells and flexes, so the pocket is looser. A short air gap is fine since the magnet is sealed.
- Consequences: the cover is clear, so the magnets and the pause ring show through (accepted). TPU bridges sag, so the coupon in TPU is checked first. New bench item 13 (magnet retention under flex, bridge quality). The 0.15 mm gap is a mix of the requested about 0.2 and the 0.2 mm layer height, a 0.2 gap would need a 2.0 well (0.35 gap) or a non-layer-aligned well.

## 52. Cover printed OUTER face down on the textured bed, pause at 2.8, magnets 0.15 further from the case (v0.4g, 2026-11-03, refines decision 51)

- Context: Bjorn prints the TPU cover on a patterned (reflective texture) bed, so the visible face of the cover has to be the face that lies on the bed. He approved this change.
- Decision: `print_cover` and `print_coupon_cover_corner` print the cover outer face down. From the bed: roof 1.0 (5 layers, the outside), pocket 19.6 x 5.1 x 1.8 (h 1.0 to 2.8), skin 1.4 on top (h 2.8 to 4.2) whose first layer (2.8 to 3.0) bridges the 5.1 span. **Pause at h 2.8**, before the layer that closes the pocket. The pocket and skin sizes of decision 51 are unchanged. The magnet now rests on the bed side floor of the pocket (the roof), so the 0.15 air gap is on the inner (case) side and the cover magnets are 0.15 mm further from the case magnets and the reed: model z 15.55 to 17.2 instead of 15.4 to 17.05, gap between the case and cover magnet faces 2.95 instead of 2.8. Loading orientation at the pause is swapped, because "up" is now the side facing the case: left mates and trigger face B UP, right mates face A UP (v0.4f: A and B).
- Why: the textured bed finish goes on the outside, the pause and the bridge are on the inner face, hidden against the lid, and no pause or bridge touches the textured face.
- Consequences: the magnetic coupling is a little weaker. Estimates (small magpylib model, ideal blocks, N35, same +/-50 percent caveat as 4e): drive at the reed with the cover on about 3 to 4 percent lower (about 67 AT instead of 70 AT, still about 2 times the 35 AT worst pull-in), cover off unchanged, pull force of the four pairs about 7 percent lower (about 9.0 N N35 and about 13.2 N N52, was 9.7 and 14.2), wrong-orientation forces change by the same order. The bridge now sits over the 0.15 gap and the magnet, so a sagging bridge touches the magnet but never the textured face. Check on the TPU cover coupon (bench item 13). The pause ring is on the inner face side, 1.4 under the face against the lid.

## 53. Reed moved to (8.75, 91) and trigger footprint kept off the glass middle (v0.4h, 2026-11-14, supersedes the reed y and trigger position in decision 47)

- Context: on the bench a single magnet, face down, closes the MKA14103 reliably when it sits over one end of the reed glass, either end, at about 5 mm. Centred over the middle it is unreliable (a null zone). The reed is very sensitive, so no other magnet may sit near either end, and the trigger magnet must never pass over the middle, including as the cover opens. The first v0.4h try left the reed at y 106 and put the trigger centre on the south end at (8.75, 98.9), but a 19 mm bar centred on that end still covers the glass middle (its north edge was 2.4 mm past the centre). Bjorn asked for the reed to move further down (about 8 to 15 mm) and for the magnet footprint to stay off the middle.
- Decision: move the reed 15 mm south to (8.75, 91), do not rotate it. Place the trigger at (8.75, 79.5), 4.4 mm south of the south glass end (y 83.9). The magnet spans y 70 to 89, so its north edge is 2.0 mm south of the glass centre (y 91). That is the 19 mm half-length plus 2 mm. The south end is the driven end (clearance to L1 is 52.4 mm in y, to L2 from the north end is 51.4 mm, nearly equal). The TPU cover pocket, pause (h 2.8), outer-face-down print pose, polarity (trigger like the left mates: face B up at the pause) and the four closure pairs are unchanged. The SW insert locator is notched around the reed post, which now extends to y 77.55 to 104.45; the locator X-arm east of the post still locates the insert south edge. R01 is rerouted: it drops in z just south of the post and joins the old run at y 57 (the old y 89 and y 84 waypoints would now sit north of the south lead). R02 stays in the west wall lane until it is south of the post, then joins the old run.
- Why: 15 mm is the far end of the requested 8 to 15 mm window and nearly the midpoint between L1 (y 31.5) and L2 (y 149.5), so the two ends have almost equal clearance. The next limit to the south is the left boss at y 50 (north edge about 53.2), which still leaves 24 mm to the post south face, and then L1. Going further would make L1 the nearer magnet. The 2 mm footprint rule keeps the whole magnet off the middle. The magnet bottom to glass top gap is still 5.20 mm. Field estimates (same surface-charge AT model as section 4e, N35, about +/-50 percent): trigger alone 97.6 AT, cover on 97.6 AT nominal and 71.2 AT in a worst-case position sweep, against a 35 AT pull-in (margin about 2.0 times in the worst case). Cover off 0.01 AT nominal, 0.03 AT worst, under the 4 AT drop-out (L1 and L2 nearly cancel). Worst stray is L2 at the unused north end: 51.47 mm centre to centre, 41.94 mm nearest edge, 0.11 mT (3.4 percent of the trigger field at that end), 0.11 AT. No magnet is over 20 percent of the trigger field or over 7 AT. As the cover opens about the right edge, the trigger keeps the same y, so it never sweeps over the glass middle, and it lifts up and to the right.
- Consequences: coupon_cover_corner does not contain the trigger (it is still the L1 corner). The back, the battery insert and the cover change. R01 is 89.0 mm routed / 104.0 cut, R02 is 115.6 / 130.6. Totals 40 wires, 3910.6 mm routed, 4550.6 mm cut (29.3 mm shorter than v0.4e). In-situ cover-on, cover-off and wrong-orientation reed tests remain on the bench list.

## 54. Wire channels in the back tray along every harness route (v0.4i, 2026-11-14)

- Context: the tray already had guide points at the comb slots, the 3 mm button pillar slots, the reed lead channels and the 1 mm pinch beside the left boss, but between those points the 40 harness wires lay loose on the floor or in mid air. Bjorn asked for neat channels that follow the existing routes.
- Decision: add additive PETG channels on the inner face of the back, built from the same `harness[]` waypoint polylines. Channel inner width is the wire OD plus 0.4 (0.2 per side). Floor troughs (low walls on the floor) are used where the wire is near the floor (about z 1.75 to 3.5). Raised rib walls 0.8 to 1.2 wide (two or three 0.4 perimeters) run up from the floor where the wire is higher, with 45 degree snap-in lips every 18 mm that sit above the nominal wire so the stiff centre-line model does not intersect the plastic. Parallel lanes whose pitch is tighter than a wall plus two half-channels share one trough: the HAT loom (x 73.2 to 77.6, four z layers, 1.1 pitch) between the insert and the HAT, the five button west lanes (x 124.4 to 128.4, z 1.75, 1.0 pitch), and the battery lead corridor (x 114 and 116.2, stacked in z). Where a case wall already forms one side (R02 west of the reed post, P02/P03 on the east and south edges, L01/L02 on the north edge) only the open side gets a rib. Routes and cut lengths are unchanged. The reed glass and its lead channels are left as they are, and no channel plastic is added inside the reed post or in the 1.15 mm west wall lane beside the post. V01 and V02, and the USB divider, stay as short loose runs on the Amigo pocket floor so the guides do not hit the divider body or the PCB; the pocket walls and the west gate already hold them. Channels stay out of the cell insert, the Amigo and HAT pockets, the SD card swipe path, the BOOTSEL boss, the antenna keep-out, the bosses, the magnet pockets (none of which are in the tray floor) and under the lid/backer (channel top at or below 8.5, the existing pocket-top limit; the backer underside is 9.65). Overall size stays 138.7 x 181 x 14.0. The back still prints outside face down: no new bed recesses, the 1.2 floor is not cut through.
- Why: the wires already have a clash-tested route and measured cut lengths. Guiding them in place without moving them keeps the harness document and the wirecheck result, and makes the loom easier to lay. Shared troughs are required in the dense lanes because a 0.8 wall cannot fit between 1.0 or 1.1 pitch 0.9 to 1.0 mm wires.
- Consequences: only the back (and the back coupon, if it overlaps a channel) changes. The cover, the lid, the bezel and the insert are unchanged. Clash and wirecheck are rerun on the v0.4i model. Wires are pressed into the clips after the print, not threaded. Tall 0.8 to 1.2 ribs should be checked on the first tray print for stiffness and for the short 6 mm overpass bridges where the button trunks cross the loom at z 6.15.

## 55. Gauge in the north courtyard and printed bridge loops in the tray (v0.4j, 2026-11-14)

- Context: the v0.4i layout study put the MAX17048 in the north courtyard, west of the Amigo, so the cell leads could be short again. v0.4i also added full-length wire channels (troughs, ribs and snap-in clips) along every harness route. Björn approved v0.4j and asked for small printed bridge loops instead of those channels, with opening width chosen from the wire count on each lane. The first courtyard pose sat the board at y 155.28 to 175.60, leaving only 0.40 mm between the mated JST plug rear (y 178.60) and the wall inner at y 179. Björn said that gap was too tight for the top battery plugs, and asked for the gauge to move at least 3 mm south.
- Decision: move the gauge to the north courtyard on the real Adafruit MAX17048 (PID 5580, 25.4 x 20.32, corners r 2.54, height 7.18 set by the JST PH housings). Board x 73.5 to 98.9, y 151.28 to 171.60 (4.0 mm south of the first courtyard pose). Rotate so the two JST PH battery plugs face the cell (north, mouth y 172.10, plug rear y 174.60, 4.40 mm to the wall inner at 179, enough for insertion and the cable bend) and the 1x6 pads face south. Both STEMMA QT sockets are desoldered, so the model has no side housings and the board sits lower in XY. Clearances: 2.70 mm west to the insert (x 70.8), 2.30 mm east to the Amigo board (x 101.2), 0.90 mm east to the Amigo west wall outer (x 99.8). The south wall and a pad-row gate stay; the north, east and west sides stay open, and the east end of the south wall is open from x 97.15 so L03/L04 can pass south at x 98.4. Four locating pins at the Eagle holes. Pico, SD, reed, HAT and Amigo stay put. L01/L02 are a short cell pair along y 177.4, then south to the west face of the west JST plug at y 173.35. L03/L04 leave the east face of plug B at y 173.35, go north to y 177.4, rise to mid height (z 6.4 / 4.6), run east to x 98.4 and then south, east of the NE mounting pin (96.36) and west of the Amigo wall (99.8), and go south of the BAT plug rear to the Amigo BAT socket. They stay at mid height: a roof over a high crossing would hit the backer. A west-of-board U-turn was tried and dropped: it hit the insert, the JST housings, the NW pin and the Amigo walls. The west hook on L03/L04 sits at (98.4, 174.5), in the courtyard east of plug B, north of the board and south of the y 177.4 corridor (a hook south of the new south wall cannot fit between the wall at y 149.88 and V03 at y 148.5). G01 to G05 use the loom lanes again, run east south of the south wall at y 149.22, and rise at y 150.48 before they enter the pad-row gate. The pins, the south wall and the pad-row gate move with the board. V03 leaves the Amigo west gate at y 148.5 (gate y 146.0 to 149.5, z 1.2 to 5.8, north of the BAT socket at y 147.8), drops to z 2.0 under the L pair at x 98.4, rises back to z 4.2 at x 96.5, runs over the G trunk, and joins its lane. Remove the v0.4i channels. In their place, 15 printed bridge loops (closed arches, or a north hook on the short cell pair, a west hook on the L03/L04 southbound, or a roof bar in the 2.9 mm P02/P03 east strip): wall and roof 1.2 mm, 3 mm along the wire, opening equal to the packed wires plus 0.5 mm, roofs at or under z 8.9 (backer underside 9.65). Spacing about 30 to 40 mm, with extras at bends and near the plugs. The back still prints outside face down; the short roofs are PETG bridges and need no support. Wires are threaded through the loops, not pressed in. Button wires still fan at the 3.0 mm pillar slots. No bridge in the 1.15 mm reed west lane, and none over the high L/V03 crossing (a roof there would hit the backer). Overall size stays 138.7 x 181 x 14.0.
- Why: plugs facing the cell make the cell lead short (21.9 mm routed each, well under the supplied 90 mm). The first courtyard pose left only 0.40 mm behind the plugs, which was too tight to insert them. 4.0 mm south gives 4.40 mm behind the plug rear (6.90 mm from the mouth to the wall) and is about as far as the courtyard allows without moving V03 or the G trunk (the G rise at y 147.82 stays 1.32 mm north of the V03 loom join at y 146.5). The 0.90 mm east air cannot take a wall, but L03/L04 can run at x 98.4 at mid height, overlapping the board edge in plan and clearing the PCB in z. Opening width follows the wire count so a 15-wire loom gets a wide arch and a 2-wire run stays a small slot. Full-length channels are gone because the loops hold the same routes with much less printed plastic, and the short roofs stay inside the 8.45 mm floor-to-backer budget and clear the button cross at z 6.15.
- Consequences: the back (bridges and the gauge pocket) and the harness change. The cover, the lid, the bezel and the insert stay as in v0.4h. Routed length is 4063.2 mm, cut 4703.2 mm (152.6 mm longer than v0.4i): the gauge group is 642.6 mm longer, the battery group is 506.9 mm shorter, V03 is 16.9 mm longer. Against the first courtyard pose the total is 4.0 mm shorter (G 20 mm shorter, L 16 mm longer). STLs go to `case/stl/v04j/` and `case/stl/v04j/print/`. Top views are in `case/png/v04j/`. Still a DRAFT: do not print until the bench passes.

## 56. Fit fixes after the v0.4j tray print, thinner plates, and the as-printed Pico Panel gauge mount (v0.4k, 2026-11-15)

- Context: the first v0.4j tray print did not fit. The Amigo was not mirrored (the board is mounted component side down), the gauge bay was not the Pico Panel as-printed mount, the wire bridges were too small and too short, the HAT was tight on length and the FPC cutout sat too high, the SD and switch pockets needed relief, and the back, lid and cover were thicker than wanted. Fit coupons were added so each pocket can be printed before another full tray. Björn measured the Amigo at 35.2 x 23.0 and asked for the Pico Panel gauge mount as printed (round 2b), unlabelled coupons, a full HAT coupon, and thinner plates.
- Decision: the Amigo Pro footprint is mirrored in X. Length is one parameter, `amigo_len`, measured 35.2 x 23.0 (2026-11-15), with 1.0 mm USB overhang. The MAX17048 uses the Pico Panel as-printed mount in `case/gauge_mount.scad` (2026-10-29 round 2b): pocket 20.66 x 25.93, rails 1.5 wide at local x 0.5 and 18.66, corner fences, and hooks on the +X and +Y edges. The mount origin is the pocket corner on the floor top face; features sink 0.5 into the 1.0 floor, and the bed face stays flat. The bay position is unchanged: the PCB bottom edge lines up with the Amigo PCB bottom, and the east cable lane is about 7.2 mm past the east plug. Both plug ends stay open. Sixteen printed wire bridges, open-top hooks 9 to 10 mm along the wire, with openings 6.5 x 5 or more where the lane allows. HAT pocket 0.5 mm per side on 65.3 x 30.5, FPC cutout 8 mm further south, west cable dip 1.5 mm deep (cut to z 5.7, wall top 7.2), and snap hooks on both long edges. microSD 0.3 mm per side, socket side open to the floor, ledge only on the pad side, corner notch kept clear. Tact pillars get pin relief slots and snap lips over the body edges. Back floor and front lid plate are 1.0 mm (5 layers, down from 1.2). Walls stay 2.0 and 1.2. Cover is 3.0 mm (was 4.2): skin 0.6, pocket 1.8, roof 0.6, pause at 2.4; the magnet bar is still 19 x 4.5 x 1.65, and the cover still prints outer face down. Unlabelled fit coupons live in `case/stl/print/coupons/`, including a full HAT coupon (whole pocket, hooks, pins, FPC cutout and cable dip) on a 1.0 mm floor, with no raised text. One design set: STLs in `case/stl/` and `case/stl/print/`, no per-version folders. Versions live in git and in this file.
- Why: the v0.4j tray was printed from a model that did not match the flipped Amigo or the proven Panel gauge mount, and the bridges and the HAT cutout were too tight. Thinner plates cut bulk. Coupons let each pocket be checked before another full tray.
- Consequences: this is a DRAFT. Print the fit coupons first, not a full tray. Known open items: the gauge west fence and west plug overlap the cell insert (about 0.6 mm and 0.4 mm), so the west plug does not have the 6 mm of bend room of the east lane; and `z_plate_in` is 13.0 while `z_split` is 12.8, leaving a 0.2 mm gap at the joint. The stock HAT cable plug (stack 9.2) still does not fit under the backer. The cell has no clips (LiPo safety: pocket and pad only).

## 57. Waveshare e-Paper Driver HAT Rev2.3 mounted upside down on posts and rails (v0.4l, 2026-11-16)

- Context: Björn checked the ribbon against Waveshare's own photos and the wiki rule "do not bend the cable toward the front of the screen". The screen lies face up, the panel FPC leaves the centre of the screen's long edge on the spine side, and the ribbon makes one U bend toward the back. The HAT then sits upside down, centred under that edge: the 2x20 GPIO header points up at the screen backer, and the FPC connector, the JST and the two slide switches face down at the case floor. The v0.4k pocket had the board flat on the floor, component side up, so it no longer matched. Björn measured: PCB 65.3 x 30.5 x 1.61 (Waveshare says 65.0), holes d3.0 at 2.6 from the short ends and 2.3 from the long sides, header 51 x 5 and 3.6 tall, about 6.8 from each short end, JST 16.5 wide x 3.2 high, centred on the west long edge (about 24 from each end), slide switches 1.8 tall, FPC connector mid east edge. He asked for the JST notch to go all the way down to the floor, for the old tiny pins to go, and for JST-height supports at the sides and corners.
- Decision: one shared module, `hat_mount()` (= `hat_pocket_walls()` + `hat_supports()`), used by the tray and by `coupon_fit_hat_full`. Pocket 30.9 x 66.3 (0.2 per side across the width, length kept at 66.3, 0.5 per end). The v0.4k 0.5 per side widening, the old hook windows (the notch at the north end of the west wall) and the old d2.6 x 1.2 pins are removed. Four corner posts d4.4, 3.2 tall (JST height), at the hole centres, each with a d2.6 locating peg 1.4 tall (0.21 under the PCB top, 0.2 per side in the d3.0 hole). Rails 3.2 tall, 1.5 under the PCB plus the 0.2 fit gap so they merge with the wall, along both long edges. West rails stop 0.5 clear of the JST slot (v 0 to 23.7 and 41.6 to 65.3, v measured from the board's south end). East rails stop 0.5 clear of the FPC connector, of the FPC / U-bend cutout and of both slide switch zones; the switch zones are kept clear in both board orientations (photo position and its end-for-end mirror), which leaves v 0 to 8.8, 41.0 to 44.1 and 56.5 to 65.3. JST slot: 16.9 wide (16.5 + 0.4), through the west wall from the floor top up, centred on the board length (y 81.4 to 98.3); it is also the cable exit. The FPC / U-bend cutout in the east wall stays as in v0.4k (from the floor up, y 73.2 to 98.2). Four snap clips in the Panel gauge hook style (arm 0.8 x 4.0, lip 0.2, 45 degree lead-in, printed vertical, arm root on the floor top, arm 4.9 long, strain about 1.2 %), lip underside at PCB top + 0.1 (z 5.91), top z 6.81, two per long edge at v 2.6 to 6.6 and 58.7 to 62.7, so they stay clear of the JST, the FPC, the switches, the ribbon and the header (the header runs from about v 7 to 58). Walls stay at z 7.2. The H01 to H09 harness tails now rise over the loom lanes at z 7.36, drop inside the JST slot and end at the plug rear under the board at z 2.6 (routed lengths about 2.6 mm longer, longest cut H06 138.4 mm, cable 200 mm).
- Why: with the board upside down the JST is the tallest part under it, so posts and rails at JST height hold the PCB flat and level with the JST just resting on the floor. The pegs locate the board without going through it, and the clips hold it down against the posts and rails. The JST slot to the floor lets the plug and cable sit under the board and leave sideways. Keeping the clips near the board ends keeps them off every connector, the switches and the ribbon side.
- Consequences: stack from the floor top (z 1.0): posts 3.2, PCB 1.61 (z 4.2 to 5.81), header 3.6 to z 9.41, backer underside 9.85, so the header has 0.44 mm under the backer. The PCB rests on the posts and rails (face contact only in the clash test, no overlap). No new contact with neighbouring parts or with the harness, and no new wire to wire overlap (the 3 known L lead overlaps are unchanged). Assumptions to check on the coupon: the switch and FPC connector positions were read off Björn's photo scaled to the hole spacing; the JST depth (5.4) and the FPC connector height (2.0) are ghost sizes only; the header position across the width does not matter for the fit because the clip lips reach only 0.2 over the PCB edge. The ribbon return strand in the model still ends at z 5.98 at the HAT east edge; in the real build it has to come down about 2.8 mm to the connector under the board, inside the open FPC cutout. Still a DRAFT: print `coupon_fit_hat_full.stl` before any full tray.

## 58. HAT and microSD mounts signed off after fit coupons (v0.4m HAT, v0.4n SD, 2026-11-16)

- Decision (HAT, signed off by Björn on the `coupon_fit_hat_full.stl` print): flat posts d4.4 x 3.4 with no pegs (the pegs did not go through the board), rails at post height, and four clips 6.0 wide with a 0.6 reach (lip 0.4 over the PCB, 45 degree lead-in) instead of 4.0 / 0.4. The JST under the board sticks out 2.9 and has 0.5 under the PCB. PCB z 4.4 to 6.01, header top z 9.61, 0.24 under the backer.
- Decision (microSD, signed off by Björn on the `sd_coupon.scad` print): the D1 mini Micro SD shield was redrawn from photos of the real board, 27.9 along the card axis by 26.2, NW corner notch 4.6 x 4.75, two 8 pin rows (2.54 pitch) 1.67 in from the S and N edges, socket on top at the west end. The board sits socket side up on 1.2 supports (east ledge, two ribs, SW pad), walls 0.8 to floor top + 4.0 on the S, N and E sides, two short west corner walls with the card side open between them, 1.8 wire relief slots at every pin, four clips (two 6.0 wide on the east edge, 3.6 at the SW corner, 2.0 on the north edge east of the notch), 0.3 fit. The notch block of the first coupon was dropped (it came out too big on the print) and the north wall runs the full length. The tray pocket is the coupon geometry at the old SW corner (PCB x 31.8 to 59.7, y 63.5 to 89.7), card still exiting toward -X inside the case. The printed fit coupon is now `sd_coupon.scad` itself, not a tray cut.
- Why: every earlier SD pocket was built on assumed pads, an assumed socket and swapped board axes, and did not clip in. The coupons were printed and checked on the real boards before going into the tray.
- Consequences: the SD wires now land on the real pins (CLK D5, MISO D6, MOSI D7, CS D8, 3V3 on the N row, GND on the S row), see `harness.md`. The SD group is 156 mm longer routed. Clash test: no new contact, the SD board only touches its supports (face contact) and no wire touches the board. The volume contacts left are the same as before this change, with the same volumes: gauge vs insert and tray, L leads at the gauge, and S01 / S03 touching the sd_v bridge roof and lip south of the SD pocket (the lanes there did not move). Wirecheck: no new overlap, the 3 known L lead overlaps are unchanged. Socket height (1.9) is still ASSUMED. The Amigo PWR button position is under test on its own coupon and is not changed here.

## 59. Closed wire bridges and the Amigo PWR plunger (v0.4o, 2026-11-16)

- Context: the open hook bridges of v0.4k needed support under the lip, and the tray prints outside face down, so support on the final back would have to be cleaned out by hand. Björn ruled that out. The Amigo PWR button was tested on its own coupon (`pwr_coupon.scad`).
- Decision (bridges): every wire bridge is CLOSED: two legs and a flat roof, no lip, no support. Openings are as wide as the lane allows (up to 16 mm across, enough to thread many wires) and 7.0 mm high (7.75 where a high wire runs inside). Bridges sit about every 3 cm along each harness lane. Since v0.4p each bridge is 4 mm along the wire (was 8 to 10). Where no free leg fits, one leg is an existing tray wall raised to the roof. The two gauge lane shelves (`l_lane_s`, `l_lane_n`) and the `p_ne` bar stay as they were.
- Decision (PWR, signed off by Björn: "thinner button working perfectly"): D shaped guide boss d7.5 on the floor (west flat just inside the pocket wall face, north flat 2.4 from the centre to clear the post), boss top 1.45 above the floor top, 4.0 bore through the floor, 3.0 plunger with a 0.8 D head, no nub, shaft 1.5 proud of the outside face. The plunger is a separate print (`amigo_pwr_plunger.stl`), head flat on the bed. Button housing height (2.0) is still ASSUMED.
- Why: closed roofs bridge cleanly between two legs, so the tray prints with no support. The thin head plunger passed on the printed coupon.
- Consequences: bridgecheck reports no wire touching bridge plastic. The bridge coupon (`coupon_fit_bridge_closed.stl`) carries the thinnest leg bridge (loom_s) and the widest, highest bridge (loom_m), 4 mm along the wire. The old `coupon_fit_bridge_hook.stl` is dropped.

## 60. Final layout: gauge turned with the plugs up, Amigo 2 mm east (v0.4p, 2026-11-16, final design)

- Context: Björn's printed tray showed the gauge the wrong way round (v0.4j had turned it so the plugs faced west and east) and too little room for the gauge to Amigo cable.
- Decision (gauge): the Pico Panel as-printed gauge mount (`gauge_mount.scad`, pocket and snap clips, unchanged, no tape) is turned 90 degrees so both JST PH plugs of the Adafruit MAX17048 sit on the north edge and point up, cell to the west, Amigo to the east. Board in the tray: x 72.2 to 97.73, y 142.6 to 162.86 (25.53 along X, 20.26 along Y). The gauge PCB bottom edge lines up with the Amigo PCB bottom edge (y 142.6). The west fence is 0.2 clear of the battery insert. Plug positions along the edge and the pad edge are ASSUMED.
- Decision (Amigo): the Amigo moves 2 mm east, board x 103.2 to 126.2 (was 101.2), with its pocket, walls, posts, clips, PWR boss, bore and plunger position and the USB-C cutout.
- Cable gap: the clear space for the gauge to Amigo cable, from the gauge east fence and clip (x 98.93) to the Amigo west pocket wall (x 101.8), is 2.87 mm. Board edge to board edge is 5.47 mm. The gauge lane shelf legs (x 99.8 to 101.0, at y 144 to 148 and 168 to 172) stand inside that gap and are kept.
- Signed off and unchanged: tact switch pocket, HAT mount (decision 58), microSD mount (decision 58), PWR plunger (decision 59), closed bridges (decision 59).
- Wire changes that follow the moves: cell lead L01 / L02 comes down to plug A west of the `l_cell` bridge leg. L03 / L04 leave plug B to the north, turn east into the old lane columns and swap columns once over the gauge east strip (red over black, 1.8 mm apart in z) so red still lands on the west pin of the Amigo BAT socket. The gauge signal column moves to x 74.8, 0.05 higher, clear of the turned south clip. V03 moves with the Amigo (x 120.6, was 118.6), back between the BAT socket and the SE post.
- Consequences: clash test, wirecheck and bridgecheck pass (see the PR notes): no wire to wire overlap, no wire touching bridge plastic, and the only volume contacts are wires ending in their own plug or pad (harness x gauge 3.96, Amigo x harness 0.04) and the gauge PCB resting on its mount rails (0.01 deep eps overlap, 0.59). The Amigo east edge (126.2) is now 1.8 mm past the glass pocket edge (124.4); nothing touches it. This is the final v0.4p design. Print the fit coupons first, then the full set.


## 61. Pico pry notch (v0.4q, 2026-11-17)

- Request (Björn): a small notch on one side of the Pico pocket so the board is easier to pop out. No USB slot, the Pico stays where it is and keeps its USB facing south.
- Change: an 8.0 mm gap in the north end wall of the Pico pocket, x 42.7 to 50.7 (centred on the board), y 55.1 to 56.5 (through the 1.2 wall), from the floor top (z 1.0) up. The floor and the back face are not cut.
- Why the north end: it has no snap hooks (pico_w1 / w2 / e1 / e2 are all on the long walls) and no wire comb slots, the end of the board over it has no parts underneath, and the gap sits between the two north posts. The west and east walls carry the hooks and the comb slots, and the south end is the case wall.
- Use: put a fingernail or a small flat screwdriver into the gap, under the north end of the PCB, and lever the board up off its pegs while easing the hooks. Wires B01 / B02 pass 1.7 mm north of the wall at z 6.85 and are not touched.
- Consequences: nothing else moved. No wire, bridge, hook or other tray plastic sits inside the notch. Clash test, wirecheck and bridgecheck give the same results as v0.4p.

## 62. Gauge area bridges: two removed, one moved north (v0.4r, 2026-11-17)

- Request (Björn): the half bridge between the Amigo and the gauge blocks the cable run from the gauge to the Amigo, remove it. The north one should move up, and the top left one gets in the way of a plug.
- Removed `l_lane_s`: open shelf at (97.0, 146.0), roof x 94.2 to 101.0, y 144 to 148, leg x 99.8 to 101.0 in the gauge to Amigo gap. It carried L03 / L04.
- Removed `l_cell`: closed bridge at x 80 to 84, y 169.45 to 179 (north leg = case wall), 5.6 mm north of the gauge plug A rear and overlapping plug A in x by 2.7 mm, so it stood in front of plug A and its cable exit. No wire used it.
- Moved `l_lane_n` north: y 168 to 172 -> 175 to 179 (centre 170.0 -> 177.0), now against the north case wall. Its south face is 11.2 mm north of the gauge plug rears (y 163.8), which is 5 mm plus a PH2.0 plug body (about 6 mm) for inserting a plug from the north. In x it stays 1.0 mm east of plug B (roof x 94.2 to 101.0). Size, height and leg are unchanged. No wire runs under it.
- Consequences: L03 / L04 (gauge plug B to Amigo BAT, about 25 mm down the gap and 20 mm east to the socket) and L01 / L02 (cell lead to plug A) now have no bridge. They are short 24 AWG leads that end in plugs, so they are held at both ends. Tape or a dab of hot glue on the floor if they need holding. Nothing else changed. Wirecheck and bridgecheck pass (0 overlaps, 0 plastic hits, 19 bridges).

## 63. Thicker PWR plunger shaft (v0.4r, 2026-11-17)

- Request (Björn): make the PWR button shaft slightly thicker.
- Change: `pwr_shaft_d` 3.0 -> 3.4. The bore in the back floor stays 4.0 (`pwr_hole_d`), so the play is 0.3 per side. The 0.8 D head, the 7.5 head size and the shaft length are unchanged.
- Consequences: only `amigo_pwr_plunger.stl` changes. If a print binds, run a 4 mm drill through the bore by hand.
- Fit check (Björn, 2026-11-17): the printed v0.4q back with all parts fitted, "all fits perfectly".

## 64. Wire bridges replaced by zip tie anchors (v0.4s, 2026-11-22)

- Context (Björn): soldering burned holes in the printed v0.4r back tray, so the back is reprinted and the finished harness moves across. The wires already carry their plugs, and closed printed bridge loops cannot go over finished wires.
- Decision: every wire bridge in the back tray (the closed bridges of decision 59, the `l_lane_n` shelf and the `p_ne` bar) is replaced by a zip tie anchor (`za_spec`, `wire_anchors()`). An anchor is a small block on the floor with a through slot under its roof. The slot is parallel to the floor and runs across the wire run. A tie goes in one slot end, out the other, round the wires lying on the block roof, then it is pulled tight and trimmed. Any number of wires, and it can be redone.
- Slot: 4.0 along the wire (across the tie) x 1.8 high, from the floor top up, so it takes ties 2.5 to 3.6 wide. The 1.0 floor is not cut. Roof 0.8, so the block top is 2.6 above the floor top (z 3.6). Block 9 along the wire (8 where the room is short) and 5 to 8 across. The tray prints outside face down, so the roof is a 4.0 bridge between the two block ends: no support.
- Clearance rule: each slot end has at least 5 mm of free floor in front of it (a 6 wide strip centred on the slot, nothing from the tray walls, pockets, bosses, hooks, the insert or any part in it), so the tie can be pushed through and pulled. The block keeps at least 0.5 off any wall, pocket, boss or part. No anchor sits in another anchor's slot strip. Wires are not counted as obstacles, they move aside.
- Anchors (12), wire run axis, centre (x, y), block along x across: loom_s y (71.0, 62.5) 9 x 5; loom_m y (70.3, 76.0) 9 x 6; g_n y (78.5, 129.0) 8 x 5; btn_w x (88.0, 43.05) 9 x 8; btn_m x (117.0, 43.05) 9 x 8; p_s1 x (82.5, 10.7) 9 x 5; p_s2 x (100.0, 10.7) 9 x 5; p_s3 x (127.0, 10.7) 9 x 5; p_turn x (125.5, 133.65) 8 x 5; v_w x (91.0, 132.2) 9 x 5; v_m x (110.0, 132.0) 9 x 5; reed_s x (20.0, 56.4) 9 x 8.
- Moved: loom_s 8.5 north (B01 runs over the old spot); g_n 2.5 north (HAT pocket corner); p_s1 10.5 east (H09 and G01 drop over the old spot); p_turn 0.5 east and 8 long (between V03 and the spine boss); v_w 6 east (clear of the g_n slot strip). Where a lane hugs a wall the block sits up to 4.5 off the wire line and the tie pulls the wires onto the roof: P02 / P03 south run 4.5 north of the case wall, p_turn 3.5 south of the Amigo pocket, g_n 3.5 east of the insert, loom_s 4.0 west.
- Dropped (no spot with 5 mm in front of both slot ends): g_mid (merged into g_n; the insert to HAT wall lane is 7.6 wide, so the G wires are held between the two walls there anyway), p_e1, p_e2, p_e3 and p_ne (P02 / P03 run 1 to 2 mm from the east case wall, and between the tact pockets the strip is 2.7 wide), reed_w (the reed pair runs beside the Pico pocket wall; reed_s holds the pair), l_lane_n (held no wire). The P02 / P03 east run is held by p_s3 and p_turn at its two ends; tape or a dab of hot glue on the floor if it lifts.
- Check: `tools/anchorcheck.py` (run from `case/`) builds the obstacle plan (`part="obst_plan"`, `with_guides=false`) and checks every anchor. Minimum free floor in front of a slot end is 5.05 (p_turn, south end toward the Amigo pocket). `tools/bridgecheck.py` has no bridges left to check. The harness model keeps its v0.4r routes, so in the model some wires pass through the blocks; in the build they lie on the roof.
- Renders: `case/png/38_tray_anchors_top.png` (back tray top view, anchors yellow) and `case/png/39_zip_anchor_closeup.png` (one anchor, a 3.0 tie through the slot, three wires on the roof). The fit coupon is now `anchor_coupon` (an 8 wide and a 5 wide anchor), replacing the closed bridge coupon. No STL is exported until Björn signs off the pictures.
- Also (wiring, 2026-11-22): B05, the button GND trunk, moved from Pico pin 23 to pin 18 (GND, next to pins 19 and 20). Pin 23 is now the SD GND (S06) only. Already in `docs/wiring_pico.md`.

## 65. Pico turned 180 deg, USB up, BOOTSEL hole removed (v0.4t, 2026-11-24)

- Why: Björn's harness. With the Pico face down and the USB toward the top edge, the pin map matches his soldered wires (back view, USB up) and gives the better cable routing.
- What: the Pico 2 W stays face down (parts to the floor, pad face up) in the same pocket (21.4 x 53.2), turned 180 deg about the pocket centre. The micro-B now points north (toward the top edge and the microSD shield). Pins 1 to 20 are on the east wall, 21 to 40 on the west wall. Posts and pegs move 1.8 mm south (y 6.0 / 53.0 to 4.2 / 51.2), the two USB end stops move to the north end with the USB shell, the hooks turn with the board.
- Wire slots: direct exits only, every wired pin on its own side, no over-board crossings. East wall: pins 6, 7, 9 to 20. West wall: pins 21 to 29, 33, 36, 38, 39. The two hooks on the pins 1 to 20 side moved to the unwired pins 2 and 4.5 (pins 7 and 9 now carry slots).
- BOOTSEL: pin hole and guide boss removed. Once MicroPython is on the board, code goes over USB with mpremote and a reflash can start from software (`machine.bootloader()`). A board that does not boot is recovered with the case open. The floor under the Pico is plain 1.0 skin, nothing on the bed face.
- No USB opening (as since v0.4b). The Pico is far from any outside wall, and with the board in the tray a micro-B plug body would sit below the floor top, so the board comes out of its hooks to plug in on the bench.
- Pry notch (decision 61): unchanged, still the 8.0 gap in the north end wall, which is now the USB end and lines up with the USB shell. Do not lever on the connector; release the board by springing the hooks. The notch cannot move to the south end, that pocket wall is the case wall.
- Not changed yet: the zip tie anchors (decision 64) and the harness model keep the v0.4s routes; only the pad ends follow the board. The west side wires (3V3, VSYS and GND to the Amigo, HAT GND, gauge GND, buttons on pins 26 / 27, SD) now leave west and wrap round the north end (6.0 mm between the Pico pocket and the SD walls). p_s1 to p_s3 are probably unused now. Anchors move once the real routes are agreed.
- Check: Pico against every printed part and every component, contact only on the post shoulders (face contact, as v0.4s).

## 66. Bezel locating hole 112.6 x 172.0 (2026-11-29)

- Why: the printed v0.4t bezel locating hole was too tight (about 110.4 wide against cad 111.6).
- Decision: keep the ring OUTSIDE on the old pocket (x 10.8 to 126.4, y 3.0 to 178.0). Cut the inner hole 112.6 x 172.0 at x 12.8, y 4.5 to 176.5 (1.0 wider, all on the right, and 1.0 taller, 0.5 top and 0.5 bottom). Left stays at 12.8 so the magnet pockets keep their 0.6 wall. Glass, window, ears and bez_x1 unchanged. Do not grow glass_pocket_w/h.
- Check: reprinted, the glass fits. Locked.
- Files: `case/pi_reader_case.scad` `bezel()` ring cut, `case/stl/print/bezel.stl`, `case/stl/bezel.stl`. Print-guide pause text not changed.

## 67. Button caps print flange down, icon and edge ring on top (2026-11-29)

- Why: the face-down 0.1 mm two-colour inlay caps printed badly. 0.1 layers did not work. One nozzle cannot put the icon in a second colour when the face is on the bed, because the rim and the icon both print in the first layers.
- Decision: 4 separate caps, same size and fit (10 x 12, r 2, flange 11.6 x 13.6 x 0.8, 45 deg cone, height still 2.0, still sits z 12.0 to 14.0, underside still a flat flange, lid holes and funnel unchanged). Print flange down, face up. Body is one PETG colour from the bed to 1.6 mm. Last 0.4 mm (2 layers of 0.2) is only the icon and a 0.8 mm ring around the face edge, in the second colour. No dish. The face field is the body colour, 0.4 below the icon and the ring. Layer height 0.2. House roof points +Y on the plate, same as on the face. Same row and order as before.
- Colour split: `cap_black` / `print_caps_black` is the body. `cap_accent` / `print_caps_white` is the icon and the ring (the export name is unchanged; the second colour need not be white). `cap_white` is still symbol only, for the TPU strip, which is unchanged.
- Print: pause at 1.6 mm, swap colour, last two layers are the icon and the ring. One nozzle.
- Files: `case/pi_reader_case.scad` cap modules and `print_cap_place`, `case/stl/print/caps_black.stl`, `case/stl/print/caps_white.stl`, `case/stl/caps.stl`. Print-guide not changed.

## 68. Button caps tighter in the lid holes and 2 layers taller (caps v2, 2026-12-08)

- Why: the printed caps were loose in their lid holes and moved sideways. Björn also asked for the caps to be 1 to 2 layers higher.
- Decision: the cap stem and face grow by `cap_grow` = 0.15 per side, 10.0 x 12.0 (r 2) to 10.3 x 12.3 (r 2.15). The lid holes stay 10.6 x 12.6, so the gap in the straight part of the hole drops from 0.3 to 0.15 per side. The caps grow `cap_taller` = 0.4 on top (2 layers of 0.2), height 2.0 to 2.4. The underside stays at z 12.0, the top is at z 14.4, 0.4 above the lid face (14.0). Flange 11.6 x 13.6 x 0.8, lid holes and funnel unchanged. The cone from the flange to the stem is no longer exactly 45 deg (0.65 run over 0.8 height).
- Colour: same scheme. Body colour from the bed to 2.0 mm (was 1.6). Last 0.4 mm (2 layers of 0.2) is the icon and the 0.8 mm edge ring in the second colour. Pause at 2.0 mm (layer 10 at 0.2 mm layers), swap colour, last two layers are the icon and the ring.
- Travel, from the model: the cap cone meets the lid funnel when the cap moves up 0.09 mm from the drawn flush position (was 0.20). Pre-travel from that funnel rest down to the tact plunger is 0.19 mm (was 0.30). The gap from the cap underside to the plunger top is unchanged at 0.1 mm in the drawn position.
- Files: `case/pi_reader_case.scad` (`cap_grow`, `cap_taller`, `stem_w` / `stem_h` / `stem_r`, cap modules), `case/stl/print/caps_black.stl`, `case/stl/print/caps_white.stl`, `case/stl/caps.stl`, `docs/print-guide.md`.

## 69. Next release: closed joint, 8 screws, thicker lid and floor, new anchors (2026-12-08)

- Why: Björn's feedback on the first print: the corners lift, the top and bottom open up a little, the lid feels thin, the screw bosses by the buttons can break off, the button clips can break at the base, the Amigo clip is loose, and a few wire anchors should move. The model also showed a 0.2 mm slit: the lid plate underside was at z 13.0 but the tray rim, the tongue and the boss tops stopped at z 12.8 and 12.81, so the tongue and bosses only touched the plate on paper.
- Joint: `z_split` 12.8 to 13.0 (= `z_plate_in`). The tray rim, the tongue and every boss top now meet the plate underside at z 13.0, and the lid is one fused body. Tongue clearance 0.1 per side (`tongue_fit`, was `fit` 0.2): groove 1.0 wide, tongue inset 0.9 to 1.7, groove 0.8 to 1.8. The wall on the inside of the groove is 1.0 so the tray wall stays 2.8. Air above the tongue tip stays 0.2.
- Thickness: lid plate 1.0 to 1.2 (`front_plate`, 6 layers) and tray floor 1.0 to 1.2 (`floor_ext` 0.2), both grown OUTWARD. Every inner z (glass stack, backer, boards, anchors) is unchanged. Lid outer face z 14.0 to 14.2, tray bed face z 0 to -0.2, total thickness 14.4 (was 14.0). The print poses are shifted so the bed face is still z 0 (tray 13.2 tall, lid 10.2 tall).
- Spine magnet pockets: top z 12.6 to 13.2 (skin on the outside face 1.4 to 1.0, pocket z 11.35 to 13.2). The cover pair gap on the spine column drops from 2.0 to 1.6. The left (bezel) magnets did not move, so with the cover 0.2 higher their gap grows from 2.0 to 2.2 (check the pull on the bench).
- Screws: 8 instead of 5, left column (7.6, 3.9), (7.0, 52.0), (7.0, 131.7), (6.9, 176.0), right column mirrored (138.5, 3.9), (139.1, 52.0), (139.1, 131.7), (139.2, 176.0). All 8 are wall posts: the lid post merges with the case wall and the tray wall is notched for it above z 4.0, on both sides. The tray stubs are clipped to the rounded outline. The old free-standing right bosses in the spine are gone. A root cone and a rib to the east wall were planned for those free-standing bosses; a wall post already is fused to the wall and the plate, and a cone toward the inside would hit the bezel ring (0.6 gap), so none was added. The screw path from the bed face is 0.2 longer: recommended M2 length 7.6 to 7.8 without a counterbore, 6.2 to 6.4 with one (`bed_cbore` stays false).
- Power plunger: shaft 0.2 longer (`pwr_shaft_l` includes `floor_ext`) so it still sticks out 1.5 from the new bed face. Print height 4.95.
- Caps: height 2.4 to 2.6 (the cap underside stays z 12.0, the top is z 14.6, still 0.4 proud of the lid face 14.2). Colour swap 2.0 to 2.2 mm (layer 11 at 0.2 mm layers), last two layers (2.2 to 2.6) are the icon and the edge ring. Nothing else on the cap changed.
- Amigo clips: two west clips at y0 + 10.0 and y0 + 21.0 (was one at y0 + 15.2), lip reach 0.6 (was 0.4). The east clip is unchanged.
- Button clips: rev 4 root rib on the outer face of each of the 8 clip arms, 4 wide, 0.6 thick, starts z 3.0, cosine ease up to 0.6 at the arm root (z 6.9), cosine ease down to 0 at z 9.2. Model strain at the root 2.4 percent across layers.
- Wire anchors: every anchor is 5 across x 9 long. Positions (x, y): loom_s 71.0, 62.5 and loom_m 70.3, 82.0 (both along y); reed_s 20.0, 56.4 (turned, along y); pico_1 20.0, 16.8 and pico_2 20.0, 37.4 (new, along y); btn_b1 119.9, 66.5 and btn_b4 119.9, 114.5 (new, along y); p_s1 88.0, 10.7 and p_s3 117.0, 10.7 (along x, in line with btn_w and btn_m); p_r 133.5, 26.9 (new, along y); g_n, btn_w, btn_m, v_w, v_m unchanged position. p_s2 and p_turn are deleted. 15 anchors.
- Clashes found in the model, not fixed (report to Björn): the harness is not re-routed. The right screw column sits on the east P02/P03 wire run. In the model the wire overlaps the tray stubs of the right screws: about 7 mm3 at the SE screw (138.5, 3.9) and about 11 mm3 at each of (139.1, 52.0) and (139.1, 131.7), and the wire also crosses the screw holes there (about 1.2 mm of the 0.9 mm wire run reaches into the 2.4 hole). The top of that wire also touches the lid post bottoms at z 4.0 to 4.1 (0.76 mm3 in all). The new rib on the west face of button clips 2, 3 and 4 touches the B jumper wire at x 128.8 (about 0.3 mm, z 7.0 to 7.8). The five new anchors (pico_1, pico_2, btn_b1, btn_b4, p_r) have no wire under them yet, and the narrower btn_w, btn_m, loom_m and reed_s anchors do not match the old wire routes. The tray against the wires is 72.9 mm3 in the model (was 58.3).
- Reed: the cover trigger magnet is now 0.2 mm farther from the reed (cover face z 14.0 to 14.2, reed pocket unchanged). Check on the bench that the reed still closes with the cover down and releases when it is lifted (see the print guide).
- Files: `case/pi_reader_case.scad`, `case/stl/*.stl`, `case/stl/print/*.stl` (tray, lid, caps, plunger, cover, the corner, button and pad coupons, the strip, and the Amigo and switch fit coupons), `docs/print-guide.md`, `docs/bom.md`. Not changed: bezel, backer, screen pad, battery insert, gauge, HAT and zip anchor coupons.
