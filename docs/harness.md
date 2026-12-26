# Pi Reader harness map v0.4j (DRAFT, untested, do not print until the bench passes)

Date: 2026-11-14 (v0.4j gauge in the north courtyard and printed bridge loops; v0.4i channels removed; v0.4h reed at y 91 and R01/R02 rerouted), 2026-11-03 (v0.4e and v0.4d), first written 2026-11-02. Scope: the Pico 2 W is a bare board (no headers, 21 x 51 x 1.0 PCB, about 3 mm of parts including the RF can), mounted FLIPPED (components toward the clear back, flat pad face toward the cavity), and every connection is a soldered wire on that pad face. This file lists every wire, where it goes and how long to cut it. The geometry comes from `case/pi_reader_case.scad` section 13 (`harness`), the table is the output of `stack_tables()` (lines starting with `WIRE|`).

Do not trust any length until a real board has been laid out in the case. Items marked ASSUMED or TBD are not verified.

## 0. What changed from v0.4i to v0.4j

v0.4j moves the MAX17048 to the north courtyard and replaces the v0.4i full-length channels with 15 printed bridge loops (decision 55). Same 40 wires and the same pins. 11 of the 40 routes change (G01 to G05, L01 to L04, V03). Wires are threaded through the loops after the tray is printed, not pressed in.

1. **The gauge sits at x 73.5 to 98.9, y 151.28 to 171.60** (4.0 mm south of the first courtyard pose), pads south, JST PH plugs north toward the cell (mouth y 172.10, plug rear y 174.60, 4.40 mm to the wall inner at 179). STEMMA QT sockets are desoldered. Clearances: 2.70 mm to the insert, 2.30 mm to the Amigo board, 0.90 mm to the Amigo wall outer (x clearances unchanged). The pins, the south wall and the pad-row gate move with the board.
2. **L01 and L02 are short again**: 21.9 mm routed each (cut 36.9), down from 208.0 mm each. They run from the cell slot along y 177.4 (north of the insert and of the plug rear at 174.60), then south to the west face of the west JST plug at y 173.35. The supplied 90 mm cell lead is now long enough and is cut to length.
3. **L03 and L04 run south east of the board** at x 98.4 (the 0.90 mm plan gap cannot take a wall, and a roof over the board would hit the backer). They leave the east face of plug B at y 173.35, go north to y 177.4, rise to mid height (z 6.4 / 4.6), go east to x 98.4, then south at mid height, and end south of the BAT plug rear: 65.4 / 63.4 mm routed (cut 80.4 / 78.4), shorter than the v0.4i 131.4 / 132.1 mm. The west hook sits at (98.4, 174.5). A west-lane U-turn was tried and dropped.
4. **G01 to G05 use the loom lanes again** and fan to the south pads: 870.5 mm routed in the group (was 227.9), 159.6 to 196.6 mm each.
5. **V03** leaves the Amigo west gate at y 148.5 (gate y 146.0 to 149.5, z 1.2 to 5.8, north of the BAT socket at y 147.8), drops to z 2.0 under L at x 98.4, rises back to z 4.2 at x 96.5, runs at y 146.5 over the G trunk, and joins its lane: 223.9 mm routed (was 207.0), cut 238.9 mm.
6. **Totals.** 40 wires, **4063.2 mm routed, 4703.2 mm cut**: 152.6 mm longer than v0.4i (gauge group +642.6, battery group -506.9, V03 +16.9). The battery group is 172.6 mm routed / 232.6 mm cut (was 679.5 / 739.5). Against the first courtyard pose the total is 4.0 mm shorter. The wire against wire check reports 0 overlapping pairs. Every occupied bridge opening is clear of the arch plastic.
7. P, H, S, B and R routes are unchanged to the 0.1 mm. The v0.4i, v0.4h and v0.4e notes below are kept as history.

## 0i. What changed from v0.4d to v0.4e (history)

v0.4i added additive wire channels on the inner face of the back along every route below (decision 54). Those channels are removed in v0.4j. In v0.4i the waypoints, the routed lengths and the cut lengths did not change from v0.4h (40 wires, 3910.6 mm routed, 4550.6 mm cut). Wires pressed into the snap-in clips after the tray was printed. The v0.4h notes below are kept as history.

v0.4h moves the reed switch from y 106 to y 91 and reroutes R01 (it now drops in z just south of the post, and R02 stays in the west wall lane until it is south of the post). R01 is 89.0 mm routed / 104.0 cut, R02 is 115.6 / 130.6, totals 3910.6 mm routed and 4550.6 mm cut (29.3 mm shorter than v0.4e). The v0.4e notes below are kept as history.

v0.4e moves the reed switch from y 140 to y 106 (see `hardware-design.md` section 4e: it has to sit away from every case magnet so the cover can switch it). Nothing else in the harness moved. Same 40 wires, same pins, the only two routes that changed are R01 and R02. The lead height above the post also changed (see 3).

1. **R01 (GP7, pin 10) and R02 (GND, pin 13) are much shorter.** R01 is 103.3 mm routed (was 137.5, 34.2 mm shorter), cut 118.3 mm. R02 is 130.6 mm routed (was 169.3, 38.7 mm shorter), cut 145.6 mm. The reed is now 34 to 39 mm closer to where its wires go.
2. **R01** leaves the south end of the glass (y 95.2), runs on to y 92.0 at the lead height, drops to z 4.2 at x 8.6, y 89.0 and joins the old common run (x 8.6, down to y 57, east to the Pico at z 1.75). **R02** leaves the north end (y 116.8, then y 120.5), drops to z 3.0 in the wall lane x 6.3 at y 121.5 and runs south along the outer wall past the post (the lane is 1.15 wide for a 0.9 wire, the tightest spot in the harness, unchanged) down to y 87.0, then x 6.8 (z 3.0, then z 1.75 at y 83.5) and joins the old common run. In v0.4d R02 started at y 155 and ran 47 mm further along the wall beside the cell insert.
3. **Lead height.** The reed leads leave the post at z 9.9 (post top 10.45 minus 0.55), v0.4d had 0.65. The real MKA-14103 glass is 2.3 mm (it was modelled 2.0), so the glass top is now at z 10.35 and the wire has to stay clear of it. This only changes the first 3.5 mm of R01 and R02.
4. **Totals.** 40 wires, **3939.9 mm routed, 4579.9 mm cut**: 72.9 mm shorter than v0.4d, 414.6 mm shorter than v0.4c, 497.8 mm shorter than v0.4b. The reed group is 233.9 mm routed (was 306.8), 263.9 mm cut (was 336.8).
5. The wire against wire check reports 0 overlapping pairs on the final geometry.
6. The case magnets and the cover are not wired, they only matter here because the reed is 22.9 mm from the nearest case magnet (cover off) and 5.1 mm from the trigger magnet in the cover (cover on).

## 0a. Earlier: v0.4c to v0.4d

v0.4d moves the Amigo 12.0 mm further west (x0 101.2, was 113.2) so it sits behind the screen, and makes the black trim uniform. The electronics are the same, the harness is still 40 wires with the same pins. 12 of the 40 routes changed (G01 to G05, L01 to L04, P02, P03, V03).

1. **The gauge moved to the south band.** The earlier estimate in v0.4c ("move the Amigo about 12 mm, saves about 50 mm") was wrong. With the gauge in the top band the Amigo could not go west, because the gauge pocket and its wire columns (x 105.4 to 109.4) are in the same y range as the Amigo. So the gauge now sits at x 86.0 to 106.26, y 10.5 to 36.03 (south of the HAT, east of the Pico), pad edge toward the Pico (-X), plugs toward +X. This is a bigger change than asked for and it is the reason the Amigo can move.
2. **The five gauge wires (G01 to G05) are about 180 mm shorter each**: 227.9 mm routed in total instead of 1046.9 mm. They leave the Pico side, cross over the board at z 6.85 or run at z 6.0 and enter the pocket from the west through a gate in the pocket wall (z 3.3). No lane in the loom is used by them any more (the loom lanes carry the HAT wires and V03).
3. **The two battery leads are much longer** (679.5 mm routed in total instead of 214.5 mm). The plugs are on the east side of the gauge now, so the cell lead runs from the cell insert along the top edge band (x 97.0, y 177.4 to 128.5), east, and down a lead corridor east of the HAT wall (x 114.0 and 116.2) to plug A: 208.0 mm routed. Lead (b) comes back up the same corridor to the Amigo BAT socket: 131.4 / 132.1 mm. The corridor passes under the ribbon return strand (leads dip from z 6.5 and 4.7 to 3.9 and 2.1 between y 81 and 98.5), so the cell lead is no longer the supplied 90 mm lead: it has to be made to length and re-terminated (see `bom.md`). The coil bay for the spare lead is gone.
4. **P02 and P03 are 12.4 and 12.4 mm longer** (they run to the east wall and come back along y 138 and y 136.3 to the DEVICE plug, which moved west with the Amigo). **V03 is 12.5 mm shorter** (207.0 mm), it now leaves the Amigo west gate and goes down x 95.5 to y 126.4, then west to the lane.
5. All other routes are unchanged to the 0.1 mm (HAT, SD, buttons, reed).
6. The wire against wire check reports 0 overlapping pairs. Totals are **341.7 mm shorter routed than v0.4c** and 424.9 mm shorter than v0.4b (section 3a).
7. The trim change (black frame 6.5 mm on every side) does not touch any wire, but it does change what is visible from the front: see `hardware-design.md`.

### 0b. Earlier: v0.4b to v0.4c

v0.4c is a case change (flat one piece front, tray and lid split at the front edge, narrower case, Amigo moved west). The electronics are the same, so the harness is the same 40 wires with the same pins. Only the routes that touch the changed areas moved. Everything from v0.4b (internal microSD next to the Pico, no Pico USB opening, stock HAT cable soldered direct, PH2.0 battery leads, BOOTSEL pin hole) is kept.

1. The whole electronics stack behind the glass is +1.0 mm higher in the case frame, because the glass, screen pad and backer moved up 1.0 mm together (backer underside z 8.65 to 9.65). The wires did NOT move: the loom lanes, the HAT crossings and the Pico crossings are at the same z as in v0.4b, so every wire to component gap grew by 1.0 mm. See `hardware-design.md` for the clearance table.
2. The button side changed the most. The case lost its separate spine plate, the button pillars are 1.0 mm taller (top z 7.7) and the pillar slot wire runs at z 7.25 (was 6.25), jumpers hop at z 8.35 (was 7.35). The east wire strip beside the pillars is gone, so the four button wires now arrive on WEST lanes at x 124.4, 126.4, 127.4 and 128.4 (GND lane x 125.4), 1.0 pitch, between the ribbon bend and the pillars. The end runs hop over their neighbours at z 2.9 (gap 1.15 for OD 0.9).
3. The Amigo moved 4.0 mm west (x 113.6 instead of 117.6). P02 and P03 climb the east wall at x 139.6 and 138.8 (was 143.2 and 142.4, the case is 3.6 mm narrower on the east side). The L03 and L04 corner moved from x 112.6 to x 111.0, the BAT socket is now at x 123.0 and the DEVICE socket at x 132.0. The USB sense divider and V03 moved with the Amigo (V03 gate x 111.4 unchanged).
4. The reed switch and its post moved 0.4 mm west (x 8.75, post 3.8 wide) so the post clears the glass ring, R02 now runs along the wall at x 6.3 (z 3.0, was x 3.0) up to y 108, then rises to z 5.2 and joins x 8.6.
5. The wire against wire check still reports 0 overlapping pairs. Totals are 83.2 mm shorter routed than v0.4b (section 3a).

## 1. How to read the table

- Pico pin numbers are the datasheet pin numbers 1 to 40. The board is turned over about its long axis (components face the back): pins 1 to 20 are on the -X wall (left edge in the top view), pins 21 to 40 on the +X wall (right edge). Pin 1 is next to the USB end, y=5.4. Pin n and pin 41-n sit at the same y across the board. Wires that must reach the other side cross over the board at z 6.85 on a row half a pitch (1.27) off the pad row (see the notes on crossings and the antenna).
- Routed mm is the length of the 3D waypoint polyline in the model, along the bridge loops, comb slots and over-board runs that exist in the scad. It is measured to the pad centre (to the plug face for the L wires).
- Slack: 15 mm per wire (strain relief at both ends, rework, closing the case without pulling a joint). The 8 stock HAT cable wires (H01 to H08) get a 20 mm service loop instead (section 3b). Cut length = routed + slack. The slack column is shown per row.
- Wires are soldered flush onto the castellated pads from the cavity side (the flat pad face, z=5.5), one wire per pad (the 3V3 pad carries three wires, see P01, H01 and, through the splice node, S05, G01 and H09). Signal wires are 30 AWG silicone (OD about 0.9 mm). Power wires (P01 to P03) are 26 AWG silicone (OD about 1.4 mm). S05 is 28 AWG. The stock HAT cable wires are modelled at OD 1.0 (ASSUMED, measure the cable). The L leads are 24 AWG silicone (OD about 1.7 with the PH crimp transition, ASSUMED).
- Colours are suggestions, they repeat between groups. The HAT wires take the stock cable colours. Group each loom with a short piece of tape or heat shrink and label it.
- The last column is the change in routed length against the same wire in v0.4b (negative is shorter).
- In the lanes north of the Pico up to 15 wires run side by side in four layers (section 3d).

## 2. Pin map used (from the repo docs and firmware)

| Function | GPIO | Pico pin | Source |
| --- | --- | --- | --- |
| Panel SPI1 CLK, DIN (MOSI), CS | GP10, GP11, GP9 | 14, 15, 12 | firmware pin map |
| Panel DC, RST, BUSY | GP8, GP12, GP13 | 11, 16, 17 | firmware pin map |
| Panel PWR | TBD | TBD | Rev2.3 HAT has a PWR pin, no GPIO is defined anywhere |
| SD SPI0 CLK, MOSI, MISO, CS | GP18, GP19, GP16, GP17 | 24, 25, 21, 22 | firmware pin map (fixed by the RP2350 SPI0 pin function, GP16 to GP19) |
| USB present sense (Amigo 5V through a 100k / 100k divider, 2.5 V) | GP6 | 9 | firmware assigned, next to the reed on GP7 |
| Buttons prev, next, menu, back | GP14, GP15, GP20, GP21 | 19, 20, 26, 27 | firmware pin map, pull-ups, other leg to GND |
| Reed switch | GP7 to GND | 10 | hardware-design.md section 4e |
| Gauge SDA, SCL (I2C0) | GP4, GP5 | 6, 7 | address 0x36 |
| Gauge INT (optional) | GP22 | 29 | docs only, firmware does not read it yet |
| 3V3(OUT) | none | 36 | Pico |
| VSYS | none | 39 | fed from the Amigo DEVICE output |
| GND used | none | 13, 18, 23, 28, 33, 38 | one per group, picked on the side the group leaves from, see the table |

There is no P-FET or other power switch for the SD shield or the HAT in the docs or firmware, so none is in this harness. If one is added later it needs a GPIO (also TBD) and the HAT PWR line would use it. The SD pins are not a choice the case can change: moving them to GP0 to GP3 (the pins nearest the antenna end of the -X side would be shorter for an SD shield placed there) needs a firmware change and sign-off, so v0.4b keeps GP16 to GP19.

## 3. Wire table

All coordinates in the model frame (X 3.7 to 142.4 across, so the case is 138.7 wide, Y 0 to 181 up, USB end of the Pico at y=2.2). Order of the groups is the order in the scad.

| ID | From (Pico pin, GPIO) | To (part, pad) | Signal | AWG | Routed mm | Slack mm | Cut length mm | Colour | vs v0.4b / vs v0.4c routed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | Pico pin 36 3V3(OUT) | 3V3 node (splice, outside +X wall) | 3V3 trunk | 26 | 10.3 | 15 | 25.3 | red | +0.0 / +0.0 |
| P02 | Pico pin 39 VSYS | Amigo DEVICE plug, pin + (ASSUMED) | VSYS | 26 | 243.4 | 15 | 258.4 | red | +9.2 / +12.4 |
| P03 | Pico pin 38 GND | Amigo DEVICE plug, pin - (ASSUMED) | GND | 26 | 243 | 15 | 258 | black | +9.2 / +12.4 |
| H01 | Pico pin 36 3V3(OUT) (pad shared with P01) | HAT VCC (cable grey) | VCC 3V3 | stock | 100.5 | 20 | 120.5 | grey | +0.0 / +0.0 |
| H02 | Pico pin 28 GND | HAT GND (cable brown) | GND | stock | 79.3 | 20 | 99.3 | brown | +0.0 / +0.0 |
| H03 | Pico pin 15 GP11 | HAT DIN (cable blue) | SPI1 MOSI | stock | 99.7 | 20 | 119.7 | blue | +0.0 / +0.0 |
| H04 | Pico pin 14 GP10 | HAT CLK (cable yellow) | SPI1 SCK | stock | 103.5 | 20 | 123.5 | yellow | +0.0 / +0.0 |
| H05 | Pico pin 12 GP9 | HAT CS (cable orange) | SPI1 CS | stock | 107.6 | 20 | 127.6 | orange | +0.0 / +0.0 |
| H06 | Pico pin 11 GP8 | HAT DC (cable green) | DC | stock | 115.8 | 20 | 135.8 | green | +0.0 / +0.0 |
| H07 | Pico pin 16 GP12 | HAT RST (cable white) | RST | stock | 104.3 | 20 | 124.3 | white | +0.0 / +0.0 |
| H08 | Pico pin 17 GP13 | HAT BUSY (cable purple) | BUSY | stock | 103 | 20 | 123 | purple | +0.0 / +0.0 |
| H09 | 3V3 node (TBD, not in the 8 wire cable) | HAT PWR (pad 9) | PWR enable | 30 | 105.7 | 15 | 120.7 | red | +0.0 / +0.0 |
| G01 | 3V3 node | Gauge VIN | VIN 3V3 | 30 | 159.6 | 15 | 174.6 | red | -51.9 / -51.9 |
| G02 | Pico pin 33 GND | Gauge GND | GND | 30 | 162.8 | 15 | 177.8 | black | -45.3 / -45.3 |
| G03 | Pico pin 7 GP5 | Gauge SCL | I2C0 SCL | 30 | 188.1 | 15 | 203.1 | yellow | -34.8 / -34.8 |
| G04 | Pico pin 6 GP4 | Gauge SDA (SDI) | I2C0 SDA | 30 | 196.6 | 15 | 211.6 | green | -26.5 / -26.5 |
| G05 | Pico pin 29 GP22 | Gauge INT | INT (optional) | 30 | 163.4 | 15 | 178.4 | white | -17.9 / -17.9 |
| S01 | Pico pin 24 GP18 | SD CLK (N row D5) | SPI0 SCK | 30 | 70.1 | 15 | 85.1 | yellow | +29.8 / +29.8 |
| S02 | Pico pin 21 GP16 | SD MISO (N row D6) | SPI0 MISO | 30 | 63.9 | 15 | 78.9 | green | +29.6 / +29.6 |
| S03 | Pico pin 25 GP19 | SD MOSI (N row D7) | SPI0 MOSI | 30 | 81.9 | 15 | 96.9 | blue | +32.0 / +32.0 |
| S04 | Pico pin 22 GP17 | SD CS (N row D8) | SPI0 CS | 30 | 78.0 | 15 | 93.0 | orange | +34.0 / +34.0 |
| S05 | 3V3 node | SD 3V3 (N row 3V3) | 3V3 | 28 | 108.8 | 15 | 123.8 | red | +29.8 / +29.8 |
| S06 | Pico pin 23 GND (pad shared with B05) | SD GND (S row GND) | GND | 30 | 54.7 | 15 | 69.7 | black | +0.8 / +0.8 |
| B01 | Pico pin 19 GP14 | Button 1 prev, signal leg | prev | 30 | 154.6 | 15 | 169.6 | blue | -9.2 / +0.0 |
| B02 | Pico pin 20 GP15 | Button 2 next, signal leg | next | 30 | 172 | 15 | 187 | green | -13.2 / +0.0 |
| B03 | Pico pin 26 GP20 | Button 3 menu, signal leg | menu | 30 | 143.5 | 15 | 158.5 | yellow | -15.2 / +0.0 |
| B04 | Pico pin 27 GP21 | Button 4 back, signal leg | back | 30 | 162 | 15 | 177 | orange | -17.2 / +0.0 |
| B05 | Pico pin 23 GND (pad shared with S06) | Button 1 GND leg | GND | 30 | 122.3 | 15 | 137.3 | black | -8.0 / +0.0 |
| B06 | Button 1 GND leg | Button 2 GND leg | GND jumper | 30 | 31.1 | 15 | 46.1 | black | +0.0 / +0.0 |
| B07 | Button 2 GND leg | Button 3 GND leg | GND jumper | 30 | 31.1 | 15 | 46.1 | black | +0.0 / +0.0 |
| B08 | Button 3 GND leg | Button 4 GND leg | GND jumper | 30 | 31.1 | 15 | 46.1 | black | +0.0 / +0.0 |
| V01 | Amigo 5V pad (USB VBUS, ASSUMED position) | Divider IN (R1 100k) | 5V to divider | 30 | 9.6 | 15 | 24.6 | pink | +0.0 / +0.0 |
| V02 | Divider GND (R2 100k) | Amigo GND pad (ASSUMED position) | GND | 30 | 16.8 | 15 | 31.8 | black | +0.0 / +0.0 |
| V03 | Divider OUT (centre tap, 2.5 V) | Pico pin 9 GP6 (USB present) | USB sense | 30 | 223.9 | 15 | 238.9 | grey | +0.4 / +4.4 |
| R01 | Pico pin 10 GP7 | Reed lead (south end) | reed to GND | 30 | 89.0 | 15 | 104.0 | green | -47.9 / -48.5 |
| R02 | Pico pin 13 GND | Reed lead (north end) | GND | 30 | 115.6 | 15 | 130.6 | black | -51.3 / -53.7 |
| L01 | Cell lead + (red, PH2.0 plug at the gauge) | Gauge BAT-in plug A, pin + | cell + to gauge | 24 | 21.9 | 15 | 36.9 | red | -9.2 / -8.4 |
| L02 | Cell lead - (black, PH2.0 plug at the gauge) | Gauge BAT-in plug A, pin - | cell - to gauge | 24 | 21.9 | 15 | 36.9 | black | -9.2 / -8.4 |
| L03 | Gauge BAT-out plug B, pin + | Amigo BAT socket, pin + | gauge + to Amigo | 24 | 65.4 | 15 | 80.4 | red | -17.4 / -11.7 |
| L04 | Gauge BAT-out plug B, pin - | Amigo BAT socket, pin - | gauge - to Amigo | 24 | 63.4 | 15 | 78.4 | black | -18.5 / -12.8 |

v0.4n: only the SD group (S) changed, rerouted to the real pin rows: S group 457.4 mm routed, 547.4 mm cut (was 301.4 / 391.4, +156.0). The longest SD cut is S05 at 123.8 mm. The other rows and totals below are unchanged by v0.4n.

Totals v0.4j: **40 wires, 4063.2 mm routed, 4703.2 mm cut length including slack** (152.6 mm longer than v0.4i; 541.7 mm of 26 AWG power wire cut, 172.6 mm routed / 232.6 mm cut of 24 AWG leads, the rest 28 to 30 AWG or stock cable wire). v0.4i and v0.4h were 3910.6 mm routed, 4550.6 mm cut. v0.4e was 3939.9 mm routed, 4579.9 mm cut. v0.4d had 4012.8 mm routed, 4652.8 mm cut.

v0.4c had 40 wires, 4354.5 mm routed, 4994.5 mm cut. v0.4b had 4437.7 mm routed, 5077.7 mm cut. So v0.4e is **414.6 mm shorter routed and cut than v0.4c** (497.8 mm shorter than v0.4b), same wire count. The last column shows the change against v0.4b and against v0.4c.

### 3a0j. Change against v0.4i (v0.4j, gauge move)

| Group | v0.4j routed | v0.4j cut | v0.4i routed | v0.4i cut | Change routed / cut |
| --- | --- | --- | --- | --- | --- |
| power trunk (P) | 496.7 | 541.7 | 496.7 | 541.7 | +0.0 / +0.0 |
| e-paper HAT (H) | 919.4 | 1094.4 | 919.4 | 1094.4 | +0.0 / +0.0 |
| gauge signals (G) | 870.5 | 945.5 | 227.9 | 302.9 | +642.6 / +642.6 |
| SD shield (S) | 301.4 | 391.4 | 301.4 | 391.4 | +0.0 / +0.0 |
| buttons (B) | 847.7 | 967.7 | 847.7 | 967.7 | +0.0 / +0.0 |
| USB sense (V) | 250.3 | 295.3 | 233.4 | 278.4 | +16.9 / +16.9 |
| reed (R) | 204.6 | 234.6 | 204.6 | 234.6 | +0.0 / +0.0 |
| battery leads (L) | 172.6 | 232.6 | 679.5 | 739.5 | -506.9 / -506.9 |
| **total** | **4063.2** | **4703.2** | 3910.6 | 4550.6 | **+152.6 / +152.6** |

The cell lead is about 186 mm shorter per wire. The five gauge signals pay most of that back because they now run the length of the loom again. V03 is 12.5 mm longer because it leaves the Amigo through a gate south of the gauge. P, H, S, B and R do not change.

### 3a0. Change against v0.4d (v0.4e, only the reed group)

| Group | v0.4e routed | v0.4e cut | v0.4d routed | v0.4d cut | Change routed / cut |
| --- | --- | --- | --- | --- | --- |
| reed (R) | 233.9 | 263.9 | 306.8 | 336.8 | -72.9 / -72.9 |
| all other groups | 3706.0 | 4316.0 | 3706.0 | 4316.0 | +0.0 / +0.0 |
| **total** | **3939.9** | **4579.9** | 4012.8 | 4652.8 | **-72.9 / -72.9** |

v0.4h (reed at y 91) changes only the reed group again: R01 89.0 / 104.0, R02 115.6 / 130.6, reed group 204.6 routed / 234.6 cut, total 3910.6 / 4550.6 (29.3 mm shorter than the v0.4e total above).

The table in 3a below is the v0.4d result against v0.4c and is kept as history: its reed row (306.8 / 336.8) and its total (4012.8 / 4652.8) are v0.4d numbers.

### 3a. History: v0.4d change against v0.4c (same 40 wires)

| Group | v0.4d routed | v0.4d cut | v0.4c routed | v0.4c cut | v0.4b routed | Change vs v0.4c routed / cut |
| --- | --- | --- | --- | --- | --- | --- |
| power trunk (P) | 496.7 | 541.7 | 471.9 | 516.9 | 478.3 | +24.8 / +24.8 |
| e-paper HAT (H) | 919.4 | 1094.4 | 919.4 | 1094.4 | 919.4 | +0.0 / +0.0 |
| gauge signals (G) | 227.9 | 302.9 | 1046.9 | 1121.9 | 1046.9 | -819.0 / -819.0 |
| SD shield (S) | 301.4 | 391.4 | 301.4 | 391.4 | 301.4 | +0.0 / +0.0 |
| buttons (B) | 847.7 | 967.7 | 847.7 | 967.7 | 910.5 | +0.0 / +0.0 |
| USB sense (V) | 233.4 | 278.4 | 245.9 | 290.9 | 249.9 | -12.5 / -12.5 |
| reed (R) | 306.8 | 336.8 | 306.8 | 336.8 | 303.8 | +0.0 / +0.0 |
| battery leads (L) | 679.5 | 739.5 | 214.5 | 274.5 | 227.5 | +465.0 / +465.0 |
| **total** | **4012.8** | **4652.8** | 4354.5 | 4994.5 | 4437.7 | **-341.7 / -341.7** |

Where the 341.7 mm comes from:

- Gauge signals (-819.0 mm): the gauge is in the south band next to the Pico, so G01 to G05 are 32.6 to 61.9 mm instead of 181 to 223 mm. This is the main saving.
- Battery leads (+465.0 mm): the plugs moved from the cell side to the east side of the gauge. The cell lead is 208.0 mm (was 30.3), lead (b) is 131.4 / 132.1 mm (was 77.7 / 76.2). Copper wise this is the price of the move: most of the saving in the gauge signals is paid back in two heavier 24 AWG leads. The net is still 341.7 mm shorter and the 30 AWG wires, which are the fragile ones, are far shorter.
- Power trunk (+24.8 mm): P02 and P03 run the full height of the east strip and come back west along y 138.0 and y 136.3, the Amigo is 12.0 mm further west, so each is 12.4 mm longer.
- USB sense V03 (-12.5 mm): the divider moved 12.0 mm west with the Amigo.
- HAT, SD, buttons and reed wires are unchanged to the 0.1 mm.

Correction to v0.4c: that file claimed v0.4d could move the Amigo about 12 mm and save roughly 50 mm across P02, P03, L03, L04 and V03. The move needs the gauge moved too, and the real result is the table above (gauge wires 819 mm shorter, leads 465 mm longer, P02 and P03 24.8 mm longer, V03 12.5 mm shorter).

### 3b. HAT: stock Waveshare 8 pin cable, soldered direct to the Pico

- The Waveshare 7.5in HAT cable is the stock 8 pin cable, 20 cm, supplied with the HAT. It keeps its plug at the HAT end and is not replaced, no new part (see `bom.md`).
- The other end is cut to length and stripped. Each of the 8 wires is soldered directly onto its bare Pico pad (H01 to H08). No dupont, no header and no connector at the Pico end. Hold the 8 wires together as one bundle (tape or a few turns of heat shrink every 30 mm) so the visible run in the clear back looks like a ribbon.
- Cut length = routed + 20 mm service loop (one loop of slack that sits in the bundle, so the wires can be resoldered once or twice). The longest cut is H06 at 135.8 mm, the stock cable is 200 mm, so the cable always has at least 64 mm to spare. Cut the Pico end only after laying the cable from the HAT plug along its lane.
- Colour mapping VCC grey, GND brown, DIN blue, CLK yellow, CS orange, DC green, RST white, BUSY purple is the standard Waveshare cable. ASSUMED, check on the cable and with a meter.
- H09 (PWR) is not in the 8 wire cable: it is a separate 30 AWG wire and its Pico end is TBD (no GPIO is defined).
- The cable wire OD (1.0, ASSUMED) and pitch were checked in the wire check at that OD. If the real cable wires are thicker, the HAT lanes need a re-check.
- Each HAT wire crosses the HAT wall gate and the HAT top at z 7.36 (top 7.86, now 1.79 under the backer underside at z 9.65, was 0.79 in v0.4b).

### 3c. Battery power path leads (cell, gauge, Amigo)

The cell power runs cell, then MAX17048 gauge BAT-in plug, then gauge BAT-out plug, then the Amigo BAT socket. Two leads are added as wires L01 to L04. Lengths below are v0.4j.

| Lead | Wires | From | To | Connector at both ends | Routed mm | Cut length mm (routed + 15) | Wire |
| --- | --- | --- | --- | --- | --- | --- | --- |
| (a) cell lead | L01 red, L02 black | cell protection board lead (cut to length, see below) | gauge BAT-in plug A (west JST, faces the cell) | PH2.0 2 pin at both ends (cell side plug re-crimped or the supplied plug cut to length), gauge side a PH2.0 plug into the gauge socket | 21.9 (L01), 21.9 (L02) | 36.9 (L01), 36.9 (L02) | 24 AWG or heavier, red and black |
| (b) gauge to Amigo | L03 red, L04 black | gauge BAT-out plug B (east JST) | Amigo BAT PH socket | PH2.0 2 pin at both ends | 65.4 (L03), 63.4 (L04) | 80.4 (L03), 78.4 (L04) | 24 AWG or heavier, red and black |

- The gauge board is unflipped, in the north courtyard: board x 73.5 to 98.9, y 151.28 to 171.60 (4.0 mm south of the first courtyard pose), pads south, both PH plugs on the north edge (mouth y 172.10, plug rear y 174.60, 4.40 mm to the wall inner at 179). Plug A (cell in, Eagle X2) is at x 81.88 and plug B (BAT out, Eagle X1) at x 90.52. The plug tops are at z 8.38, 1.27 under the backer. STEMMA QT sockets are desoldered.
- Lead (a): from the cell insert slot at x 61.6, north of the insert along y 177.4, then south to the west face of the west JST plug at y 173.35. 21.9 mm routed each. The supplied 90 mm cell lead is long enough: cut it to length and keep the cell-end plug, or remake it, one wire at a time, and check polarity first.
- Lead (b): from the east face of plug B at y 173.35, north to y 177.4, rise to mid height (L03 at x 96.0 to z 6.4, L04 at x 98.4 to z 4.6), east to x 98.4, then south at x 98.4 (east of the NE pin at 96.36, west of the Amigo wall at 99.8, through the open east end of the south wall from x 97.15 and through the west hook at y 174.5), stay at mid height (V03 ducks under them at z 2.0), continue south to y 138.45 (south of the BAT plug rear at 139.3) and east to the BAT plug. 65.4 / 63.4 mm routed.
- About 217 mm of 24 AWG is cut in total (buy 0.5 m). The old v0.4d / v0.4i east-of-HAT lead corridor is gone.
- Plug and pin order, sourcing and battery safety are unchanged from the notes below (the v0.4d path description is kept as history; do not use those lengths).

v0.4d / v0.4i path (history, superseded): the gauge sat in the south band (x 86.0 to 106.26, y 10.5 to 36.03), pads -X, plugs +X. Lead (a) was 208.0 mm routed, lead (b) 131.4 / 132.1 mm, both in a corridor east of the HAT at x 114.0 and 116.2. Those lengths and that corridor are not used in v0.4j.

- The gauge board is unflipped, rotated 180 degrees about Z and placed in the south band: board x 86.0 to 106.26, y 10.5 to 36.03. The 7 pads are on the -X edge (toward the Pico), both PH plugs on the +X edge (plug face x 108.19, plug rear 110.69 with the housing, ASSUMED sizes). Plug A (cell in) is at y 27.3 and plug B (BAT out) at y 19.3 (4 mm each side of the centre line, ASSUMED). The plug tops are at z 8.38, 1.27 under the backer.
- Both leads use a lead corridor east of the HAT east wall (outer x 111.7): lead A at x 114.0, lead B at x 116.2. Red runs at z 6.5 and black at z 4.7 (gap 1.8 for the 1.7 OD). At the plugs the pair is side by side at z 5.6.
- Between y 81.0 and y 98.5 the corridor crosses under the ribbon return strand (z 5.78). The leads dip together by 2.6 mm (red to z 3.9, black to z 2.1) with 8 mm ramps, so the red top is 0.88 under the ribbon (gap 0.9) and the black bottom is at z 1.25, 0.05 above the tray floor. The four trunk rows of the button wires (z 1.8, y 38.4 to 47.8) cross the corridor at z 1.8 and are under the leads (gap 1.6, the leads are not dipped there).
- Lead (a): from the cell insert slot, east along the top band at y 177.4 to x 97.0, south down x 97.0 to y 128.5 (outside the Amigo pocket, west wall outer x 99.8), east to x 114.0, south through the corridor to plug A. 208.0 mm routed. The cell protection lead as supplied (90 mm) is far too short: make this lead from new wire and re-terminate the cell end with a PH2.0 plug, one wire at a time (cut and insulate one wire at a time, never both together), and check polarity first.
- Lead (b): from plug B east to x 116.2, north through the corridor to y 134.4, west along y 134.4 to the BAT socket x (111.6 for the red, 109.6 for the black), then north into the socket mouth at y 138.5. 131.4 and 132.1 mm routed.
- The plug bodies (gauge plugs A and B, the Amigo BAT socket mouth and the lead ends) are modelled as `comp_plugs`. The plug mapping was fixed in v0.4c (in v0.4b the clash test pointed at a module that does not exist). The v0.4d clash test passes these pairs with 0 mm3 overlap.
- Plug and pin order: the PH2.0 housings are keyed, but the polarity of the cell plug, the gauge plugs and the Amigo BAT socket is NOT verified. Many LiPo cells ship with a swapped red/black. Check every plug against the board silkscreen with a meter before the first connection. Do not connect the cell until all checks pass.
- Sourcing is in `bom.md`: PiShop has a 200 mm PH2.0 jumper (A to A) but no single ended PH2.0 pigtail that I found. Both v0.4d leads are longer than 200 mm cut (223 mm and 146.4 / 147.1 mm), so lead (a) cannot be made from that jumper at all and lead (b) just fits. Björn crimps both leads himself (24 AWG silicone, PH2.0 housings).

Battery safety (applies to the whole build): the cell is a protected 1S LiPo (PCM on the cell). Charge only between 0 and 45 C. Never charge unattended. Keep the cell unplugged while wiring and check continuity and polarity first. Never short the leads while cutting or re-terminating. Do not crush or bend the pouch.

### 3d. Lane assignment and the wire to wire check

- Lanes north of the Pico: `lane(k) = [73.2 + 1.1 * (k % 5), 1.7 + 1.1 * floor(k / 5)]`, four layers of five lanes (z 1.7, 2.8, 3.9, 5.0, v0.4 had three). A wire takes lane `LK[i]` for wires H01 to H09, G01 to G05, V03 (`LK = [12, 16, 10, 11, 19, 7, 6, 5, 14, 4, 1, 9, 2, 0, 8]`). In v0.4j G01 to G05 use the loom lanes again (with V03 and H01 to H09, 15 wires in the south and mid loom bridges). In v0.4d to v0.4i their routes stayed south of the HAT and did not use the lanes. Within a layer wires nest (higher exit y further west), different layers need at least 0.9 to 1.1 mm of z.
- `tools/wirecheck.py` (run it from `case/`) reads the `WPT|` lines of the scad and measures centre-line distance between every pair of wires in 3D. It flags a pair closer than the sum of the radii minus 0.05 mm. Shared pads, splice nodes and the two bunching points (H09 and S05 at the node) are whitelisted. `tools/lane_opt.py` is the local search that picked `LK`.
- v0.4 had real overlaps (fixed in v0.4b, see that version). In v0.4d the changed routes (gauge, leads, P02, P03, V03) were re-checked: the first lead pair overlapped by 0.14 mm on the corner rows (fixed by turning each lead at its own x and offsetting the corner rows to y 134.4 and 136.4) and the dip ramps need 8 mm, a 4 mm ramp made the red and black closer than the sum of the radii in the slope. In v0.4c the changed routes were re-checked: the first west lane order crossed itself (the lower trunk rows have to end east of the higher rows, and the end runs need the opposite order), which is why the end runs hop over their neighbours at z 2.9, and R02 initially passed 0.72 mm from R01 at the post (fixed by rising to z 5.2 at y 105). Result v0.4d: 40 wires, 0 overlapping pairs. Result now (v0.4e, reed moved to y 106 and R01, R02 rerouted): 40 wires, 0 overlapping pairs. Result v0.4h (reed at y 91, R01 and R02 rerouted again): 40 wires, 0 overlapping pairs. Result v0.4j (gauge in the north courtyard, L03/L04 east of the board, G and V03 rerouted): 40 wires, 0 overlapping pairs. `tools/bridgecheck.py`: 15 occupied openings, 0 plastic hits.
- The check treats wires as stiff centre lines at their nominal OD. It does not model insulation squash, solder blobs or real bending radius. A bundle of 15 wires in four layers still needs patience at the first build.

Notes on specific rows:

- P01: the 3V3 pad (pin 36) feeds the splice node just outside the +X wall (P01), which supplies HAT PWR (H09), gauge VIN (G01) and SD 3V3 (S05). H01 (HAT VCC) goes from the same pad directly. P01 crosses over the board at z 7.2 (top 7.9, 0.75 under the backer). Pin 36 is the on-board regulator output, check the current budget on the bench (panel refresh peak plus SD write).
- P02 and P03: Amigo DEVICE out to VSYS (pin 39) and GND (pin 38). Both pads are on the +X wall, so they leave straight out through the comb slots and drop to the east trunk. The DEVICE plug pin polarity is ASSUMED (board silkscreen not checked), verify with a meter before soldering. These two run the full height of the case along the east edge (x 139.6 for P02 at z 1.9 and x 138.8 for P03 at z 3.5, between the tray wall inner face at x 140.4 and the pillars at x 137.5), well under the tray ledge, and then come back west along y 138.0 (P02) and y 136.3 (P03) to the DEVICE socket at x 120.6 and 118.6 (v0.4d, 12.0 mm west of v0.4c). Their length dominates the table.
- H09 (HAT PWR): the Waveshare Rev2.3 HAT has a 9th pin PWR. No GPIO is defined for it, so the Pico end is TBD. The length is computed as if it came from the 3V3 node. If PWR is only meant to be tied high, it can be bridged to VCC at the HAT and this wire is dropped. Rev2.2 HATs have an 8 pin PH2.0 connector and no PWR, the connector position in the pocket would differ.
- H01 to H09: connector pads are ASSUMED on the long edge opposite the FPC, pin 1 at the low-Y end, 1.25 mm pitch (GH1.25). Check against the real HAT. Wires pass over the HAT top (z 7.36) to the pad row, they are not buried in the pocket.
- G01 to G05: pad order VIN, GND, SCL, SDA, INT, QStart at 2.54 mm pitch on the south edge (JP1; Bat and QStart unused). In v0.4j the five wires use the loom lanes (159.6 to 196.6 mm routed), rise south of the south wall, go east at y 149.22, then at each pad x go to y 150.48, rise to z 3.3 if needed, and enter the pad-row gate onto the pad. The south-band path below is v0.4d history. In v0.4d the gauge sits in the south band (x 86.0 to 106.26, y 10.5 to 36.03) rotated 180 degrees about Z: the pad row is on the -X edge facing the Pico and the order runs top to bottom (VIN has the highest y), plugs on the +X edge. The five wires are short (32.6 to 61.9 mm). G01 (3V3 from the splice node at x 62.4) and G02, G05 run at z 6.0, G03 and G04 cross over the Pico at z 6.85 (pins 7 and 6 are on the -X wall) and all five fan out to their pad rows (y 15.6, 20.7, 23.3, 25.8, 28.3) in a comb: G03 hops over its neighbours at z 8.1 (top 8.55, 1.1 under the backer underside at 9.65) and G02 at z 7.05, then every wire drops to z 3.3 through a gate in the west pocket wall and ends on its pad. The Bat and QStart pads are not used (the cell goes through the JST PH leads). INT has a 10k pull-up to VIN on the Adafruit board, so it is safe on a Pico input. G05 is optional (the firmware does not use INT yet), omit it if the pad is not wired. Check the pad order on the real board before cutting: if the order is reversed, the wires cross at the pocket gate.
- S01 to S06 (v0.4n): the shield is internal at x 31.8 to 59.7, y 63.5 to 89.7 (north of the Pico antenna end), socket side up on 1.2 mm supports (PCB top z 3.8). The board and its two 8 pin rows were read from Björn's photos: S row (y 65.17, west to east 5V GND D4 D3 D2 D1 RX TX) and N row (y 88.03, west to east 3V3 D8 D7 D6 D5 D0 A0 RST), x 40.0 to 57.78 at 2.54 pitch. The card exits toward -X (card centre y 77.0, tip at x 29.3) through the open west side of the pocket, the case wall is at x 2. The SPI wires and SD 3V3 come north up the east lanes (x 66 and 67 at z 5.95 / 6.95 through the sd_v bridge, S05 on x 63.4 at z 7.95), turn west over the east wall (top 5.0) at their own row and drop onto the N row pads: CLK on D5 (row y 88.03), MOSI on D7 (y 89.13), CS on D8 (y 90.23, over the N wall slot), MISO on D6 (y 86.93), 3V3 on the 3V3 pad (y 85.83, z 7.95 over the socket). The rows nest, so no run crosses another wire's drop. SD GND (S06) leaves pin 23, runs north along x 68, drops to z 4.6 and runs west along y 61.65 just south of the S wall, then enters through the S wall relief slot onto the GND pad. The N wall is 1.2 mm from the insert wall, too tight to bring wires out through the N slots. S05 is still the tightest wire to the backer (top 8.4, 1.45 under it). The shield sits 8.5 mm from the Pico antenna end (y 55): check Wi-Fi RSSI against a bare Pico on the bench.
- B01 to B08: each tact has its legs on the -Y and +Y faces of the pillar. The signal wire enters from the gap south of each pillar. The GND legs are chained: B05 from pin 23 to button 1, then B06 to B08 jumpers around the WEST side of the tact pockets (x 128.8, z 7.25; the east side is the pillar wall at x 137.5). Each jumper leaves its tact at x 133.4 and arrives at the next tact at x 134.5 over the next departure (arrival row z 8.35, 1.1 clear). A tact body fills its slot, so the jumpers cannot pass through the pillars. v0.4c: the wires reach the pillars on west lanes (x 124.4 S0, 125.4 GND, 126.4 S1, 127.4 S2, 128.4 S3, z 1.75), then run east at z 2.9 to x 132.9 (hopping over the neighbouring lane risers) and rise into the pillar slot at z 7.25. The slot floor is z 6.7, so the slot depth is unchanged. Tact leg positions on the +-Y faces are ASSUMED. B03 and B04 (pins 26 and 27) and B05 are on the +X wall and leave straight out. B01 and B02 (pins 19 and 20) are on the -X wall at the antenna end, so they leave west, rise to z 6.85, wrap round the north end and cross the lanes at z 6.15 into the free band under the HAT pocket.
- V01 to V03 (USB present sense): the Amigo Pro breaks out a 5V pad (USB VBUS, per the Pimoroni board description, and a GND pad). Their position on the board is ASSUMED (west edge near the JST end, 2.54 pitch, soldered from the component side so the wire stays under the PCB at z 6.35). Check the pad names and positions on the real board before cutting wires. The divider is two 100k 0603 resistors in series, a 12 mm body under 3 mm heat shrink with three pigtails: IN (free end of R1, to 5V), GND (free end of R2) and OUT (the centre tap, 2.5 V). It sits at the Amigo end so no 5 V wire runs through the loom, only a 2.5 V line. It lies on the floor of the Amigo pocket at x 102.8, y 154.5 to 166.5 (v0.4d, 12.0 mm west of v0.4c). In v0.4j, V03 leaves the divider, goes to x 108.5, south to y 148.5 (north of the BAT socket at y 147.8) at z 4.2, drops to z 2.0 at x 102, west through the Amigo west gate (y 146.0 to 149.5, z 1.2 to 5.8) under L at x 98.4, rises back to z 4.2 at x 96.5, then along y 146.5 to its loom lane and over the board at z 6.85 to pin 9: 223.9 mm routed, cut 238.9 mm. The v0.4d path below is history: out of the Amigo pocket through the west gate at y 160.5 (z 2.7), west to x 95.5, south along x 95.5 to y 126.4 (z 3.9, between the Amigo pocket and the lead A column at x 97.0), west along y 126.4 to x 84.5, down to z 2.8 and on to lane x 76.5, south down the lane and over the board at z 6.85 to pin 9 (pin 9 is on the -X wall in the flipped layout). It was 207.0 mm routed in v0.4d (219.5 in v0.4c, 223.5 in v0.4b, 266.4 in v0.4). 2.5 V is inside the Pico input range (3.3 V max), the divider limits the current to 25 uA at 5 V. While the USB cable is not plugged in the node sits at 0 V through R2, so the line reads low, no pull is needed. The Pico own VBUS is not connected to the Amigo 5V, because it feeds VSYS inside the Pico and bypasses the Amigo power switch.
- R01 and R02 (v0.4h): the reed has two leads. R01 goes to GP7 (pin 10), R02 to GND (pin 13). The reed sits in a post at (8.75, 91), glass 14.2 x 2.3 (MKA-14103 maximum body) in a 16.5 x 2.6 x 2.4 pocket, post x 6.85 to 10.65, y 77.55 to 104.45, post top z 10.45. It is no longer under a magnet: the nearest case magnets L2 and L1 are about 42 mm (edge) from the nearer ends, the cover trigger magnet (x 8.75, y 79.5) sits 5.20 mm above the south end only with the cover on, and its north edge is 2 mm south of the glass centre. The leads run at z 9.9 (post top minus 0.55, the 2.3 glass top is z 10.35). R01 leaves the south end (y 80.2), stays at lead height to y 77, then drops to z 4.2 at x 8.6, y 75 (just south of the post) and follows the common run (x 8.6 down to y 57, east at z 1.75 to the Pico). R02 leaves the north end, drops to z 3.0 in the wall lane x 6.3 (wall inner face 5.7, post west face 6.85, so the lane is 1.15 wide for a 0.9 wire, the tightest spot in the harness, unchanged from v0.4c) and stays in that lane until y 76.55, just south of the post, then drops to z 1.75 at y 75.05 and joins the old run at x 6.8, y 55.8. The SW insert locator is notched around the post. Handling of the glass and the leads is in `hardware-design.md` section 4e.
- Crossings (flip): pins 1 to 20 are on the -X wall but most of the loom goes east, so nine wires (pins 6, 7, 9, 11, 12, 14, 15, 16, 17: gauge SDA and SCL, USB sense, HAT DC, CS, CLK, DIN, RST, BUSY) cross over the board at z 6.85 (wire top 7.3 to 7.35, 1.3 under the backer underside at 8.65, 0.3 over the pocket wall top at 7.0). Each crosses on the row half a pitch (1.27) below its pad row and leaves through its own comb slot. The GND wires are picked on the side they leave from (pins 13 and 18 west, 23, 28, 33 and 38 east), so none of them crosses.
- Antenna keep-out: the Pico 2 W datasheet asks for no material in the 14 x 9 area at the antenna end (about y 46 to 55). No wire crosses it in this model. The five signals at that end (pins 19 and 20 on the -X wall, 21, 22 and 24 on the +X wall) go round the north end of the pocket instead, 3 to 9 mm beyond the board end. In v0.4b the SD shield (a metal can and a card) sits just north of that, 8.5 mm from the antenna end. This is a risk for Wi-Fi range: check the RSSI against a bare Pico on the bench.
- BOOTSEL: the button is on the component face, now toward the back. A 2.0 pin hole through the back skin at (43.2, 15.9) lines up with it, with a 4.0 boss on the inner face that stops a pin 0.4 short of the button. The pin pushes the button board away from the pin, so the board needs a hold-down (see decision 20 in `decisions.md`). With no USB opening, flashing the Pico needs the front half off (micro-B plug straight into the Pico, unplug the Amigo DEVICE lead or the cell first) or SWD on the pads.

## 4. Diagram

Renders for v0.4d are in `case/png/v04d/`. Top view of the model (front half removed, looking at the cavity from the front side, X to the right, Y up, USB end of the Pico at the bottom). Orange is the harness, green is the Pico (flipped, so you look at its pad face), blue the SD shield, the other colours are the other parts.

![Harness top view](../case/png/v04e/08_harness_top.png)

Gauge and lead corridor (top view, the gauge in the south band, the corridor x 114 to 116 east of the HAT):

![Gauge and leads top view](../case/png/v04d/10_gauge_leads_top.png)

Pico and SD area (iso):

![Pico and SD area iso](../case/png/v04d/09_pico_sd_area_iso.png)

Section across the Pico and the SD shield (2 mm slab at x 47.5):

![Section across the Pico and the SD shield](../case/png/v04d/07_section_pico_sd.png)

Whole case and the printed back (the back tray with all walls, no USB opening for the Pico):

![Assembly iso](../case/png/v04e/01_iso_assembly.png)
![Back, inside, walls closed](../case/png/v04d/05_back_view.png)

Schematic (not to scale):

```mermaid
flowchart LR
  subgraph Pico["Pico 2 W (bare)"]
    P36[36 3V3]
    P39[39 VSYS]
    P3[38 GND]
    SPI1["GP8 GP9 GP10 GP11 GP12 GP13"]
    I2C["GP4 GP5 GP22"]
    SD["GP16 GP17 GP18 GP19"]
    BTN["GP14 GP15 GP20 GP21"]
    REED[GP7]
    USBS[GP6]
  end
  AMIGO[Amigo DEVICE plug] --> P39
  AMIGO --> P3
  SPI1 --> HAT[e-Paper HAT, stock 8 wire cable soldered to the Pico]
  P36 --> HAT
  PWR[PWR TBD] -.-> HAT
  I2C --> GAUGE[MAX17048]
  P36 --> GAUGE
  SD --> SDS[microSD shield, internal, next to the Pico]
  P36 --> SDS
  BTN --> TACT[4 tact switches, GND chained]
  REED --> RS[reed switch, other lead GND]
  AMIGO5V[Amigo 5V pad] --> DIV[100k / 100k divider at the Amigo]
  DIV --> USBS
  CELL[LiPo cell, protected 1S] -- "PH2.0 lead (a)" --> GAUGE
  GAUGE -- "PH2.0 lead (b)" --> AMIGOBAT[Amigo BAT socket]
```

## 5. TBD and ASSUMED list

| Item | Status |
| --- | --- |
| HAT PWR GPIO (and P-FET if wanted) | TBD, no definition in docs or firmware |
| USB present sense | GP6 (pin 9), assigned, not TBD. Amigo 5V and GND pad positions ASSUMED |
| Gauge INT use in firmware | optional, GP22 reserved |
| HAT connector position and pin order | ASSUMED |
| Stock HAT cable wire OD (1.0), colour order and pitch | ASSUMED, measure the cable |
| SD shield pin rows and order | read from photos (v0.4n), check the silk on the real board before soldering |
| SD shield 8.5 mm from the Pico antenna end | Wi-Fi range unverified, needs a bench RF check |
| SD socket footprint on top of the shield | read from photos (+-0.5), height ASSUMED 1.9 |
| Gauge pad order and pitch | ASSUMED |
| Gauge flip | not done, stack height (decision 17). Closed: the gauge stays unflipped |
| Gauge rotated 180 degrees and placed in the south band, plugs toward +X (v0.4d, decision 41) | done. Gauge pad order after the rotation (VIN at the highest y) and the plug positions ASSUMED |
| PH2.0 plug body size and protrusion on the gauge and Amigo BAT | ASSUMED |
| Cell lead gauge (24 AWG or heavier needed), plug polarity of cell, gauge plugs and Amigo BAT | NOT verified, check with a meter before the first connection |
| L lead OD 1.7 at the PH crimp | ASSUMED |
| Lead corridor dip under the ribbon return strand (red z 3.9, black z 2.1 between y 81 and 98.5) | modelled, 0.9 mm under the ribbon and 0.05 above the floor for the black lead, bench check with the real ribbon height and lead OD |
| Reed leads: bend radius and the 0.55 mm lead exit height against the 2.3 glass, R02 in the 1.15 wide wall lane (v0.4e) | modelled with stiff centre lines, bench check, the glass diameter is the datasheet maximum |
| Cell lead made to length (208.0 mm routed, 223 mm cut) with a re-crimped PH2.0 at the cell end | new in v0.4d, polarity check with a meter before the first connection |
| BOOTSEL button position on the Pico | taken from the datasheet drawing, about +-0.3 mm. Button height 1.5 assumed |
| Pico hold-down against the BOOTSEL pin | not modelled, bench item |
| Wi-Fi range with wires 3 to 9 mm from the antenna end | unverified |
| Tact leg positions | ASSUMED |
| Amigo DEVICE plug polarity | ASSUMED, verify |
| Pico castellation tolerance | pad centre on the 2.54 grid from the datasheet drawing, +-0.1 |
| Which of the three test point pads in the TP column is TP6 (USB D+/D- area) | unverified. They are on the pad face, open from the cavity with the front half off, no window needed |
