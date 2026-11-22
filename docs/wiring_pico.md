# Pi Reader Pico 2 W wiring (v0.4p)

Read-only map of which Pico pad goes to which part. Pin numbers are the official Pico 2 W datasheet pins 1 to 40. GPIO names are GPxx.

In the case the Pico is flipped (parts face the clear back, wires are soldered on the pad face). The picture and the tables still use the official pinout view (USB at the top, pin 1 at the top left) so the pad numbers match the datasheet.

Picture: `case/png/30_pico_pinmap.png`

Wire cards, one picture per part:

- `case/png/31_wire_hat.png`  e-ink HAT, H01 to H09
- `case/png/32_wire_sd.png`  SD shield, S01 to S06
- `case/png/33_wire_buttons.png`  tact switches, B01 to B08
- `case/png/34_wire_gauge.png`  MAX17048, G01 to G05
- `case/png/35_wire_power.png`  cell, Amigo and USB sense: L01 to L04, P02, P03, V01 to V03
- `case/png/36_wire_reed.png`  reed switch, R01 and R02
- `case/png/37_wire_3v3.png`  3V3 trunk and splice: P01, H01, H09, G01, S05


Sources: `case/pi_reader_case.scad` section 13 (harness), `docs/harness.md` section 2 and 3, `docs/hardware-design.md` section 7, and the firmware pin map in the firmware docs (`architecture.md` section 3). The seed firmware tree is a placeholder and has no pins.py. Official pin numbers were checked against the Raspberry Pi Pico 2 W pinout (RP-008305) and datasheet (RP-008304).

HAT cable colours are the standard Waveshare 8 wire colours. The docs mark them ASSUMED, so check the real cable with a meter before soldering. Amigo DEVICE plug polarity is also ASSUMED.

The HAT and the SD shield use separate SPI buses: HAT on SPI1, SD on SPI0. The gauge uses I2C0. That matches the docs.

Keep the cell unplugged while wiring. First charge supervised, on a non-flammable surface.

## Buses and power chain

- Cell (protected 1S LiPo) to gauge plug A (L01, L02). Gauge plug B to Amigo BAT (L03, L04). Amigo DEVICE out to Pico VSYS and GND. The Pico is not wired straight to the cell.
- Pico 3V3(OUT) pin 36 feeds a splice node, which feeds HAT VCC, HAT PWR, gauge VIN and SD 3V3.
- No P-FET or other power switch is in the v0.4p harness.

## 1. Waveshare 7.5in e-ink HAT (Rev2.3), SPI1

Stock 8 wire cable, plug stays on the HAT, Pico end soldered to the pads. H09 (PWR) is a separate 30 AWG wire, not in the 8 wire cable.

| HAT pin | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| VCC | H01, grey | 36 | 3V3(OUT) | pad shared with P01 | from docs |
| GND | H02, brown | 28 | GND | | from docs |
| DIN (MOSI) | H03, blue | 15 | GP11 | SPI1 TX | from docs and firmware |
| CLK (SCK) | H04, yellow | 14 | GP10 | SPI1 SCK | from docs and firmware |
| CS | H05, orange | 12 | GP9 | SPI1 CSn | from docs and firmware |
| DC | H06, green | 11 | GP8 | GPIO | from docs and firmware |
| RST | H07, white | 16 | GP12 | GPIO | from docs and firmware |
| BUSY | H08, purple | 17 | GP13 | GPIO | from docs and firmware |
| PWR (pad 9) | H09, red | 3V3 node, not a GPIO | none | always on in this harness | from docs: GPIO not assigned |

SPI1 group is valid: GP10 SCK, GP11 MOSI, GP9 CS.

## 2. D1 mini SD shield, SPI0

N row west to east on the shield: 3V3, D8, D7, D6, D5, D0, A0, RST. Used pads: D5 SCK, D6 MISO, D7 MOSI, D8 CS, 3V3. GND is on the S row. D0, A0 and RST are unused.

| SD pad | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| D5 (CLK / SCK) | S01, yellow | 24 | GP18 | SPI0 SCK | from docs and firmware |
| D6 (MISO) | S02, green | 21 | GP16 | SPI0 RX | from docs and firmware |
| D7 (MOSI) | S03, blue | 25 | GP19 | SPI0 TX | from docs and firmware |
| D8 (CS) | S04, orange | 22 | GP17 | SPI0 CSn | from docs and firmware |
| 3V3 | S05, red | 3V3 node (from pin 36) | none | 28 AWG | from docs |
| GND (S row) | S06, black | 23 | GND | SD only | from docs |

SPI0 group is valid: GP16 MISO, GP19 MOSI, GP18 SCK, GP17 CS. These are also the Pico default SPI0 pins.

## 3. Four tact switches

Active low, Pico internal pull-ups. The other leg of each switch goes to GND. B05 is the GND trunk from the Pico. B06, B07 and B08 are GND jumpers between the switches, not Pico pads.

| Switch | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| Button 1 prev, signal | B01, blue | 19 | GP14 | | from docs and firmware |
| Button 2 next, signal | B02, green | 20 | GP15 | | from docs and firmware |
| Button 3 menu, signal | B03, yellow | 26 | GP20 | | from docs and firmware |
| Button 4 back, signal | B04, orange | 27 | GP21 | | from docs and firmware |
| Button 1 GND leg | B05, black | 18 | GND | moved from 23 on 2026-11-22, next to pins 19 and 20 | from docs |
| Button 2 GND | B06, black | (jumper from button 1) | none | | from docs |
| Button 3 GND | B07, black | (jumper from button 2) | none | | from docs |
| Button 4 GND | B08, black | (jumper from button 3) | none | | from docs |

## 4. Adafruit MAX17048 gauge, I2C0, address 0x36

I2C0 group is valid: GP4 SDA, GP5 SCL (Pico default I2C0 pins). INT is reserved in the docs. The firmware does not read it yet. The board has a 10k pull-up on INT.

| Gauge pad | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| VIN | G01, red | 3V3 node (from pin 36) | none | | from docs |
| GND | G02, black | 33 | AGND | official name is AGND, used as gauge ground | from docs |
| SCL | G03, yellow | 7 | GP5 | I2C0 SCL | from docs and firmware |
| SDA (SDI) | G04, green | 6 | GP4 | I2C0 SDA | from docs and firmware |
| INT | G05, white | 29 | GP22 | optional | from docs (reserved, not used in firmware yet) |

The cell and Amigo battery leads (L01 to L04) go to the gauge JST PH plugs, not to the Pico.

## 5. Pimoroni LiPo Amigo Pro

Power into the Pico, plus a USB-present sense. The Amigo PWR button is a mechanical button on the Amigo, not a Pico pin. No SW, CH or ON pin is wired to the Pico in the docs or the harness.

| Amigo pad | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| DEVICE plug, pin + | P02, red | 39 | VSYS | polarity ASSUMED, check with a meter | from docs |
| DEVICE plug, pin - | P03, black | 38 | GND | polarity ASSUMED | from docs |
| 5V pad (USB VBUS) | V01, pink | none | none | into the 100k / 100k divider at the Amigo, not 5 V on the Pico | from docs |
| GND pad | V02, black | none | none | divider ground, stays at the Amigo | from docs |
| Divider centre tap (2.5 V) | V03, grey | 9 | GP6 | USB present sense | from docs and firmware |

P01 (red) is the 3V3 trunk from Pico pin 36 to the 3V3 splice node, 26 AWG.

## 6. Reed switch (cover)

| Reed lead | Wire | Pico pin | GPIO | Notes | Status |
| --- | --- | --- | --- | --- | --- |
| South end | R01, green | 10 | GP7 | internal pull-up, closed = cover on = GP7 low | from docs and firmware |
| North end | R02, black | 13 | GND | | from docs |

## 7. Not assigned yet

These have no GPIO in the docs or firmware. They are not wired to a Pico pin in v0.4p.

| Function | Current wiring | Proposal (not assigned, not in the model) |
| --- | --- | --- |
| HAT PWR (Rev2.3 pad 9) | H09 to the 3V3 node, so the panel enable is always on | GP0, pin 1, if you later want the Pico to switch PWR |
| SD (or HAT) P-FET power switch | none, decision 33: no switch in the design | GP1, pin 2, if a P-FET is added later |

Both proposals are free GPIOs, not used by the wireless chip, and are not SPI or I2C pins already taken. Do not solder them unless you decide to add that function.

## 8. Pin check

No GPIO is used twice. Shared pads are intentional:

- Pin 36 3V3(OUT): P01 and H01, and through the splice node G01, S05 and H09.
- Pin 23 GND: S06 (SD). Pin 18 GND: B05 (buttons), moved from 23 on 2026-11-22.

Wireless chip pins GP23, GP24, GP25 and GP29 are not used. They are not on the 40-pin header.

GND in the harness: pins 13 (reed), 18 (buttons), 23 (SD), 28 (HAT), 33 (gauge, official name AGND), 38 (Amigo).

Free header GPIOs: GP0 (pin 1), GP1 (pin 2), GP2 (pin 4), GP3 (pin 5), GP26 (pin 31, ADC0), GP27 (pin 32, ADC1), GP28 (pin 34, ADC2). Also unused: RUN (30), ADC_VREF (35), 3V3_EN (37), VBUS (40), and GND pins 3, 8 and 18.

All assigned SPI and I2C pins sit on valid RP2350 function pins, checked against the official Pico 2 W pinout.

## 9. Wire code list

One line per wire. Grab a wire by its code, this is where each end goes. Colours marked (assumed) are the standard Waveshare cable colours, or plug polarity that has not been checked on the real part. Check those with a meter before soldering.

H01  grey (assumed): HAT VCC to Pico pin 36 (3V3)
H02  brown (assumed): HAT GND to Pico pin 28 (GND)
H03  blue (assumed): HAT DIN to Pico pin 15 (GP11)
H04  yellow (assumed): HAT CLK to Pico pin 14 (GP10)
H05  orange (assumed): HAT CS to Pico pin 12 (GP9)
H06  green (assumed): HAT DC to Pico pin 11 (GP8)
H07  white (assumed): HAT RST to Pico pin 16 (GP12)
H08  purple (assumed): HAT BUSY to Pico pin 17 (GP13)
H09  red: HAT PWR to 3V3 node

S01  yellow: SD D5 (CLK) to Pico pin 24 (GP18)
S02  green: SD D6 (MISO) to Pico pin 21 (GP16)
S03  blue: SD D7 (MOSI) to Pico pin 25 (GP19)
S04  orange: SD D8 (CS) to Pico pin 22 (GP17)
S05  red: SD 3V3 to 3V3 node (from Pico pin 36)
S06  black: SD GND to Pico pin 23 (GND)

B01  blue: button 1 prev to Pico pin 19 (GP14)
B02  green: button 2 next to Pico pin 20 (GP15)
B03  yellow: button 3 menu to Pico pin 26 (GP20)
B04  orange: button 4 back to Pico pin 27 (GP21)
B05  black: button 1 GND to Pico pin 18 (GND)
B06  black: button 1 GND to button 2 GND
B07  black: button 2 GND to button 3 GND
B08  black: button 3 GND to button 4 GND

G01  red: gauge VIN to 3V3 node (from Pico pin 36)
G02  black: gauge GND to Pico pin 33 (AGND)
G03  yellow: gauge SCL to Pico pin 7 (GP5)
G04  green: gauge SDA to Pico pin 6 (GP4)
G05  white: gauge INT to Pico pin 29 (GP22)

P01  red: Pico pin 36 (3V3) to 3V3 node
P02  red (assumed): Amigo DEVICE + to Pico pin 39 (VSYS)
P03  black (assumed): Amigo DEVICE - to Pico pin 38 (GND)

V01  pink: Amigo 5V pad to divider IN
V02  black: divider GND to Amigo GND pad
V03  grey: divider OUT to Pico pin 9 (GP6)

R01  green: reed south end to Pico pin 10 (GP7)
R02  black: reed north end to Pico pin 13 (GND)

L01  red (assumed): cell + to gauge plug A +
L02  black (assumed): cell - to gauge plug A -
L03  red (assumed): gauge plug B + to Amigo BAT +
L04  black (assumed): gauge plug B - to Amigo BAT -
