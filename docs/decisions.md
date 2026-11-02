# Pi Reader design decisions

All entries dated 2026-11-01 (design sessions v0.1 to v0.3). Status of every entry is Accepted unless stated. Format: context, decision, why, consequences.

## 1. Four buttons (prev, next, menu, back)

- Context: a reader needs page turns and a way out of a book. More buttons mean more holes and more pins.
- Decision: 4 tactile 6 x 6 buttons on the spine at x=133.5, pitch 16 mm (y = 66.5, 82.5, 98.5, 114.5). Pins prev GP14, next GP15, menu GP20, back GP21.
- Why: thumb reach along the grip, four wake pins on the Pico are enough for page turn, menu and back, internal pull-ups need no extra parts.
- Consequences: caps are 10 x 12, symbols are chevrons, menu bars and a house.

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

## 5. Reed switch instead of a Hall sensor

- Context: the cover magnet must wake the Pico, battery life is the key goal.
- Decision: MKA14103 reed switch, one lead to a GPIO with pull-up, one to GND, in a 16.5 x 2.6 x 2.4 pocket at (6.9,140).
- Why: a reed draws no current at rest and needs no supply pin, a Hall sensor draws power all the time.
- Consequences: glass body is fragile, lead channels 1 x 4 protect the leads, the trigger distance needs a magnet test.

## 6. Bar magnets 19 x 4.5 x 1.65 (4 + 4)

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

## 11. Tongue and groove joint

- Context: the lap joint of v0.2 gave little alignment and no stiffness.
- Decision: tongue 0.8 x 1.0 on the back rim (inset 1.0 to 1.8, z 4.0 to 5.0) into a groove 1.2 x 1.2 in the front (0.2 per side, 0.2 above), full perimeter with breaks at the SD slot, Pico pocket and the lead corridor. Front wall thickened to 2.8 along the joint with a 45 degree ramp.
- Why: aligns the halves, stiffens the seam, blocks light, and keeps 0.8 mm (2 perimeters) of wall each side of the groove with no supports and no bed-face recess.
- Consequences: one more fit to tune (`fit`), the clash probe proves at least 0.19 clearance, the tongue stops 0.4 before a break.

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
- Consequences: wire against wire overlap is not modelled. The pinch at the left boss (1.0 mm) is the tightest spot. Several pad positions are ASSUMED (see `harness.md`). Total 4620 mm routed, 5160 mm cut (was 4069 and 4609 before the flip and the gauge rotation).

## 14. Access: USB micro-B opening, SWD and test points from the cavity, BOOTSEL pin hole

- Context: flashing the Pico had no path in v0.3 (decision 7), and the bare board changes the geometry.
- Decision: a 12.5 x 7.7 micro-B opening through the bottom (low Y) wall, in both halves, under the Pico USB nose. With the flipped board (decision 12) the SWD pads and the test point column are on the pad face, which looks into the cavity: they are reachable with the front half off, so the v0.4 floor windows are removed. BOOTSEL is now on the back side: a 2.0 pin hole through the back at the button, with a 4.0 boss on the inner face (top z 2.6, 0.4 under the button underside). Details in decision 20. The normal flashing route is still software: `machine.bootloader()` (or `mpremote bootloader`) over USB. For an unresponsive board, press BOOTSEL through the pin hole while plugging in, or use the SWD pads with the case open.
- Why: the USB opening costs one 12.5 mm gap in the wall of a clear case. SWD (probe on the three pads) is the recovery path, and the pad face is open anyway.
- Consequences: this supersedes decision 7 (no USB opening). The Amigo is still the only charging port. While flashing over USB the board VBUS may back-feed the Amigo DEVICE output (unverified): unplug the DEVICE lead or the cell first. SWD and TP are not reachable with the case closed. The antenna keep-out (14 x 9 at the antenna end) has no wire in it, but pin 17 and pin 24 sit on its edge (see `harness.md`).

## 15. No power switch for the SD shield or the HAT in this draft

- Context: the brief allowed a P-FET switch for the SD shield if the docs have one.
- Decision: none. The repo docs and firmware define no such switch, so none is drawn. HAT PWR (Rev2.3 pin 9) has no GPIO either and is marked TBD.
- Consequences: needs a firmware and schematic decision before the first bench build.

## 16. microSD shield flipped, socket toward the clear back (draft, `sd_flip = true`)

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

## 19. Gauge rotated 180 degrees about Z, plugs toward the cell (closes the open decision of 17)

- Context: the gauge stays unflipped (decision 17), but Björn wants the two JST PH plugs (cell in, out to the Amigo BAT socket) to face the cell, with the two short leads in their own lane.
- Decision: the gauge is turned 180 degrees about Z. The plugs are now on the -X edge (plug face at x 80.81, clear to the cell pocket wall 10.01, minimum 10), the pad row on the +X edge. The pocket west wall is open at the plugs, the east wall has a gate for the wires from z 1.8. Lead 1 (cell to plug A) runs out of the cell insert slot, east along y 177.4 and down its own lane at x 76.8: 31.9 mm of the 90 mm lead. Lead 2 (plug B to the Amigo BAT socket) leaves the plug to the west, runs down its own lane at x 79.3, along y 144.5, to x 114, then y 139 to the BAT socket: 68.2 mm path (was 46), the 200 mm jumper still fits. The five gauge signal wires G01 to G05 now fan out in their own rows (y 140.9 to 144.9) and columns (x 105.4 to 109.4) east of the pocket and enter through the +X gate at z 3.3, so they are 180 to 224 mm routed (were 159 to 226 mm).
- Why: no height change (the unflipped gauge top stays at 8.38, 0.27 under the backer), the plugs face the cell and the leads are short and separate from the signal lanes.
- Consequences: the pad order after the rotation (VIN at the highest y) and the plug positions (4 mm each side of the centre line) are ASSUMED, check on the real board. No wire to wire overlap check for the lead lanes (they are at z 4.5 to 6.0, the gauge wires at z 1.7 to 3.3, the clash test has the new component `comp_leads`).

## 20. BOOTSEL pin hole and Pico hold-down

- Context: with the Pico flipped (decision 12) the BOOTSEL button is on the component face toward the back, so it can be pressed through the back.
- Decision: a 2.0 plain hole through the back skin at the button (x 43.2, y 15.9), with a 4.0 boss on the inner face, top z 2.6, so a pin stops 0.4 under the button underside (z 3.0, button assumed 1.5 high). No recess on the bed face (the hole is only 1.2 deep through the skin plus the boss).
- Why: the unresponsive-board recovery needs the button without opening the case, and the hole does not weaken the back skin.
- Consequences: a pin pushing the button pushes the board away from the pin, so the board needs a hold-down. Not modelled: a strip of foam (about 1 mm, compressed) on the backer underside above the board, a bench item (added to `bom.md`). The BOOTSEL position comes from the datasheet drawing (about 0.3 mm tolerance), the 2.0 pin is smaller than the 2.75 actuator, so a 0.3 position error still presses the button, check with the real board.
