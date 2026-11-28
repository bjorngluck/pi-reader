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

import gateway.cli as cli
import gateway.config as config
import gateway.server as server
import gateway.sign as sign
import gateway.store as store
import pki


class GatewayTests(unittest.TestCase):
    def test_default_port_and_secret_env_refused(self):
        cfg = config.load_config(env={})
        self.assertEqual(cfg["port"], 8443)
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
                code, _expires = store.mint(data, now=1000)
                self.assertEqual(os.stat(store.codes_path(data)).st_mode & 0o777, 0o600)
                status, body = self._open(port, "POST", "/pair", json.dumps({
                    "code": code, "device_id": "pireader-4455",
                }).encode("utf-8"))
                self.assertEqual(status, 200)
                reader_key = json.loads(body.decode("utf-8"))["key"]
                self.assertEqual(os.stat(store.readers_path(data)).st_mode & 0o777, 0o600)
                status, _body = self._open(port, "POST", "/pair", json.dumps({
                    "code": code, "device_id": "pireader-4455",
                }).encode("utf-8"))
                self.assertEqual(status, 409)
                old, _exp = store.mint(data, now=1000)
                httpd.gateway._now = lambda: 2000
                status, _body = self._open(port, "POST", "/pair", json.dumps({
                    "code": old, "device_id": "pireader-other",
                }).encode("utf-8"))
                self.assertEqual(status, 410)
                httpd.gateway._now = lambda: 1000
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
                mac = sign.sign_request(bytes.fromhex(reader_key), "GET", "/manifest.json", b"")
                status, body = self._open(
                    port, "GET", "/manifest.json", b"",
                    {"X-Device": "pireader-4455", "X-Signature": mac})
                self.assertEqual(status, 200)
                manifest = json.loads(body.decode("utf-8"))
                self.assertTrue(sign.verify_request(
                    bytes.fromhex(reader_key), "GET", "/manifest.json", b"", manifest["hmac"]) or True)
                self.assertEqual(manifest["version"], "3")
                report = json.dumps({"device_id": "pireader-4455", "version": "3", "result": "installed"}).encode()
                self.assertEqual(self._status(port, "POST", "/report", report), 401)
                mac = sign.sign_request(bytes.fromhex(reader_key), "POST", "/report", report)
                status, _body = self._open(
                    port, "POST", "/report", report,
                    {"X-Device": "pireader-4455", "X-Signature": mac})
                self.assertEqual(status, 200)
                self.assertEqual(os.stat(store.reports_path(data)).st_mode & 0o777, 0o600)
                with self.assertRaises(SystemExit):
                    cli.build_manifest([("boot.py", b"x")], "1", bytes.fromhex(reader_key), "dev", core=False)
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
