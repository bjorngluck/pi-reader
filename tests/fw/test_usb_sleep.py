"""USB present, or the first minute, must not call machine.lightsleep."""
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board


def _arm(usb, start, timeout):
    calls = []
    clock = {"t": start}

    class Pin:
        IN = 1
        PULL_UP = 2
        IRQ_FALLING = 4
        IRQ_RISING = 8

        def __init__(self, level):
            self.level = level

        def init(self, mode=None, pull=None):
            return None

        def value(self):
            return self.level

        def irq(self, handler=None, trigger=None):
            return None

    machine = types.ModuleType("machine")
    machine.Pin = Pin

    def lightsleep(ms):
        calls.append(ms)
        clock["t"] += ms

    machine.lightsleep = lightsleep
    saved_machine = sys.modules.get("machine")
    sys.modules["machine"] = machine
    import time
    saved = (
        getattr(time, "ticks_ms", None),
        getattr(time, "ticks_diff", None),
        getattr(time, "sleep_ms", None),
    )
    time.ticks_ms = lambda: clock["t"]
    time.ticks_diff = lambda later, earlier: later - earlier

    def sleep_ms(ms):
        clock["t"] += ms

    time.sleep_ms = sleep_ms
    try:
        hw = board.PicoHardware()
        hw._ensure = lambda: None
        hw._pins = {}
        for name in board.WAKE_NAMES:
            level = usb if name == "usb_present" else 1
            hw._pins[name] = Pin(level)
        hw.arm_and_sleep(timeout)
    finally:
        time.ticks_ms, time.ticks_diff, time.sleep_ms = saved
        if time.ticks_ms is None:
            del time.ticks_ms
        if time.ticks_diff is None:
            del time.ticks_diff
        if time.sleep_ms is None:
            del time.sleep_ms
        if saved_machine is None:
            sys.modules.pop("machine", None)
        else:
            sys.modules["machine"] = saved_machine
    return calls


class UsbSleepTests(unittest.TestCase):
    def test_usb_present_never_lightsleeps_and_a_call_is_capped(self):
        with_usb = _arm(1, 120000, 5000)
        self.assertEqual(with_usb, [])
        capped = _arm(0, 120000, 90000)
        self.assertTrue(capped)
        self.assertTrue(all(ms <= 60000 for ms in capped))


if __name__ == "__main__":
    unittest.main()
