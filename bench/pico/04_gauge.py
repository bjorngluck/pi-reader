# MAX17048 on I2C0 SDA GP4, SCL GP5, address 0x36.
# Prints VCELL, SOC, and CRATE next to VSYS.
# On Pico 2 W, GPIO29 is the VSYS/3 divider and is shared with the wireless
# SPI. Drive GP25 high so the radio releases GPIO29, read ADC(29), then
# restore GP25. VSYS volts are raw * 3 * 3.3 / 65535.

import time
from machine import ADC, I2C, Pin

ADDR = 0x36
REG_VCELL = 0x02
REG_SOC = 0x04
REG_CRATE = 0x16
REG_VERSION = 0x08

SDA = 4
SCL = 5


def s16(value):
    if value & 0x8000:
        return value - 65536
    return value


def read16(i2c, reg):
    raw = i2c.readfrom_mem(ADDR, reg, 2)
    return (raw[0] << 8) | raw[1]


def vsys_volts():
    # GP25 high releases GPIO29 from the wireless SPI. Restore the level after.
    pin = Pin(25)
    level = pin.value()
    pin.init(mode=Pin.OUT, value=1)
    try:
        raw = ADC(29).read_u16()
    finally:
        pin.init(mode=Pin.OUT, value=level)
    return raw * 3 * 3.3 / 65535, raw


def main():
    i2c = I2C(0, sda=Pin(SDA), scl=Pin(SCL), freq=100000)
    found = i2c.scan()
    print("i2c", " ".join("0x%02x" % a for a in found) or "(none)")
    vsys, raw = vsys_volts()
    print("VSYS_V %.3f adc3 %d" % (vsys, raw))
    if ADDR not in found:
        print("MAX17048 not found at 0x36")
        return
    version = read16(i2c, REG_VERSION)
    print("VERSION 0x%04x" % version)
    for _ in range(5):
        vcell = read16(i2c, REG_VCELL) * 78.125 / 1000000
        soc = read16(i2c, REG_SOC) / 256.0
        crate = s16(read16(i2c, REG_CRATE)) * 0.208
        vsys, raw = vsys_volts()
        print("VCELL_V %.3f SOC_PCT %.2f CRATE_PCT_PER_H %.2f VSYS_V %.3f" % (
            vcell, soc, crate, vsys))
        time.sleep_ms(1000)


main()
