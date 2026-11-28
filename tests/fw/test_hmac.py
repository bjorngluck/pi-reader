"""HMAC-SHA256 matches CPython without importing hmac on the device."""
import hashlib
import hmac
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import update


class HmacTests(unittest.TestCase):
    def test_helper_matches_cpython(self):
        cases = (
            (b"key", b"msg"),
            (b"", b"empty-key"),
            (b"k" * 80, b"key longer than the 64 byte block"),
        )
        self.assertGreater(len(cases[2][0]), 64)
        for key, msg in cases:
            expect = hmac.new(key, msg, hashlib.sha256).hexdigest()
            self.assertEqual(update.hmac_sha256(key, msg), expect)


if __name__ == "__main__":
    unittest.main()
