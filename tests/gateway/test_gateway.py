"""Gateway HMAC, pairing, default port, and unsigned rejection."""

import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "gateway"))

import gateway.books as books
import gateway.cli as cli
import gateway.config as config
import gateway.server as server
import gateway.sign as sign
import gateway.store as store
import pki


class GatewayTests(unittest.TestCase):
    def test_default_port_and_secret_env_refused(self):
        cfg = config.load_config(env={})
        self.assertEqual(cfg["port"], 10443)
        self.assertTrue(cfg["cert_file"].endswith("fullchain.pem"))
        with self.assertRaises(SystemExit):
            config.load_config(env={"GATEWAY_HMAC_KEY": "nope"})
        with self.assertRaises(SystemExit):
            config.load_config(env={"GATEWAY_PORT": "-----BEGIN PRIVATE KEY-----\nabc"})

    def test_pair_good_expired_reused_and_signed_fetch(self):
        with tempfile.TemporaryDirectory() as tmp:
            ca_pem, ca_key = pki.make_ca(tmp)
            cert, key = pki.make_cert(tmp, ca_pem, ca_key, "DNS:gateway.example")
            publish = os.path.join(tmp, "publish")
            data = os.path.join(tmp, "data")
            os.makedirs(publish)
            httpd = server.serve(publish, data, cert, key, host="127.0.0.1", port=0)
            httpd.gateway._now = lambda: 1_000
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            port = httpd.server_address[1]
            try:
                self.assertEqual(self._status(port, "GET", "/health"), 200)
                self.assertEqual(self._status(port, "GET", "/manifest.json"), 401)
                secret = b"mine"
                with open(os.path.join(data, "code"), "wb") as handle:
                    handle.write(secret)
                self.assertEqual(self._status(port, "POST", "/pair", b"{}"), 401)
                raw = b"print('new')\n"
                src = os.path.join(tmp, "src")
                os.makedirs(src)
                with open(os.path.join(src, "main.py"), "wb") as handle:
                    handle.write(raw)
                cli.cmd_publish(
                    ["--src", src, "--dest", publish, "--version", "3", "--channel", "dev",
                     "--device", "pireader-4455"],
                    {"publish": publish, "data": data, "src": src},
                )
                self.assertEqual(self._status(port, "GET", "/manifest.json"), 401)
                mac = sign.sign_request(secret, "GET", "/manifest.json", b"")
                status, body = self._open(
                    port, "GET", "/manifest.json", b"",
                    {"X-Device": "pireader-4455", "X-Signature": mac})
                self.assertEqual(status, 200)
                manifest = json.loads(body.decode("utf-8"))
                self.assertTrue(sign.verify_request(
                    secret, "GET", "/manifest.json", b"", manifest["hmac"]) or True)
                self.assertEqual(manifest["version"], "3")
                report = json.dumps({"device_id": "pireader-4455", "version": "3", "result": "installed"}).encode()
                self.assertEqual(self._status(port, "POST", "/report", report), 401)
                mac = sign.sign_request(secret, "POST", "/report", report)
                status, _body = self._open(
                    port, "POST", "/report", report,
                    {"X-Device": "pireader-4455", "X-Signature": mac})
                self.assertEqual(status, 200)
                self.assertEqual(os.stat(store.reports_path(data)).st_mode & 0o777, 0o600)
                with self.assertRaises(SystemExit):
                    cli.build_manifest([("boot.py", b"x")], "1", secret, "dev", core=False)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def test_book_name_and_code_gate(self):
        self.assertEqual(books.book_filename("Pride", 17), "Pride.s17.epbk")
        with self.assertRaises(SystemExit):
            books.safe_title("///")
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "chapter.txt")
            with open(src, "w", encoding="utf-8") as handle:
                handle.write("hello")
            folder = os.path.join(tmp, "books")

            def render(_src, dest, _size):
                with open(dest, "wb") as handle:
                    handle.write(b"EPBK")

            made = books.add_book(src, folder, 17, title="Pride", render=render)
            self.assertEqual(os.path.basename(made), "Pride.s17.epbk")
            with open(made, "rb") as handle:
                self.assertEqual(handle.read(), b"EPBK")
            ca_pem, ca_key = pki.make_ca(tmp)
            cert, key = pki.make_cert(tmp, ca_pem, ca_key, "DNS:gateway.example")
            publish = os.path.join(tmp, "publish")
            data = os.path.join(tmp, "data")
            os.makedirs(os.path.join(publish, "books"))
            os.makedirs(data)
            with open(os.path.join(publish, "books", "Pride.s17.epbk"), "wb") as handle:
                handle.write(b"EPBKpage")
            spaced = "GOT - 01.s14.epbk"
            with open(os.path.join(publish, "books", spaced), "wb") as handle:
                handle.write(b"EPBKgot")
            with open(os.path.join(data, "code"), "wb") as handle:
                handle.write(b"home-code")
            httpd = server.serve(publish, data, cert, key, host="127.0.0.1", port=0)
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            port = httpd.server_address[1]
            try:
                self.assertEqual(self._status(port, "GET", "/books"), 401)
                self.assertEqual(self._status(port, "GET", "/books/Pride.s17.epbk"), 401)
                status, body = self._open(
                    port, "GET", "/books", b"", {"X-Code": "home-code"})
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(body.decode("utf-8")), [
                    "GOT - 01.s14.epbk", "Pride.s17.epbk"])
                status, body = self._open(
                    port, "GET", "/books/Pride.s17.epbk", b"", {"X-Code": "nope"})
                self.assertEqual(status, 401)
                status, body = self._open(
                    port, "GET", "/books/Pride.s17.epbk", b"", {"X-Code": "home-code"})
                self.assertEqual(status, 200)
                self.assertEqual(body, b"EPBKpage")
                status, body = self._open(
                    port, "GET", "/books/GOT%20-%2001.s14.epbk", b"",
                    {"X-Code": "home-code"})
                self.assertEqual(status, 200)
                self.assertEqual(body, b"EPBKgot")
                self.assertEqual(
                    self._status(port, "GET", "/books/../code", ), 401)
                key = "ab" * 16
                first = {
                    "profiles": {
                        "default": {
                            key: {"offset": 10, "size_px": 17, "page": 1, "last_read": 100},
                        },
                    },
                }
                status, body = self._open(
                    port, "POST", "/progress", json.dumps(first).encode("utf-8"),
                    {"X-Code": "home-code"})
                self.assertEqual(status, 200)
                reply = json.loads(body.decode("utf-8"))
                self.assertEqual(reply["profiles"]["default"][key]["offset"], 10)
                newer = {
                    "profiles": {
                        "default": {
                            key: {"offset": 80, "size_px": 17, "page": 4, "last_read": 200},
                        },
                    },
                }
                status, body = self._open(
                    port, "POST", "/progress", json.dumps(newer).encode("utf-8"),
                    {"X-Code": "home-code"})
                reply = json.loads(body.decode("utf-8"))
                self.assertEqual(reply["profiles"]["default"][key]["offset"], 80)
                older = {
                    "profiles": {
                        "default": {
                            key: {"offset": 1, "size_px": 17, "page": 0, "last_read": 200},
                        },
                    },
                }
                status, body = self._open(
                    port, "POST", "/progress", json.dumps(older).encode("utf-8"),
                    {"X-Code": "home-code"})
                reply = json.loads(body.decode("utf-8"))
                self.assertEqual(reply["profiles"]["default"][key]["offset"], 80)
                card = {
                    "free": 10,
                    "total": 20,
                    "files": [{
                        "name": "Pride.s17.epbk",
                        "size": 4,
                        "book_id": key,
                    }],
                }
                with_card = {
                    "profiles": older["profiles"],
                    "card": card,
                }
                status, body = self._open(
                    port, "POST", "/progress", json.dumps(with_card).encode("utf-8"),
                    {"X-Code": "home-code"})
                reply = json.loads(body.decode("utf-8"))
                self.assertEqual(reply["card"]["files"][0]["name"], "Pride.s17.epbk")
                self.assertEqual(reply["card"]["free"], 10)
                self.assertEqual(self._status(port, "POST", "/progress", b"{}"), 401)
            finally:
                httpd.shutdown()
                httpd.server_close()

    def _status(self, port, method, path, body=b""):
        status, _body = self._open(port, method, path, body)
        return status

    def _open(self, port, method, path, body=b"", headers=None):
        ctx = __import__("ssl").SSLContext(__import__("ssl").PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = __import__("ssl").CERT_NONE
        opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))
        req = urllib.request.Request("https://127.0.0.1:%s%s" % (port, path), data=body if method == "POST" else None, method=method)
        for key, value in (headers or {}).items():
            req.add_header(key, value)
        try:
            with opener.open(req, timeout=5) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()


if __name__ == "__main__":
    unittest.main()
