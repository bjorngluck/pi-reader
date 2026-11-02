"""The desktop simulator runs the app and writes a PNG of the panel."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fake_sd"))

import state
import sim


class SimTests(unittest.TestCase):
    def test_presses_write_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            png = os.path.join(tmp, "out", "page.png")
            import build_image
            build_image.build(sd)
            hw = sim.run_presses(sd, ["next", "next", "prev"], png)
            self.assertEqual(state.load(sd)["page"], 1)
            with open(png, "rb") as handle:
                magic = handle.read(8)
            self.assertEqual(magic, b"\x89PNG\r\n\x1a\n")
            self.assertEqual(hw.last_image[0], 2)


if __name__ == "__main__":
    unittest.main()
