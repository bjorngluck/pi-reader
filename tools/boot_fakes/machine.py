# Pins and SPI for the boot gate. Levels are shared by pin number.
# steps is the press after each refresh: the pin falls once the draw has
# sampled the previous level, so the reader sees one new press.

levels = {}
dc = 1
refreshes = []
stop = ""
steps = ()
waits = 0
PINS = {"next": 15, "prev": 14, "menu": 20, "home": 21}
BTNS = (14, 15, 20, 21)


def _release():
    for pin in BTNS:
        levels[pin] = 1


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
        global stop, waits
        if dc == 0 and len(buf) == 1 and buf[0] == 0x12:
            refreshes.append(1)
            waits = 0
            _release()
            if len(refreshes) > len(steps):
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


def tick(ms):
    global waits
    if not refreshes or ms != 20:
        return
    waits += 1
    if waits == 2 and len(refreshes) <= len(steps):
        _release()
        levels[PINS[steps[len(refreshes) - 1]]] = 0


def reset():
    raise SystemExit


def lightsleep(ms):
    return None


def unique_id():
    return b"\x00" * 8


def freq(hz=None):
    return 150000000
