# Pi Reader hardware design v0.3 / v0.4 draft

Date: 2026-11-01 (v0.4 draft 2026-11-02). Case source: `case/pi_reader_case.scad` (OpenSCAD 2021.01). Status: v0.3 designed and clash tested in CAD, not printed yet. **v0.4 is a DRAFT, untested: do not print until the bench passes.** v0.4 changes only the Pico area, the wire harness and the access openings, see section 4a.

Pi Reader is a DIY e-ink book reader. Pages are pre-rendered on a PC, the device only decodes and shows them. The case is a portrait grip with the spine on the right edge, a clear PETG shell, a black bezel, four buttons on the spine and bar magnets for a cover.

## 1. Overview

| Item | Value |
| --- | --- |
| Outer size | 146 x 181 mm, 13.0 mm thick, 14.0 mm at the spine |
| Walls | 2.0 mm shell wall, 1.2 mm back floor, 1.2 mm front plate |
| Panel | Waveshare 7.5in e-Paper, 800 x 480, glass 111.3 x 170.8 x 1.45 mm, active area 97.92 x 163.2 mm |
| Window | 98.42 x 163.7 mm cut right through the clear front (0.25 mm per side around the active area), 0.4 mm chamfer outside |
| Brain | Raspberry Pi Pico 2 W (bare board in v0.4) in a pocket in the cavity, USB micro-B opening in the bottom wall in v0.4 |
| Power | 2800 mAh 1S LiPo, MAX17048 gauge, LiPo Amigo Pro charger (USB-C) |
| Storage | microSD shield on the left edge |
| Input | 4 tactile buttons under dished PETG caps on the spine, reed switch for the cover magnet |
| Printer assumptions | 0.4 mm nozzle, 0.2 mm layers, walls in multiples of 0.4, floors in multiples of 0.2, PETG fit 0.2 mm per side |

Renders (in the bundle under `case/png/`):

- `01_assembled_iso.png` assembled, `02_interior_ghosted.png` interior with component ghosts, `03_front_face.png`, `04_exploded_iso.png`, `05_back_view.png`
- `06_caps.png` the spine strip with the four caps seated in the front
- `07_cap_section.png` cap section with labels (dish, white symbol, funnel, plunger)
- `08_tongue_groove.png` tongue and groove section, SD break section and the plan of the breaks

## 2. Axes and key dimensions

X is width (0 to 146, spine on the right, spine plate from x=121). Y is height (0 to 181). Z is thickness, z=0 is the outside of the back, +Z points to the reader.

| Feature | Value |
| --- | --- |
| Corner radius | 6 mm |
| Split plane (back to front) | z = 4.0 |
| Screw bosses | (4.8,14), (4.8,90), (4.8,167), (133.5,52), (133.5,131.7), d 6.8, M2 insert hole 3.2 x 6.5, M2 x 6 screws, 5 off |
| Glass pocket | 111.6 x 171.0 at x 12.8, y 5.0 |
| Bezel | black PETG, body 0.6 thick in a recess of the front, ring down to z=8.65 (3.75 total), window 98.42 x 163.7 |
| Screen backer | 111.1 x 170.6 x 1.2, ribbon notch 21 x 3 |
| Screen pad | black TPU 110.5 x 170 x 0.5, 4 mm frame and a 1.2 mm line grid on about 8 mm pitch |
| Battery insert | 60.4 x 84.4 x 7.3, cell pocket 82 x 58 x 6.5 |
| Bar magnets | 19 x 4.5 x 1.65 in 19.4 x 4.9 x 1.85 pockets: (6.9,72), (6.9,140) in the bezel lugs, (133.5,12.3), (133.5,32.7) under the spine |
| Reed pocket | 16.5 x 2.6 x 2.4 at (6.9,140), lead channels 1 x 4, post top z=9.45 |
| Buttons | x=133.5, y = 66.5, 82.5, 98.5, 114.5 (16 mm pitch), caps 10 x 12, radius 2 |
| SD slot | left edge, centre y=38, slot 12 x 1.6 at z=3.6 |
| PWR pin hole | d 2.2 at (137.6,164.8) in the back floor |

## 3. Assembly stack (front to back, z from the outside of the back)

| z range (mm) | Layer | Material | Note |
| --- | --- | --- | --- |
| 14.0 | Cap tops | black PETG, white symbols | flush with the spine plate top, dish 0.3 deep |
| 13.0 to 14.0 | Spine plate | black PETG | spine only, glued on the front |
| 12.4 to 13.0 | Front skin | clear PETG | 0.6 thick, window cut through it |
| 11.8 to 12.4 | Bezel body | black PETG | sits in the front recess |
| 10.35 to 11.8 | e-ink glass | Waveshare panel | 1.45 thick, pressed against the bezel |
| 9.85 to 10.35 | Screen pad | black TPU | 0.5 thick, replaces foam |
| 8.65 to 9.85 | Backer | black PETG | 1.2 thick |
| 8.5 | top of the tallest back parts | | insert 8.5, MAX17048 8.38, Amigo 8.1; 0.15 clearance to the backer |
| 6.85 to 8.1 | Amigo Pro PCB | | component side down, pocket to z=8.5 |
| up to 7.05 | LiPo cell | 2800 mAh | cell top 7.05, 3.15 below the glass back |
| up to 6.85 | e-ink HAT stack | | pocket to z=7.4 |
| up to 5.5 | Pico 2 W (v0.4b bare board, flipped: parts z 1.5 to 4.5, PCB 4.5 to 5.5, wire pads at 5.95, crossings to 7.3) | | pocket to z=7.0 in v0.4b (6.2 in v0.3), 1.65 under the backer |
| up to 4.7 | microSD shield | | pocket to z=5.2 |
| 4.0 to 5.2 | Tongue and groove | | tongue on the back z 4.0 to 5.0, groove in the front z 4.0 to 5.2 |
| 1.2 to 8.5 | Battery insert | PETG | 7.3 tall |
| 0 to 1.2 | Back floor | clear PETG | prints outside face down |

Zone checks (from the `echo()` table): glass zone 1.2 + 9 + 1.6 + 1.2 = 13.0 (limit 13), spine 13 + 1 = 14 (limit 14), cap top 14.0 with zero protrusion, M2 insert top 10.5 against a plate underside of 11.8 (2.5 skin, limit 1.2).

Button stack: tact pillar top z=6.7, tact body bottom z=5.7, plunger top z=10.7, cap underside z=10.8 (flange 0.8 wide x 0.8 thick plus a 45 degree cone 0.8 high). The cap rests on a front-side funnel (0.2 gap), pre-travel at rest is 0.3.

## 4. What changed in v0.3

### 4.1 Tongue and groove

The v0.2 lap joint is replaced by a tongue on the back half rim that enters a groove in the front half.

| Parameter | Value |
| --- | --- |
| Tongue | 0.8 wide x 1.0 tall, inset 1.0 to 1.8 from the outside, z 4.0 to 5.0 |
| Groove | 1.2 wide x 1.2 deep, inset 0.8 to 2.0, z 4.0 to 5.2 |
| Clearance | 0.2 per side, 0.2 above the tongue |
| Wall each side of the groove | 0.8 outside, 0.8 inside (2 perimeters each, limit 0.8) |
| Front wall at the joint | 2.8 (a 0.8 wide inward ledge, 45 degree ramp from z=5.2 to z=6.0, no support) |

Why a ledge: the 2.0 shell wall cannot hold a 1.2 groove and keep two walls of 0.8. The front wall grows inward by 0.8 along the joint, with a 45 degree ramp so the front still prints face down without support.

Breaks (no tongue, no groove, the walls meet flat on the split plane): the SD slot and shield pocket on the left wall (y 20.65 to 55.35, x up to 12), the Pico pocket on the bottom wall (x 32.8 to 60.6, y up to 12), and the lead corridor, Amigo pocket and USB-C slot on the top wall (x from 58.6 to the spine, y from 169). The tongue stops 0.4 before each break, the ledge runs 0.4 into it so no solid touches only along an edge (this keeps the STL manifold). Screw bosses need no break: the groove runs past them with the boss material as the inside wall.

Nothing is recessed on a bed face: the groove opens toward the back side of the front and the tongue stands on the back wall rim.

### 4.2 Dished caps, flush with the spine

Cap tops stay at z=14.0, flush with the spine plate. Each cap face carries a 0.3 deep elliptical dish (8.4 x 10.4 on the 10 x 12 face, 0.8 flat rim). The white symbols stand flush with the rim (0.4 thick), up to 0.3 proud of the dish floor, so they stay readable and the white layers are the first layers on the bed when the cap prints face down.

Print risk, flagged: the dish is a shallow recess on the bed face of the cap (0.3 deep, about 7 degrees at the edge). The first black layer in the dish bridges over air between the white strokes. Print the cap coupon first. The 0.3 dish depth is not a multiple of the 0.2 layer, so print the caps at 0.1 mm layers (tiny parts, the dish then resolves exactly). If the dish sags, set `cap_dish_d = 0` (flat, flush caps, symbols unchanged).

## 4a. v0.4 draft: bare Pico, harness, access (UNTESTED, do not print until the bench passes)

- Pico pocket (v0.4b, flipped): in the inner face of the back half only, inner 21.4 x 53.2 (21.4 x 51.4 board plus a 1.8 USB nose), flat floor, depth 5.8 (walls to z=7.0). The parts face the back and hang 0.3 off the floor (parts z 1.5 to 4.5, PCB z 4.5 to 5.5, four posts), skin behind the pocket 1.2, no recess on the bed face. Wire pads at z 5.95, crossings at z 6.85 (wire top 7.3). Gap from the wall tops to the backer underside 1.65, from the wire tops 1.35, limit 8.5 for pocket tops, so the shell stays 13.0. No stack-height problem.
- Wires: 36 wires in `harness` (scad section 13), table and diagram in `harness.md`. Comb slots, band gates and pocket wall gates are cut into the back.
- Access: micro-B opening 12.5 x 7.7 in the bottom wall (the USB shell z 1.9 to 4.5 sits inside it). SWD pads and the test point column are on the pad face, open to the cavity with the front off (no windows in v0.4b). BOOTSEL: 2.0 pin hole through the back at (43.2, 15.9) with a 4.0 boss, a foam hold-down is a bench item (decision 20).
- microSD shield flipped (socket toward the back, ledge ring, card slot centre z=2.3, finger relief z 0.6 to 4.6), top z unchanged at 4.7, see decision 16. The MAX17048 gauge is NOT flipped (a flip puts the wire face 0.63 mm above the backer underside, decision 17), it is rotated 180 degrees about Z so the plugs face the cell, with own lanes for the two short leads (decision 19).
- Renders: `case/png/v04/`. STLs are not regenerated for v0.4.

## 5. Clash test (v0.3 text, rerun for v0.4b)

167 pairs: every component ghost against every printed part, tact switches against all printed parts, printed against printed, component against component, and the joint clearance probe (the tongue grown by 0.19 mm on every side against the front). Result: no volume overlap anywhere. The only contacts are zero-volume face contacts (glass on bezel and pad, back floor under the hat, Amigo, gauge, Pico and SD, back on front at the split plane, spine plate on the front, backer on the pad, glass ribbon and hat ribbon). Sensitivity check: the same probe grown by 0.21 mm touches the front (11.4 mm3), so the 0.19 pass proves at least 0.19 clearance. `case/clash_test.sh` reruns all of it.

v0.4b rerun (2026-11-02, flipped Pico, rotated gauge, 12 components including `comp_harness` and `comp_leads`): no volume overlap anywhere, every contact is a zero-volume face contact (the v0.3 list plus the lead 1 end on the battery insert and the lead 2 end on the Amigo BAT socket and the gauge plug). No Pico, harness or lead contact with any printed part. The `tongue_grown` probe against the front does not appear.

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

Power chain: LiPo 2800 mAh (protected cell) to the MAX17048 plug A, gauge plug B through a short JST PH jumper to the Amigo Pro BAT socket, Amigo DEVICE output to the Pico supply. The gauge sits in line and measures the cell. The older bench drawing `wiring.png` still shows a TP4056 and a Schottky diode, the Amigo Pro replaces them (see decision 8).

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
4. SD socket centring on the shield (slot centre y=38 assumes a centred socket).
5. HAT FPC connector position (assumed centred on the long edge, 32.5 mm from the end) and the ribbon return strand height (z about 3.31, assumed).
6. Reed wire routing through the 1 x 4 lead channels and out to the Pico (v0.4 draft routes it, see `harness.md`, including the 1.0 mm pinch at the left boss).
7. Magnet pull test: 4 + 4 bars 19 x 4.5 x 1.65, check polarity, hold and the reed trigger distance.
8. Cap dish print test (bridging over the dish, see 4.2) and the tongue clearance coupon (0.2 per side may need 0.25 on this printer).
9. Pico firmware update path: v0.3 had no USB access. v0.4 draft adds a micro-B opening. SWD and the test points are open on the pad face with the case open. Updates over USB use `machine.bootloader()` (BOOTSEL by software), an unresponsive board needs BOOTSEL through the 2.0 pin hole in the back, or SWD with the case open. Wi-Fi update is not implemented. Unplug the Amigo DEVICE lead or the cell while flashing (VBUS back-feed unverified).
12. v0.4b Pico flip: BOOTSEL position and height, the hold-down against the pin, the antenna keep-out (nine wires cross, five wrap round the north end, pins 17 and 24 on the edge) and Wi-Fi range need a bench check, see `harness.md`.
11. v0.4 harness: HAT PWR GPIO is TBD, HAT connector, SD shield pad, gauge pad, tact leg and Amigo DEVICE polarity positions are assumed, see `harness.md` section 5.
10. The back screw counterbores (d 4.2 x 1.4, `bed_cbore = true`, from v0.1) open onto the bed face. The step at z=1.4 is a short bridge (0.9 mm per side). Check it on the back corner coupon, else set `bed_cbore = false`.

## 11. Battery safety

- The cell must have a protection circuit (PCM on the cell, as the 2800 mAh cell has). Never press on the protection board end. The pouch needs room to swell: the pocket leaves 1.45 mm above the cell and 3.15 mm to the glass back.
- Charge only between 0 and 45 C. Stop and unplug if the cell or the case feels warm above 45 C.
- Charge limit 4.2 V per cell, 1S only.
- Never charge unattended. Charge in a LiPo bag the first times.
- Keep the cell unplugged while wiring, check continuity first.
- Do not puncture, bend or crush the pouch. Do not mix a different cell without checking the pinout and polarity of the PH plug first.

## 12. Decision log

See `decisions.md`. Summary (all 2026-11-01): 4 buttons, clear PETG with black bezel and backer, open screen window, TPU screen pad instead of foam, reed instead of Hall sensor, bar magnets, Pico in the cavity (v0.4: bare board with a USB opening, decisions 12 to 15), Amigo Pro replacing the TP4056, separate PETG caps over the TPU strip, flush dished caps, tongue and groove joint.

## bench checks added 2026-11-02

- wifi rssi with the back fitted, compared to bare board. if range drops, move the pico antenna end, do not change the sync model.
- time a full sync with the back fitted.
