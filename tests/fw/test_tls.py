"""Reader TLS: port in the URL, two roots, wrong CA, hostname, wildcard, reload."""

import hashlib
import os
import signal
import socket
import ssl
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)

import board
import gateway.server as gserver
import pki
import sync
import tlsclient
import update
import lab


def _peer(host, port, ca_pem):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = True
    ctx.verify_mode = ssl.CERT_REQUIRED
    ctx.load_verify_locations(cafile=ca_pem)
    raw = socket.create_connection(("127.0.0.1", port), 5)
    tls = ctx.wrap_socket(raw, server_hostname=host)
    try:
        tls.sendall(b"GET /health HTTP/1.0\r\nHost: %s\r\n\r\n" % host.encode("ascii"))
        data = b""
        while b"\r\n" not in data:
            block = tls.recv(64)
            if not block:
                break
            data += block
        der = tls.getpeercert(binary_form=True)
    finally:
        tls.close()
    return hashlib.sha256(der).hexdigest(), data


class TlsTests(unittest.TestCase):
    def test_parse_host_and_port(self):
        roots = tlsclient.ca_paths(os.path.join(ROOT, "app"))
        self.assertEqual(len(roots), 2)
        self.assertTrue(roots[0].endswith("isrg-root-x1.pem"))
        self.assertTrue(roots[1].endswith("isrg-root-x2.pem"))
        self.assertEqual(tlsclient.parse_https("https://gateway.example:8443/health"), ("gateway.example", 8443))
        self.assertEqual(tlsclient.parse_https("https://gateway.example/health"), ("gateway.example", 443))
        with self.assertRaises(tlsclient.TlsError):
            tlsclient.parse_https("http://gateway.example/")

    def test_url_with_port_checks_host_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp)
            try:
                app = os.path.join(tmp, "app")
                os.makedirs(app)
                lab.reader_cas(app, ca_pem)
                hw = board.FakeHardware(tmp, app)
                hw.resolve = lambda host: "127.0.0.1"
                url = "https://gateway.example:%s/health" % port
                status, _body = tlsclient.https_request(
                    "GET", url, b"", None, None, tlsclient.ca_paths(app), hw, sign=False)
                self.assertEqual(status, 200)
                self.assertEqual(hw.tls_hosts, ["gateway.example"])
                self.assertIn(port, hw.tls_ports)
                self.assertTrue(any(line.startswith("tls mem_free before=") for line in hw.tls_log))
                self.assertTrue(any(line.startswith("tls mem_free after=") for line in hw.tls_log))
            finally:
                lab.stop_gateway(httpd)

    def test_two_roots_then_wrong_ca_and_hostname(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp, san="DNS:gateway.example")
            try:
                wrong_pem, _wrong_key = pki.make_ca(tmp, "other")
                app = os.path.join(tmp, "app")
                os.makedirs(app)
                lab.reader_cas(app, wrong_pem, ca_pem)
                hw = board.FakeHardware(tmp, app)
                hw.resolve = lambda host: "127.0.0.1"
                url = "https://gateway.example:%s/health" % port
                status, _body = tlsclient.https_request(
                    "GET", url, b"", None, None, tlsclient.ca_paths(app), hw, sign=False)
                self.assertEqual(status, 200)
                self.assertTrue(hw.tls_ca.endswith("isrg-root-x2.pem"))
                only = os.path.join(tmp, "only")
                os.makedirs(only)
                lab.reader_cas(only, wrong_pem)
                hw2 = board.FakeHardware(tmp, only)
                hw2.resolve = lambda host: "127.0.0.1"
                with self.assertRaises(tlsclient.TlsError):
                    tlsclient.https_request(
                        "GET", url, b"", None, None, tlsclient.ca_paths(only), hw2, sign=False)
            finally:
                lab.stop_gateway(httpd)
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp, san="DNS:other.example")
            try:
                app = os.path.join(tmp, "app")
                os.makedirs(app)
                lab.reader_cas(app, ca_pem)
                update.save_reader(app, {
                    "device_id": "pireader-4455",
                    "gateway": "https://gateway.example:%s" % port,
                    "networks": [{"ssid": "example", "password": "x"}],
                    "key": "ab" * 16,
                })
                hw = board.FakeHardware(tmp, app)
                hw.resolve = lambda host: "127.0.0.1"
                result = sync.sync_now(tmp, "default", hw)
                self.assertEqual(result["reason"], "tls")
                self.assertFalse(update.ready(tmp))
            finally:
                lab.stop_gateway(httpd)

    def test_wildcard_hostname(self):
        with tempfile.TemporaryDirectory() as tmp:
            httpd, port, ca_pem, _ca_key = lab.start_gateway(tmp, san="DNS:*.example.com")
            try:
                app = os.path.join(tmp, "app")
                os.makedirs(app)
                lab.reader_cas(app, ca_pem)
                hw = board.FakeHardware(tmp, app)
                hw.resolve = lambda host: "127.0.0.1"
                url = "https://gateway.example.com:%s/health" % port
                status, _body = tlsclient.https_request(
                    "GET", url, b"", None, None, tlsclient.ca_paths(app), hw, sign=False)
                self.assertEqual(status, 200)
                self.assertEqual(hw.tls_hosts, ["gateway.example.com"])
            finally:
                lab.stop_gateway(httpd)

    def test_reload_on_mtime_and_sighup(self):
        with tempfile.TemporaryDirectory() as tmp:
            ca_pem, ca_key = pki.make_ca(tmp)
            cert, key = pki.make_cert(tmp, ca_pem, ca_key, "DNS:gateway.example", serial=1)
            publish = os.path.join(tmp, "publish")
            data = os.path.join(tmp, "data")
            os.makedirs(publish)
            os.makedirs(data)
            httpd = gserver.serve(publish, data, cert, key, host="127.0.0.1", port=0)
            started = httpd.reloads
            thread_started = __import__("threading").Thread(target=httpd.serve_forever, daemon=True)
            thread_started.start()
            port = httpd.server_address[1]
            try:
                first, _body = _peer("gateway.example", port, ca_pem)
                cert2, _key2 = pki.make_cert(
                    tmp, ca_pem, ca_key, "DNS:gateway.example",
                    name="server2", serial=2, key_in=key)
                with open(cert2, "rb") as handle:
                    blob = handle.read()
                with open(cert, "wb") as handle:
                    handle.write(blob)
                second, _body = _peer("gateway.example", port, ca_pem)
                self.assertNotEqual(first, second)
                self.assertGreater(httpd.reloads, started)
                previous = signal.getsignal(signal.SIGHUP)
                gserver.install_sighup(httpd)
                try:
                    before = httpd.reloads
                    signal.raise_signal(signal.SIGHUP)
                    self.assertGreater(httpd.reloads, before)
                finally:
                    signal.signal(signal.SIGHUP, previous)
            finally:
                lab.stop_gateway(httpd)


if __name__ == "__main__":
    unittest.main()
