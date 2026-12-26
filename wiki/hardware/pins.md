# Pins

Buttons are inputs with pull-ups, the other lead to ground. Level 0 is pressed. Reed level 0 is closed.

| Function | Pin |
|----------|-----|
| Reed | GP7 |
| Previous | GP14 |
| Next | GP15 |
| Menu | GP20 |
| Home | GP21 |
| USB present | GP6, no pull. High means USB is present |
| Panel SPI1 | CLK GP10, DIN GP11, CS GP9, DC GP8, RST GP12, BUSY GP13 |
| EPD power | GP1, EPD_PWR, active high. High is on |
| SD SPI0 | CLK GP18, MOSI GP19, MISO GP16, CS GP17 |
| Gauge I2C0 | address 0x36, SDA GP4, SCL GP5 |

Next is GP15, physical pin 20.

The full pad map is in [docs/wiring_pico.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/wiring_pico.md). The firmware contract is [docs/CONVENTIONS.md](https://github.com/bjorngluck/pi-reader/blob/main/docs/CONVENTIONS.md).
