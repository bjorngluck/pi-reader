"""Atomic state writes, and newest last_read wins a profile merge."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import library
import state


class StateTests(unittest.TestCase):
    def test_atomic_write_replaces_and_leaves_no_tmp(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "state.json")
            state.atomic_write(path, b'{"page":0}')
            state.atomic_write(path, b'{"page":2}')
            with open(path, "rb") as handle:
                self.assertEqual(handle.read(), b'{"page":2}')
            self.assertFalse(os.path.exists(path + ".tmp"))
            loaded = state.load(tmp)
            # The hand-written file above is not a full state document, so load
            # keeps defaults for missing keys and the page we stored.
            state.save(tmp, {"mode": "reading", "profile": "default", "book": "a.epbk",
                             "page": 4, "partials": 1, "index": 0, "trial": ""})
            again = state.load(tmp)
            self.assertEqual(again["page"], 4)
            self.assertEqual(again["book"], "a.epbk")
            self.assertFalse(os.path.exists(os.path.join(tmp, "state.json.tmp")))
            with open(os.path.join(tmp, "state.json"), "rb") as handle:
                json.loads(handle.read().decode("utf-8"))
            self.assertEqual(loaded["mode"], "reading")

    def test_newest_last_read_wins(self):
        local = {
            "aa": {"offset": 10, "size_px": 17, "last_read": 100},
            "bb": {"offset": 1, "size_px": 17, "last_read": 50},
        }
        other = {
            "aa": {"offset": 80, "size_px": 28, "last_read": 90},
            "bb": {"offset": 40, "size_px": 28, "last_read": 70},
            "cc": {"offset": 3, "size_px": 17, "last_read": 5},
        }
        merged = library.merge_profiles(local, other)
        self.assertEqual(merged["aa"]["offset"], 10)
        self.assertEqual(merged["bb"]["offset"], 40)
        self.assertEqual(merged["cc"]["offset"], 3)
        tied = library.merge_profiles(
            {"aa": {"offset": 1, "size_px": 17, "last_read": 5}},
            {"aa": {"offset": 2, "size_px": 17, "last_read": 5}},
        )
        self.assertEqual(tied["aa"]["offset"], 2)
        order = library.last_read_list(merged)
        self.assertEqual([key for key, _entry in order], ["aa", "bb", "cc"])


if __name__ == "__main__":
    unittest.main()
