"""Full refresh every N partials, and EPBK polarity on the wire."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import gauge
import panel


def _streams(log):
    streams = []
    current = None
    for dc, data in log:
        if dc == 0 and len(data) == 1:
            if data[0] in (0x10, 0x13):
                current = bytearray()
                streams.append((data[0], current))
            else:
                current = None
        elif dc == 1 and current is not None:
            current.extend(data)
    return streams


class RefreshTests(unittest.TestCase):
    def test_counter(self):
        partials = 10
        kinds = []
        for _ in range(12):
            kind, partials = panel.plan(partials, 10)
            kinds.append(kind)
        self.assertEqual(kinds, ["full"] + ["partial"] * 10 + ["full"])
        self.assertEqual(partials, 0)

    def test_full_inverts_old_plane_only(self):
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        view = panel.Panel(hw)
        self.assertEqual(view.every, 10)
        image = bytes((index * 3) & 0xFF for index in range(panel.PAGE))
        nxt = view.show(image, 10)
        self.assertEqual(view.last_kind, "full")
        self.assertEqual(nxt, 0)
        streams = _streams(hw.log)
        self.assertEqual(streams[0][0], 0x10)
        self.assertEqual(streams[1][0], 0x13)
        self.assertEqual(bytes(byte ^ 0xFF for byte in streams[0][1]), image)
        self.assertEqual(bytes(streams[1][1]), image)
        hw.log = []
        nxt = view.show(image, nxt)
        self.assertEqual(view.last_kind, "partial")
        self.assertEqual(nxt, 1)
        commands = [data[0] for dc, data in hw.log if dc == 0 and len(data) == 1]
        self.assertIn(0x91, commands)
        self.assertNotIn(0x10, commands)
        streams = _streams(hw.log)
        self.assertEqual(streams[0][0], 0x13)
        self.assertEqual(bytes(streams[0][1]), bytes(byte ^ 0xFF for byte in image))
        self.assertIn(0xA9, [data[0] for dc, data in hw.log if dc == 1 and len(data) == 1])

    def test_gauge_math(self):
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        hw.vsys = 19859
        reading = gauge.read(hw)
        self.assertEqual(reading["source"], "vsys")
        self.assertLess(reading["voltage"], 3.3)
        self.assertTrue(gauge.low(hw, 3.3))
        hw.vsys = 27000
        hw.i2c_present = True
        raw_v = 48640
        hw.i2c_mem[(board.GAUGE_ADDR, 0x02)] = bytes((raw_v >> 8, raw_v & 0xFF))
        hw.i2c_mem[(board.GAUGE_ADDR, 0x04)] = bytes((0x32, 0x00))
        reading = gauge.read(hw)
        self.assertEqual(reading["source"], "max17048")
        self.assertAlmostEqual(reading["voltage"], raw_v * 78.125 / 1000000.0, places=4)
        self.assertAlmostEqual(reading["percent"], 50.0, places=4)
        self.assertFalse(gauge.low(hw, 3.3))


if __name__ == "__main__":
    unittest.main()
