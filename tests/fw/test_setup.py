"""Setup portal: blank fields, secrets, one client, idle, QR, bad credentials."""

import hashlib
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import panel
import qr
import setup_ap
import update


WIFI = "WIFI:T:WPA;S:pireader-4455;P:abcd2345;;"
WIFI_HASH = "2c5fed3be420cbf78ba228f8f324f236a8be42176ee956aaa9a748d28e7776b1"


class SetupTests(unittest.TestCase):
    def test_qr_matches_the_wifi_string(self):
        self.assertEqual(setup_ap.wifi_payload("pireader-4455", "abcd2345"), WIFI)
        grid = qr.matrix(WIFI)
        raw = bytes(cell for row in grid for cell in row)
        self.assertEqual(len(grid), 29)
        self.assertEqual(hashlib.sha256(raw).hexdigest(), WIFI_HASH)
        self.assertEqual(grid[0][0], 1)
        hw = board.FakeHardware("/tmp", "/tmp")
        hw._mac = "001122334455"
        session = setup_ap.Session(hw, "/tmp", now=0, rng=_Seq())
        image = setup_ap.screen(session)
        self.assertGreater(sum(image), 10)

    def test_one_client_idle_and_cap(self):
        hw = board.FakeHardware("/tmp", "/tmp")
        session = setup_ap.Session(hw, "/tmp", now=0, rng=_Seq())
        self.assertTrue(setup_ap.accept_client(session, "c1", 0))
        self.assertFalse(setup_ap.accept_client(session, "c2", 10))
        self.assertEqual(session.max_clients, 1)
        self.assertEqual(hw.start_ap("a", "b") or True, True)
        self.assertEqual(hw.ap["max_clients"], 1)
        fresh = setup_ap.Session(hw, "/tmp", now=0, rng=_Seq())
        setup_ap.poll(fresh, 300)
        self.assertEqual(fresh.closed, "idle")
        later = setup_ap.Session(hw, "/tmp", now=0, rng=_Seq())
        self.assertTrue(setup_ap.accept_client(later, "c1", 100))
        setup_ap.poll(later, 600)
        self.assertEqual(later.closed, "timeout")

    def test_blank_keeps_old_and_secrets_render_as_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            hw = board.FakeHardware(tmp, tmp)
            hw.probe_gateway = lambda url, key, device: True
            old = {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:8443",
                "networks": [{"ssid": "example", "password": "kept-secret"}],
                "key": "ab" * 16,
            }
            update.save_reader(tmp, old)
            session = setup_ap.Session(hw, tmp, now=0, rng=_Seq())
            html = setup_ap.page(session)
            self.assertIn("set", html)
            self.assertNotIn("kept-secret", html)
            self.assertNotIn(old["key"], html)
            form = {
                "ssid1": "",
                "pass1": "",
                "ssid2": "",
                "pass2": "",
                "ssid3": "",
                "pass3": "",
                "gateway": "",
                "code": "",
                "key": "",
            }
            self.assertEqual(setup_ap.save(session, form, 0), "ok")
            self.assertEqual(session.closed, "saved")
            saved = update.load_reader(tmp)
            self.assertEqual(saved["networks"][0]["password"], "kept-secret")
            self.assertEqual(saved["gateway"], old["gateway"])
            self.assertEqual(saved["key"], old["key"])

    def test_http_gateway_and_bad_wifi_keep_the_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            hw = board.FakeHardware(tmp, tmp)
            old = {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:8443",
                "networks": [{"ssid": "example", "password": "kept-secret"}],
                "key": "cd" * 16,
            }
            update.save_reader(tmp, old)
            before = open(update.config_path(tmp), "rb").read()
            session = setup_ap.Session(hw, tmp, now=0, rng=_Seq())
            bad_url = dict(ssid1="example", pass1="", gateway="http://gateway.example:8443")
            self.assertEqual(setup_ap.save(session, bad_url, 0), "fail")
            self.assertEqual(open(update.config_path(tmp), "rb").read(), before)
            hw.bad_passwords.add("wrong")
            bad_wifi = dict(ssid1="example", pass1="wrong", gateway="https://gateway.example:8443")
            self.assertEqual(setup_ap.save(session, bad_wifi, 1), "fail")
            self.assertEqual(open(update.config_path(tmp), "rb").read(), before)

    def test_raw_key_is_stored(self):
        with tempfile.TemporaryDirectory() as tmp:
            hw = board.FakeHardware(tmp, tmp)
            hw.probe_gateway = lambda url, key, device: key == "ab" * 16
            session = setup_ap.Session(hw, tmp, now=0, rng=_Seq())
            form = {
                "ssid1": "example",
                "pass1": "secret",
                "gateway": "https://gateway.example:8443",
                "key": "ab" * 16,
            }
            self.assertEqual(setup_ap.save(session, form, 0), "ok")
            self.assertEqual(update.load_reader(tmp)["key"], "ab" * 16)
            self.assertEqual(session.closed, "saved")

    def test_wifi_order(self):
        hw = board.FakeHardware("/tmp", "/tmp")
        hw.bad_passwords.add("nope")
        ok = update.try_wifi(hw, [
            {"ssid": "first", "password": "nope"},
            {"ssid": "second", "password": "yes"},
        ])
        self.assertTrue(ok)
        self.assertEqual(hw.wifi_attempts[0][0], "first")
        self.assertEqual(hw.wifi_attempts[1][0], "second")

    def test_ap_address_matches_screen_and_page(self):
        hw = board.FakeHardware("/tmp", "/tmp")
        self.assertFalse(hasattr(hw, "show"))
        session = setup_ap.serve(hw, "/tmp")
        self.assertEqual(hw.ap["ip"], board.AP_IP)
        self.assertEqual(session.portal, "http://192.168.4.1/")
        self.assertEqual(hw.ap["ssid"], session.ssid)
        self.assertEqual(hw.ap["password"], session.password)
        html = setup_ap.page(session)
        self.assertIn("http://192.168.4.1/", html)
        image = setup_ap.screen(session)
        self.assertEqual(bytes(hw.last_image), bytes(image))
        blank = bytearray(panel.PAGE)
        panel.draw_text(blank, session.portal[:40], 16, 64)
        panel.draw_text(blank, session.ssid[:24], 16, 16)
        panel.draw_text(blank, session.password[:24], 16, 40)
        for index, value in enumerate(blank):
            if value:
                self.assertEqual(image[index] & value, value)


class _Seq:
    def randrange(self, limit):
        return 0


if __name__ == "__main__":
    unittest.main()
