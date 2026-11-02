# Pins and hardware access for the Pico 2 W reader.
# Host tests bind a FakeHardware. The device binds PicoHardware.
# Nothing in this module imports machine until a Pico method runs.

PINS = {
    "clk": 10,
    "din": 11,
    "panel_cs": 9,
    "panel_dc": 8,
    "panel_rst": 12,
    "panel_busy": 13,
    "sd_clk": 18,
    "sd_mosi": 19,
    "sd_miso": 16,
    "sd_cs": 17,
    "prev": 14,
    "next": 15,
    "menu": 20,
    "back": 21,
    "reed": 7,
    "usb_present": 6,
    "sda": 4,
    "scl": 5,
}

# GP6, input, no pull. A 100k/100k divider off USB 5V. High means USB is present.
USB_PRESENT = PINS["usb_present"]

GAUGE_ADDR = 0x36
VSYS_ADC = 3

BUTTONS = ("prev", "next", "menu", "back")
WAKE_NAMES = BUTTONS + ("reed", "usb_present")
# Reed and USB present wake on either edge. Buttons wake on press (falling).
EDGE_WAKE = ("reed", "usb_present")


def app_dir():
    """Directory that holds these modules. '/' on the Pico when they live at the root."""
    path = __file__
    slash = path.rfind("/")
    if slash < 0:
        return "."
    if slash == 0:
        return "/"
    return path[:slash]


class FakeHardware:
    """CPython stand-in. Pin value 0 is pressed (pull-up to ground). Busy idles high."""

    def __init__(self, sd_root, app_directory=None):
        self.fake = True
        self.once = True
        self.sd_root = sd_root
        self.app_dir = app_dir() if app_directory is None else app_directory
        self.pins = {}
        for name in (
            "panel_cs", "panel_dc", "panel_rst", "panel_busy",
            "prev", "next", "menu", "back", "reed", "sd_cs",
        ):
            self.pins[name] = 1
        self.pins["panel_dc"] = 0
        # No USB until a test says so. High means the 5V divider is up.
        self.pins["usb_present"] = 0
        self.log = []
        self.i2c_present = False
        self.i2c_mem = {}
        self.vsys = 27000
        self._epoch = 1700000000
        self._ticks = 0
        self.slept = 0
        self._wake = None
        self.reset_requested = False
        self.panel_mode = None
        self.panel_awake = False
        self.last_image = None
        self.last_kind = None

    def pin_value(self, name, value=None):
        if value is None:
            return self.pins[name]
        self.pins[name] = 1 if value else 0
        return self.pins[name]

    def spi_write(self, bus, data):
        if bus == "panel":
            self.log.append((self.pins["panel_dc"], bytes(data)))

    def i2c_scan(self):
        if self.i2c_present:
            return [GAUGE_ADDR]
        return []

    def i2c_read(self, addr, reg, n):
        return self.i2c_mem.get((addr, reg), bytes(n))

    def vsys_raw(self):
        return self.vsys

    def sleep_ms(self, ms):
        self._ticks += ms

    def ticks_ms(self):
        self._ticks += 1
        return self._ticks

    def epoch(self):
        self._epoch += 1
        return self._epoch

    def set_wake(self, name):
        self._wake = name

    def take_wake(self):
        name = self._wake
        self._wake = None
        return name

    def arm_and_sleep(self, timeout_ms):
        self.slept += 1

    def reset(self):
        self.reset_requested = True

    def mount_sd(self):
        return


class PicoHardware:
    """Real Pico 2 W pins. machine is imported on first use."""

    def __init__(self):
        self.fake = False
        self.once = False
        self.sd_root = "/sd"
        self.app_dir = app_dir()
        self._pins = None
        self._spi = None
        self._i2c = None
        self._wake = None
        self.reset_requested = False
        self.panel_mode = None
        self.panel_awake = False
        self.last_image = None
        self.last_kind = None

    def _ensure(self):
        if self._pins is not None:
            return
        from machine import Pin, SPI
        self._spi = SPI(
            1, baudrate=4000000, polarity=0, phase=0,
            sck=Pin(PINS["clk"]), mosi=Pin(PINS["din"]),
        )
        self._pins = {
            "panel_cs": Pin(PINS["panel_cs"], Pin.OUT, value=1),
            "panel_dc": Pin(PINS["panel_dc"], Pin.OUT, value=0),
            "panel_rst": Pin(PINS["panel_rst"], Pin.OUT, value=1),
            "panel_busy": Pin(PINS["panel_busy"], Pin.IN, Pin.PULL_UP),
            "sd_cs": Pin(PINS["sd_cs"], Pin.OUT, value=1),
        }
        for name in WAKE_NAMES:
            if name == "usb_present":
                self._pins[name] = Pin(PINS[name], Pin.IN)
            else:
                self._pins[name] = Pin(PINS[name], Pin.IN, Pin.PULL_UP)

    def pin_value(self, name, value=None):
        self._ensure()
        pin = self._pins[name]
        if value is None:
            return pin.value()
        pin.value(1 if value else 0)
        return pin.value()

    def spi_write(self, bus, data):
        self._ensure()
        if bus == "panel":
            self._spi.write(data)

    def _i2c_bus(self):
        if self._i2c is None:
            from machine import I2C, Pin
            self._i2c = I2C(0, sda=Pin(PINS["sda"]), scl=Pin(PINS["scl"]), freq=100000)
        return self._i2c

    def i2c_scan(self):
        return self._i2c_bus().scan()

    def i2c_read(self, addr, reg, n):
        return self._i2c_bus().readfrom_mem(addr, reg, n)

    def vsys_raw(self):
        from machine import ADC
        return ADC(VSYS_ADC).read_u16()

    def sleep_ms(self, ms):
        import time
        time.sleep_ms(ms)

    def ticks_ms(self):
        import time
        return time.ticks_ms()

    def epoch(self):
        import time
        return time.time()

    def take_wake(self):
        name = self._wake
        self._wake = None
        return name

    def arm_and_sleep(self, timeout_ms):
        import machine
        self._ensure()
        self._wake = None

        def latch(name):
            def handler(_pin):
                if self._wake is None:
                    self._wake = name
            return handler

        pins = []
        for name in WAKE_NAMES:
            pin = self._pins[name]
            if name in EDGE_WAKE:
                pin.irq(latch(name), machine.Pin.IRQ_FALLING | machine.Pin.IRQ_RISING)
            else:
                pin.irq(latch(name), machine.Pin.IRQ_FALLING)
            pins.append(pin)
        # A no-argument lightsleep on this port does not arm the buttons.
        # A timed sleep still returns on a GPIO edge.
        machine.lightsleep(timeout_ms)
        for pin in pins:
            pin.irq(handler=None)

    def reset(self):
        import machine
        machine.reset()

    def mount_sd(self):
        import os
        from machine import Pin, SPI
        import sdcard
        spi = SPI(
            0, baudrate=1000000, polarity=0, phase=0,
            sck=Pin(PINS["sd_clk"]), mosi=Pin(PINS["sd_mosi"]), miso=Pin(PINS["sd_miso"]),
        )
        cs = Pin(PINS["sd_cs"], Pin.OUT, value=1)
        card = sdcard.SDCard(spi, cs)
        try:
            os.mount(card, "/sd")
        except OSError as exc:
            print("sd", exc)
