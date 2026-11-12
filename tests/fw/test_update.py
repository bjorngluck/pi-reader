""" /next swap, and rollback when the boot flag is still set."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import main
import state


def _write(path, text):
    folder = os.path.dirname(path)
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _read(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


class UpdateTests(unittest.TestCase):
    def _layout(self, tmp):
        sd = os.path.join(tmp, "sd")
        app = os.path.join(tmp, "app")
        os.makedirs(sd)
        os.makedirs(app)
        _write(os.path.join(app, "main.py"), "OLD")
        _write(os.path.join(sd, "next", "main.py"), "NEW")
        return sd, app

    def test_swap_then_success_clears_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd, app = self._layout(tmp)
            hw = board.FakeHardware(sd, app)
            main.step(hw)
            self.assertTrue(hw.reset_requested)
            self.assertEqual(_read(os.path.join(app, "main.py")), "NEW")
            self.assertEqual(_read(os.path.join(sd, "prev", "main.py")), "OLD")
            self.assertFalse(os.path.exists(os.path.join(sd, "next", "main.py")))
            self.assertEqual(state.load(sd)["trial"], "staged")
            hw.reset_requested = False
            main.step(hw)
            self.assertEqual(_read(os.path.join(app, "main.py")), "NEW")
            self.assertEqual(state.load(sd)["trial"], "")

    def test_attempt_flag_rolls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd, app = self._layout(tmp)
            hw = board.FakeHardware(sd, app)
            main.step(hw)
            st = state.load(sd)
            st["trial"] = "attempt"
            state.save(sd, st)
            hw.reset_requested = False
            main.step(hw)
            self.assertEqual(_read(os.path.join(app, "main.py")), "OLD")
            self.assertEqual(state.load(sd)["trial"], "")


if __name__ == "__main__":
    unittest.main()
