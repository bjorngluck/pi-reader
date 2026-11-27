"""MicroPython on the Pico has no struct.Struct, and GP26 must wake."""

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

    def test_next_gp26_is_pullup_falling_wake(self):
        self.assertEqual(board.PINS["next"], 26)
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
        self.assertIn("machine.Pin.IRQ_FALLING", arm)
        self.assertIn("machine.Pin.IRQ_RISING", arm)
        self.assertLess(arm.find("pin.init("), arm.find("pin.irq("))
        self.assertLess(arm.find("self._ensure()"), arm.find("pin.init("))

        with open(
            os.path.join(ROOT, "bench", "pico", "03_buttons_sleep.py"),
            encoding="utf-8",
        ) as handle:
            bench = handle.read()
        self.assertIn('(26, "next")', bench)
        self.assertIn("pull=Pin.PULL_UP", bench)
        self.assertIn("Pin.IRQ_FALLING", bench)
        self.assertIn("pin.init(mode=Pin.IN, pull=Pin.PULL_UP)", bench)
        init_at = bench.find("pin.init(mode=Pin.IN, pull=Pin.PULL_UP)")
        irq_at = bench.find("pin.irq(on_edge(name), trigger=trigger)")
        self.assertGreater(init_at, 0)
        self.assertGreater(irq_at, init_at)
        sleep_at = bench.find("machine.lightsleep(SLEEP_MS)")
        t0_at = bench.find("t0 = time.ticks_ms()")
        show_at = bench.find("show(epd, page, source)")
        self.assertGreater(t0_at, sleep_at)
        self.assertGreater(show_at, t0_at)
        handler = bench[bench.find("def on_edge"):bench.find("def arm")]
        self.assertNotIn("ticks_ms", handler)

    def test_wake_source_is_low_pins_not_first_irq(self):
        with open(
            os.path.join(ROOT, "bench", "pico", "03_buttons_sleep.py"),
            encoding="utf-8",
        ) as handle:
            bench = handle.read()
        self.assertIn("DEBOUNCE_MS = 20", bench)
        self.assertIn("RAW_PINS = (14, 26, 20, 21, 7)", bench)
        self.assertIn('return "gp14=%d gp26=%d gp20=%d gp21=%d gp7=%d"', bench)
        self.assertIn("if values[gp] == 0:", bench)
        self.assertIn('print("pins %s" % format_pins(values))', bench)
        self.assertIn('print("source %s irq_only" % irq_name)', bench)
        debounce_at = bench.find("time.sleep_ms(DEBOUNCE_MS)")
        read_at = bench.find("values = read_levels(items)")
        show_at = bench.find("show(epd, page, source)")
        self.assertGreater(read_at, debounce_at)
        self.assertGreater(show_at, read_at)
        self.assertIn("if not lows:", bench)
        self.assertLess(bench.find("if not lows:"), show_at)
        # A wake with no pin low does not draw. The continue is that branch.
        branch = bench[bench.find("if not lows:"):show_at]
        self.assertIn("continue", branch)

    def test_vsys_drives_gp25_around_adc29(self):
        with open(
            os.path.join(ROOT, "bench", "pico", "04_gauge.py"),
            encoding="utf-8",
        ) as handle:
            text = handle.read()
        high = text.find("pin.init(mode=Pin.OUT, value=1)")
        adc = text.find("ADC(29).read_u16()")
        restore = text.find("pin.init(mode=Pin.OUT, value=level)")
        self.assertGreater(high, 0)
        self.assertGreater(adc, high)
        self.assertGreater(restore, adc)
        self.assertIn("finally:", text)
        self.assertIn("raw * 3 * 3.3 / 65535", text)
        self.assertLess(text.find("finally:"), restore)


if __name__ == "__main__":
    unittest.main()
