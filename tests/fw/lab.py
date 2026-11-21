"""Start a throwaway TLS gateway for reader tests."""

import os
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import gateway.server as server
import pki


def start_gateway(folder, san="DNS:gateway.example", serial=1):
    ca_pem, ca_key = pki.make_ca(folder)
    cert, key = pki.make_cert(folder, ca_pem, ca_key, san, serial=serial)
    publish = os.path.join(folder, "publish")
    data = os.path.join(folder, "data")
    os.makedirs(publish)
    os.makedirs(data)
    httpd = server.serve(publish, data, cert, key, host="127.0.0.1", port=0)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, httpd.server_address[1], ca_pem, ca_key


def stop_gateway(httpd):
    httpd.shutdown()
    httpd.server_close()


def reader_cas(app_dir, primary, secondary=None):
    folder = os.path.join(app_dir, "ca")
    os.makedirs(folder, exist_ok=True)
    with open(primary, "rb") as handle:
        data = handle.read()
    with open(os.path.join(folder, "isrg-root-x1.pem"), "wb") as handle:
        handle.write(data)
    other = secondary if secondary is not None else primary
    with open(other, "rb") as handle:
        data = handle.read()
    with open(os.path.join(folder, "isrg-root-x2.pem"), "wb") as handle:
        handle.write(data)
