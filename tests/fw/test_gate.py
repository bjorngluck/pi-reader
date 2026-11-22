"""From an empty reader: portal setup, then one signed update."""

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
import boot
import gateway.cli as cli
import gateway.store as store
import main
import panel
import setup_ap
import state
import update
import lab


class GateTests(unittest.TestCase):
    def test_portal_then_one_update(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp)
            try:
                app = os.path.join(tmp, "app")
                sd = os.path.join(tmp, "sd")
                os.makedirs(app)
                os.makedirs(sd)
                lab.reader_cas(app, ca_pem)
                with open(os.path.join(app, "main.py"), "wb") as handle:
                    handle.write(b"OLD")
                code, _expires = store.mint(httpd.gateway.data_dir, now=httpd.gateway.now())
                hw = board.FakeHardware(sd, app)
                hw.resolve = lambda host: "127.0.0.1"
                session = setup_ap.Session(hw, app, now=0, rng=_Seq())
                self.assertFalse(hasattr(hw, "show"))
                self.assertEqual(boot.prepare(sd, app, hw), "setup")
                hw.pin_value("menu", 0)
                hw.pin_value("back", 0)
                self.assertEqual(boot.prepare(sd, app, hw), "setup")
                self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"OLD")
                html = setup_ap.page(session)
                self.assertNotIn("kept-secret", html)
                form = {
                    "ssid1": "example",
                    "pass1": "kept-secret",
                    "gateway": "https://gateway.example:%s" % port,
                    "code": code,
                }
                self.assertEqual(setup_ap.save(session, form, 1), "ok")
                saved = update.load_reader(app)
                self.assertTrue(saved["key"])
                self.assertNotIn(saved["key"], setup_ap.page(session))
                self.assertIn("set", setup_ap.page(session))
                hw.pin_value("menu", 1)
                hw.pin_value("back", 1)
                self.assertEqual(boot.prepare(sd, app, hw), "ok")
                src = os.path.join(tmp, "src")
                os.makedirs(src)
                with open(os.path.join(src, "main.py"), "wb") as handle:
                    handle.write(b"NEW")
                cli.cmd_publish(
                    ["--src", src, "--dest", httpd.gateway.publish_dir, "--version", "7", "--channel", "dev"],
                    {"publish": httpd.gateway.publish_dir, "data": httpd.gateway.data_dir, "src": src},
                )
                main.step(hw)
                self.assertTrue(update.ready(sd))
                self.assertEqual(bytes(hw.last_image), bytes(panel.message_image("READY")))
                update.install(sd, app, hw)
                self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"NEW")
                woke = board.FakeHardware(sd, app)
                main.step(woke)
                self.assertEqual(bytes(woke.last_image), bytes(panel.message_image("ready, no books")))
                self.assertEqual(state.load(sd)["mode"], "reading")
                self.assertTrue(woke.panel_awake)
            finally:
                lab.stop_gateway(httpd)

    def test_recovery_from_setup(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp)
            try:
                app = os.path.join(tmp, "app")
                sd = os.path.join(tmp, "sd")
                os.makedirs(app)
                os.makedirs(sd)
                lab.reader_cas(app, ca_pem)
                with open(os.path.join(app, "main.py"), "wb") as handle:
                    handle.write(b"OLD")
                src = os.path.join(tmp, "src")
                os.makedirs(src)
                with open(os.path.join(src, "main.py"), "wb") as handle:
                    handle.write(b"GOOD")
                code, _expires = store.mint(httpd.gateway.data_dir, now=httpd.gateway.now())
                hw = board.FakeHardware(sd, app)
                hw.resolve = lambda host: "127.0.0.1"
                session = setup_ap.Session(hw, app, now=0, rng=_Seq())
                self.assertEqual(setup_ap.save(session, {
                    "ssid1": "example",
                    "pass1": "pw",
                    "gateway": "https://gateway.example:%s" % port,
                    "code": code,
                }, 1), "ok")
                cli.cmd_publish(
                    ["--src", src, "--dest", httpd.gateway.publish_dir, "--version", "8", "--channel", "dev"],
                    {"publish": httpd.gateway.publish_dir, "data": httpd.gateway.data_dir, "src": src},
                )
                hw.pin_value("menu", 0)
                hw.pin_value("back", 0)
                self.assertEqual(boot.prepare(sd, app, hw), "setup")
                session.closed = ""
                self.assertEqual(setup_ap.save(session, {"recover": "1"}, 2), "ok")
                self.assertEqual(open(os.path.join(app, "main.py"), "rb").read(), b"GOOD")
                self.assertEqual(session.status, "recovered")
            finally:
                lab.stop_gateway(httpd)


    def test_timeout_while_unconfigured_redraws_qr(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(tmp, "app")
            sd = os.path.join(tmp, "sd")
            os.makedirs(app)
            os.makedirs(sd)
            hw = board.FakeHardware(sd, app)
            self.assertFalse(hasattr(hw, "show"))
            session = setup_ap.serve(hw, app)
            self.assertEqual(hw.ap["ssid"], session.ssid)
            self.assertEqual(hw.ap["password"], session.password)
            self.assertEqual(hw.ap["ip"], "192.168.4.1")
            self.assertIsNotNone(hw.last_image)
            self.assertEqual(bytes(hw.last_image), bytes(setup_ap.screen(session)))
            self.assertTrue(setup_ap.keep_unconfigured(session, session.started + 600))
            self.assertEqual(session.closed, "")
            self.assertEqual(hw.ap["ssid"], session.ssid)
            self.assertEqual(hw.ap["password"], session.password)
            self.assertEqual(bytes(hw.last_image), bytes(setup_ap.screen(session)))
            self.assertEqual(hw.slept, 0)
            self.assertIn("http://192.168.4.1/", setup_ap.page(session))
            update.save_reader(app, {
                "device_id": "pireader-4455",
                "gateway": "https://gateway.example:8443",
                "networks": [{"ssid": "example", "password": "x"}],
                "key": "ab" * 16,
            })
            later = setup_ap.Session(hw, app, now=0, rng=_Seq())
            self.assertFalse(setup_ap.keep_unconfigured(later, 600))
            self.assertEqual(later.closed, "timeout")


class _Seq:
    def randrange(self, limit):
        return 1


if __name__ == "__main__":
    unittest.main()
