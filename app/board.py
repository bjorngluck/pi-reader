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
    "next": 26,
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

# MicroPython's AP interface uses this address. The portal is http://<AP_IP>/.
AP_IP = "192.168.4.1"
AP_MASK = "255.255.255.0"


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
        self.blinks = 0
        self.led_on = 0
        self._mac = "001122334455"
        self.ntp_ok = True
        self.bad_passwords = set()
        self.wifi_attempts = []
        self.tls_log = []
        self.tls_hosts = []
        self.tls_ports = []
        self.resolve = None
        self.ap = None

    def led(self, on):
        self.led_on = 1 if on else 0
        if on:
            self.blinks += 1

    def mac(self):
        return self._mac

    def wifi_join(self, ssid, password):
        self.wifi_attempts.append((ssid, password))
        if password in self.bad_passwords or ssid in getattr(self, "bad_ssids", ()):
            return False
        return True

    def start_ap(self, ssid, password):
        self.ap = {
            "ssid": ssid,
            "password": password,
            "max_clients": 1,
            "ip": AP_IP,
        }

    def stop_ap(self):
        self.ap = None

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
        self._led = None
        self.blinks = 0

    def led(self, on):
        from machine import Pin
        if self._led is None:
            self._led = Pin("LED", Pin.OUT)
        self._led.value(1 if on else 0)
        if on:
            self.blinks += 1

    def mac(self):
        import network
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        raw = wlan.config("mac")
        text = []
        for byte in raw:
            text.append("%02x" % byte)
        return "".join(text)

    def wifi_join(self, ssid, password):
        import network
        import time
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        if wlan.isconnected():
            wlan.disconnect()
        wlan.connect(ssid, password)
        for _ in range(40):
            if wlan.isconnected():
                return True
            time.sleep_ms(250)
        return False

    def start_ap(self, ssid, password):
        import network
        ap = network.WLAN(network.AP_IF)
        ap.active(True)
        try:
            ap.config(essid=ssid, password=password, security=4, max_clients=1)
        except TypeError:
            ap.config(essid=ssid, password=password)
        ap.ifconfig((AP_IP, AP_MASK, AP_IP, AP_IP))
        self._ap = ap
        self.ap_ip = AP_IP

    def stop_ap(self):
        ap = getattr(self, "_ap", None)
        if ap is not None:
            ap.active(False)

    def _ensure(self):
        if self._pins is not None:
            return
        from machine import Pin, SPI
        # SPI(1) defaults MISO to GP8, which is panel DC. miso=None leaves
        # that pin free. The DC output is created after the SPI object.
        self._spi = SPI(
            1, baudrate=4000000, polarity=0, phase=0,
            sck=Pin(PINS["clk"]), mosi=Pin(PINS["din"]), miso=None,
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
        import time
        self._ensure()
        self._wake = None

        def latch(name):
            # Kept for diagnostics. The button source is the pin level
            # after wake (see input.read_reason), not this first IRQ.
            def handler(_pin):
                if self._wake is None:
                    self._wake = name
            return handler

        # USB present: timed lightsleep is __wfi() plus a timer. USBCTRL_IRQ
        # returns from that wait at once, so a 1 ms return is not a pin wake.
        # USB absent: lightsleep() with no arguments is xosc_dormant().
        # app/dormant.py enables IO_BANK0 DORMANT_WAKE for the reed and the
        # buttons first. That sleep has no timer, so timeout_ms is not armed
        # while the oscillators are stopped. An immediate return (cyw43 poll)
        # falls back to the 50 ms poll.
        pins = []
        start = {}
        for name in WAKE_NAMES:
            pin = self._pins[name]
            if name == "usb_present":
                pin.init(mode=machine.Pin.IN)
            else:
                pin.init(mode=machine.Pin.IN, pull=machine.Pin.PULL_UP)
            level = pin.value()
            start[name] = level
            if level == 0:
                trigger = machine.Pin.IRQ_RISING
            else:
                trigger = machine.Pin.IRQ_FALLING
            pin.irq(handler=None)
            pin.irq(latch(name), trigger=trigger)
            pins.append(pin)

        def changed():
            if self._wake is not None:
                return True
            for name in WAKE_NAMES:
                if self._pins[name].value() != start[name]:
                    return True
            return False

        t0 = time.ticks_ms()
        use_poll = False
        usb_off = self._pins["usb_present"].value() == 0
        while time.ticks_diff(time.ticks_ms(), t0) < timeout_ms:
            if use_poll:
                time.sleep_ms(50)
            elif usb_off:
                import dormant
                levels = [
                    (PINS[name], start[name])
                    for name in WAKE_NAMES
                    if name != "usb_present"
                ]
                dormant.arm(levels, machine.mem32)
                before = time.ticks_ms()
                machine.lightsleep()
                slept = time.ticks_diff(time.ticks_ms(), before)
                dormant.disarm([gpio for gpio, _level in levels], machine.mem32)
                if changed():
                    break
                if slept < 50:
                    use_poll = True
                    if not getattr(self, "_sleep_poll_told", False):
                        print("lightsleep returned in %d ms without a pin edge." % slept)
                        print("dormant returned before a gpio edge. polling.")
                        self._sleep_poll_told = True
                    continue
                break
            else:
                remain = timeout_ms - time.ticks_diff(time.ticks_ms(), t0)
                if remain <= 1:
                    break
                before = time.ticks_ms()
                machine.lightsleep(remain)
                slept = time.ticks_diff(time.ticks_ms(), before)
                if changed():
                    break
                if slept < 50:
                    use_poll = True
                    if not getattr(self, "_sleep_poll_told", False):
                        print("lightsleep returned in %d ms without a pin edge." % slept)
                        print("rp2 lightsleep cannot wake on gpio while usb is attached. polling.")
                        self._sleep_poll_told = True
                    continue
            if changed():
                break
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
            import book
            book.raise_sd_baud(spi, card)
            os.mount(card, "/sd")
        except OSError as exc:
            print("sd", exc)
