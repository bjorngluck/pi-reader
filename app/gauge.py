# MAX17048 on I2C0 address 0x36. If it is missing, voltage is VSYS from ADC3.
# ADC3 is the VSYS/3 divider, so the pin volts are scaled by 3.

import board

REG_VCELL = 0x02
REG_SOC = 0x04


def vsys_volts(raw):
    return raw * 3.3 * 3 / 65535


def read(hw):
    vsys = vsys_volts(hw.vsys_raw())
    if board.GAUGE_ADDR not in hw.i2c_scan():
        return {"voltage": vsys, "percent": None, "source": "vsys"}
    raw_v = hw.i2c_read(board.GAUGE_ADDR, REG_VCELL, 2)
    raw_s = hw.i2c_read(board.GAUGE_ADDR, REG_SOC, 2)
    vcell = ((raw_v[0] << 8) | raw_v[1]) * 78.125 / 1000000.0
    percent = ((raw_s[0] << 8) | raw_s[1]) / 256.0
    return {"voltage": vcell, "percent": percent, "source": "max17048", "vsys": vsys}


def low(hw, threshold):
    return read(hw)["voltage"] < threshold
