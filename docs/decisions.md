# Pi Reader design decisions

All entries dated 2026-11-01 (design sessions v0.1 to v0.3). Status of every entry is Accepted unless stated. Format: context, decision, why, consequences.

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
