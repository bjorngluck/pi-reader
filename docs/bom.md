# Pi Reader bill of materials v0.3 (v0.4b, v0.4c and v0.4d draft changes marked)

Date: 2026-11-01 (v0.4b and v0.4c draft notes 2026-11-02, v0.4d 2026-11-03, untested, DRAFT, do not print until the bench passes). v0.4d changes no part except the length and making of the two battery leads: the gauge moved to the south band, so the cell lead is 208.0 mm routed (223 mm cut) and has to be made to length, lead (b) is 131.4 / 132.1 mm routed. v0.4c changes only the case (flat one piece front, tray and lid, 138.7 x 181 x 14.0 mm) and the lengths of a few wires, no electronics part is added or removed. The spine plate (and its glue) is gone from the list. Quantities are for one reader. "Link" is an earlier project candidate from the project URL list, not re-checked for stock or price today. Parts with no link have no source recorded in the project yet.

## Electronics

| Qty | Part | Key dimensions and notes | Link |
| --- | --- | --- | --- |
| 1 | Waveshare 7.5in e-Paper HAT, V2, 800 x 480, 1-bit | glass 111.3 x 170.8 x 1.45, active 97.92 x 163.2, driver HAT 65 x 30.5 with FPC. Partial refresh needs a panel sold after 2023-10-24 | none recorded (Waveshare e-Paper driver library is used, see `bench/README.md`) |
| 1 | Waveshare 8 pin HAT cable, 20 cm (stock, supplied with the HAT) | v0.4b: reuse the stock cable, no new part. Plug stays at the HAT, the other end is cut to length (routed + 20 mm service loop, longest cut 135.8 mm, unchanged in v0.4c) and soldered direct to the bare Pico pads as one bundle. No dupont, no header at the Pico. H09 (PWR) is a separate 30 AWG wire | supplied with the HAT |
| 1 | Raspberry Pi Pico 2 W, bare board, no headers (v0.4 draft) | 21 x 51 x 1.0 PCB, about 3 mm of parts including the RF can, castellated pads, USB micro-B (no opening in the v0.4b and v0.4c case, flash with the lid off), BOOTSEL (2.0 pin hole in the back). Mounted flipped (parts toward the clear back). Order from DIYElectronics, PC2SC. Wires are soldered flat on the pad face from the cavity side | https://www.pishop.co.za/store/raspberry-pi-pico-2-w (v0.3 candidate, check the DIYElectronics listing for the bare board) |
| 1 | LiPo Amigo Pro (USB-C LiPo/Li-ion charger) | 23 x 35, BAT and DEVICE JST sockets, PWR button, component side down in the case | https://www.pishop.co.za/store/lipo-amigo-pro-lipoliion-battery-charger |
| 1 | Adafruit MAX17048 fuel gauge (STEMMA JST PH) | 20.26 x 25.53 x 7.18, I2C 0x36, two JST PH plugs, in line between the cell and the Amigo | https://www.pishop.co.za/store/adafruit-max17048-lipoly--liion-fuel-gauge-and-battery-monitor---stemma-jst-ph |
| 1 | LiPo cell 3.7 V 2800 mAh with protection (PCM) | 80.41 x 56.23 x 5.05, PCM and leads on a short edge | none recorded |
| 2 | Battery power path leads, JST PH2.0 2 pin at both ends, 24 AWG or heavier silicone, red and black (v0.4d lengths) | (a) cell to the gauge BAT-in plug: 208.0 mm routed, cut 223.0 mm per wire (v0.4c 30.3 mm, the cell supplied 90 mm lead is too short, make the lead from new wire and re-crimp a PH2.0 plug at the cell end, one wire at a time). (b) gauge BAT-out plug to the Amigo BAT socket: 131.4 / 132.1 mm routed, cut 146.4 / 147.1 mm (v0.4c 77.7 / 76.2). Lengths in `harness.md` section 3c. Wire for the leads: about 1.0 m of 24 AWG (2 x 223 + 146.4 + 147.1 = 740 mm cut) | see sourcing below |
| 1 | microSD shield (D1 mini style, 3V3, SPI) | 26.2 x 27.9, INTERNAL north of the Pico (x 31.8 to 58, y 63.5 to 91.4), flipped, card exits toward -X with 2 mm finger slack, no wall slot (v0.4b). Pad edge and order ASSUMED | none recorded |
| 4 | Tactile switch 6 x 6 x 5 mm, 2 pin | plunger top z=11.7 in the v0.4c case (10.7 in v0.4b), 5-pack gives a spare | https://www.pishop.co.za/store/micro-tactile-push-button-switch-6x6x5mm-2p-5-pack (alt: https://www.pishop.co.za/store/micro-tactile-switch-6x6-pack-of-5) |
| 1 | Reed switch MKA14103 | glass body in a 16.5 x 2.6 x 2.4 pocket, 1 x 4 lead channels | none recorded |
| 1 | microSD card, 16 GB or more | 16 GB holds about 400 books | none recorded |
| 2 | Resistor 100k, 0603 or 0805 | USB sense divider (v0.4 draft), series pair under 3 mm heat shrink, 12 mm body | none recorded |
| 1 | Foam strip, closed cell, about 1 mm thick, 20 x 10 mm | hold-down for the Pico under the backer against the BOOTSEL pin (v0.4b draft, bench item, thickness to be checked) | none recorded |
| 1 | Silicone hookup wire, 30 AWG (signals, about 3.2 m for the harness, the stock HAT cable wires are not counted), 26 AWG (power, about 0.5 m), 28 AWG for the SD 3V3 wire, 24 AWG red and black for the leads (about 0.75 m cut in total, buy 1 m), heat shrink | v0.4d: 40 wires, 4012.8 mm routed, 4652.8 mm cut (v0.4c: 4354.5 / 4994.5, v0.4b: 40 wires, 4437.7 / 5077.7, v0.4: 36 wires, 4620.3 / 5160.3), cut lengths in `harness.md` (routed + 15 mm slack, HAT cable wires + 20 mm loop). 7 colours suggested. A short 2 pin Amigo DEVICE plug lead is needed on the Amigo end (polarity ASSUMED, check) | none recorded |

## Battery power path leads, sourcing (v0.4b, lengths updated for v0.4d)

PiShop first. PiShop has no single ended PH2.0 2 pin pigtail and no PH2.0 housing or crimp kit that I found (its connector results are XH2.54 kits and PH jumper cables). So Björn makes the leads himself (two, or four wires: v0.4d lead (a) is 223 mm cut and lead (b) 146 to 147 mm cut). Prices and stock below are from search results opened today (2026-11-02), not re-checked on the product pages (the PiShop page itself returned an error when fetched).

- [JST-PH 2-pin Jumper Cable, 200 mm, A-A, red/black (PiShop)](https://www.pishop.co.za/store/jst-ph-2-pin-jumper-cable---200mm-longopposite-direction), R10.90, stock not confirmed (it showed out of stock earlier), wire gauge not stated. Nominally 200 mm long. In v0.4d it is too short for lead (a) (223 mm cut) and only just long enough for lead (b) (146.4 / 147.1 mm cut), whose plug ends are PH2.0 at both ends, so it can serve lead (b) by cutting to length and re-terminating one end, if Björn does not want to crimp. Lead (a) has to be made from new wire.
- [JST 2P Female Connectors Housing Plug PH2.0, 10 pack (Netram, not PiShop)](https://www.netram.co.za/connectors/11000-jst-2p-female-connectors-housing-plug-ph20-10-pack.html), R15.00, in stock. Housings only, the crimp terminals are sold separately. Only available elsewhere than PiShop.
- [JST-PH 2.0 female pigtail, 24 AWG silicone, 55 mm (Goblin Hobbies, not PiShop)](https://goblinhobbies.co.za/jst-ph-2-0-powerwhoop-power-cable-pigtail.html), R20, in stock. 55 mm is far too short for both v0.4d leads (223 mm and 146 mm cut), it would only give a plug end to crimp onto new wire. Only available elsewhere than PiShop.

Fit note: PH2.0 crimp terminals are usually specified for 26 to 28 AWG (one listing says 28 to 26 AWG). A 24 AWG silicone wire may not fit those terminals, so check the terminal data sheet before buying wire. If it does not fit, use 26 AWG silicone for the two leads (the current is small, the cell is 2800 mAh and the load is a few hundred mA at most, but this has not been calculated for the build) and say so in `harness.md`. This is a gap against the 24 AWG or heavier request and is not resolved here.

Battery safety: the cell is a protected 1S LiPo. Charge only between 0 and 45 C. Never charge unattended. Keep the cell unplugged while wiring, check polarity of every PH2.0 plug (cell, gauge BAT-in, gauge BAT-out, Amigo BAT) with a meter before the first connection, and never short the leads while cutting or re-terminating (one wire at a time, insulate each cut end).

## Magnets and fasteners

| Qty | Part | Notes |
| --- | --- | --- |
| 8 | Bar magnet 19 x 4.5 x 1.65 mm | 4 in the reader (2 in the bezel lugs at x=9.15, black ears under the clear lid in v0.4d, 2 in the lid pads under the spine at x=133.5), 4 in the cover (cover not modelled yet). Pocket 19.4 x 4.9 x 1.85. Check polarity |
| 5 | M2 heat-set insert, 3.2 mm hole x 6.5 deep | one per boss, pressed into the lid bosses from below (the hole is open at the lid post end, z 4.0) |
| 5 | M2 x 6 screw | recommended 6.2, M2 x 6 fits with the counterbore. The screws enter from the outside of the tray (the printed bed face), through the 4.0 mm boss stub, into the insert in the lid |

## Filament

| Material | Use | Parts |
| --- | --- | --- |
| Clear PETG | shell | back (tray), front (lid) |
| Black PETG | bezel and mechanics | bezel, backer, cap bodies |
| White PETG | cap symbols (assumed, white TPU is the alternative) | cap symbols |
| Black TPU 95A | cushion | screen pad |
| White TPU 95A | only for the optional one-piece strip (`btn_style = "strip"`) | not used by default |
| PETG, any colour | insert | battery insert |

Printer assumptions: 0.4 mm nozzle, 0.2 mm layers (caps 0.1). Temperatures follow the spool.
