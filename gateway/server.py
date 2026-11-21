# HTTPS gateway. The certificate is loaded from files that external automation
# drops in. There is no ACME client here. The context is rebuilt when those
# files change, and also on SIGHUP. HMAC is required on top of TLS.

import json
import logging
import os
import signal
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import gateway.sign as sign
import gateway.store as store

log = logging.getLogger("gateway")

OPEN = {"/health", "/pair", "/pair/mint"}


def _safe(root, rel):
    rel = rel.replace("\\", "/").lstrip("/")
    if not rel or rel.startswith("../") or "/../" in "/%s/" % rel or rel == "..":
        return None
    full = os.path.normpath(os.path.join(root, rel))
    root_norm = os.path.normpath(root)
    if full != root_norm and not full.startswith(root_norm + os.sep):
        return None
    return full


class Gateway:
    def __init__(self, publish_dir, data_dir, now=None):
        self.publish_dir = publish_dir
        self.data_dir = data_dir
        self._now = now or __import__("time").time
        os.makedirs(self.data_dir, exist_ok=True)

    def now(self):
        return int(self._now())

    def manifest(self):
        path = os.path.join(self.publish_dir, "manifest.json")
        with open(path, "rb") as handle:
            return handle.read()

    def file(self, rel):
        path = _safe(os.path.join(self.publish_dir, "files"), rel)
        if path is None or not os.path.isfile(path):
            return None
        with open(path, "rb") as handle:
            return handle.read()

    def key_for(self, device_id):
        text = store.load_readers(self.data_dir).get(device_id or "")
        if not text:
            return None
        try:
            return bytes.fromhex(text)
        except ValueError:
            return None

    def authorized(self, device_id, method, path, body, signature):
        key = self.key_for(device_id)
        if key is None:
            return False
        return sign.verify_request(key, method, path, body, signature)


def make_handler(gateway):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            log.info("%s - %s", self.address_string(), fmt % args)

        def _send(self, status, body, content_type):
            data = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if data:
                self.wfile.write(data)

        def _path(self):
            return self.path.split("?", 1)[0]

        def _guard(self, method, body):
            path = self._path()
            if path in OPEN or path.startswith("/health"):
                return True
            device = self.headers.get("X-Device", "")
            signature = self.headers.get("X-Signature", "")
            if not gateway.authorized(device, method, path, body, signature):
                self._send(401, b"", "text/plain")
                return False
            return True

        def do_GET(self):
            if hasattr(self.server, "maybe_reload"):
                self.server.maybe_reload()
            path = self._path()
            if path == "/health":
                self._send(200, b"", "text/plain")
                return
            if not self._guard("GET", b""):
                return
            if path == "/manifest.json":
                try:
                    body = gateway.manifest()
                except OSError:
                    self._send(404, b"", "text/plain")
                    return
                self._send(200, body, "application/json")
                return
            prefix = "/files/"
            if path.startswith(prefix):
                body = gateway.file(path[len(prefix):])
                if body is None:
                    self._send(404, b"", "text/plain")
                    return
                self._send(200, body, "application/octet-stream")
                return
            self._send(404, b"", "text/plain")

        def do_POST(self):
            if hasattr(self.server, "maybe_reload"):
                self.server.maybe_reload()
            length = int(self.headers.get("Content-Length", "0") or "0")
            body = self.rfile.read(length) if length else b""
            path = self._path()
            if path not in OPEN and not self._guard("POST", body):
                return
            if path == "/pair/mint":
                code, expires = store.mint(gateway.data_dir, now=gateway.now())
                payload = json.dumps({"code": code, "expires": expires}).encode("utf-8")
                log.info("minted a pairing code")
                self._send(200, payload, "application/json")
                return
            if path == "/pair":
                try:
                    incoming = json.loads(body.decode("utf-8"))
                except (ValueError, UnicodeError):
                    self._send(400, b"", "text/plain")
                    return
                key, status = store.redeem(
                    gateway.data_dir,
                    str(incoming.get("code") or ""),
                    str(incoming.get("device_id") or ""),
                    now=gateway.now(),
                )
                if status == "expired":
                    self._send(410, b"", "text/plain")
                    return
                if status == "used":
                    self._send(409, b"", "text/plain")
                    return
                if status != "ok" or not key:
                    self._send(404, b"", "text/plain")
                    return
                log.info("paired %s", incoming.get("device_id") or "")
                self._send(200, json.dumps({"key": key}).encode("utf-8"), "application/json")
                return
            if path != "/report":
                self._send(404, b"", "text/plain")
                return
            try:
                json.loads(body.decode("utf-8"))
            except (ValueError, UnicodeError):
                self._send(400, b"", "text/plain")
                return
            store.append_report(gateway.data_dir, body)
            self._send(200, b"{\"ok\":true}", "application/json")

    return Handler


class TlsServer(ThreadingHTTPServer):
    """Plain accept, then wrap with the current context so a reload is visible."""

    def __init__(self, address, handler, cert_file, key_file):
        super().__init__(address, handler)
        self.cert_file = cert_file
        self.key_file = key_file
        self.ctx = None
        self._mtime = None
        self.reloads = 0
        self.reload_ssl()

    def reload_ssl(self):
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(certfile=self.cert_file, keyfile=self.key_file)
        self.ctx = ctx
        self._mtime = _mtime(self.cert_file, self.key_file)
        self.reloads += 1
        log.info("tls context loaded")

    def maybe_reload(self):
        current = _mtime(self.cert_file, self.key_file)
        if current != self._mtime:
            self.reload_ssl()

    def get_request(self):
        sock, addr = super().get_request()
        self.maybe_reload()
        try:
            tls = self.ctx.wrap_socket(sock, server_side=True)
        except ssl.SSLError:
            sock.close()
            raise
        return tls, addr


def _mtime(cert_file, key_file):
    return (
        os.stat(cert_file).st_mtime_ns,
        os.stat(key_file).st_mtime_ns,
    )


def install_sighup(httpd):
    def handler(signum, frame):
        httpd.reload_ssl()
        log.info("sighup reloaded tls")

    signal.signal(signal.SIGHUP, handler)
    return handler


def serve(publish_dir, data_dir, cert_file, key_file, host="0.0.0.0", port=8443, now=None):
    gateway = Gateway(publish_dir, data_dir, now=now)
    httpd = TlsServer((host, port), make_handler(gateway), cert_file, key_file)
    httpd.gateway = gateway
    return httpd
