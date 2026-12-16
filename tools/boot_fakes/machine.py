# Pins and SPI for the boot gate. Levels are shared by pin number.

levels = {}
dc = 1
refreshes = []
stop = ""


class Pin:
    IN = 0
    OUT = 1
    PULL_UP = 2
    IRQ_FALLING = 4
    IRQ_RISING = 8

    def __init__(self, n, *args, **kwargs):
        self.n = n
        if n not in levels:
            levels[n] = 1
        if "value" in kwargs:
            levels[n] = kwargs["value"]

    def init(self, *args, **kwargs):
        if "value" in kwargs:
            levels[self.n] = kwargs["value"]
        return None

    def value(self, level=None):
        global dc
        if level is None:
            return levels.get(self.n, 1)
        levels[self.n] = level
        if self.n == 8:
            dc = level
        return level

    def irq(self, *args, **kwargs):
        return None

    def on(self):
        self.value(1)

    def off(self):
        self.value(0)


class SPI:
    def __init__(self, *args, **kwargs):
        return None

    def init(self, *args, **kwargs):
        return None

    def write(self, buf):
        global stop
        if dc == 0 and len(buf) == 1 and buf[0] == 0x12:
            refreshes.append(1)
            if len(refreshes) == 1:
                levels[15] = 0
            if len(refreshes) >= 2:
                stop = "refresh"
                raise SystemExit
        return None

    def read(self, n, write=0):
        return bytes(n)

    def readinto(self, buf):
        return len(buf)

    def write_readinto(self, wbuf, rbuf):
        return None


class I2C:
    def __init__(self, *args, **kwargs):
        return None

    def readfrom_mem(self, addr, reg, n):
        return bytes(n)


class ADC:
    def __init__(self, pin):
        return None

    def read_u16(self):
        return 0


def reset():
    raise SystemExit


def lightsleep(ms):
    return None


def unique_id():
    return b"\x00" * 8


def freq(hz=None):
    return 150000000
