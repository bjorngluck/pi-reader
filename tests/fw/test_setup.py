"""Phone setup saves the network and the code the user typed."""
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
    def test_quote_path_encodes_spaces(self):
        quoted = tlsclient._quote_path("/books/GOT - 01.s14.epbk")
        self.assertEqual(quoted, "/books/GOT%20-%2001.s14.epbk")
        self.assertNotIn(" ", quoted)

    def test_missing_file_needs_setup(self):
        wifi = {"ssid": "home", "password": "secret", "joined": True}
        reader = {"device_id": "r-ab", "gateway": "https://gateway.example:10443", "key": "aa"}
        self.assertFalse(setup_ap.need_setup(wifi, reader))
        self.assertFalse(setup_ap.need_setup(wifi, None))
        self.assertTrue(setup_ap.need_setup(None, reader))
        self.assertFalse(setup_ap.need_setup({"ssid": "home", "password": "secret"}, reader))
        self.assertFalse(setup_ap.need_setup(None, None, {"ssid": "home", "password": "secret"}))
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
            (b"Weak", b"", 1, -80),
            (b"Near", b"", 6, -40),
            (b"Far", b"", 11, -90),
            (b"Mid", b"", 3, -60),
            (b"Near", b"", 6, -55),
        ])
        self.assertEqual(names, ["Near", "Mid", "Weak"])
        listed = setup_ap.form_html(names)
        self.assertIn("type=radio name=ssid", listed)
        self.assertIn("value=\"Near\" checked", listed)
        self.assertIn("Mid", listed)
        self.assertIn("Weak", listed)
        self.assertNotIn("Far", listed)
        self.assertNotIn("/rescan", listed)
        chosen = setup_ap.form_fields({
            "ssid": "Home",
            "ssid_other": "Shed",
            "password": "secret",
            "gateway": "https://gateway.example:10443",
            "code": "1234",
        })
        self.assertEqual(chosen["ssid"], "Shed")

    def test_listen_uses_a_longer_passive_dwell(self):
        buf = setup_ap.iovar_u32("scan_passive_time", 300)
        self.assertTrue(buf.startswith(b"scan_passive_time\x00"))
        self.assertEqual(bytes(buf[-4:]), b"\x2c\x01\x00\x00")

        class _Sta:
            def __init__(self, batches, boom=None):
                self.batches = list(batches)
                self.boom = boom
                self.cmds = []
                self.passive = []

            def ioctl(self, cmd, buf):
                self.cmds.append((cmd, bytes(buf)))

            def scan(self, passive=False):
                self.passive.append(passive)
                if self.boom and not self.batches:
                    raise self.boom
                return self.batches.pop(0)

        one = _Sta([[(b"Near", b"", 1, -40), (b"Mid", b"", 6, -60)]])
        self.assertEqual(setup_ap.listen(one, passes=3), ["Near", "Mid"])
        self.assertEqual(len(one.passive), 3)
        self.assertTrue(all(one.passive))
        self.assertEqual(one.cmds[0][0], setup_ap.SET_VAR)

        full = _Sta([[
            (b"A", b"", 1, -40),
            (b"B", b"", 2, -50),
            (b"C", b"", 3, -60),
        ]])
        self.assertEqual(setup_ap.listen(full, passes=3), ["A", "B", "C"])
        self.assertEqual(len(full.passive), 1)

        empty = _Sta([], OSError("radio"))
        with self.assertRaises(OSError):
            setup_ap.listen(empty, passes=2)

    def test_failed_join_keeps_the_attempt(self):
        wifi = []

        def join(*_args):
            raise OSError("Wrong Wi-Fi password")

        outcome = setup_ap.apply(
            {
                "ssid": "Cafe@Home",
                "password": "nope",
                "gateway": "https://gateway.example:10443",
                "code": "1234",
            },
            lambda: None, join, lambda *_args: None, wifi.append, lambda _obj: None, "r-aa",
        )
        self.assertEqual(outcome, "Wrong Wi-Fi password")
        self.assertEqual(wifi[0]["ssid"], "Cafe@Home")
        self.assertEqual(wifi[0]["password"], "nope")
        page = setup_ap.form_html(["Other"], outcome, wifi[0])
        self.assertIn("type=radio name=ssid", page)
        self.assertIn("value=\"Cafe@Home\" checked", page)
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

    def test_saved_boot_leaves_the_radio_off(self):
        import json
        import tempfile
        joined = []
        real = setup_ap.start_saved
        setup_ap.start_saved = lambda *_a, **_k: joined.append("join")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with open(os.path.join(tmp, "wifi.json"), "w", encoding="utf-8") as handle:
                    json.dump({"ssid": "home", "password": "secret"}, handle)
                setup_ap.run(tmp)
        finally:
            setup_ap.start_saved = real
        self.assertEqual(joined, [])

    def test_radio_off_powers_down_an_active_station(self):
        import sys
        seen = {}

        class Sta:
            def active(self, on=None):
                if on is None:
                    return True
                seen["active"] = on
                return None

            def isconnected(self):
                return True

            def disconnect(self):
                seen["disconnect"] = True

            def deinit(self):
                seen["deinit"] = True

        class Net:
            STA_IF = 0

            def WLAN(self, _which=0):
                return Sta()

        sys.modules["network"] = Net()
        try:
            setup_ap.radio_off()
        finally:
            sys.modules.pop("network", None)
        self.assertTrue(seen.get("disconnect"))
        self.assertFalse(seen.get("active"))
        self.assertTrue(seen.get("deinit"))

    def test_saved_join_does_not_hold_the_book(self):
        import time
        shown = []
        saved = []
        sleeps = []
        seen = {}

        class Sta:
            def active(self, on=None):
                if on is None:
                    return seen.get("active", False)
                seen["active"] = on
                return None

            def deinit(self):
                seen["deinit"] = True

            def scan(self, passive=False):
                seen["scan"] = passive
                return []

            def isconnected(self):
                return False

            def status(self):
                return -1

            def connect(self, ssid, password, security=None):
                seen["ssid"] = ssid
                seen["password"] = password
                seen["security"] = security

            def disconnect(self):
                return None

            def config(self, **kwargs):
                seen["pm"] = kwargs.get("pm")

        class Net:
            STA_IF = 0
            AP_IF = 1

            def WLAN(self, which=0):
                seen["which"] = which
                return Sta()

            def country(self, code):
                seen["country"] = code

        sys.modules["network"] = Net()
        real_show, real_save, real_sleep = setup_ap._show, setup_ap._save, time.sleep
        try:
            setup_ap._show = shown.append
            setup_ap._save = saved.append
            time.sleep = sleeps.append
            setup_ap._join_saved(
                {"ssid": "home", "password": "secret"}, ("home", "secret"))
        finally:
            setup_ap._show, setup_ap._save, time.sleep = real_show, real_save, real_sleep
            sys.modules.pop("network", None)
        self.assertEqual(shown, [])
        self.assertEqual(saved, [])
        self.assertEqual(seen.get("country"), "GB")
        self.assertTrue(seen.get("deinit"))
        self.assertTrue(seen.get("scan"))
        self.assertTrue(seen.get("active"))
        self.assertIn(1, sleeps)
        self.assertIn(3, sleeps)
        self.assertEqual(seen["ssid"], "home")
        self.assertEqual(seen["password"], "secret")
        self.assertIsNone(seen["security"])
        self.assertTrue(seen["active"])

    def test_join_uses_wpa2_psk(self):
        seen = {}

        class _Sta:
            def connect(self, ssid, password, security=None):
                seen["ssid"] = ssid
                seen["password"] = password
                seen["security"] = security

        setup_ap.station_connect(_Sta(), "Home", "secret")
        self.assertEqual(seen["ssid"], "Home")
        self.assertEqual(seen["password"], "secret")
        self.assertIsNone(seen["security"])

    def test_join_saves_the_users_code(self):
        wifi, reader, calls = [], [], []

        def pair(*_args):
            calls.append("pair")

        outcome = setup_ap.apply(
            {"ssid": "home", "password": "secret", "gateway": "https://gateway.example:10443", "code": "mine"},
            lambda: None, lambda *_a: None, pair,
            wifi.append, reader.append, "r-aa",
        )
        self.assertEqual(outcome, "joined")
        self.assertEqual(calls, [])
        self.assertEqual(reader, [])
        self.assertEqual(wifi[-1]["code"], "mine")
        self.assertEqual(wifi[-1]["password"], "secret")
        self.assertTrue(wifi[-1]["joined"])

    def test_tls_connects_to_the_resolved_address(self):
        import sys
        seen = {}

        class _Reader:
            def __init__(self):
                self._sent = False

            def write(self, _data):
                return None

            def read(self, _size):
                if self._sent:
                    return b""
                self._sent = True
                return b"HTTP/1.0 200 OK\r\n\r\n"

            def close(self):
                return None

        class _Sock:
            def connect(self, addr):
                seen["addr"] = addr

            def settimeout(self, _seconds):
                return None

            def close(self):
                return None

        class _Ctx:
            def wrap_socket(self, _sock, server_hostname=None):
                seen["name"] = server_hostname
                return _Reader()

        class _Socket:
            def getaddrinfo(self, host, port):
                seen["lookup"] = (host, port)
                return [(2, 1, 0, "", ("192.0.2.10", port))]

            def socket(self, _family, _kind, _proto=0):
                return _Sock()

        previous = sys.modules.get("socket")
        sys.modules["socket"] = _Socket()
        try:
            status, body = tlsclient._finish(_Ctx(), "gateway.example", 10443, b"GET / HTTP/1.0\r\n\r\n")
        finally:
            if previous is None:
                sys.modules.pop("socket", None)
            else:
                sys.modules["socket"] = previous
        self.assertEqual(seen["lookup"], ("gateway.example", 10443))
        self.assertEqual(seen["addr"], ("192.0.2.10", 10443))
        self.assertEqual(seen["name"], "gateway.example")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")

    def test_tls_save_writes_past_one_chunk(self):
        import sys
        import tempfile

        body = b"EPBK" + (b"x" * (tlsclient._SAVE_CHUNK + 100))

        class _Reader:
            def __init__(self):
                self.payload = b"HTTP/1.0 200 OK\r\n\r\n" + body

            def write(self, _data):
                return None

            def read(self, size):
                part = self.payload[:size]
                self.payload = self.payload[size:]
                return part

            def close(self):
                return None

        class _Sock:
            def connect(self, _addr):
                return None

            def settimeout(self, _seconds):
                return None

            def close(self):
                return None

        class _Ctx:
            def wrap_socket(self, _sock, server_hostname=None):
                return _Reader()

        class _Socket:
            def getaddrinfo(self, host, port):
                return [(2, 1, 0, "", ("192.0.2.10", port))]

            def socket(self, _family, _kind, _proto=0):
                return _Sock()

        previous = sys.modules.get("socket")
        sys.modules["socket"] = _Socket()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                dest = os.path.join(tmp, "book.epbk")
                status = tlsclient._save(
                    _Ctx(), "gateway.example", 10443, b"GET / HTTP/1.0\r\n\r\n", dest)
                self.assertEqual(status, 200)
                with open(dest, "rb") as handle:
                    self.assertEqual(handle.read(), body)
                self.assertFalse(os.path.exists(dest + ".tmp"))
        finally:
            if previous is None:
                sys.modules.pop("socket", None)
            else:
                sys.modules["socket"] = previous

    def test_tls_save_reports_content_length(self):
        import sys
        import tempfile

        body = b"EPBK-body"
        seen = []

        def note(got, total):
            seen.append((got, total))

        class _Reader:
            def __init__(self):
                self.payload = (
                    b"HTTP/1.0 200 OK\r\nContent-Length: %d\r\n\r\n" % len(body)
                ) + body

            def write(self, _data):
                return None

            def read(self, size):
                part = self.payload[:size]
                self.payload = self.payload[size:]
                return part

            def close(self):
                return None

        class _Sock:
            def connect(self, _addr):
                return None

            def settimeout(self, _seconds):
                return None

            def close(self):
                return None

        class _Ctx:
            def wrap_socket(self, _sock, server_hostname=None):
                return _Reader()

        class _Socket:
            def getaddrinfo(self, host, port):
                return [(2, 1, 0, "", ("192.0.2.10", port))]

            def socket(self, _family, _kind, _proto=0):
                return _Sock()

        previous = sys.modules.get("socket")
        sys.modules["socket"] = _Socket()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                dest = os.path.join(tmp, "book.epbk")
                status = tlsclient._save(
                    _Ctx(), "gateway.example", 10443, b"GET / HTTP/1.0\r\n\r\n",
                    dest, note)
                self.assertEqual(status, 200)
        finally:
            if previous is None:
                sys.modules.pop("socket", None)
            else:
                sys.modules["socket"] = previous
        self.assertEqual(seen[0], (0, len(body)))
        self.assertEqual(seen[-1], (len(body), len(body)))

    def test_tls_must_stay_verified(self):
        stuck = _Ssl(sticks=False)
        with self.assertRaises(OSError):
            tlsclient.context(stuck)
        good = _Ssl(sticks=True)
        ctx = tlsclient.context(good)
        self.assertEqual(ctx.verify_mode, _Ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)
        self.assertEqual(ctx.loaded, ["isrgrootx1.pem", "isrgrootx2.pem"])

    def test_setup_ends_with_gp1_high(self):
        import epd
        import main
        panels = []

        class EPD:
            def __init__(self, *_args):
                self.gp1 = 0
                panels.append(self)

            def power_off(self):
                self.gp1 = 1

        real_epd = epd.EPD
        real_draw = main.draw
        real_wait = setup_ap._wait_choice
        epd.EPD = EPD
        main.draw = lambda *_args, **_kwargs: None
        setup_ap._wait_choice = lambda: "read"
        setup_ap._held[0] = None
        try:
            setup_ap.offer()
        finally:
            epd.EPD = real_epd
            main.draw = real_draw
            setup_ap._wait_choice = real_wait
            setup_ap._held[0] = None
        self.assertEqual(len(panels), 1)
        self.assertEqual(panels[0].gp1, 1)

    def test_menu_offer_leaves_the_reader_rail_on(self):
        import epd
        import main
        built = []

        class EPD:
            def __init__(self, *_args):
                built.append(self)

        class Reader:
            def __init__(self):
                self.gp1 = 0
                self.calls = []

            def power_off(self):
                self.gp1 = 1
                self.calls.append("power_off")

        panel = Reader()
        real_epd = epd.EPD
        real_draw = main.draw
        real_wait = setup_ap._wait_choice
        drawn = []
        epd.EPD = EPD
        main.draw = lambda held, *_a, **_k: drawn.append(held)
        setup_ap._wait_choice = lambda: "read"
        setup_ap._held[0] = None
        try:
            setup_ap.offer(panel)
        finally:
            epd.EPD = real_epd
            main.draw = real_draw
            setup_ap._wait_choice = real_wait
            setup_ap._held[0] = None
        self.assertEqual(built, [])
        self.assertEqual(drawn, [panel])
        self.assertEqual(panel.calls, [])
        self.assertEqual(panel.gp1, 0)


if __name__ == "__main__":
    unittest.main()
