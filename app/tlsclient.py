# HTTPS client for the reader. Verification stays on: up to two root CAs,
# hostname checked against the host (not the port), and a clock set from NTP
# before the handshake. A failed check does not download an update.
# A custom root lives in the protected reader config. When it is set, it
# replaces the Let's Encrypt files for verify. There is no skip-verify path.

import os
import socket

CA_NAMES = ("ca/isrg-root-x1.pem", "ca/isrg-root-x2.pem")
OVERRIDE_NAMES = ("ca/override-1.pem", "ca/override-2.pem")
PENDING_NAMES = ("ca/pending-1.pem", "ca/pending-2.pem")
PEM_MAX = 4096
PEM_BEGIN = "-----BEGIN CERTIFICATE-----"
PEM_END = "-----END CERTIFICATE-----"
_B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/="


class TlsError(Exception):
    pass


def _join(root, name):
    root = root.rstrip("/")
    return root + "/" + name


def parse_root_pem(text):
    """One CA certificate, or "" when the text is not a single PEM cert.

    Requires the BEGIN and END lines, base64 body, and at most PEM_MAX bytes.
    A second certificate, a private key, or a larger blob is rejected.
    """
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeError:
            return ""
    if text is None:
        return ""
    raw = str(text).strip()
    if not raw:
        return ""
    try:
        size = len(raw.encode("utf-8"))
    except UnicodeError:
        return ""
    if size > PEM_MAX:
        return ""
    if "PRIVATE KEY" in raw or "BEGIN RSA" in raw:
        return ""
    if raw.count(PEM_BEGIN) != 1 or raw.count(PEM_END) != 1:
        return ""
    if not raw.startswith(PEM_BEGIN) or not raw.endswith(PEM_END):
        return ""
    body = raw[len(PEM_BEGIN):-len(PEM_END)]
    compact = "".join(body.split())
    if not compact or len(compact) % 4:
        return ""
    for ch in compact:
        if ch not in _B64:
            return ""
    try:
        import binascii
        der = binascii.a2b_base64(compact)
    except Exception:
        return ""
    if not der or der[0] != 0x30:
        return ""
    wrapped = _format_pem(compact)
    try:
        import ssl
        fn = getattr(ssl, "PEM_cert_to_DER_cert", None)
        if fn is not None:
            parsed = fn(wrapped)
            if not parsed or parsed[0] != 0x30:
                return ""
    except Exception:
        return ""
    return wrapped


def _format_pem(compact):
    lines = []
    index = 0
    while index < len(compact):
        lines.append(compact[index:index + 64])
        index += 64
    return PEM_BEGIN + "\n" + "\n".join(lines) + "\n" + PEM_END + "\n"


def fingerprint(pem):
    """Short sha256 of the certificate DER. Empty when the PEM is not a cert."""
    parsed = parse_root_pem(pem)
    if not parsed:
        return ""
    compact = "".join(parsed.replace(PEM_BEGIN, "").replace(PEM_END, "").split())
    import binascii
    import hashlib
    der = binascii.a2b_base64(compact)
    return hashlib.sha256(der).hexdigest()[:16]


def stored_pems(app_dir):
    """Custom roots from the protected config. At most two. Never the SD card."""
    import update
    data = update.load_reader(app_dir) or {}
    found = []
    for item in data.get("roots") or []:
        pem = parse_root_pem(item)
        if not pem:
            continue
        found.append(pem)
        if len(found) == 2:
            break
    return found


def root_label(app_dir):
    """Fingerprint of the first custom root, or the Let's Encrypt default."""
    pems = stored_pems(app_dir)
    if not pems:
        return "let's encrypt default"
    return "sha256:" + fingerprint(pems[0])


def _write_pem(path, pem):
    import state
    folder = path.rsplit("/", 1)[0]
    if folder:
        try:
            os.mkdir(folder)
        except OSError:
            pass
    state.atomic_write(path, pem.encode("utf-8"))


def materialize(app_dir, pems, names=None):
    """Write up to two PEM roots under app_dir (flash). Returns their paths."""
    if names is None:
        names = OVERRIDE_NAMES
    paths = []
    for index, pem in enumerate(pems[:2]):
        path = _join(app_dir, names[index])
        _write_pem(path, pem)
        paths.append(path)
    return paths


def clear_named(app_dir, names):
    for name in names:
        try:
            os.remove(_join(app_dir, name))
        except OSError:
            pass


def default_ca_paths(app_dir):
    """Bundled ISRG roots, at most two. Missing files are skipped."""
    found = []
    for name in CA_NAMES:
        path = _join(app_dir, name)
        try:
            os.stat(path)
        except OSError:
            continue
        found.append(path)
        if len(found) == 2:
            break
    return found


def ca_paths(app_dir):
    """Custom roots when the protected config has them, else the ISRG files.

    Verification is unchanged either way. Override files are rewritten from
    the config so a normal app update cannot be the source of the trust anchor.
    """
    pems = stored_pems(app_dir)
    if pems:
        clear_named(app_dir, OVERRIDE_NAMES[len(pems):])
        return materialize(app_dir, pems, OVERRIDE_NAMES)
    return default_ca_paths(app_dir)


def parse_https(url):
    """Return (host, port) from an https URL. The host is used for the name check."""
    if not url.startswith("https://") or "://" in url[8:]:
        raise TlsError("https required")
    rest = url[len("https://"):]
    if not rest or "/" in rest[:1] or "@" in rest.split("/")[0]:
        raise TlsError("https required")
    hostport = rest.split("/", 1)[0]
    if hostport.startswith("["):
        end = hostport.find("]")
        if end < 0:
            raise TlsError("https required")
        host = hostport[1:end]
        tail = hostport[end + 1:]
        if tail.startswith(":"):
            port = int(tail[1:])
        elif tail:
            raise TlsError("https required")
        else:
            port = 443
    elif ":" in hostport:
        host, port_text = hostport.rsplit(":", 1)
        if not host or not port_text.isdigit():
            raise TlsError("https required")
        port = int(port_text)
    else:
        host = hostport
        port = 443
    if not host or port < 1 or port > 65535:
        raise TlsError("https required")
    return host, port


def origin(url):
    host, port = parse_https(url)
    return "https://%s:%s" % (host, port)


def _mem_free():
    import gc
    fn = getattr(gc, "mem_free", None)
    if fn is None:
        return 0
    return int(fn())


def _log_mem(hw, label, value):
    line = "tls mem_free %s=%s" % (label, value)
    print(line)
    if hw is not None and hasattr(hw, "tls_log"):
        hw.tls_log.append(line)


def ntp_sync(hw=None):
    """Set the clock before TLS. False means skip this sync and try the next one."""
    if hw is not None and hasattr(hw, "ntp_ok"):
        return bool(hw.ntp_ok)
    data = b"\x1b" + (b"\0" * 47)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.settimeout(3)
        sock.sendto(data, ("pool.ntp.org", 123))
        packet, _addr = sock.recvfrom(48)
    except OSError:
        return False
    finally:
        sock.close()
    if len(packet) < 48:
        return False
    seconds = int.from_bytes(packet[40:44], "big")
    unix = seconds - 2208988800
    if unix < 1700000000:
        return False
    try:
        import machine
        import time
        tm = time.gmtime(unix)
        machine.RTC().datetime((tm[0], tm[1], tm[2], tm[6], tm[3], tm[4], tm[5], 0))
    except Exception:
        pass
    return True


def _wrap(sock, ca_file, hostname, hw):
    """CERT_REQUIRED and a hostname check. There is no path that turns this off."""
    import ssl
    if hw is not None:
        hw.tls_hosts.append(hostname)
        hw.tls_ca = ca_file
    ctx_cls = getattr(ssl, "SSLContext", None)
    proto = getattr(ssl, "PROTOCOL_TLS_CLIENT", None)
    if ctx_cls is not None and proto is not None:
        ctx = ctx_cls(proto)
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED
        ctx.load_verify_locations(cafile=ca_file)
        if hasattr(ssl, "TLSVersion"):
            ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        return ctx.wrap_socket(sock, server_hostname=hostname)
    return ssl.wrap_socket(
        sock,
        cert_reqs=ssl.CERT_REQUIRED,
        ca_certs=ca_file,
        server_hostname=hostname,
    )


def _connect(host, port, hw):
    target = host
    if hw is not None and getattr(hw, "resolve", None):
        target = hw.resolve(host)
    if hw is not None:
        hw.tls_ports.append(port)
    return socket.create_connection((target, port), 5)


def https_request(method, url, body, key, device_id, ca_files, hw=None, sign=True):
    """One HTTPS request. Tries each root. Raises TlsError if every root fails."""
    if not ntp_sync(hw):
        raise TlsError("ntp")
    host, port = parse_https(url)
    slash = url.find("/", len("https://"))
    path = "/" if slash < 0 else url[slash:]
    if not path.startswith("/"):
        path = "/" + path
    payload = body if isinstance(body, bytes) else (body or "").encode("utf-8")
    if not ca_files:
        raise TlsError("tls")
    before = _mem_free()
    _log_mem(hw, "before", before)
    last = None
    try:
        for ca_file in ca_files[:2]:
            sock = None
            try:
                sock = _connect(host, port, hw)
                tls = _wrap(sock, ca_file, host, hw)
                header = "%s %s HTTP/1.0\r\nHost: %s\r\nConnection: close\r\nContent-Length: %d\r\n" % (
                    method, path, host if port == 443 else "%s:%s" % (host, port), len(payload))
                if sign and key:
                    import update
                    mac = update.sign_request(key, method, path, payload)
                    header += "X-Device: %s\r\nX-Signature: %s\r\n" % (device_id, mac)
                tls.sendall(header.encode("utf-8") + b"\r\n" + payload)
                chunks = []
                while True:
                    block = tls.recv(2048)
                    if not block:
                        break
                    chunks.append(block)
                tls.close()
                raw = b"".join(chunks)
                head, _, data = raw.partition(b"\r\n\r\n")
                line = head.split(b"\r\n", 1)[0]
                parts = line.split()
                status = int(parts[1]) if len(parts) > 1 else 0
                last = None
                return status, data
            except TlsError:
                raise
            except Exception as exc:
                import ssl
                if sock is not None:
                    try:
                        sock.close()
                    except Exception:
                        pass
                if isinstance(exc, ssl.SSLError):
                    last = exc
                    continue
                if isinstance(exc, OSError):
                    raise TlsError("gateway")
                last = exc
                continue
        raise TlsError("tls")
    finally:
        _log_mem(hw, "after", _mem_free())
        if last is not None and hw is not None:
            hw.tls_error = str(last.__class__.__name__)
