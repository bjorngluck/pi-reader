"""Phone setup decides when to run, and pairs only after the clock is set."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))

import setup_ap
import tlsclient


class _Ctx:
    def __init__(self, sticks):
        self._sticks = sticks
        self._verify = None
        self.check_hostname = False
        self.loaded = []

    @property
    def verify_mode(self):
        return self._verify

    @verify_mode.setter
    def verify_mode(self, value):
        if self._sticks:
            self._verify = value

    def load_verify_locations(self, name):
        self.loaded.append(name)


class _Ssl:
    PROTOCOL_TLS_CLIENT = 1
    CERT_REQUIRED = 2

    def __init__(self, sticks):
        self.sticks = sticks
        self.made = None

    def SSLContext(self, _protocol):
        self.made = _Ctx(self.sticks)
        return self.made


class SetupTests(unittest.TestCase):
    def test_missing_file_needs_setup(self):
        wifi = {"ssid": "home", "password": "secret"}
        reader = {"device_id": "r-ab", "gateway": "https://gateway.example:8443", "key": "aa"}
        self.assertFalse(setup_ap.need_setup(wifi, reader))
        self.assertTrue(setup_ap.need_setup(None, reader))
        self.assertTrue(setup_ap.need_setup(wifi, None))
        self.assertTrue(setup_ap.need_setup({"ssid": "home"}, reader))

    def test_panel_shows_the_session(self):
        password = setup_ap.session_password(b"\x10\x11\x12\x13\x14\x15\x16\x17")
        self.assertEqual(len(password), 8)
        self.assertNotEqual(password, setup_ap.session_password(b"\x00\x01\x02\x03\x04\x05\x06\x07"))
        lines = setup_ap.panel_lines(password)
        self.assertEqual(lines, ["pi-reader", password, "http://192.168.4.1"])

    def test_empty_form_writes_nothing(self):
        wifi, reader, calls = [], [], []
        outcome = setup_ap.apply(
            None, lambda: calls.append("ntp"), lambda *_a: None,
            lambda *_a: calls.append("pair"), wifi.append, reader.append, "r-aa",
        )
        self.assertEqual(outcome, "empty")
        self.assertEqual(wifi, [])
        self.assertEqual(reader, [])
        self.assertEqual(calls, [])

    def test_ntp_failure_does_not_call_the_gateway(self):
        wifi, reader, calls = [], [], []

        def ntp():
            raise OSError("clock")

        outcome = setup_ap.apply(
            {"ssid": "home", "password": "secret", "gateway": "https://gateway.example:8443", "code": "1234"},
            ntp, lambda *_a: None, lambda *_a: calls.append("pair"),
            wifi.append, reader.append, "r-aa",
        )
        self.assertEqual(outcome, "ntp")
        self.assertEqual(calls, [])
        self.assertEqual(reader, [])
        self.assertEqual(wifi[0]["password"], "secret")

    def test_bad_pair_leaves_the_reader_file_absent(self):
        for status in (410, 409, 404):
            reader = []
            outcome = setup_ap.apply(
                {"ssid": "home", "password": "secret", "gateway": "https://gateway.example:8443", "code": "1234"},
                lambda: None, lambda *_a: None, lambda *_a: (status, None),
                lambda _obj: None, reader.append, "r-aa",
            )
            self.assertEqual(outcome, "pair")
            self.assertEqual(reader, [])

    def test_good_pair_stores_the_key(self):
        reader = []

        def pair(gateway, code, ident):
            self.assertEqual(gateway, "https://gateway.example:8443")
            self.assertEqual(code, "1234")
            self.assertEqual(ident, "r-aa")
            return 200, "abc"

        outcome = setup_ap.apply(
            {"ssid": "home", "password": "secret", "gateway": "https://gateway.example:8443", "code": "1234"},
            lambda: None, lambda *_a: None, pair,
            lambda _obj: None, reader.append, "r-aa",
        )
        self.assertEqual(outcome, "paired")
        self.assertEqual(reader[0]["key"], "abc")
        self.assertEqual(reader[0]["gateway"], "https://gateway.example:8443")
        self.assertNotIn("password", reader[0])

    def test_tls_must_stay_verified(self):
        stuck = _Ssl(sticks=False)
        with self.assertRaises(OSError):
            tlsclient.context(stuck)
        good = _Ssl(sticks=True)
        ctx = tlsclient.context(good)
        self.assertEqual(ctx.verify_mode, _Ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)
        self.assertEqual(ctx.loaded, ["isrgrootx1.pem", "isrgrootx2.pem"])


if __name__ == "__main__":
    unittest.main()
