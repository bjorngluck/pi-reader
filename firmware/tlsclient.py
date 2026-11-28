# Verified TLS POST. There is no path that turns verification off.

import json

ROOTS = ("isrgrootx1.pem", "isrgrootx2.pem")


def context(ssl_module):
    """A client context that requires the two ISRG roots and checks the name."""
    ctx = ssl_module.SSLContext(ssl_module.PROTOCOL_TLS_CLIENT)
    ctx.verify_mode = ssl_module.CERT_REQUIRED
    ctx.check_hostname = True
    if getattr(ctx, "verify_mode", None) != ssl_module.CERT_REQUIRED:
        raise OSError("tls verify")
    if not getattr(ctx, "check_hostname", False):
        raise OSError("tls verify")
    for name in ROOTS:
        ctx.load_verify_locations(name)
    return ctx


def tls_post(gateway, path, body, ssl_module=None, opener=None):
    """POST body to https gateway. Returns (status, payload bytes)."""
    if ssl_module is None:
        import ssl as ssl_module
    ctx = context(ssl_module)
    if opener is None:
        opener = _socket_post
    return opener(ctx, gateway, path, body)


def pair(gateway, code, device_id, post):
    """POST /pair. Returns (status, key or None). post is not a clock."""
    payload = json.dumps({"code": code, "device_id": device_id})
    status, raw = post(gateway, "/pair", payload)
    if status != 200:
        return status, None
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8")
    try:
        key = json.loads(raw).get("key")
    except (ValueError, TypeError, AttributeError):
        return status, None
    if not key:
        return status, None
    return 200, str(key)


def _split(url):
    if not url.startswith("https://"):
        raise OSError("tls verify")
    rest = url[len("https://"):]
    if "/" in rest:
        raise OSError("tls verify")
    if ":" in rest:
        host, port = rest.rsplit(":", 1)
        return host, int(port)
    return rest, 443


def _socket_post(ctx, gateway, path, body):
    import socket
    host, port = _split(gateway)
    raw = body.encode("utf-8") if isinstance(body, str) else body
    request = (
        "POST %s HTTP/1.0\r\nHost: %s\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
        % (path, host, len(raw))
    ).encode("utf-8") + raw
    sock = socket.socket()
    try:
        sock.connect((host, port))
        secured = ctx.wrap_socket(sock, server_hostname=host)
        secured.write(request)
        chunks = []
        while True:
            part = secured.read(1024)
            if not part:
                break
            chunks.append(part)
    finally:
        sock.close()
    data = b"".join(chunks)
    head, _, payload = data.partition(b"\r\n\r\n")
    line = head.split(b"\r\n", 1)[0]
    status = int(line.split(b" ")[1])
    return status, payload
