"""Reader loop: open a book, turn pages, pick from the library, resume, sleep."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "renderer"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fake_sd"))

import board
import main
import state
import build_image
import sim


def press(hw, name):
    sim._set_press(hw, name)
    main.step(hw)
    sim._set_press(hw, "idle")


class ReaderLoopTests(unittest.TestCase):
    def test_cover_open_turn_and_library_select(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            cfg_path = os.path.join(tmp, "config.json")
            with open(cfg_path, encoding="utf-8") as handle:
                text = handle.read().replace('"full_every": 10', '"full_every": 2')
            with open(cfg_path, "w", encoding="utf-8") as handle:
                handle.write(text)
            saved = state.load(tmp)
            saved["partials"] = 0
            state.save(tmp, saved)

            hw = board.FakeHardware(tmp)
            self.assertEqual(hw.pin_value("reed"), 1)
            press(hw, "idle")
            self.assertEqual(state.load(tmp)["book"], "demo.s17.epbk")
            self.assertEqual(state.load(tmp)["page"], 0)
            self.assertEqual(hw.last_kind, "partial")

            press(hw, "next")
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(hw.last_kind, "partial")
            press(hw, "next")
            self.assertEqual(state.load(tmp)["page"], 2)
            self.assertEqual(hw.last_kind, "full")
            press(hw, "prev")
            self.assertEqual(state.load(tmp)["page"], 1)

            press(hw, "menu")
            self.assertEqual(state.load(tmp)["mode"], "library")
            press(hw, "next")
            press(hw, "menu")
            self.assertEqual(state.load(tmp)["book"], "demo.s28.epbk")
            self.assertEqual(state.load(tmp)["mode"], "reading")
            self.assertEqual(state.load(tmp)["page"], 0)
            press(hw, "menu")
            press(hw, "back")
            self.assertEqual(state.load(tmp)["mode"], "reading")
            self.assertEqual(state.load(tmp)["book"], "demo.s28.epbk")


class PositionTests(unittest.TestCase):
    def test_save_survives_power_cycle_and_corrupt_falls_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            hw = board.FakeHardware(tmp)
            press(hw, "next")
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(state.load(tmp)["book"], "demo.s17.epbk")

            order = []
            real_rename = state.os.rename

            def rename(src, dst):
                order.append((os.path.basename(src), os.path.basename(dst)))
                return real_rename(src, dst)

            state.os.rename = rename
            try:
                press(hw, "next")
            finally:
                state.os.rename = real_rename
            self.assertIn(("state.json.tmp", "state.json"), order)
            self.assertFalse(os.path.exists(os.path.join(tmp, "state.json.tmp")))

            again = board.FakeHardware(tmp)
            press(again, "idle")
            self.assertEqual(state.load(tmp)["page"], 2)
            self.assertEqual(state.load(tmp)["book"], "demo.s17.epbk")

            with open(os.path.join(tmp, "state.json"), "w", encoding="utf-8") as handle:
                handle.write("{")
            fresh = board.FakeHardware(tmp)
            press(fresh, "idle")
            self.assertEqual(state.load(tmp)["page"], 0)
            self.assertEqual(state.load(tmp)["book"], "demo.s17.epbk")


class CoverSleepTests(unittest.TestCase):
    def test_close_open_redraws_same_page_and_a_button_is_handled(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            hw = board.FakeHardware(tmp)
            press(hw, "next")
            self.assertEqual(state.load(tmp)["page"], 1)

            seen = []

            def arm(ms):
                seen.append(ms)
                self.assertEqual(state.load(tmp)["page"], 1)
                hw.pin_value("reed", 1)

            hw.arm_and_sleep = arm
            hw.pin_value("reed", 0)
            main.step(hw)
            self.assertEqual(seen, [5000])
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(hw.last_kind, "full")

            seen.clear()

            def arm_button(ms):
                seen.append(ms)
                hw.pin_value("next", 0)

            hw.arm_and_sleep = arm_button
            hw.pin_value("reed", 0)
            main.step(hw)
            self.assertEqual(seen, [5000])
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 2)


if __name__ == "__main__":
    unittest.main()
