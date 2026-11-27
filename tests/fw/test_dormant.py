"""Dormant GPIO wake uses the RP2350 DORMANT_WAKE registers."""
import io
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import dormant


class Mem:
    def __init__(self):
        self.writes = []

    def __setitem__(self, addr, value):
        self.writes.append((addr, value & 0xFFFFFFFF))

    def __getitem__(self, addr):
        return 0


class RegisterTests(unittest.TestCase):
    def test_high_pins_arm_falling_edge_then_clear(self):
        mem = Mem()
        dormant.arm([(7, 1), (26, 1)], mem)
        self.assertIn((0x40028230, 0xC0000000), mem.writes)
        self.assertIn((0x4002B2D8, 0xF0000000), mem.writes)
        self.assertIn((0x4002A2D8, 0x40000000), mem.writes)
        self.assertIn((0x4002823C, 0x00000C00), mem.writes)
        self.assertIn((0x4002B2E4, 0x00000F00), mem.writes)
        self.assertIn((0x4002A2E4, 0x00000400), mem.writes)
        mem.writes.clear()
        dormant.disarm([7, 26], mem)
        self.assertIn((0x4002B2D8, 0xF0000000), mem.writes)
        self.assertIn((0x4002B2E4, 0x00000F00), mem.writes)

    def test_low_reed_arms_rising_edge(self):
        mem = Mem()
        dormant.arm([(7, 0)], mem)
        self.assertIn((0x4002A2D8, 0x80000000), mem.writes)
        self.assertNotIn((0x4002A2D8, 0x40000000), mem.writes)


class _Pin:
    def __init__(self, number, level):
        self.number = number
        self.level = level

    def value(self):
        return self.level


class BenchWakeTests(unittest.TestCase):
    def test_immediate_return_is_not_a_wake_and_a_edge_is(self):
        import time
        path = os.path.join(ROOT, "bench", "pico", "07_sleep.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        stripped = text.rstrip() + "\n"
        cut = stripped.rfind("\nmain()\n")
        self.assertGreaterEqual(cut, 0)
        text = stripped
        machine = types.ModuleType("machine")
        machine.Pin = type("Pin", (), {"IN": 1, "PULL_UP": 2})
        epd75 = types.ModuleType("epd75")
        saved = {
            "machine": sys.modules.get("machine"),
            "epd75": sys.modules.get("epd75"),
        }
        sys.modules["machine"] = machine
        sys.modules["epd75"] = epd75
        tick = {"n": 0}
        saved_time = (getattr(time, "ticks_ms", None), getattr(time, "ticks_diff", None))
        time.ticks_ms = lambda: tick["n"]
        time.ticks_diff = lambda later, earlier: later - earlier
        try:
            module = types.ModuleType("sleep07")
            exec(compile(text[:cut] + "\n", path, "exec"), module.__dict__)
            reed = _Pin(7, 1)
            nxt = _Pin(26, 1)
            mem = Mem()

            def lightsleep():
                tick["n"] += 1

            self.assertFalse(module.enter_dormant(
                [(7, reed), (26, nxt)], mem, lightsleep,
                time.ticks_ms, time.ticks_diff, lambda _line: None,
            ))
            self.assertIn((0x4002A2D8, 0x40000000), mem.writes)
            tick["n"] = 0

            def press():
                tick["n"] += 100
                reed.level = 0

            self.assertTrue(module.enter_dormant(
                [(7, reed), (26, nxt)], mem, press,
                time.ticks_ms, time.ticks_diff, lambda _line: None,
            ))
        finally:
            for name, mod in saved.items():
                if mod is None:
                    sys.modules.pop(name, None)
                else:
                    sys.modules[name] = mod
            time.ticks_ms, time.ticks_diff = saved_time
            if time.ticks_ms is None:
                del time.ticks_ms
            if time.ticks_diff is None:
                del time.ticks_diff


class AppSleepTests(unittest.TestCase):
    def test_usb_present_stays_on_timed_lightsleep(self):
        import board
        import time
        tick = {"n": 0}
        saved_time = (
            getattr(time, "ticks_ms", None),
            getattr(time, "ticks_diff", None),
            getattr(time, "sleep_ms", None),
        )
        time.ticks_ms = lambda: tick["n"]
        time.ticks_diff = lambda later, earlier: later - earlier

        def sleep_ms(ms):
            tick["n"] += ms

        time.sleep_ms = sleep_ms

        class Pin:
            IN = 1
            PULL_UP = 2
            IRQ_FALLING = 4
            IRQ_RISING = 8

            def __init__(self, level):
                self.level = level
                self.trigger = None

            def init(self, mode=None, pull=None):
                return None

            def value(self):
                return self.level

            def irq(self, handler=None, trigger=None):
                if trigger is not None:
                    self.trigger = trigger

        machine = types.ModuleType("machine")
        machine.Pin = Pin
        machine.mem32 = Mem()
        calls = []
        machine.lightsleep = lambda *args: calls.append(args) or tick.__setitem__("n", tick["n"] + 1)
        machine.deepsleep = lambda *_args: (_ for _ in ()).throw(AssertionError("deepsleep"))
        saved = sys.modules.get("machine")
        sys.modules["machine"] = machine
        previous = sys.stdout
        sys.stdout = io.StringIO()
        try:
            hw = board.PicoHardware()
            hw._ensure = lambda: None
            hw._pins = {}
            for name in board.WAKE_NAMES:
                hw._pins[name] = Pin(1)
            hw.arm_and_sleep(200)
        finally:
            sys.stdout = previous
            if saved is None:
                sys.modules.pop("machine", None)
            else:
                sys.modules["machine"] = saved
            time.ticks_ms, time.ticks_diff, time.sleep_ms = saved_time
            if time.ticks_ms is None:
                del time.ticks_ms
            if time.ticks_diff is None:
                del time.ticks_diff
            if time.sleep_ms is None:
                del time.sleep_ms
        self.assertEqual(calls[0], (200,))
        self.assertEqual(machine.mem32.writes, [])
        self.assertEqual(hw._pins["reed"].trigger, Pin.IRQ_FALLING)
        self.assertEqual(hw._pins["next"].trigger, Pin.IRQ_FALLING)


if __name__ == "__main__":
    unittest.main()
