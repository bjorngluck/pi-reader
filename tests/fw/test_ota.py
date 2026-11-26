"""Signed staging, trial rollback, protected paths, and a down gateway."""

import hashlib
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, ROOT)

import board
import boot
import gateway.sign as gsign
import main
import state
import sync
import update


KEY = b"k" * 32


def _manifest(files, core=False, version="1"):
    body = {
        "version": version,
        "channel": "dev",
        "core": core,
        "files": [{
            "path": name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        } for name, data in files],
    }
    return update.sign(body, KEY)


class MapTransport:
    def __init__(self, files, core=False, cut=False):
        manifest = _manifest(files, core=core)
        raw = json.dumps(manifest).encode("utf-8")
        self.files = {"/manifest.json": raw}
        for name, data in files:
            self.files["/files/" + name] = data
        self.cut = cut
        self.posts = []

    def get(self, path):
        if self.cut and path != "/manifest.json":
            raise OSError("cut")
        if path not in self.files:
            raise OSError(path)
        return self.files[path]

    def post(self, path, body):
        self.posts.append((path, body))
        return b"{}"


class OtaTests(unittest.TestCase):
    def test_sign_matches_gateway(self):
        body = {"version": "1", "channel": "dev", "core": False, "files": []}
        self.assertEqual(update.canonical(body), gsign.canonical(body))
        self.assertEqual(update.sign(body, KEY)["hmac"], gsign.sign_manifest(body, KEY)["hmac"])

    def test_good_update_and_menu_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            app = os.path.join(tmp, "app")
            os.makedirs(sd)
            os.makedirs(app)
            with open(os.path.join(app, "main.py"), "wb") as handle:
                handle.write(b"OLD")
            transport = MapTransport([("main.py", b"NEW")])
            hw = board.FakeHardware(sd, app)
            hw.transport = transport
            record = update.fetch(sd, transport, KEY, hw)
            self.assertTrue(update.ready(sd))
            self.assertGreater(hw.blinks, 0)
            self.assertEqual(record["version"], "1")
            hw.pin_value("menu", 0)
            hw.set_wake("menu")
            main.step(hw)
            self.assertTrue(hw.reset_requested)
            self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"NEW")
            self.assertEqual(open(os.path.join(sd, "prev", "main.py"), "rb").read(), b"OLD")
            self.assertFalse(update.ready(sd))

    def test_back_skips(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            app = os.path.join(tmp, "app")
            os.makedirs(sd)
            os.makedirs(app)
            with open(os.path.join(app, "main.py"), "wb") as handle:
                handle.write(b"OLD")
            transport = MapTransport([("main.py", b"NEW")])
            update.fetch(sd, transport, KEY)
            hw = board.FakeHardware(sd, app)
            hw.pin_value("back", 0)
            hw.set_wake("back")
            main.step(hw)
            self.assertFalse(update.ready(sd))
            self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"OLD")

    def test_bad_hmac_bad_hash_and_cut_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            os.makedirs(sd)
            bad = _manifest([("main.py", b"NEW")])
            bad["hmac"] = "0" * 64
            transport = MapTransport([("main.py", b"NEW")])
            transport.files["/manifest.json"] = json.dumps(bad).encode("utf-8")
            with self.assertRaises(update.UpdateError):
                update.fetch(sd, transport, KEY)
            self.assertFalse(update.ready(sd))
            transport = MapTransport([("main.py", b"NEW")])
            transport.files["/files/main.py"] = b"NOPE"
            with self.assertRaises(update.UpdateError) as caught:
                update.fetch(sd, transport, KEY)
            self.assertEqual(str(caught.exception), "bad hash")
            self.assertFalse(update.ready(sd))
            transport = MapTransport([("main.py", b"NEW")], cut=True)
            with self.assertRaises(update.UpdateError):
                update.fetch(sd, transport, KEY)
            self.assertFalse(update.ready(sd))

    def test_protected_refused_unless_core(self):
        manifest = _manifest([("boot.py", b"x")], core=False)
        with self.assertRaises(update.UpdateError):
            update.verify_manifest(manifest, KEY)
        manifest = _manifest([("boot.py", b"x")], core=True)
        self.assertTrue(update.verify_manifest(manifest, KEY))

    def test_trial_rollback_and_good_sleep(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            app = os.path.join(tmp, "app")
            os.makedirs(sd)
            os.makedirs(app)
            with open(os.path.join(app, "main.py"), "wb") as handle:
                handle.write(b"OLD")
            update.save_reader(app, {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:8443",
                "networks": [{"ssid": "example", "password": "x"}],
                "key": "ab" * 16,
            })
            transport = MapTransport([("main.py", b"NEW")])
            hw = board.FakeHardware(sd, app)
            update.fetch(sd, transport, KEY, hw)
            update.install(sd, app, hw)
            self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"NEW")
            self.assertEqual(boot.prepare(sd, app, hw), "trial")
            self.assertEqual(boot.prepare(sd, app, hw), "trial")
            self.assertEqual(boot.prepare(sd, app, hw), "trial")
            self.assertEqual(boot.prepare(sd, app, hw), "rollback")
            self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"OLD")
            update.fetch(sd, transport, KEY, hw)
            update.install(sd, app, hw)
            boot.prepare(sd, app, hw)
            self.assertTrue(boot.good_sleep(sd))
            self.assertEqual(state.load(sd)["trial"], "")
            self.assertFalse(os.path.exists(os.path.join(sd, "prev", "main.py")))

    def test_gateway_down_keeps_reading(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            app = os.path.join(tmp, "app")
            os.makedirs(os.path.join(sd, "books"))
            os.makedirs(os.path.join(app, "ca"))
            with open(os.path.join(ROOT, "app", "ca", "isrg-root-x1.pem"), "rb") as handle:
                pem = handle.read()
            with open(os.path.join(app, "ca", "isrg-root-x1.pem"), "wb") as handle:
                handle.write(pem)
            update.save_reader(app, {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:9",
                "networks": [{"ssid": "example", "password": "x"}],
                "key": KEY.hex(),
            })
            state.save(sd, {"mode": "reading", "profile": "default", "book": "", "page": 3,
                            "partials": 10, "index": 0, "trial": ""})
            hw = board.FakeHardware(sd, app)
            hw.resolve = lambda host: "127.0.0.1"
            hw.ntp_ok = True
            result = sync.sync_now(sd, "default", hw)
            self.assertFalse(result["ok"])
            self.assertEqual(result["reason"], "gateway")
            self.assertEqual(state.load(sd)["page"], 3)
            self.assertFalse(update.ready(sd))

    def test_ntp_fail_skips_until_the_next_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            sd = os.path.join(tmp, "sd")
            app = os.path.join(tmp, "app")
            os.makedirs(sd)
            os.makedirs(app)
            update.save_reader(app, {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:8443",
                "networks": [{"ssid": "example", "password": "x"}],
                "key": KEY.hex(),
            })
            hw = board.FakeHardware(sd, app)
            hw.ntp_ok = False
            first = sync.sync_now(sd, "default", hw)
            self.assertEqual(first, {"ok": False, "reason": "ntp"})
            self.assertFalse(update.ready(sd))
            self.assertEqual(hw.tls_log, [])
            hw.ntp_ok = True
            hw.resolve = lambda host: "127.0.0.1"
            second = sync.sync_now(sd, "default", hw)
            self.assertFalse(second["ok"])
            self.assertNotEqual(second["reason"], "ntp")


if __name__ == "__main__":
    unittest.main()
