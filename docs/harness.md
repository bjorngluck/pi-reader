# Pi Reader harness map v0.4 (DRAFT, untested, do not print until the bench passes)

Date: 2026-11-02. Scope: the Pico 2 W is now a bare board (no headers, 21 x 51 x 1.0 PCB, about 3 mm of parts including the RF can), mounted FLIPPED (components toward the clear back, flat pad face toward the cavity), and every connection is a soldered wire on that pad face. This file lists every wire, where it goes and how long to cut it. The geometry comes from `case/pi_reader_case.scad` section 13 (`harness`), the table is the output of `stack_tables()` (lines starting with `WIRE|`).

Do not trust any length until a real board has been laid out in the case. Items marked ASSUMED or TBD are not verified.

## 1. How to read the table

- Pico pin numbers are the datasheet pin numbers 1 to 40. The board is turned over about its long axis (components face the back): pins 1 to 20 are on the -X wall (left edge in the top view), pins 21 to 40 on the +X wall (right edge). Pin 1 is next to the USB end, y=5.4. Pin n and pin 41-n sit at the same y across the board. Wires that must reach the other side cross over the board at z 6.85 on a row half a pitch (1.27) off the pad row (see the notes on crossings and the antenna).
- Routed mm is the length of the 3D waypoint polyline in the model, along the channels, comb slots and over-board bridges that exist in the scad. It is measured to the pad centre.
- Slack is a fixed 15 mm per wire (strain relief at both ends, rework, closing the case without pulling a joint). Cut length = routed + 15. This is stated once here and applied to every row.
- Wires are soldered flush onto the castellated pads from the cavity side (the flat pad face, z=5.5), one wire per pad (the 3V3 pad carries two wires, see P01 and S05). Signal wires are 30 AWG silicone (OD about 0.9 mm). Power wires (P01 to P03) are 26 AWG silicone (OD about 1.4 mm). S05 is 28 AWG.
- Colours are suggestions, they repeat between groups. Group each loom with a short piece of tape or heat shrink and label it.
- The loom is modelled as single wires. Wire against wire overlap is not checked (the clash test checks wires against all parts). In the lanes north of the Pico up to 14 wires run side by side, allow about 1.1 mm per wire.

## 2. Pin map used (from the repo docs and firmware)

| Function | GPIO | Pico pin | Source |
| --- | --- | --- | --- |
| Panel SPI1 CLK, DIN (MOSI), CS | GP10, GP11, GP9 | 14, 15, 12 | firmware pin map |
| Panel DC, RST, BUSY | GP8, GP12, GP13 | 11, 16, 17 | firmware pin map |
| Panel PWR | TBD | TBD | Rev2.3 HAT has a PWR pin, no GPIO is defined anywhere |
| SD SPI0 CLK, MOSI, MISO, CS | GP18, GP19, GP16, GP17 | 24, 25, 21, 22 | firmware pin map |
| USB present sense (Amigo 5V through a 100k / 100k divider, 2.5 V) | GP6 | 9 | firmware assigned, next to the reed on GP7 |
| Buttons prev, next, menu, back | GP14, GP15, GP20, GP21 | 19, 20, 26, 27 | firmware pin map, pull-ups, other leg to GND |
| Reed switch | GP7 to GND | 10 | hardware-design.md, main |
| Gauge SDA, SCL (I2C0) | GP4, GP5 | 6, 7 | address 0x36 |
| Gauge INT (optional) | GP22 | 29 | docs only, firmware does not read it yet |
| 3V3(OUT) | none | 36 | Pico |
| VSYS | none | 39 | fed from the Amigo DEVICE output |
| GND used | none | 13, 18, 23, 28, 33, 38 | one per group, picked on the side the group leaves from, see the table |

There is no P-FET or other power switch for the SD shield or the HAT in the docs or firmware, so none is in this harness. If one is added later it needs a GPIO (also TBD) and the HAT PWR line would use it.

## 3. Wire table

All coordinates in the model frame (X 0 to 146 across, Y 0 to 181 up, USB end of the Pico at y=2.2).

| ID | From (Pico pin, GPIO) | To (part, pad) | Signal | AWG | Routed mm | Slack mm | Cut length mm | Colour |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P01 | Pico pin 36 3V3(OUT) | 3V3 node (splice, outside +X wall) | 3V3 trunk | 26 | 9.8 | 15 | 24.8 | red |
| P02 | Pico pin 39 VSYS | Amigo DEVICE plug, pin + (ASSUMED) | VSYS | 26 | 234.2 | 15 | 249.2 | red |
| P03 | Pico pin 38 GND | Amigo DEVICE plug, pin - (ASSUMED) | GND | 26 | 235.9 | 15 | 250.9 | black |
| H01 | 3V3 node | HAT VCC (pad 1) | VCC 3V3 | 30 | 90.2 | 15 | 105.2 | red |
| H02 | Pico pin 28 GND | HAT GND (pad 2) | GND | 30 | 80.5 | 15 | 95.5 | black |
| H03 | Pico pin 15 GP11 | HAT DIN (pad 3) | SPI1 MOSI | 30 | 99.2 | 15 | 114.2 | blue |
| H04 | Pico pin 14 GP10 | HAT CLK (pad 4) | SPI1 SCK | 30 | 103.4 | 15 | 118.4 | yellow |
| H05 | Pico pin 12 GP9 | HAT CS (pad 5) | SPI1 CS | 30 | 110.2 | 15 | 125.2 | orange |
| H06 | Pico pin 11 GP8 | HAT DC (pad 6) | DC | 30 | 114.7 | 15 | 129.7 | green |
| H07 | Pico pin 16 GP12 | HAT RST (pad 7) | RST | 30 | 104.1 | 15 | 119.1 | white |
| H08 | Pico pin 17 GP13 | HAT BUSY (pad 8) | BUSY | 30 | 99.8 | 15 | 114.8 | purple |
| H09 | TBD (no GPIO in the docs or firmware; 3V3 node assumed for the length) | HAT PWR (pad 9) | PWR enable | 30 | 100.8 | 15 | 115.8 | brown |
| G01 | 3V3 node | Gauge VIN | VIN 3V3 | 30 | 208.9 | 15 | 223.9 | red |
| G02 | Pico pin 33 GND | Gauge GND | GND | 30 | 204 | 15 | 219 | black |
| G03 | Pico pin 7 GP5 | Gauge SCL | I2C0 SCL | 30 | 224.2 | 15 | 239.2 | yellow |
| G04 | Pico pin 6 GP4 | Gauge SDA (SDI) | I2C0 SDA | 30 | 222.2 | 15 | 237.2 | green |
| G05 | Pico pin 29 GP22 | Gauge INT | INT (optional) | 30 | 180.3 | 15 | 195.3 | white |
| S01 | Pico pin 24 GP18 | SD CLK | SPI0 SCK | 30 | 80.5 | 15 | 95.5 | yellow |
| S02 | Pico pin 21 GP16 | SD MISO | SPI0 MISO | 30 | 62 | 15 | 77 | green |
| S03 | Pico pin 25 GP19 | SD MOSI | SPI0 MOSI | 30 | 82.2 | 15 | 97.2 | blue |
| S04 | Pico pin 22 GP17 | SD CS | SPI0 CS | 30 | 63.6 | 15 | 78.6 | orange |
| S05 | Pico pin 36 3V3(OUT) | SD 3V3 | 3V3 | 28 | 68.8 | 15 | 83.8 | red |
| S06 | Pico pin 18 GND | SD GND | GND | 30 | 16.3 | 15 | 31.3 | black |
| B01 | Pico pin 19 GP14 | Button 1 prev, signal leg | prev | 30 | 239.5 | 15 | 254.5 | blue |
| B02 | Pico pin 20 GP15 | Button 2 next, signal leg | next | 30 | 256.1 | 15 | 271.1 | green |
| B03 | Pico pin 26 GP20 | Button 3 menu, signal leg | menu | 30 | 217.7 | 15 | 232.7 | yellow |
| B04 | Pico pin 27 GP21 | Button 4 back, signal leg | back | 30 | 235.1 | 15 | 250.1 | orange |
| B05 | Pico pin 23 GND | Button 1 GND leg | GND | 30 | 196.5 | 15 | 211.5 | black |
| B06 | Button 1 GND leg | Button 2 GND leg | GND jumper | 30 | 28.8 | 15 | 43.8 | black |
| B07 | Button 2 GND leg | Button 3 GND leg | GND jumper | 30 | 28.8 | 15 | 43.8 | black |
| B08 | Button 3 GND leg | Button 4 GND leg | GND jumper | 30 | 28.8 | 15 | 43.8 | black |
| V01 | Amigo 5V pad (USB VBUS, ASSUMED position) | Divider IN (R1 100k) | 5V to divider | 30 | 9.6 | 15 | 24.6 | pink |
| V02 | Divider GND (R2 100k) | Amigo GND pad (ASSUMED position) | GND | 30 | 16.8 | 15 | 31.8 | black |
| V03 | Divider OUT (centre tap, 2.5 V) | Pico pin 9 GP6 (USB present) | USB sense | 30 | 266.4 | 15 | 281.4 | grey |
| R01 | Pico pin 10 GP7 | Reed lead (south end) | reed to GND | 30 | 136.9 | 15 | 151.9 | green |
| R02 | Pico pin 13 GND | Reed lead (north end) | GND | 30 | 163.5 | 15 | 178.5 | black |

Totals: 36 wires, 4620 mm routed, 5160 mm cut length including slack (525 mm of 26 AWG power wire, 4635 mm of 28 to 30 AWG).

Notes on specific rows:

- P01 and S05: 3V3 pad (pin 36) feeds the splice node just outside the +X wall (P01), which supplies HAT VCC, HAT PWR (H09) and gauge VIN. SD 3V3 (S05) leaves the same pad, crosses the board west at z 6.85 and goes to the shield. Pin 36 is the on-board regulator output, check the current budget on the bench (panel refresh peak plus SD write).
- P02 and P03: Amigo DEVICE out to VSYS (pin 39) and GND (pin 38). Both pads are on the +X wall, so they leave straight out through the comb slots at z 6.2 (26 AWG sits on the pad face) and drop to the east trunk. The DEVICE plug pin polarity is ASSUMED (board silkscreen not checked), verify with a meter before soldering. These two run the full height of the case along the east edge (x=143.2, z=1.9 and 3.25), under the front wall tongue at z 4.0, and end at the DEVICE socket at x=136. Their length dominates the table.
- H09 (HAT PWR): the Waveshare Rev2.3 HAT has a 9th pin PWR. No GPIO is defined for it, so the Pico end is TBD. The length is computed as if it came from the 3V3 node. If PWR is only meant to be tied high, it can be bridged to VCC at the HAT and this wire is dropped. Rev2.2 HATs have an 8 pin PH2.0 connector and no PWR, the connector position in the pocket would differ.
- H01 to H09: connector pads are ASSUMED on the long edge opposite the FPC, pin 1 at the low-Y end, 1.25 mm pitch (GH1.25). Check against the real HAT. Wires pass over the HAT top (z 7.3) to the pad row, they are not buried in the pocket.
- G01 to G05: pad order VIN, Bat, GND, SCL, SDA, INT, QStart at 2.54 mm pitch is ASSUMED from the Adafruit drawing. The gauge is rotated 180 degrees about Z in v0.4b (plugs on the -X edge facing the cell), so the pad row is on the +X edge and the order runs top to bottom (VIN has the highest y). Each wire has its own lane (x 73.2 to 77.6 north of the Pico), its own row (y 140.9 to 144.9, south of the pocket) and its own column (x 105.4 to 109.4, east of the pocket wall), lowest row to the east-most column, and enters the pocket through the +X gate at z 3.3. The Bat and QStart pads are not used (the cell goes through the JST PH leads). INT has a 10k pull-up to VIN on the Adafruit board, so it is safe on a Pico input. G05 is optional (the firmware does not use INT yet), omit it if the pad is not wired. They are longer than in v0.3 (180 to 224 mm routed) because the pads moved from the -X edge to the +X edge.
- S01 to S06: the shield is flipped in v0.4 (socket toward the clear back), the pad face looks into the cavity and the wires solder on it, top z=4.7 as before. Shield pad positions are ASSUMED (six solder pads in one row on the +X edge of the shield, 2.54 pitch, order CLK, MISO, MOSI, CS, 3V3, GND). Order and pitch must be checked on the real shield. SD GND (S06) leaves pin 18 straight west through the -X slot. SD 3V3 (S05) crosses over the board from pin 36 at z 6.85 (row y 14.26) and leaves through the -X slot. The four SPI wires (pins 21, 22, 24, 25) sit at the antenna end on the +X wall, so they do not cross the board: they go round the north end of the pocket (rows y 58.5 to 61.8, z 5.95) and come down into the west corridor at x=33.65, where all six SD wires run south and rise over the shield wall gate to the pads.
- B01 to B08: each tact has its legs on the -Y and +Y faces of the pillar. The signal wire enters from the gap south of each pillar. The GND legs are chained: B05 from pin 23 to button 1, then B06 to B08 jumpers around the east side of the pillars (x=138.0, z 6.25). A tact body fills its slot, so the jumpers cannot pass through the pillars. Tact leg positions on the +-Y faces are ASSUMED. B03 and B04 (pins 26 and 27) and B05 are on the +X wall and leave straight out. B01 and B02 (pins 19 and 20) are on the -X wall at the antenna end, so they leave west, rise to z 6.85 in the west corridor (x 33.1 and 34.2), run round the north end (rows y 63.0 and 64.1) and come down east of the pocket at x 60.6 and 61.7. The two wraps are the long wires of the group (240 and 256 mm).
- V01 to V03 (USB present sense): the Amigo Pro breaks out a 5V pad (USB VBUS, per the Pimoroni board description, and a GND pad). Their position on the board is ASSUMED (west edge near the JST end, 2.54 pitch, soldered from the component side so the wire stays under the PCB at z 6.35). Check the pad names and positions on the real board before cutting wires. The divider is two 100k 0603 resistors in series, a 12 mm body under 3 mm heat shrink with three pigtails: IN (free end of R1, to 5V), GND (free end of R2) and OUT (the centre tap, 2.5 V). It sits at the Amigo end so no 5 V wire runs through the loom, only a 2.5 V line. It lies on the floor of the Amigo pocket at x 119.2, y 154.5 to 166.5 (glue or Kapton, no extra pocket is cut). V03 is the one long wire: out of the Amigo pocket through the existing JST gate at x 123.45, along y 136.0, down the east side at x 140.8 (z 2.7, above the button wires at z 1.75 and below the tongue at z 4.0), then west along y 24.42 and over the board at z 6.85 to pin 9 (pin 9 is on the -X wall in the flipped layout, the crossing row is half a pitch below the pad row). The +X wall has a comb slot at that row. 2.5 V is inside the Pico input range (3.3 V max), the divider limits the current to 25 uA at 5 V. While the USB cable is not plugged in the node sits at 0 V through R2, so the line reads low, no pull is needed. The Pico own VBUS is not connected to the Amigo 5V, because it feeds VSYS inside the Pico and bypasses the Amigo power switch.
- R01 and R02: the reed has two leads. R01 goes to GP7 (pin 10), R02 to GND (pin 13). Lead exit notches in the post end walls are at z 8.8 (the bar magnet above leaves no room over the post top at 9.45). Both wires run down the west edge of the case. The corridor between the boss at (4.8, 90) and the battery insert locator at x=9.0 is only 1.0 mm wide there, so the wires pass at x=8.6 over the top of the locator (about 3.2), at z 4.2. This is the tightest spot in the harness. R02 leaves the north end of the post, runs along the outer wall at x=3.0 (z 3.0) and joins the R01 corridor at y=102.
- Crossings (v0.4b flip): pins 1 to 20 are on the -X wall but most of the loom goes east, so nine wires (pins 6, 7, 9, 11, 12, 14, 15, 16, 17: gauge SDA and SCL, USB sense, HAT DC, CS, CLK, DIN, RST, BUSY) cross over the board at z 6.85 (wire top 7.3, 1.35 under the backer underside at 8.65, 0.3 over the pocket wall top at 7.0). Each crosses on the row half a pitch (1.27) below its pad row, so it never shares a row with a wire that leaves straight from the +X wall pad at the same y, and leaves through its own comb slot (the slots at half pitch merge into bands, the board is held by the four posts, not by the walls). Only SD 3V3 (pin 36) crosses the other way. The GND wires are picked on the side they leave from (pins 13 and 18 west, 23, 28, 33 and 38 east), so none of them crosses.
- Antenna keep-out: the Pico 2 W datasheet asks for no material in the 14 x 9 area at the antenna end (about v 42 to 51 from the USB end, y 46 to 55). No wire crosses it in this model. The five signals at that end (pins 19 and 20 on the -X wall, 21, 22 and 24 on the +X wall) go round the north end of the pocket instead, 3 to 9 mm beyond the board end. Pin 17 and pin 24 pad stubs sit on the keep-out edge by design of the board, the pin 17 wire crosses on the row 1.3 mm below it. This is a risk for Wi-Fi range: check the RSSI against a bare Pico on the bench. The pad stubs themselves are inside the area on any soldered build.
- Gauge leads (not part of the wire table, JST PH leads): lead 1 (cell PCM to plug A, 31.9 mm of the 90 mm lead, the rest coils in the coil bay) runs out of the cell insert slot, east along y 177.4 and down its own lane at x 76.8 to plug A. Lead 2 (plug B to the Amigo BAT socket, 68.2 mm path, the 200 mm jumper is long enough) leaves plug B to the west, runs down its own lane at x 79.3 and along y 144.5 under the gauge pocket, then south of the Amigo pocket (y 139) to the BAT socket. The two lanes are 2.5 mm apart in x and meet no wire (z 4.5 to 6.0, the gauge wires run at z 1.7 to 3.3).
- BOOTSEL: the button is on the component face, now toward the back. A 2.0 pin hole through the back skin at (43.2, 15.9) lines up with it, with a 4.0 boss on the inner face that stops a pin 0.4 short of the button (the board flexes onto the button when pushed). The pin pushes the button board away from the pin, so the board needs a hold-down (see decision 20 in `decisions.md`).

## 4. Diagram

Top view of the model (front half removed, looking at the cavity from the front side, X to the right, Y up, USB end of the Pico at the bottom). Orange is the harness, green is the Pico (flipped, so you look at its pad face), the other colours are the v0.3 parts.

![Harness top view](../case/png/v04/02_harness_top.png)

Pico area, top and iso:

![Pico area top](../case/png/v04/01_pico_area_top.png)
![Pico area iso](../case/png/v04/04_pico_area_iso.png)

Back view (from outside, tilted, the back skin cut away over the north half so the flipped Pico parts, the RF can, the low parts block and the posts show, the BOOTSEL pin hole is the small hole in the skin):

![Pico from the back](../case/png/v04/12_pico_back_view.png)
![Back outside, pin hole](../case/png/v04/13_back_outside_pinhole.png)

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
  SPI1 --> HAT[e-Paper HAT 9 pin]
  P36 --> HAT
  PWR[PWR TBD] -.-> HAT
  I2C --> GAUGE[MAX17048]
  P36 --> GAUGE
  SD --> SDS[microSD shield]
  P36 --> SDS
  BTN --> TACT[4 tact switches, GND chained]
  REED --> RS[reed switch, other lead GND]
  AMIGO5V[Amigo 5V pad] --> DIV[100k / 100k divider at the Amigo]
  DIV --> USBS
```

## 5. TBD and ASSUMED list

| Item | Status |
| --- | --- |
| HAT PWR GPIO (and P-FET if wanted) | TBD, no definition in docs or firmware |
| USB present sense | GP6 (pin 9), assigned, not TBD. Amigo 5V and GND pad positions ASSUMED |
| Gauge INT use in firmware | optional, GP22 reserved |
| HAT connector position and pin order | ASSUMED |
| SD shield pad positions and order | ASSUMED |
| Gauge pad order and pitch | ASSUMED |
| Gauge flip | not done, stack height (decision 17). Closed: the gauge stays unflipped |
| Gauge rotated so the plugs face the cell | done in v0.4b (decision 19). Gauge pad order after the rotation (VIN at the highest y) and the plug positions ASSUMED |
| BOOTSEL button position on the Pico | taken from the datasheet drawing, about +-0.3 mm. Button height 1.5 assumed |
| Pico hold-down against the BOOTSEL pin | not modelled, bench item |
| Wi-Fi range with wires 3 to 9 mm from the antenna end | unverified |
| SD socket size and position under the shield | ASSUMED |
| Tact leg positions | ASSUMED |
| Amigo DEVICE plug polarity | ASSUMED, verify |
| Pico castellation tolerance | pad centre on the 2.54 grid from the datasheet drawing, +-0.1 |
| Which of the three test point pads in the TP column is TP6 (USB D+/D- area) | unverified. They are on the pad face, open from the cavity with the front half off, no window needed |
