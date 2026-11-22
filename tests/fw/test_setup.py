"""Setup portal: blank fields, secrets, one client, idle, QR, bad credentials."""

import hashlib
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

import board
import panel
import qr
import setup_ap
import tlsclient
import update
import lab
import pki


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

    def test_root_override_validate_keep_reset_and_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp)
            try:
                app = os.path.join(tmp, "app")
                sd = os.path.join(tmp, "sd")
                os.makedirs(app)
                os.makedirs(sd)
                lab.reader_cas(app, ca_pem)
                with open(ca_pem, "r", encoding="utf-8") as handle:
                    good = handle.read()
                other_pem, _other_key = pki.make_ca(tmp, "other")
                with open(other_pem, "r", encoding="utf-8") as handle:
                    bad = handle.read()
                self.assertTrue(tlsclient.parse_root_pem(good))
                self.assertEqual(tlsclient.parse_root_pem("not a cert"), "")
                self.assertEqual(tlsclient.parse_root_pem(good + "\n" + good), "")
                huge = tlsclient.PEM_BEGIN + "\n" + ("A" * 5000) + "\n" + tlsclient.PEM_END
                self.assertGreater(len(huge), tlsclient.PEM_MAX)
                self.assertEqual(tlsclient.parse_root_pem(huge), "")
                hw = board.FakeHardware(sd, app)
                hw.resolve = lambda host: "127.0.0.1"
                session = setup_ap.Session(hw, app, now=0, rng=_Seq())
                gateway = "https://gateway.example:%s" % port
                uploaded = _multipart(good, gateway)
                form = setup_ap.parse_request(
                    uploaded, "multipart/form-data; boundary=bound")
                self.assertIn("BEGIN CERTIFICATE", form["rootfile"])
                self.assertEqual(setup_ap.save(session, form, 1), "ok")
                saved = update.load_reader(app)
                self.assertEqual(tlsclient.parse_root_pem(saved["roots"][0]), tlsclient.parse_root_pem(good))
                self.assertEqual(len(saved["roots"]), 1)
                self.assertFalse(os.path.exists(os.path.join(sd, "reader.json")))
                self.assertFalse(os.path.exists(os.path.join(sd, "ca", "override-1.pem")))
                paths = tlsclient.ca_paths(app)
                self.assertTrue(paths[0].endswith("override-1.pem"))
                self.assertTrue(paths[0].startswith(app))
                with open(paths[0], "r", encoding="utf-8") as handle:
                    self.assertEqual(tlsclient.fingerprint(handle.read()), tlsclient.fingerprint(good))
                for name in ("ca/isrg-root-x1.pem", "ca/isrg-root-x2.pem"):
                    os.remove(os.path.join(app, name))
                status, _body = tlsclient.https_request(
                    "GET", gateway + "/health", b"", None, None, tlsclient.ca_paths(app), hw, sign=False)
                self.assertEqual(status, 200)
                self.assertTrue(hw.tls_ca.endswith("override-1.pem"))
                label = tlsclient.root_label(app)
                self.assertEqual(label, "sha256:" + tlsclient.fingerprint(good))
                image = setup_ap.screen(session)
                blank = bytearray(panel.PAGE)
                panel.draw_text(blank, label[:40], 16, 88)
                for index, value in enumerate(blank):
                    if value:
                        self.assertEqual(image[index] & value, value)
                html = setup_ap.page(session)
                self.assertIn(label, html)
                self.assertNotIn("BEGIN CERTIFICATE", html)
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {
                    "ssid1": "",
                    "pass1": "",
                    "gateway": "",
                    "root": "",
                }, 2), "ok")
                self.assertEqual(
                    tlsclient.parse_root_pem(update.load_reader(app)["roots"][0]),
                    tlsclient.parse_root_pem(good))
                before = open(update.config_path(app), "rb").read()
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {"root": "garbage"}, 3), "fail")
                self.assertEqual(session.status, "bad cert")
                self.assertEqual(open(update.config_path(app), "rb").read(), before)
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {"root": huge}, 4), "fail")
                self.assertEqual(open(update.config_path(app), "rb").read(), before)
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {"root": bad}, 5), "fail")
                self.assertEqual(session.status, "failed")
                kept = update.load_reader(app)
                self.assertEqual(tlsclient.fingerprint(kept["roots"][0]), tlsclient.fingerprint(good))
                lab.reader_cas(app, ca_pem)
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {"reset_roots": "1"}, 6), "ok")
                cleared = update.load_reader(app)
                self.assertFalse(cleared.get("roots"))
                self.assertEqual(tlsclient.root_label(app), "let's encrypt default")
                self.assertIn("let's encrypt default", setup_ap.page(session))
                defaults = tlsclient.ca_paths(app)
                self.assertTrue(defaults[0].endswith("isrg-root-x1.pem"))
                self.assertTrue(defaults[1].endswith("isrg-root-x2.pem"))
                with open(os.path.join(app, "main.py"), "wb") as handle:
                    handle.write(b"OLD")
                update.save_reader(app, dict(cleared, roots=[tlsclient.parse_root_pem(good)]))
                transport = _Transport(b"NEW")
                update.fetch(sd, transport, _KEY, hw)
                update.install(sd, app, hw)
                self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"NEW")
                after = update.load_reader(app)
                self.assertEqual(tlsclient.fingerprint(after["roots"][0]), tlsclient.fingerprint(good))
                self.assertFalse(os.path.exists(os.path.join(sd, "reader.json")))
                self.assertTrue(update.is_protected("ca/override-1.pem"))
                blocked = update.sign({
                    "version": "9",
                    "channel": "dev",
                    "core": False,
                    "files": [{"path": "ca/override-1.pem", "sha256": "aa", "size": 1}],
                }, _KEY)
                with self.assertRaises(update.UpdateError):
                    update.verify_manifest(blocked, _KEY)
            finally:
                lab.stop_gateway(httpd)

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


_KEY = b"k" * 32


def _multipart(pem, gateway):
    parts = [
        b"--bound\r\nContent-Disposition: form-data; name=\"ssid1\"\r\n\r\nexample\r\n",
        b"--bound\r\nContent-Disposition: form-data; name=\"pass1\"\r\n\r\nsecret\r\n",
        b"--bound\r\nContent-Disposition: form-data; name=\"gateway\"\r\n\r\n"
        + gateway.encode("utf-8") + b"\r\n",
        b"--bound\r\nContent-Disposition: form-data; name=\"rootfile\"; filename=\"root.pem\"\r\n"
        b"Content-Type: application/x-pem-file\r\n\r\n" + pem.encode("utf-8") + b"\r\n",
        b"--bound--\r\n",
    ]
    return b"".join(parts)


class _Transport:
    def __init__(self, payload):
        manifest = update.sign({
            "version": "4",
            "channel": "dev",
            "core": False,
            "files": [{
                "path": "main.py",
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size": len(payload),
            }],
        }, _KEY)
        raw = json.dumps(manifest).encode("utf-8")
        self.files = {"/manifest.json": raw, "/files/main.py": payload}

    def get(self, path):
        return self.files[path]

    def post(self, path, body):
        return b"{}"


if __name__ == "__main__":
    unittest.main()
