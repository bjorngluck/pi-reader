# Pi Reader bill of materials v0.3 (v0.4 draft changes marked)

Date: 2026-11-01 (v0.4 draft notes 2026-11-02, untested, do not print until the bench passes). Quantities are for one reader. "Link" is an earlier project candidate from the project URL list, not re-checked for stock or price today. Parts with no link have no source recorded in the project yet.

## Electronics

| Qty | Part | Key dimensions and notes | Link |
| --- | --- | --- | --- |
| 1 | Waveshare 7.5in e-Paper HAT, V2, 800 x 480, 1-bit | glass 111.3 x 170.8 x 1.45, active 97.92 x 163.2, driver HAT 65 x 30.5 with FPC. Partial refresh needs a panel sold after 2023-10-24 | none recorded (Waveshare e-Paper driver library is used, see `bench/README.md`) |
| 1 | Raspberry Pi Pico 2 W, bare board, no headers (v0.4 draft) | 21 x 51 x 1.0 PCB, about 3 mm of parts including the RF can, castellated pads, USB micro-B, BOOTSEL. Mounted flipped (parts toward the clear back). Order from DIYElectronics, PC2SC. Wires are soldered flat on the pad face from the cavity side | https://www.pishop.co.za/store/raspberry-pi-pico-2-w (v0.3 candidate, check the DIYElectronics listing for the bare board) |
| 1 | LiPo Amigo Pro (USB-C LiPo/Li-ion charger) | 23 x 35, BAT and DEVICE JST sockets, PWR button, component side down in the case | https://www.pishop.co.za/store/lipo-amigo-pro-lipoliion-battery-charger |
| 1 | Adafruit MAX17048 fuel gauge (STEMMA JST PH) | 20.26 x 25.53 x 7.18, I2C 0x36, two JST PH plugs, in line between the cell and the Amigo | https://www.pishop.co.za/store/adafruit-max17048-lipoly--liion-fuel-gauge-and-battery-monitor---stemma-jst-ph |
| 1 | LiPo cell 3.7 V 2800 mAh with protection (PCM) | 80.41 x 56.23 x 5.05, PCM and leads on a short edge | none recorded |
| 1 | JST PH 2-pin jumper cable, about 200 mm | gauge plug B to the Amigo BAT socket (path about 68 mm after the gauge rotation) | https://www.pishop.co.za/store/jst-ph-2-pin-jumper-cable---200mm-longopposite-direction |
| 1 | microSD shield (D1 mini style, 3V3, SPI) | 26.2 x 27.9 on the left edge, slot centre y=38 | none recorded |
| 4 | Tactile switch 6 x 6 x 5 mm, 2 pin | plunger top z=10.7 in the case, 5-pack gives a spare | https://www.pishop.co.za/store/micro-tactile-push-button-switch-6x6x5mm-2p-5-pack (alt: https://www.pishop.co.za/store/micro-tactile-switch-6x6-pack-of-5) |
| 1 | Reed switch MKA14103 | glass body in a 16.5 x 2.6 x 2.4 pocket, 1 x 4 lead channels | none recorded |
| 1 | microSD card, 16 GB or more | 16 GB holds about 400 books | none recorded |
| 2 | Resistor 100k, 0603 or 0805 | USB sense divider (v0.4 draft), series pair under 3 mm heat shrink, 12 mm body | none recorded |
| 1 | Foam strip, closed cell, about 1 mm thick, 20 x 10 mm | hold-down for the Pico under the backer against the BOOTSEL pin (v0.4b draft, bench item, thickness to be checked) | none recorded |
| 1 | Silicone hookup wire, 30 AWG (signals, about 4.6 m total for the harness) and 26 AWG (power, about 0.5 m), 28 AWG for the SD 3V3 wire, heat shrink | v0.4: 36 wires, cut lengths in `harness.md` (routed + 15 mm slack). 7 colours suggested. A short 2 pin Amigo DEVICE plug lead is needed on the Amigo end (polarity ASSUMED, check) | none recorded |

## Magnets and fasteners

| Qty | Part | Notes |
| --- | --- | --- |
| 8 | Bar magnet 19 x 4.5 x 1.65 mm | 4 in the reader (2 in the bezel lugs at x=6.9, 2 under the spine at x=133.5), 4 in the cover (cover not modelled yet). Pocket 19.4 x 4.9 x 1.85. Check polarity |
| 5 | M2 heat-set insert, 3.2 mm hole x 6.5 deep | one per boss |
| 5 | M2 x 6 screw | recommended 6.2, M2 x 6 fits with the counterbore |
| 1 | CA glue or PETG-safe adhesive | spine plate on the front |

## Filament

| Material | Use | Parts |
| --- | --- | --- |
| Clear PETG | shell | back, front |
| Black PETG | bezel and mechanics | bezel, backer, spine plate, cap bodies |
| White PETG | cap symbols (assumed, white TPU is the alternative) | cap symbols |
| Black TPU 95A | cushion | screen pad |
| White TPU 95A | only for the optional one-piece strip (`btn_style = "strip"`) | not used by default |
| PETG, any colour | insert | battery insert |

Printer assumptions: 0.4 mm nozzle, 0.2 mm layers (caps 0.1). Temperatures follow the spool.
