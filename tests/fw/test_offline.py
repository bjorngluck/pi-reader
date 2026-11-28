"""An SD card with no reader.json still opens the book."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fake_sd"))

import board
import boot
import main
import panel
import state
import build_image
import sim


class OfflineBootTests(unittest.TestCase):
    def test_missing_reader_json_is_ok_until_the_chord(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(tmp, "app")
            sd = os.path.join(tmp, "sd")
            os.makedirs(app)
            os.makedirs(sd)
            hw = board.FakeHardware(sd, app)
            sys.modules.pop("setup_ap", None)
            self.assertEqual(boot.run(hw), "ok")
            self.assertNotIn("setup_ap", sys.modules)
            hw.pin_value("menu", 0)
            hw.pin_value("back", 0)
            self.assertEqual(boot.prepare(sd, app, hw), "setup")

    def test_boot_then_step_shows_page_zero_then_a_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            extra = os.path.join(tmp, "books", "demo.s28.epbk")
            os.remove(extra)
            app = os.path.join(tmp, "app")
            os.makedirs(app)
            self.assertFalse(os.path.exists(os.path.join(app, "reader.json")))
            hw = board.FakeHardware(tmp, app)
            self.assertEqual(hw.pin_value("reed"), 1)
            sys.modules.pop("setup_ap", None)
            self.assertEqual(boot.run(hw), "ok")
            self.assertNotIn("setup_ap", sys.modules)
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 0)
            self.assertEqual(hw.last_kind, "full")
            self.assertIsNotNone(hw.last_image)
            sim._set_press(hw, "next")
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(hw.last_kind, "partial")

    def test_run_draws_a_forced_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            hw = board.FakeHardware(tmp)
            original = main.step

            def boom(_hw):
                raise OSError("sd")

            main.step = boom
            out = io.StringIO()
            err = io.StringIO()
            try:
                with redirect_stdout(out), redirect_stderr(err):
                    main.run(hw)
            finally:
                main.step = original
            self.assertIn("reader start", out.getvalue())
            self.assertIn("OSError", err.getvalue())
            self.assertEqual(bytes(hw.last_image), bytes(panel.message_image("OSError sd")))
            self.assertEqual(hw.slept, 1)


if __name__ == "__main__":
    unittest.main()
