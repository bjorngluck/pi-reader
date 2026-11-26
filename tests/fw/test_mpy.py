"""MicroPython on the Pico has no struct.Struct, and GP15 must wake."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board


def _py_files(root):
    found = []
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if name.endswith(".py"):
                found.append(os.path.join(dirpath, name))
    return found


class MicroPythonLimitTests(unittest.TestCase):
    def test_no_struct_class_in_device_trees(self):
        hits = []
        for root in (os.path.join(ROOT, "bench", "pico"), os.path.join(ROOT, "app")):
            for path in _py_files(root):
                with open(path, encoding="utf-8") as handle:
                    text = handle.read()
                if "struct.Struct" in text:
                    hits.append(os.path.relpath(path, ROOT))
        self.assertEqual(hits, [])

    def test_sd_stream_uses_format_strings(self):
        with open(os.path.join(ROOT, "bench", "pico", "02_sd_stream.py"), encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn('HEADER = "<4sHHHHBBBBB3xIIIIIIII16s"', text)
        self.assertIn('ENTRY = "<IIIIIBBH"', text)
        self.assertIn("ENTRY_SIZE = struct.calcsize(ENTRY)", text)
        self.assertIn("struct.unpack_from(HEADER, raw_hdr, 0)", text)
        self.assertIn("struct.unpack(ENTRY,", text)

    def test_next_gp15_is_pullup_falling_wake(self):
        self.assertEqual(board.PINS["next"], 15)
        self.assertIn("next", board.BUTTONS)
        self.assertIn("next", board.WAKE_NAMES)
        self.assertNotIn("next", board.EDGE_WAKE)

        with open(os.path.join(ROOT, "app", "board.py"), encoding="utf-8") as handle:
            app = handle.read()
        spi_at = app.find("self._spi = SPI(")
        wake_at = app.find("for name in WAKE_NAMES:")
        self.assertGreater(spi_at, 0)
        self.assertGreater(wake_at, spi_at)
        arm_at = app.find("def arm_and_sleep")
        arm = app[arm_at:]
        self.assertIn("pull=machine.Pin.PULL_UP", arm)
        self.assertIn("trigger = machine.Pin.IRQ_FALLING", arm)
        self.assertLess(arm.find("pin.init("), arm.find("pin.irq("))
        self.assertLess(arm.find("self._ensure()"), arm.find("pin.init("))

        with open(
            os.path.join(ROOT, "bench", "pico", "03_buttons_sleep.py"),
            encoding="utf-8",
        ) as handle:
            bench = handle.read()
        self.assertIn('(15, "next")', bench)
        self.assertIn("pull=Pin.PULL_UP", bench)
        self.assertIn("Pin.IRQ_FALLING", bench)
        self.assertIn("pin.init(mode=Pin.IN, pull=Pin.PULL_UP)", bench)
        init_at = bench.find("pin.init(mode=Pin.IN, pull=Pin.PULL_UP)")
        irq_at = bench.find("pin.irq(on_edge(name), trigger=trigger)")
        self.assertGreater(init_at, 0)
        self.assertGreater(irq_at, init_at)
        sleep_at = bench.find("machine.lightsleep(SLEEP_MS)")
        t0_at = bench.find("t0 = time.ticks_ms()")
        show_at = bench.find("show(epd, page, name)")
        self.assertGreater(t0_at, sleep_at)
        self.assertGreater(show_at, t0_at)
        handler = bench[bench.find("def on_edge"):bench.find("def arm")]
        self.assertNotIn("ticks_ms", handler)


if __name__ == "__main__":
    unittest.main()
