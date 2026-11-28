# Fetch a signed manifest, stage files in /next, install on a button press.
# A normal update cannot replace the boot path, this file, setup, TLS, or wifi.
# The closed case has no card slot and no USB, so there is no SD /update drop.
# Gateway calls are HTTPS, and HMAC stays on top of TLS.

import hashlib
import json
import os

import state
import tlsclient

PROTECTED = (
    "boot.py",
    "app/boot.py",
    "update.py",
    "app/update.py",
    "setup_ap.py",
    "app/setup_ap.py",
    "tlsclient.py",
    "app/tlsclient.py",
    "wifi.json",
    "app/wifi.json",
    "reader.json",
    "app/reader.json",
    "ca/isrg-root-x1.pem",
    "ca/isrg-root-x2.pem",
    "app/ca/isrg-root-x1.pem",
    "app/ca/isrg-root-x2.pem",
    "ca/override-1.pem",
    "ca/override-2.pem",
    "app/ca/override-1.pem",
    "app/ca/override-2.pem",
)

CONFIG_NAME = "reader.json"


class UpdateError(Exception):
    pass


def _join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def _norm(path):
    text = path.replace("\\", "/").lstrip("/")
    while text.startswith("./"):
        text = text[2:]
    return text


def is_protected(path):
    return _norm(path) in PROTECTED


def _sort(value):
    if isinstance(value, dict):
        return {key: _sort(value[key]) for key in sorted(value)}
    if isinstance(value, list):
        return [_sort(item) for item in value]
    return value


def canonical(manifest):
    """Bytes that the manifest HMAC covers. The hmac field itself is left out."""
    body = {key: manifest[key] for key in manifest if key != "hmac"}
    text = json.dumps(_sort(body), separators=(",", ":"))
    return text.encode("utf-8")


def hmac_sha256(key, msg):
    """HMAC-SHA256 with hashlib only. Block size is 64. No hmac module."""
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    padded = bytearray(64)
    padded[:len(key)] = key
    ipad = bytearray(64)
    opad = bytearray(64)
    for i in range(64):
        ipad[i] = padded[i] ^ 0x36
        opad[i] = padded[i] ^ 0x5c
    inner = hashlib.sha256(bytes(ipad) + msg).digest()
    return hashlib.sha256(bytes(opad) + inner).hexdigest()


def _mac_equal(left, right):
    left = str(left)
    right = str(right)
    diff = len(left) ^ len(right)
    width = len(left) if len(left) > len(right) else len(right)
    for i in range(width):
        a = ord(left[i]) if i < len(left) else 0
        b = ord(right[i]) if i < len(right) else 0
        diff |= a ^ b
    return diff == 0


def sign(manifest, key):
    signed = dict(manifest)
    signed.pop("hmac", None)
    mac = hmac_sha256(_key_bytes(key), canonical(signed))
    signed["hmac"] = mac
    return signed


def sign_request(key, method, path, body):
    """HMAC over method, path, and body. The gateway rejects a missing one."""
    payload = body if isinstance(body, bytes) else (body or "").encode("utf-8")
    msg = method.encode("utf-8") + b"\n" + path.encode("utf-8") + b"\n" + payload
    return hmac_sha256(_key_bytes(key), msg)


def _key_bytes(key):
    if isinstance(key, bytes):
        return key
    text = str(key).strip()
    if text and len(text) % 2 == 0:
        try:
            return bytes.fromhex(text)
        except ValueError:
            pass
    return text.encode("utf-8")


def verify_manifest(manifest, key):
    mac = manifest.get("hmac") or ""
    expect = hmac_sha256(_key_bytes(key), canonical(manifest))
    if not _mac_equal(expect, str(mac)):
        raise UpdateError("bad hmac")
    core = bool(manifest.get("core"))
    for item in manifest.get("files") or []:
        if is_protected(item.get("path", "")) and not core:
            raise UpdateError("protected")
    return core


def config_path(flash_root):
    return _join(flash_root, CONFIG_NAME)


def load_reader(flash_root):
    path = config_path(flash_root)
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return None
    if not isinstance(data, dict):
        return None
    return data


def configured(flash_root):
    """True when a gateway and at least one network are stored."""
    data = load_reader(flash_root)
    if not data:
        return False
    if not str(data.get("gateway") or "").strip():
        return False
    for net in data.get("networks") or []:
        if isinstance(net, dict) and str(net.get("ssid") or "").strip():
            return True
    return False


def save_reader(flash_root, data):
    path = config_path(flash_root)
    _mkdirs(path)
    state.atomic_write(path, json.dumps(data).encode("utf-8"))
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def load_key(flash_root):
    data = load_reader(flash_root)
    if not data or not data.get("key"):
        raise UpdateError("empty key")
    return _key_bytes(data["key"])


def ready_path(sd_root):
    return _join(_join(sd_root, "next"), "READY")


def ready(sd_root):
    try:
        os.stat(ready_path(sd_root))
        return True
    except OSError:
        return False


def read_ready(sd_root):
    with open(ready_path(sd_root), "rb") as handle:
        return json.loads(handle.read().decode("utf-8"))


def _mkdir(path):
    if not path:
        return
    try:
        os.mkdir(path)
    except OSError:
        pass


def _mkdirs(path):
    parts = path.split("/")
    acc = ""
    for part in parts[:-1]:
        if not part:
            acc = "/"
            continue
        acc = part if acc in ("", "/") else acc + "/" + part
        if acc == "/":
            continue
        _mkdir(acc)


def _blink(hw):
    if hw is None or not hasattr(hw, "led"):
        return
    hw.led(1)
    hw.sleep_ms(20)
    hw.led(0)


def _write_file(path, data):
    _mkdirs(path)
    state.atomic_write(path, data)


def fetch(sd_root, transport, key, hw=None):
    """Download a verified release into /next. READY is written last."""
    _blink(hw)
    try:
        raw = transport.get("/manifest.json")
    except tlsclient.TlsError as exc:
        raise UpdateError(str(exc) or "tls")
    manifest = json.loads(raw.decode("utf-8"))
    verify_manifest(manifest, key)
    folder = _join(sd_root, "next")
    _mkdir(folder)
    try:
        os.remove(ready_path(sd_root))
    except OSError:
        pass
    staged = []
    try:
        for item in manifest.get("files") or []:
            path = _norm(item["path"])
            if is_protected(path) and not manifest.get("core"):
                raise UpdateError("protected")
            _blink(hw)
            data = transport.get("/files/" + path)
            digest = hashlib.sha256(data).hexdigest()
            if digest != item.get("sha256"):
                raise UpdateError("bad hash")
            if int(item.get("size", len(data))) != len(data):
                raise UpdateError("bad size")
            _write_file(_join(folder, path), data)
            staged.append(path)
    except tlsclient.TlsError as exc:
        raise UpdateError(str(exc) or "tls")
    except UpdateError:
        raise
    except Exception:
        raise UpdateError("gateway")
    record = {
        "version": str(manifest.get("version", "")),
        "core": bool(manifest.get("core")),
        "files": staged,
    }
    state.atomic_write(ready_path(sd_root), json.dumps(record).encode("utf-8"))
    return record


def skip(sd_root):
    try:
        os.remove(ready_path(sd_root))
    except OSError:
        pass


def _copy_file(src, dst):
    with open(src, "rb") as handle:
        data = handle.read()
    _write_file(dst, data)


def _copy_named(src_dir, dst_dir, names):
    _mkdir(dst_dir)
    for name in names:
        src = _join(src_dir, _norm(name))
        try:
            os.stat(src)
        except OSError:
            continue
        _copy_file(src, _join(dst_dir, _norm(name)))


def _clear_tree(path):
    try:
        names = os.listdir(path)
    except OSError:
        return
    for name in names:
        full = _join(path, name)
        try:
            mode = os.stat(full)[0]
        except OSError:
            continue
        if mode & 0x4000:
            _clear_tree(full)
            try:
                os.rmdir(full)
            except OSError:
                pass
        else:
            try:
                os.remove(full)
            except OSError:
                pass
    try:
        os.rmdir(path)
    except OSError:
        pass


def install(sd_root, app_dir, hw=None):
    """Move the live app aside and copy /next into place. Sets the trial."""
    if not ready(sd_root):
        raise UpdateError("not ready")
    record = read_ready(sd_root)
    names = []
    for name in record.get("files") or []:
        if is_protected(name) and not record.get("core"):
            raise UpdateError("protected")
        names.append(name)
    prev = _join(sd_root, "prev")
    _mkdir(prev)
    _copy_named(app_dir, prev, names)
    st = state.load(sd_root)
    st["trial"] = "trial"
    st["trial_boots"] = 0
    st["pending_confirm"] = 1
    st["version"] = record.get("version", "")
    state.save(sd_root, st)
    _copy_named(_join(sd_root, "next"), app_dir, names)
    skip(sd_root)
    _clear_tree(_join(sd_root, "next"))
    report(app_dir, hw, "installed")
    return record


def restore(sd_root, app_dir):
    prev = _join(sd_root, "prev")
    try:
        names = os.listdir(prev)
    except OSError:
        return
    _copy_named(prev, app_dir, names)


def clear_prev(sd_root):
    _clear_tree(_join(sd_root, "prev"))


def report(flash_root, hw, result):
    cfg = load_reader(flash_root)
    if not cfg or hw is None or getattr(hw, "transport", None) is None:
        return
    st = state.load(getattr(hw, "sd_root", flash_root))
    body = json.dumps({
        "device_id": cfg.get("device_id", "reader"),
        "version": st.get("version", ""),
        "result": result,
    }).encode("utf-8")
    try:
        _blink(hw)
        hw.transport.post("/report", body)
    except Exception:
        return


def recover(sd_root, app_dir, hw):
    """Skip the app and pull the published build. Used from the setup portal."""
    key = load_key(app_dir)
    transport = getattr(hw, "transport", None)
    if transport is None:
        cfg = load_reader(app_dir) or {}
        transport = HttpTransport(
            cfg.get("gateway", ""),
            key,
            cfg.get("device_id", "reader"),
            tlsclient.ca_paths(app_dir),
            hw,
        )
        hw.transport = transport
    _blink(hw)
    fetch(sd_root, transport, key, hw)
    record = install(sd_root, app_dir, hw)
    report(app_dir, hw, "recovered")
    return record


def try_wifi(hw, networks):
    """Try saved networks in order. The first one that joins wins."""
    for net in networks or []:
        ssid = net.get("ssid") or ""
        if not ssid:
            continue
        if hw.wifi_join(ssid, net.get("password") or ""):
            return True
    return False


class HttpTransport:
    def __init__(self, base, key, device_id, ca_files, hw=None):
        self.base = tlsclient.origin(base)
        self.key = key
        self.device_id = device_id
        self.ca_files = ca_files
        self.hw = hw

    def get(self, path):
        status, data = tlsclient.https_request(
            "GET", self.base + path, b"", self.key, self.device_id,
            self.ca_files, self.hw, sign=True)
        if status != 200:
            raise UpdateError("http %s" % status)
        return data

    def post(self, path, body):
        status, data = tlsclient.https_request(
            "POST", self.base + path, body, self.key, self.device_id,
            self.ca_files, self.hw, sign=True)
        if status not in (200, 204):
            raise UpdateError("http %s" % status)
        return data


def redeem_code(url, code, device_id, ca_files, hw):
    body = json.dumps({"code": code, "device_id": device_id}).encode("utf-8")
    status, data = tlsclient.https_request(
        "POST", tlsclient.origin(url) + "/pair", body, None, None,
        ca_files, hw, sign=False)
    if status != 200:
        raise UpdateError("pair")
    payload = json.loads(data.decode("utf-8"))
    key = payload.get("key") or ""
    if not key:
        raise UpdateError("pair")
    return key


def probe_gateway(url, key, device_id, ca_files, hw):
    """TLS to /health, then a signed manifest read when a key is already known."""
    hook = getattr(hw, "probe_gateway", None) if hw is not None else None
    if hook is not None:
        return bool(hook(url, key, device_id))
    try:
        status, _data = tlsclient.https_request(
            "GET", tlsclient.origin(url) + "/health", b"", None, None,
            ca_files, hw, sign=False)
    except tlsclient.TlsError:
        return False
    if status != 200:
        return False
    if not key:
        return True
    try:
        status, _data = tlsclient.https_request(
            "GET", tlsclient.origin(url) + "/manifest.json", b"", key, device_id,
            ca_files, hw, sign=True)
    except tlsclient.TlsError:
        return False
    return status in (200, 404)
