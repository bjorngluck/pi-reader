# Hardware stand-in for the unix-port gate. No large buffers.

class Pin:
    IN = 0
    OUT = 1
    PULL_UP = 2
    IRQ_FALLING = 4
    IRQ_RISING = 8

    def __init__(self, *args, **kwargs):
        self._value = 1

    def init(self, *args, **kwargs):
        return None

    def value(self, level=None):
        if level is None:
            return self._value
        self._value = level
        return level

    def irq(self, *args, **kwargs):
        return None

    def on(self):
        self._value = 1

    def off(self):
        self._value = 0


class SPI:
    def __init__(self, *args, **kwargs):
        return None

    def init(self, *args, **kwargs):
        return None

    def write(self, buf):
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


class WDT:
    def __init__(self, id=0, timeout=8000):
        self.timeout = timeout

    def feed(self):
        return None


def reset():
    raise SystemExit(0)


def lightsleep(ms):
    return None


def unique_id():
    return b"\x00" * 8


def freq(hz=None):
    return 150000000
