"""A button wake turns one page, and the position survives a fresh boot."""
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
import book
import input
import library
import main
import state
import build_image
import sim


class InputTests(unittest.TestCase):
    def test_usb_present_is_gp6_and_idles_low(self):
        self.assertEqual(board.USB_PRESENT, 6)
        self.assertEqual(board.PINS["usb_present"], board.USB_PRESENT)
        self.assertIn("usb_present", board.WAKE_NAMES)
        self.assertIn("usb_present", board.EDGE_WAKE)
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        self.assertEqual(hw.pin_value("usb_present"), 0)
        hw.pin_value("usb_present", 1)
        self.assertEqual(hw.pin_value("usb_present"), 1)

    def test_classify_hold_and_single(self):
        idle = {name: 1 for name in ("prev", "next", "menu", "back", "reed")}
        self.assertEqual(input.classify(idle), "idle")
        pressed = dict(idle)
        pressed["next"] = 0
        self.assertEqual(input.classify(pressed), "next")
        both = dict(idle)
        both["back"] = 0
        both["menu"] = 0
        self.assertEqual(input.classify(both), "hold_back_menu")
        closed = dict(idle)
        closed["reed"] = 0
        self.assertEqual(input.classify(closed), "reed_closed")

    def test_low_pins_beat_the_irq_name(self):
        idle = {name: 1 for name in input.SENSE}
        self.assertEqual(input.low_names(idle), [])
        both = dict(idle)
        both["back"] = 0
        both["prev"] = 0
        self.assertEqual(input.low_names(both), ["prev", "back"])
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        hw.set_wake("prev")
        hw.pin_value("back", 0)
        self.assertEqual(input.read_reason(hw), "back")
        self.assertIsNone(hw.take_wake())
        hw.pin_value("back", 1)
        hw.pin_value("menu", 0)
        hw.pin_value("back", 0)
        self.assertEqual(input.read_reason(hw), "hold_back_menu")

    def test_irq_only_wake_is_idle(self):
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        hw.set_wake("prev")
        before = hw._ticks
        self.assertEqual(input.read_reason(hw), "idle")
        self.assertGreaterEqual(hw._ticks - before, input.DEBOUNCE_MS)
        self.assertIsNone(hw.take_wake())

    def test_next_then_fresh_boot_keeps_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            hw = board.FakeHardware(tmp)
            sim._set_press(hw, "next")
            main.step(hw)
            st = state.load(tmp)
            self.assertEqual(st["page"], 1)
            self.assertEqual(st["mode"], "reading")
            self.assertEqual(hw.blinks, 0)
            opened = book.Book(os.path.join(tmp, "books", "demo.s17.epbk"))
            profile = library.load_profile(tmp, "default")
            entry = profile[opened.book_id_hex()]
            self.assertEqual(entry["offset"], opened.char_for_page(1))
            self.assertEqual(hw.last_image[0], 2)
            # A later boot ignores a stale page number in state and uses the profile.
            st["page"] = 0
            state.save(tmp, st)
            again = board.FakeHardware(tmp)
            sim._set_press(again, "idle")
            main.step(again)
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(again.last_image[0], 2)
            sim._set_press(again, "prev")
            main.step(again)
            self.assertEqual(state.load(tmp)["page"], 0)
            self.assertEqual(library.load_profile(tmp, "default")[opened.book_id_hex()]["offset"], 0)

    def test_menu_and_low_battery(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            hw = board.FakeHardware(tmp)
            sim._set_press(hw, "menu")
            main.step(hw)
            self.assertEqual(state.load(tmp)["mode"], "menu")
            self.assertEqual(state.load(tmp)["page"], 0)
            hw.vsys = 19859
            sim._set_press(hw, "next")
            main.step(hw)
            st = state.load(tmp)
            self.assertEqual(st["mode"], "sleeping")
            self.assertEqual(st["page"], 0)


if __name__ == "__main__":
    unittest.main()
