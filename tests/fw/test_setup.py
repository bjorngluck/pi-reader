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
        kept = []
        again = setup_ap.saved_password({"password": password}, b"\xff" * 8, kept.append)
        self.assertEqual(again, password)
        self.assertEqual(kept, [])
        made = setup_ap.saved_password(None, b"\x10\x11\x12\x13\x14\x15\x16\x17", kept.append)
        self.assertEqual(made, password)
        self.assertEqual(kept, [{"password": password}])
        lines = setup_ap.panel_lines(password)
        self.assertEqual(setup_ap._error_lines(OSError("sd baud"))[0], "OSError")
        self.assertIn("sd baud", setup_ap._error_lines(OSError("sd baud"))[1])
        self.assertIn("Press home to set up Wi-Fi", setup_ap.confirm_lines())
        self.assertIn("Press menu to read", setup_ap.confirm_lines())
        self.assertNotIn("back", " ".join(setup_ap.confirm_lines()).lower())
        self.assertIn("Please connect to WiFi to setup the Pi Reader", lines)
        self.assertIn("Wifi Network:", lines)
        self.assertIn("Password:", lines)
        self.assertIn(password, lines)
        self.assertIn("Open Browser and go to", lines)
        rows = setup_ap.layout(lines)
        self.assertTrue(all(row[1] == 2 for row in rows))
        self.assertTrue(all(len(row[0]) <= 26 for row in rows))
        self.assertIn(password, [row[0] for row in rows])
        self.assertGreater(rows[0][3], 80)
        self.assertLess(rows[-1][3], 700)
        mid = (rows[0][3] + rows[-1][3]) // 2
        self.assertGreater(mid, 280)
        self.assertLess(mid, 520)
        for text, scale, x, _y in rows:
            self.assertGreaterEqual(x, 0)
            self.assertLessEqual(x + 8 * len(text) * scale, 480)
        page = setup_ap.form_html()
        self.assertIn("width=device-width", page)
        self.assertIn("font-size:22px", page)
        self.assertIn("Show password", page)
        self.assertIn("id=pw", page)
        self.assertEqual(
            setup_ap.parse_form("ssid=Cafe%40Home&password=a%40b")["ssid"],
            "Cafe@Home",
        )
        self.assertEqual(
            setup_ap.parse_form("ssid=Cafe@Home&password=secret")["ssid"],
            "Cafe@Home",
        )
        self.assertIn("Wifi Network", page)
        self.assertIn("href=\"/rescan\"", page)
        self.assertIn("Wrong Wi-Fi password", setup_ap.form_html(None, "Wrong Wi-Fi password"))
        self.assertEqual(setup_ap.failure_lines("Wrong Wi-Fi password", "samepass")[0], "Wrong Wi-Fi password")
        self.assertEqual(setup_ap.ap_should_stop(False, False, 179000), ("", False))
        self.assertEqual(setup_ap.ap_should_stop(False, False, 180000), ("nobody", False))
        self.assertEqual(setup_ap.ap_should_stop(False, True, 180000), ("", True))
        self.assertEqual(setup_ap.ap_should_stop(True, False, 1000), ("", True))
        self.assertEqual(setup_ap.ap_should_stop(True, False, 180000), ("nobody", True))
        self.assertEqual(setup_ap.choice_for("menu", False), "read")
        self.assertEqual(setup_ap.choice_for("home", False), "setup")
        self.assertEqual(setup_ap.choice_for("next", False), "")

        class _StatusAp:
            def status(self, _key):
                return 3

        class _StationAp:
            def status(self, _key):
                return [("aa",)]

        self.assertFalse(setup_ap._ap_has_client(_StatusAp()))
        self.assertTrue(setup_ap._ap_has_client(_StationAp()))
        names = setup_ap.network_names([
            (b"Home",), (b"Home",), (b"",), ("Cafe",),
        ])
        self.assertEqual(names, ["Cafe", "Home"])
        listed = setup_ap.form_html(names)
        self.assertIn("<select name=ssid>", listed)
        self.assertIn("Cafe", listed)
        self.assertIn("href=\"/rescan\"", listed)
        self.assertEqual(setup_ap.merge_names(["Home"], ["Home", "Shed"], ["Cafe@Home"]), ["Cafe@Home", "Home", "Shed"])
        chosen = setup_ap.form_fields({
            "ssid": "Home",
            "ssid_other": "Shed",
            "password": "secret",
            "gateway": "https://gateway.example:8443",
            "code": "1234",
        })
        self.assertEqual(chosen["ssid"], "Shed")

    def test_failed_join_keeps_the_attempt(self):
        wifi = []

        def join(*_args):
            raise OSError("Wrong Wi-Fi password")

        outcome = setup_ap.apply(
            {
                "ssid": "Cafe@Home",
                "password": "nope",
                "gateway": "https://gateway.example:8443",
                "code": "1234",
            },
            lambda: None, join, lambda *_args: None, wifi.append, lambda _obj: None, "r-aa",
        )
        self.assertEqual(outcome, "Wrong Wi-Fi password")
        self.assertEqual(wifi[0]["ssid"], "Cafe@Home")
        self.assertEqual(wifi[0]["password"], "nope")
        page = setup_ap.form_html(["Other"], outcome, wifi[0])
        self.assertIn("<select name=ssid>", page)
        self.assertIn("value=\"Cafe@Home\" selected", page)
        self.assertIn("value=\"nope\"", page)
        self.assertIn("value=\"1234\"", page)
        self.assertEqual(setup_ap.failure_lines(outcome, "ap-pass", "Cafe@Home")[2], "Tried:")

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
