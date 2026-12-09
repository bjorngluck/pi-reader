# Copy the Python files from the gateway onto this reader.

import json

PATH = "/manifest.json"
PROGRESS = "/progress"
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
    "version.py",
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


def lines(root, up, connect, clock, fetch, version="0", details=False):
    """Panel lines for one check. connect runs only when the station is down."""
    if not up():
        creds = _creds(root)
        if creds is None:
            return _done(["Not joined"], details)
        reason = connect(creds[0], creds[1])
        if reason or not up():
            return _done([reason or "Not joined"], details)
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
    try:
        if isinstance(body, bytes):
            body = body.decode("utf-8")
        manifest = json.loads(body)
    except (ValueError, UnicodeError, TypeError):
        return ["Bad update signature"], None
    if not isinstance(manifest, dict):
        return ["Bad update signature"], None
    mac = manifest.get("hmac")
    if not isinstance(mac, str) or not mac:
        return ["Bad update signature"], None
    try:
        expect = _mac(key, canonical(manifest))
    except (TypeError, ValueError):
        return ["Bad update signature"], None
    if not _same(expect, mac):
        return ["Bad update signature"], None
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
    return ["Update found", found, "Not installed yet"], manifest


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


def _post_mac(key, path, body):
    msg = b"POST\n" + path.encode("utf-8") + b"\n" + body
    return _hmac_sha256(key, msg)


def send_places(root="/sd", radio=True):
    """POST profiles when rev is ahead of acked. radio turns the station off after."""
    try:
        return _send_places(root)
    except Exception:
        return False
    finally:
        if radio:
            try:
                import setup_ap
                setup_ap.radio_off()
            except Exception:
                pass


def _send_places(root):
    state = _read(root, "state.json")
    if not isinstance(state, dict):
        return False
    rev = state.get("rev")
    acked = state.get("acked", 0)
    if isinstance(rev, bool) or not isinstance(rev, int):
        return False
    if isinstance(acked, bool) or not isinstance(acked, int):
        acked = 0
    if rev <= acked:
        return False
    if not _set_clock():
        return False
    import time
    now = int(time.time())
    profiles = _profile_docs(root)
    if _stamp_profiles(profiles, now):
        _store_profiles(root, profiles)
        rev += 1
        state = {
            "profile": state.get("profile") if isinstance(state.get("profile"), str) else "default",
            "rev": rev,
            "acked": acked,
        }
        _write_json(_path(root, "state.json"), state)
    raw = json.dumps({"rev": rev, "profiles": profiles}).encode("utf-8")
    gateway = _gateway(root)
    key = _secret(root)
    if not gateway.startswith("https://") or key is None:
        return False
    import setup_ap
    import tlsclient
    reason = _wait_joined(root, setup_ap)
    if reason:
        return False
    status, body = tlsclient.tls_post(gateway, PROGRESS, raw, {
        "X-Device": "reader",
        "X-Signature": _post_mac(key, PROGRESS, raw),
    })
    if status != 200 or not body:
        return False
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    reply = json.loads(body)
    if not isinstance(reply, dict) or reply.get("rev") != rev:
        return False
    remote = reply.get("profiles")
    if isinstance(remote, dict):
        _apply_remote(root, profiles, remote)
    state["acked"] = rev
    _write_json(_path(root, "state.json"), state)
    return True


def _profile_docs(root):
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
        if not _stem_ok(stem):
            continue
        data = _read(root, "profiles/" + name)
        doc = _as_doc(stem, data)
        if doc is not None:
            found[stem] = doc
    return found


def _stem_ok(stem):
    if not stem or len(stem) > 16:
        return False
    for ch in stem:
        if not ("a" <= ch <= "z" or "A" <= ch <= "Z" or "0" <= ch <= "9" or ch in "_-"):
            return False
    return True


def _hex32(key):
    if not isinstance(key, str) or len(key) != 32:
        return False
    for ch in key:
        if ch not in "0123456789abcdef":
            return False
    return True


def _as_doc(stem, data):
    if not isinstance(data, dict):
        return None
    if "books" in data or "last" in data or "name" in data:
        books = data.get("books") if isinstance(data.get("books"), dict) else {}
        last = data.get("last") if isinstance(data.get("last"), str) else ""
        last_at = data.get("last_at") if _num(data.get("last_at")) else 0
    else:
        books = data
        last = ""
        last_at = 0
    if "/" in last or "\\" in last or (last and not last.lower().endswith(".epbk")):
        last = ""
    kept = {}
    for key, entry in books.items():
        row = _book_row(key, entry)
        if row is None:
            continue
        kept[key] = row
    return {"name": stem, "last": last, "last_at": last_at, "books": kept}


def _num(value, lo=0):
    return isinstance(value, int) and not isinstance(value, bool) and value >= lo


def _book_row(key, entry):
    if not _hex32(key) or not isinstance(entry, dict):
        return None
    page = entry.get("page", 0)
    offset = entry.get("offset")
    size = entry.get("size_px")
    at = entry.get("at", entry.get("last_read", 0))
    if not _num(page) or not _num(offset) or not _num(size, 1) or not _num(at):
        return None
    return {"page": page, "offset": offset, "size_px": size, "at": at}


def _stamp_profiles(profiles, now):
    changed = False
    for doc in profiles.values():
        if doc.get("last") and doc.get("last_at", 0) == 0:
            doc["last_at"] = now
            changed = True
        for entry in doc["books"].values():
            if entry.get("at", 0) == 0:
                entry["at"] = now
                changed = True
    return changed


def _store_profiles(root, profiles):
    for stem, doc in profiles.items():
        _write_json(_path(root, "profiles/" + stem + ".json"), doc)


def _apply_remote(root, local, remote):
    names = set(local)
    for stem, doc in remote.items():
        if not _stem_ok(stem) or not isinstance(doc, dict):
            continue
        if stem not in names and len(names) >= 5:
            continue
        clean = _as_doc(stem, doc)
        if clean is None:
            continue
        have = local.get(stem)
        if have is None:
            local[stem] = clean
            names.add(stem)
            _write_json(_path(root, "profiles/" + stem + ".json"), clean)
            continue
        changed = False
        for key, entry in clean["books"].items():
            old = have["books"].get(key)
            if old is None or entry["at"] > old["at"]:
                have["books"][key] = entry
                changed = True
        if clean["last_at"] > have.get("last_at", 0):
            have["last"] = clean["last"]
            have["last_at"] = clean["last_at"]
            changed = True
        if changed:
            _write_json(_path(root, "profiles/" + stem + ".json"), have)


def _mac(key, raw):
    return _hmac_sha256(key, raw)


def _same(left, right):
    try:
        n = len(left)
        m = len(right)
    except Exception:
        return False
    diff = 0 if n == m else 1
    count = n if n > m else m
    i = 0
    while i < count:
        a = ord(left[i]) if i < n else 0
        b = ord(right[i]) if i < m else 0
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
        for item in planned:
            rel = item["path"]
            data = fetch_file(rel)
            if not isinstance(data, (bytes, bytearray)):
                data = bytes(data)
            digest = _mac_bytes(data)
            if digest != item["sha256"] or len(data) != item["size"]:
                _clear(incoming)
                return ["Bad file signature"]
            _write_bytes(_path(incoming, rel), data)
            target = _path(flash, rel)
            if _exists(target):
                _write_bytes(_path(prev, rel), _read_bytes(target))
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
            _write_bytes(_path(flash, rel), _read_bytes(_path(incoming, rel)))
    except Exception:
        _restore(sd, flash)
        return ["Install failed"]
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
            _write_bytes(_path(flash, rel), _read_bytes(backup))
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
    import hashlib
    return hashlib.sha256(data).hexdigest()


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
