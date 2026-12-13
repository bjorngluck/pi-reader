# Copy the Python files from the gateway onto this reader.

import json

PATH = "/manifest.json"
SCRIPTS = (
    "boot.py",
    "main.py",
    "home.py",
    "link.py",
    "epd.py",
    "sdcard.py",
    "setup_ap.py",
    "tlsclient.py",
    "update.py",
)


def run(root="/sd", flash="/"):
    """Download the Python files and write them. The radio is off again when this returns."""
    try:
        return _copy_files(root, flash)
    finally:
        import setup_ap
        setup_ap.radio_off()


def _copy_files(root, flash):
    """No signature. run turns the radio off afterwards."""
    import setup_ap

    reason = _wait_joined(root, setup_ap)
    if reason:
        return [reason]
    if not _set_clock():
        return ["Clock not set"]
    gateway = _gateway(root)
    if not gateway.startswith("https://"):
        return ["No gateway saved"]
    written = 0
    for name in SCRIPTS:
        try:
            status, body = _fetch(gateway, name)
        except OSError as exc:
            errno = exc.args[0] if exc.args else ""
            return ["Gateway error %s" % errno]
        if status == 404:
            continue
        if status != 200 or not body:
            return ["Could not reach the gateway"]
        _write_bytes(_path(flash, name), body)
        written += 1
    if not written:
        return ["No files"]
    return ["Updated", str(written)]


def _exchange_places(root, gateway, code):
    """Post local profiles and store the merged copy. Returns (ok, unix time)."""
    import tlsclient
    body = json.dumps({
        "profiles": _local_profiles(root),
        "card": _card(root),
    }).encode("utf-8")
    try:
        status, payload = tlsclient.tls_post(
            gateway, "/progress", body, headers={"X-Code": code.decode("utf-8")})
    except OSError:
        return False, None
    if status != 200 or not payload:
        return False, None
    try:
        reply = json.loads(payload.decode("utf-8"))
    except (ValueError, UnicodeError):
        return False, None
    if not isinstance(reply, dict) or not isinstance(reply.get("profiles"), dict):
        return False, None
    _store_profiles(root, _clean_profiles(reply["profiles"]))
    return True, reply.get("time")


def _local_profiles(root):
    import os
    folder = _path(root, "profiles")
    found = {}
    try:
        names = os.listdir(folder)
    except OSError:
        return found
    for name in names:
        if not name.endswith(".json"):
            continue
        stem = name[:-5]
        if not _stem(stem):
            continue
        data = _read(root, "profiles/" + name)
        if isinstance(data, dict):
            found[stem] = data
    return found


def _store_profiles(root, profiles):
    import os
    folder = _path(root, "profiles")
    try:
        os.mkdir(folder)
    except OSError:
        pass
    for name, books in profiles.items():
        if not _stem(name) or not isinstance(books, dict):
            continue
        _write_json(_path(folder, name + ".json"), books)


def _clean_profiles(profiles):
    out = {}
    for name, books in profiles.items():
        if not _stem(name) or not isinstance(books, dict):
            continue
        kept = {}
        for key, entry in books.items():
            place = _place(key, entry)
            if place is not None:
                kept[key] = place
        out[name] = kept
    return out


def _stem(name):
    if not isinstance(name, str) or not name or len(name) > 32:
        return False
    if name in (".", "..") or "/" in name or "\\" in name or "." in name:
        return False
    return True


def _hex_key(key):
    if not isinstance(key, str) or len(key) != 32:
        return False
    for ch in key:
        if ch not in "0123456789abcdef":
            return False
    return True


def _place(key, entry):
    if not _hex_key(key) or not isinstance(entry, dict):
        return None
    offset = entry.get("offset")
    size = entry.get("size_px")
    if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
        return None
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        return None
    when = entry.get("last_read", 0)
    if isinstance(when, bool) or not isinstance(when, int) or when < 0:
        when = 0
    place = {"offset": offset, "size_px": size, "last_read": when}
    page = entry.get("page")
    if not isinstance(page, bool) and isinstance(page, int) and page >= 0:
        place["page"] = page
    return place


def _set_from_gateway(seconds):
    """Set the clock from the gateway's unix time. NTP remains the fallback."""
    try:
        if isinstance(seconds, bool) or not isinstance(seconds, int):
            return False
        if seconds < 1704067200:
            return False
        import time
        parts = time.gmtime(seconds)
        import machine
        machine.RTC().datetime((
            parts[0], parts[1], parts[2], parts[6],
            parts[3], parts[4], parts[5], 0))
        return True
    except Exception:
        return False


def _set_clock():
    """Set the clock from a time server. The secure download needs the date."""
    try:
        import time
        if time.gmtime()[0] >= 2024:
            return True
    except Exception:
        pass
    import ntptime
    import time
    hosts = ("pool.ntp.org", "time.cloudflare.com")
    for host in hosts:
        ntptime.host = host
        tries = 0
        while tries < 3:
            try:
                ntptime.settime()
                return True
            except Exception:
                time.sleep(1)
            tries += 1
    return False


def _fetch(url, name):
    import tlsclient
    return tlsclient.tls_get(url, "/files/" + name, {})


def _wait_joined(root, setup_ap):
    """Join only when the station is down. A live link is left as it is."""
    creds = _creds(root)
    if creds is None:
        return "Not joined"
    import network
    sta = network.WLAN(network.STA_IF)
    if sta.isconnected():
        return ""
    setup_ap.start_saved(creds[0], creds[1])
    if setup_ap.wait_saved(20):
        return ""
    return "Wi-Fi is not up yet"


def _until_up(sta, seconds):
    import time
    count = 0
    while count < seconds:
        if sta.isconnected():
            return True
        time.sleep(1)
        count += 1
    return bool(sta.isconnected())


def lines(root, up, connect, clock, fetch, version="0", details=False, paint=None):
    """Panel lines for one check. connect runs only when the station is down."""
    if not up():
        creds = _creds(root)
        if creds is None:
            return _done(["Not joined"], details)
        reason = connect(creds[0], creds[1])
        if reason or not up():
            return _done([reason or "Not joined"], details)
    if paint is not None:
        try:
            paint(["Checking"])
        except Exception:
            pass
    try:
        clock()
    except Exception:
        return _done(["Clock not set", "Check skipped"], details)
    gateway = _gateway(root)
    if not gateway.startswith("https://"):
        return _done(["No gateway saved"], details)
    key = _secret(root)
    if key is None:
        return _done(["No code saved"], details)
    device = "reader"
    try:
        mac = _request_mac(key, PATH)
    except Exception:
        return _done(["Signing failed"], details)
    try:
        status, body = fetch(gateway, device, mac)
    except Exception:
        return _done(["Gateway not reached"], details, gateway=gateway, device=device, key=key)
    if status == 401:
        return _done(["Gateway refused the check"], details, gateway=gateway, device=device, key=key)
    if status == 404:
        return _done(["No update listed"], details, gateway=gateway, device=device, key=key)
    if status != 200 or not body:
        return _done(["Gateway not reached"], details, gateway=gateway, device=device, key=key)
    verdict, manifest = _verdict(body, key, version)
    return _done(verdict, details, manifest, gateway, device, key)


def _done(text, details, manifest=None, gateway="", device="", key=None):
    if details:
        return text, manifest, gateway, device, key
    return text


def canonical(manifest):
    """Same bytes as the gateway manifest signature, without the hmac field."""
    body = {}
    for key in manifest:
        if key != "hmac":
            body[key] = manifest[key]
    return _dump(_sort(body)).encode("utf-8")


def _verdict(body, key, version):
    """A newer version is an update. Each file hash is checked at install."""
    del key
    try:
        if isinstance(body, bytes):
            body = body.decode("utf-8")
        manifest = json.loads(body)
    except (ValueError, UnicodeError, TypeError):
        return ["Bad update"], None
    if not isinstance(manifest, dict):
        return ["Bad update"], None
    found = manifest.get("version")
    try:
        if isinstance(found, bool) or not isinstance(found, (int, str)):
            raise ValueError("version")
        found_n = int(found)
        have_n = int(version)
    except (TypeError, ValueError):
        return ["Bad update"], None
    if found_n <= have_n:
        return ["Up to date"], manifest
    return ["Update found", str(found), "Not installed yet"], manifest


def _creds(root):
    import setup_ap
    return setup_ap.wifi_credentials(_read(root, "wifi.json"), _read(root, "config.json"))


def _gateway(root):
    wifi = _read(root, "wifi.json")
    if not isinstance(wifi, dict):
        return ""
    return str(wifi.get("gateway") or "").strip()


def _secret(root):
    """The code the user typed. It is the signature secret, as they wrote it."""
    wifi = _read(root, "wifi.json")
    if not isinstance(wifi, dict):
        return None
    text = str(wifi.get("code") or "").strip()
    if not text:
        return None
    return text.encode("utf-8")


def progress_lines(name, got, total, index, count):
    """Panel lines for one file. The bar has 16 marks."""
    title = name[:-5] if name.lower().endswith(".epbk") else name
    lines = [title, "%d of %d" % (index, count)]
    if total > 0:
        if got > total:
            got = total
        pct = got * 100 // total
        filled = pct * 16 // 100
        bar = ("#" * filled) + ("-" * (16 - filled))
        lines.append("%s %d%%" % (bar, pct))
    elif got <= 0:
        lines.append("Starting")
    else:
        lines.append("%d KB" % (got // 1024))
    return lines


def _progress(show, name, index, count):
    """Tell the panel when the bar moves, not on every chunk."""
    last = [-1]

    def tick(got, total):
        if show is None:
            return
        if total > 0:
            if got > total:
                got = total
            mark = got * 16 // total
        else:
            mark = -1 if got <= 0 else got // (256 * 1024)
        if mark == last[0]:
            return
        last[0] = mark
        try:
            show(progress_lines(name, got, total, index, count))
        except Exception:
            pass

    return tick


def post_card(root="/sd", paint=None):
    """Post profiles and the card. The radio is off again when this returns."""
    try:
        return _post_card(root, paint)
    finally:
        import setup_ap
        setup_ap.radio_off()


def _post_card(root, paint):
    """Join, then one progress post. Book files stay where they are."""
    import setup_ap
    reason = _wait_joined(root, setup_ap)
    if reason:
        return None
    if paint is not None:
        try:
            paint(["Syncing"])
        except Exception:
            pass
    if not _set_clock():
        return None
    gateway = _gateway(root)
    if not gateway.startswith("https://"):
        return None
    code = _secret(root)
    if code is None:
        return None
    ok, when = _exchange_places(root, gateway, code)
    if not ok:
        return None
    if not _set_from_gateway(when):
        _set_clock()
    if isinstance(when, bool) or not isinstance(when, int):
        return None
    return when


def saved_day(root):
    data = _read(root, "day.json")
    if not isinstance(data, dict):
        return None
    day = data.get("day")
    if isinstance(day, bool) or not isinstance(day, int) or day < 0:
        return None
    return day


def store_day(root, day):
    _write_json(_path(root, "day.json"), {"day": int(day)})


def _card(root):
    """Free and total bytes, plus each book name, size, and id."""
    import os
    free = 0
    total = 0
    try:
        st = os.statvfs(root)
        fr = st[1] or st[0]
        total = int(st[2] * fr)
        free = int(st[4] * fr)
    except OSError:
        pass
    files = []
    folder = _path(root, "books")
    try:
        names = os.listdir(folder)
    except OSError:
        names = []
    for name in sorted(names):
        if "/" in name or "\\" in name or not name.lower().endswith(".epbk"):
            continue
        path = _path(folder, name)
        try:
            size = os.stat(path)[6]
        except OSError:
            continue
        ident = _book_key(path)
        if ident is None:
            continue
        files.append({"name": name, "size": int(size), "book_id": ident})
    return {"free": free, "total": total, "files": files}


def _book_key(path):
    try:
        handle = open(path, "rb")
    except OSError:
        return None
    try:
        handle.seek(52)
        raw = handle.read(16)
    finally:
        handle.close()
    if len(raw) != 16:
        return None
    digits = "0123456789abcdef"
    out = ""
    for byte in raw:
        out += digits[byte >> 4] + digits[byte & 15]
    return out


def pull_books(root="/sd", show=None):
    """Download every missing book. The radio is off again when this returns."""
    try:
        return _pull_books(root, show)
    finally:
        import setup_ap
        setup_ap.radio_off()


def _pull_books(root, show=None):
    """The profile size does not filter the list. pull_books turns the radio off."""
    import os
    import setup_ap
    import tlsclient

    reason = _wait_joined(root, setup_ap)
    if reason:
        return [reason]
    if not _set_clock():
        return ["Clock not set"]
    gateway = _gateway(root)
    if not gateway.startswith("https://"):
        return ["No gateway saved"]
    code = _secret(root)
    if code is None:
        return ["No code saved"]
    ok, when = _exchange_places(root, gateway, code)
    if not ok:
        return ["Could not reach the gateway"]
    if not _set_from_gateway(when) and not _set_clock():
        return ["Clock not set"]
    headers = {"X-Code": code.decode("utf-8")}
    try:
        status, body = tlsclient.tls_get(gateway, "/books", headers)
    except OSError as exc:
        errno = exc.args[0] if exc.args else ""
        return ["Gateway error %s" % errno]
    if status != 200 or not body:
        return ["Could not reach the gateway"]
    try:
        names = json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeError):
        return ["Could not reach the gateway"]
    if not isinstance(names, list):
        return ["Could not reach the gateway"]
    folder = _path(root, "books")
    try:
        os.mkdir(folder)
    except OSError:
        pass
    todo = []
    for name in names:
        if not isinstance(name, str) or not _wanted(name):
            continue
        dest = _path(folder, name)
        try:
            if os.stat(dest)[6] > 0:
                continue
        except OSError:
            pass
        todo.append(name)
    added = 0
    count = len(todo)
    for index, name in enumerate(todo):
        dest = _path(folder, name)
        if show is not None:
            try:
                show(progress_lines(name, 0, 0, index + 1, count))
            except Exception:
                pass
        try:
            got = tlsclient.tls_save(
                gateway, "/books/" + name, headers, dest,
                progress=_progress(show, name, index + 1, count))
        except OSError as exc:
            errno = exc.args[0] if exc.args else ""
            return ["Gateway error %s" % errno]
        if got != 200:
            return ["Could not reach the gateway"]
        added += 1
    if not added:
        return ["Up to date"]
    return ["Synced", str(added)]


def _wanted(name):
    """A book file. Size is part of the name, and every size is kept."""
    if "/" in name or "\\" in name or not name.lower().endswith(".epbk"):
        return False
    return True


def _path(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def _read(root, name):
    path = _path(root, name)
    try:
        handle = open(path, "rb")
    except OSError:
        return None
    try:
        try:
            return json.loads(handle.read().decode("utf-8"))
        except (ValueError, UnicodeError):
            return None
    finally:
        handle.close()


def _hmac_sha256(key, msg):
    """HMAC-SHA256 hex. MicroPython has no hmac module."""
    import binascii
    import hashlib
    if isinstance(key, str):
        key = key.encode("utf-8")
    if isinstance(msg, str):
        msg = msg.encode("utf-8")
    if len(key) > 64:
        key = hashlib.sha256(key).digest()
    block = bytearray(64)
    i = 0
    while i < len(key):
        block[i] = key[i]
        i += 1
    ipad = bytearray(64)
    opad = bytearray(64)
    i = 0
    while i < 64:
        ipad[i] = block[i] ^ 0x36
        opad[i] = block[i] ^ 0x5c
        i += 1
    inner = hashlib.sha256(bytes(ipad) + msg).digest()
    outer = hashlib.sha256(bytes(opad) + inner).digest()
    return binascii.hexlify(outer).decode("ascii")


def _request_mac(key, path):
    msg = b"GET\n" + path.encode("utf-8") + b"\n"
    return _hmac_sha256(key, msg)


def _mac(key, raw):
    return _hmac_sha256(key, raw)


def _same(left, right):
    if not isinstance(left, str) or not isinstance(right, str):
        return False
    diff = 0
    if len(left) != len(right):
        diff = 1
    n = len(left) if len(left) > len(right) else len(right)
    i = 0
    while i < n:
        a = ord(left[i]) if i < len(left) else 0
        b = ord(right[i]) if i < len(right) else 0
        diff |= a ^ b
        i += 1
    return diff == 0


def _sort(value):
    if isinstance(value, dict):
        out = {}
        for key in sorted(value):
            out[key] = _sort(value[key])
        return out
    if isinstance(value, list):
        return [_sort(item) for item in value]
    return value


def _dump(value):
    if isinstance(value, dict):
        parts = []
        for key in value:
            parts.append(_dump(key) + ":" + _dump(value[key]))
        return "{" + ",".join(parts) + "}"
    if isinstance(value, list):
        return "[" + ",".join(_dump(item) for item in value) + "]"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value)
    raise ValueError("manifest")


CORE = {
    "boot.py",
    "update.py",
    "setup_ap.py",
    "tlsclient.py",
    "isrgrootx1.pem",
    "isrgrootx2.pem",
    "ca/isrg-root-x1.pem",
    "ca/isrg-root-x2.pem",
}
NEVER = {"wifi.json", "reader.json"}


def _exc_name(exc):
    """MemoryError, or OSError 28 when the error carries an errno."""
    name = type(exc).__name__
    if isinstance(exc, OSError) and exc.args and isinstance(exc.args[0], int):
        return "%s %s" % (name, exc.args[0])
    return name


def prepare():
    """Free screen buffers and reader caches, then collect, before a download."""
    import gc
    import setup_ap
    setup_ap.free_buffers()
    mod = setup_ap._main()
    drop = getattr(mod, "release", None)
    if drop is not None:
        drop()
    gc.collect()
    import tlsclient
    tlsclient.reserve()


def install(sd, flash, manifest, fetch_file):
    """Copy a verified manifest onto flash. The previous files stay on the card."""
    planned, reason = _plan(manifest)
    if reason:
        return [reason]
    incoming = _path(sd, "update/incoming")
    prev = _path(sd, "update/prev")
    _clear(incoming)
    _clear(prev)
    saved = []
    created = []
    try:
        prepare()
        import gc
        for item in planned:
            gc.collect()
            rel = item["path"]
            dest = _path(incoming, rel)
            folder = dest.rsplit("/", 1)[0]
            if folder and folder != dest:
                _mkdirs(folder)
            fetch_file(rel, dest)
            digest, size = _hash_file(dest)
            if digest != item["sha256"] or size != item["size"]:
                _clear(incoming)
                return ["Bad file hash"]
            target = _path(flash, rel)
            if _exists(target):
                _copy_file(target, _path(prev, rel))
                saved.append(rel)
            else:
                created.append(rel)
        _write_json(_path(sd, "update/trial.json"), {
            "version": manifest.get("version"),
            "boots": 0,
            "files": saved,
            "created": created,
        })
        for item in planned:
            rel = item["path"]
            _copy_file(_path(incoming, rel), _path(flash, rel))
    except Exception as exc:
        _restore(sd, flash)
        return ["Install failed: %s" % _exc_name(exc)]
    return ["Installed", str(manifest.get("version")), "Close the cover once"]


def boot(sd, flash):
    """Commit a trial that slept, or restore it after three boots without sleep."""
    trial = _read(sd, "update/trial.json")
    if not isinstance(trial, dict):
        return ""
    if _exists(_path(sd, "slept")):
        _clear(_path(sd, "update"))
        _remove(_path(sd, "slept"))
        return "committed"
    boots = trial.get("boots")
    if isinstance(boots, bool) or not isinstance(boots, int):
        boots = 0
    if boots >= 3:
        _restore(sd, flash)
        return "rolled back"
    trial["boots"] = boots + 1
    _write_json(_path(sd, "update/trial.json"), trial)
    return "trial"


def reset():
    import machine
    machine.reset()


def _plan(manifest):
    if not isinstance(manifest, dict):
        return None, "Bad update"
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        return None, "No files in the update"
    core = manifest.get("core") is True
    planned = []
    for item in files:
        if not isinstance(item, dict):
            return None, "Bad update"
        rel = item.get("path")
        digest = item.get("sha256")
        size = item.get("size")
        if not _safe_rel(rel) or not isinstance(digest, str) or isinstance(size, bool) or not isinstance(size, int):
            return None, "Bad update path"
        base = rel.replace("\\", "/").rsplit("/", 1)[-1]
        if rel in NEVER or base in NEVER:
            return None, "Refused a protected file"
        if rel in CORE or base in CORE:
            if not core:
                return None, "Refused a protected file"
        planned.append({"path": rel.replace("\\", "/"), "sha256": digest, "size": size})
    return planned, ""


def _restore(sd, flash):
    trial = _read(sd, "update/trial.json")
    files = []
    created = []
    if isinstance(trial, dict):
        files = trial.get("files") or []
        created = trial.get("created") or []
    for rel in files:
        if not _safe_rel(rel):
            continue
        backup = _path(sd, "update/prev/" + rel)
        if _exists(backup):
            _copy_file(backup, _path(flash, rel))
    for rel in created:
        if _safe_rel(rel):
            _remove(_path(flash, rel))
    _clear(_path(sd, "update"))
    _remove(_path(sd, "slept"))


def _safe_rel(rel):
    if not isinstance(rel, str) or not rel or rel.startswith("/"):
        return False
    parts = rel.replace("\\", "/").split("/")
    if ".." in parts or "." in parts:
        return False
    return True


def _mac_bytes(data):
    import binascii
    import hashlib
    return binascii.hexlify(hashlib.sha256(data).digest()).decode()


def _hash_file(path):
    """sha256 hex and byte size. One 4 KB block is in memory at a time."""
    import binascii
    import hashlib
    digest = hashlib.sha256()
    buf = bytearray(4096)
    total = 0
    handle = open(path, "rb")
    try:
        while True:
            got = handle.readinto(buf)
            if not got:
                break
            digest.update(memoryview(buf)[:got])
            total += got
    finally:
        handle.close()
    return binascii.hexlify(digest.digest()).decode(), total


def _copy_file(src, dst):
    """Copy src onto dst in 4 KB blocks. The folder of dst is created."""
    folder = dst.rsplit("/", 1)[0]
    if folder and folder != dst:
        _mkdirs(folder)
    buf = bytearray(4096)
    src_h = open(src, "rb")
    try:
        dst_h = open(dst, "wb")
        try:
            while True:
                got = src_h.readinto(buf)
                if not got:
                    break
                dst_h.write(memoryview(buf)[:got])
        finally:
            dst_h.close()
    finally:
        src_h.close()


def _write_json(path, obj):
    _write_bytes(path, json.dumps(obj).encode("utf-8"))


def _write_bytes(path, data):
    folder = path.rsplit("/", 1)[0]
    if folder and folder != path:
        _mkdirs(folder)
    handle = open(path, "wb")
    try:
        handle.write(data)
    finally:
        handle.close()


def _read_bytes(path):
    handle = open(path, "rb")
    try:
        return handle.read()
    finally:
        handle.close()


def _mkdirs(path):
    import os
    if _exists(path):
        return
    parent = path.rsplit("/", 1)[0]
    if parent and parent != path:
        _mkdirs(parent)
    try:
        os.mkdir(path)
    except OSError:
        pass


def _exists(path):
    import os
    try:
        os.stat(path)
    except OSError:
        return False
    return True


def _remove(path):
    import os
    try:
        os.remove(path)
    except OSError:
        pass


def _clear(path):
    import os
    if not _exists(path):
        return
    try:
        names = os.listdir(path)
    except OSError:
        _remove(path)
        return
    for name in names:
        child = path + "/" + name
        try:
            os.listdir(child)
        except OSError:
            _remove(child)
            continue
        _clear(child)
    try:
        os.rmdir(path)
    except OSError:
        pass
