"""Press-only buttons, partial interval, and dormant sleep prep."""
import builtins
import io
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
PICO = os.path.join(ROOT, "bench", "pico")


def _strip_main(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    stripped = text.rstrip() + "\n"
    cut = stripped.rfind("\nmain()\n")
    if cut < 0:
        raise AssertionError("script does not end by calling main()")
    return stripped[:cut] + "\n"


class _BtnPin:
    IN = 1
    PULL_UP = 2
    IRQ_FALLING = 4
    IRQ_RISING = 8
    levels = {}

    def __init__(self, number, mode=None, pull=None):
        self.number = number
        self.pull = pull

    def value(self):
        return _BtnPin.levels.get(self.number, 1)

    def init(self, mode=None, pull=None):
        self.pull = pull

    def irq(self, handler=None, trigger=None):
        self.trigger = trigger


def _load_buttons(press_at):
    _BtnPin.levels = {14: 1, 26: 1, 20: 1, 21: 1}
    machine = types.ModuleType("machine")
    machine.Pin = _BtnPin
    machine.slept = []
    machine.lightsleep = lambda *args: machine.slept.append(args)
    framebuf = types.ModuleType("framebuf")
    epd75 = types.ModuleType("epd75")
    saved = {}
    for name, mod in (("machine", machine), ("framebuf", framebuf), ("epd75", epd75)):
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod
    import time
    saved_time = (getattr(time, "ticks_ms", None), getattr(time, "ticks_diff", None), getattr(time, "sleep_ms", None))
    tick = {"n": 0}

    def ticks_ms():
        return tick["n"]

    def sleep_ms(ms):
        tick["n"] += ms
        if tick["n"] == press_at:
            _BtnPin.levels[26] = 0
        if tick["n"] == press_at + 40:
            _BtnPin.levels[26] = 1

    time.ticks_ms = ticks_ms
    time.ticks_diff = lambda later, earlier: later - earlier
    time.sleep_ms = sleep_ms
    real_input = builtins.input
    builtins.input = lambda prompt="": ""
    out = io.StringIO()
    previous = sys.stdout
    sys.stdout = out
    try:
        module = types.ModuleType("btn03")
        path = os.path.join(PICO, "03_buttons_sleep.py")
        exec(compile(_strip_main(path), path, "exec"), module.__dict__)
        module.main()
    finally:
        sys.stdout = previous
        builtins.input = real_input
        for name, mod in saved.items():
            if mod is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = mod
        time.ticks_ms, time.ticks_diff, time.sleep_ms = saved_time
        if time.ticks_ms is None:
            del time.ticks_ms
        if time.ticks_diff is None:
            del time.ticks_diff
        if time.sleep_ms is None:
            del time.sleep_ms
    return module, machine, out.getvalue()


class ButtonPressTests(unittest.TestCase):
    def test_pins_and_press_mode_does_not_sleep(self):
        module, machine, text = _load_buttons(80)
        self.assertEqual(module.BUTTONS, ((14, "prev"), (26, "next"), (20, "menu"), (21, "back")))
        self.assertEqual(module.REED, (7, "reed"))
        self.assertIn("press next", text)
        self.assertIn("press window done", text)
        self.assertNotIn("asleep", text)
        self.assertEqual(machine.slept, [])


class _Panel:
    def __init__(self):
        self.calls = []
        self.slept = 0
        self.width = 800
        self.height = 480

    def display_epbk(self, image):
        self.calls.append(("epbk", bytes(image)))

    def display(self, image):
        self.calls.append(("display", bytes(image)))

    def display_partial(self, image, x, y, w, h):
        self.calls.append(("partial", bytes(image), x, y, w, h))

    def sleep(self):
        self.slept += 1


def _load_refresh():
    epd75 = types.ModuleType("epd75")
    epd75.EPD = _Panel
    machine = types.ModuleType("machine")
    machine.Pin = _BtnPin
    saved = {}
    for name, mod in (("epd75", epd75), ("machine", machine)):
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod
    import time
    if not hasattr(time, "ticks_ms"):
        time.ticks_ms = lambda: 0
        time.ticks_diff = lambda later, earlier: later - earlier
    module = types.ModuleType("refresh06")
    path = os.path.join(PICO, "06_refresh.py")
    exec(compile(_strip_main(path), path, "exec"), module.__dict__)
    return module, saved


class RefreshIntervalTests(unittest.TestCase):
    def test_full_every_two_partials_and_ctrl_c_sleeps(self):
        module, saved = _load_refresh()
        try:
            epd = _Panel()
            pages = {
                0: b"\x11\x22",
                1: b"\x33\x44",
                2: b"\x55\x66",
            }
            deltas = [1, 1, 1]

            def wait():
                if not deltas:
                    raise KeyboardInterrupt
                return deltas.pop(0)

            out = io.StringIO()
            previous = sys.stdout
            sys.stdout = out
            try:
                module.run_turns(epd, pages.get, wait, 0, 3, 1, 2)
            finally:
                sys.stdout = previous
        finally:
            for name, mod in saved.items():
                if mod is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = mod
        kinds = [call[0] for call in epd.calls]
        self.assertEqual(kinds, ["epbk", "partial", "partial", "epbk"])
        self.assertEqual(epd.calls[1][1], bytes(b ^ 0xFF for b in pages[1]))
        self.assertEqual(epd.calls[1][2:], (0, 0, 800, 480))
        self.assertEqual(module.partial_image(b"\x01\x02", 0), b"\x01\x02")
        self.assertEqual(epd.slept, 1)
        self.assertIn("stopped", out.getvalue())
        self.assertIn("page 0 full partials 0", out.getvalue())
        self.assertIn("page 2 partial partials 2", out.getvalue())
        self.assertIn("full partials 0", out.getvalue())


class _Led:
    def __init__(self):
        self.values = []

    def value(self, level):
        self.values.append(level)


class _Epd:
    def __init__(self):
        self.order = []

    def sleep(self):
        self.order.append("panel")


class SleepBenchTests(unittest.TestCase):
    def test_dormant_after_panel_sleep_and_no_deepsleep(self):
        path = os.path.join(PICO, "07_sleep.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertNotIn("machine.deepsleep", text)
        self.assertIn("do not copy this file to main.py", text.lower())
        epd75 = types.ModuleType("epd75")
        machine = types.ModuleType("machine")
        machine.Pin = _BtnPin
        saved = {}
        for name, mod in (("epd75", epd75), ("machine", machine)):
            saved[name] = sys.modules.get(name)
            sys.modules[name] = mod
        try:
            module = types.ModuleType("sleep07")
            exec(compile(_strip_main(path), path, "exec"), module.__dict__)
            epd = _Epd()
            led = _Led()
            calls = []

            def dormant():
                calls.append(tuple())
                epd.order.append("dormant")

            def sleep_ms(_ms):
                return None

            out = io.StringIO()
            previous = sys.stdout
            sys.stdout = out
            try:
                module.cycle(epd, led, sleep_ms, dormant)
            finally:
                sys.stdout = previous
        finally:
            for name, mod in saved.items():
                if mod is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = mod
        self.assertEqual(calls, [()])
        self.assertEqual(epd.order, ["panel", "dormant"])
        self.assertEqual(led.values.count(1), 8)
        self.assertIn("current C:", out.getvalue())
        self.assertEqual(len(module.HELD), 5)


if __name__ == "__main__":
    unittest.main()
