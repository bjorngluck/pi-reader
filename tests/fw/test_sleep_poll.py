"""Cover-closed sleep is a timed lightsleep of sleep_poll_s, then a pin check."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import main


class ConfigTests(unittest.TestCase):
    def test_default_is_5_seconds(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = main.load_config(tmp)
        self.assertEqual(cfg["sleep_poll_s"], 5)

    def test_value_is_respected_and_clamped(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "config.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"sleep_poll_s": 12}, handle)
            self.assertEqual(main.load_config(tmp)["sleep_poll_s"], 12)
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"sleep_poll_s": 0}, handle)
            self.assertEqual(main.load_config(tmp)["sleep_poll_s"], 1)
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"sleep_poll_s": 61}, handle)
            self.assertEqual(main.load_config(tmp)["sleep_poll_s"], 60)
            with open(path, "w", encoding="utf-8") as handle:
                json.dump({"sleep_poll_s": "nope"}, handle)
            self.assertEqual(main.load_config(tmp)["sleep_poll_s"], 5)


class CoverSleepTests(unittest.TestCase):
    def _hw(self):
        hw = board.FakeHardware(os.path.join(HERE, "unused"))
        hw.pins["reed"] = 0
        self.calls = []

        def arm(ms):
            self.calls.append(ms)
            if len(self.calls) == self.open_at:
                hw.pins["reed"] = 1

        hw.arm_and_sleep = arm
        return hw

    def test_default_5_seconds_is_the_lightsleep(self):
        self.open_at = 1
        hw = self._hw()
        with tempfile.TemporaryDirectory() as tmp:
            cfg = main.load_config(tmp)
        main._cpu_sleep(hw, cfg)
        self.assertEqual(self.calls, [5000])

    def test_config_value_is_the_lightsleep(self):
        self.open_at = 1
        hw = self._hw()
        main._cpu_sleep(hw, {"sleep_poll_s": 12, "sleep_ms": 3600000})
        self.assertEqual(self.calls, [12000])

    def test_cover_open_after_k_polls_wakes(self):
        self.open_at = 3
        hw = self._hw()
        status, polls = main.sleep_until_open(hw, 5000)
        self.assertEqual(status, "wake")
        self.assertEqual(polls, 3)
        self.assertEqual(self.calls, [5000, 5000, 5000])

    def test_cover_closed_stays_asleep(self):
        self.open_at = None
        hw = self._hw()
        status, polls = main.sleep_until_open(hw, 5000, limit=4)
        self.assertEqual(status, "asleep")
        self.assertEqual(polls, 4)
        self.assertEqual(hw.pin_value("reed"), 0)

    def test_button_while_closed_wakes(self):
        self.open_at = None
        hw = self._hw()
        real = hw.arm_and_sleep

        def arm(ms):
            real(ms)
            if len(self.calls) == 2:
                hw.pins["next"] = 0

        hw.arm_and_sleep = arm
        status, polls = main.sleep_until_open(hw, 5000)
        self.assertEqual(status, "wake")
        self.assertEqual(polls, 2)


if __name__ == "__main__":
    unittest.main()
