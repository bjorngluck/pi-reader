# Pairing codes, per-reader keys, and reports. Files under /data are mode 600.
# The key is written here when a code is redeemed. It is not an env var.

import json
import logging
import os
import time

log = logging.getLogger("gateway")


def _write(path, data):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)
    os.chmod(path, 0o600)


def _read_json(path):
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def codes_path(data_dir):
    return os.path.join(data_dir, "codes.json")


def readers_path(data_dir):
    return os.path.join(data_dir, "readers.json")


def reports_path(data_dir):
    return os.path.join(data_dir, "reports.jsonl")


PROGRESS_MAX = 65536
LOG_MAX = 2 * 1024 * 1024


def progress_path(data_dir):
    return os.path.join(data_dir, "progress.json")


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


def _merge_books(stored, incoming):
    left = stored if isinstance(stored, dict) else {}
    right = incoming if isinstance(incoming, dict) else {}
    out = {}
    for key in set(left) | set(right):
        old = _place(key, left.get(key))
        new = _place(key, right.get(key))
        if old is None and new is None:
            continue
        if old is None or (new is not None and new["last_read"] > old["last_read"]):
            out[key] = new
            continue
        out[key] = old
    return out


def _clean_card(card):
    if not isinstance(card, dict):
        return None
    free = card.get("free")
    total = card.get("total")
    if isinstance(free, bool) or not isinstance(free, int) or free < 0:
        return None
    if isinstance(total, bool) or not isinstance(total, int) or total < 0:
        return None
    files = []
    raw = card.get("files")
    if not isinstance(raw, list):
        return None
    for item in raw:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        size = item.get("size")
        ident = item.get("book_id")
        if not isinstance(name, str) or "/" in name or "\\" in name:
            continue
        if not name.lower().endswith(".epbk"):
            continue
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            continue
        if not _hex_key(ident):
            continue
        files.append({"name": name, "size": size, "book_id": ident})
    return {"free": free, "total": total, "files": files}


def saved_card(data_dir):
    stored = _read_json(progress_path(data_dir))
    card = stored.get("card") if isinstance(stored, dict) else None
    return card if isinstance(card, dict) else None


def _flags(stored):
    """removed is {profile: {book_key: 1}}. gone is a list of profile names."""
    removed = stored.get("removed") if isinstance(stored, dict) else None
    gone = stored.get("gone") if isinstance(stored, dict) else None
    if not isinstance(removed, dict):
        removed = {}
    if not isinstance(gone, list):
        gone = []
    return removed, gone


def _last_read(entry):
    if not isinstance(entry, dict):
        return 0
    when = entry.get("last_read", 0)
    if isinstance(when, bool) or not isinstance(when, int) or when < 0:
        return 0
    return when


def merge_progress(data_dir, incoming, card=None):
    """Keep the newer last_read for each book. A tie keeps the stored place.

    A profile in gone, or a book in removed, is dropped from what the reader
    sent. A tombstone is cleared once a sync no longer sends that profile or book.
    """
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    have = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    sent = incoming if isinstance(incoming, dict) else {}
    removed, gone = _flags(stored)
    blocked = set(name for name in gone if isinstance(name, str))
    filtered = {}
    for name, books in sent.items():
        if isinstance(name, str) and name in blocked:
            continue
        if isinstance(books, dict):
            drop = removed.get(name)
            if isinstance(drop, dict) and drop:
                books = {
                    key: value for key, value in books.items() if key not in drop
                }
        filtered[name] = books
    profiles = {}
    for name in set(have) | set(filtered):
        if not _stem(name):
            continue
        profiles[name] = _merge_books(have.get(name), filtered.get(name))
    still_gone = []
    seen = set()
    for name in gone:
        if not isinstance(name, str) or name in seen or name not in sent:
            continue
        seen.add(name)
        still_gone.append(name)
    still_removed = {}
    for name, books in removed.items():
        if not isinstance(books, dict):
            continue
        sent_books = sent.get(name)
        kept = {}
        for key in books:
            if not isinstance(key, str):
                continue
            if isinstance(sent_books, dict) and key not in sent_books:
                continue
            kept[key] = 1
        if kept:
            still_removed[name] = kept
    cleaned = _clean_card(card)
    if cleaned is None:
        cleaned = _clean_card(stored.get("card"))
    obj = {"profiles": profiles, "removed": still_removed, "gone": still_gone}
    if cleaned is not None:
        obj["card"] = cleaned
    _write(progress_path(data_dir), json.dumps(obj).encode("utf-8"))
    return profiles


def profiles_dir(data_dir):
    return os.path.join(data_dir, "profiles")


def profile_names(data_dir):
    stored = _read_json(progress_path(data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    return sorted(name for name in profiles if _stem(name))


def add_profile(data_dir, name):
    if not _stem(name):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    profiles = stored.get("profiles")
    if not isinstance(profiles, dict):
        profiles = {}
        stored["profiles"] = profiles
    if name in profiles:
        raise ValueError("That profile already exists.")
    profiles[name] = {}
    removed, gone = _flags(stored)
    stored["profiles"] = profiles
    stored["removed"] = removed
    stored["gone"] = [item for item in gone if item != name]
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))


def move_book(data_dir, src, dst, key):
    """Move one book onto another profile. The target position is replaced."""
    if not _stem(src) or not _stem(dst):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    if src == dst:
        raise ValueError("Pick a different profile.")
    if not _hex_key(key):
        raise ValueError("That book is not on this profile.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    profiles = stored.get("profiles")
    if not isinstance(profiles, dict):
        profiles = {}
    if src not in profiles or dst not in profiles:
        raise ValueError("That profile does not exist.")
    source = profiles.get(src)
    if not isinstance(source, dict) or key not in source:
        raise ValueError("That book is not on this profile.")
    target = profiles.get(dst)
    if not isinstance(target, dict):
        target = {}
        profiles[dst] = target
    entry = source[key]
    copied = dict(entry) if isinstance(entry, dict) else {}
    copied["last_read"] = max(_last_read(entry), _last_read(target.get(key)), 0)
    target[key] = copied
    del source[key]
    removed, gone = _flags(stored)
    source_marks = removed.get(src)
    if not isinstance(source_marks, dict):
        source_marks = {}
    else:
        source_marks = dict(source_marks)
    source_marks[key] = 1
    removed[src] = source_marks
    target_marks = removed.get(dst)
    if isinstance(target_marks, dict) and key in target_marks:
        target_marks = dict(target_marks)
        del target_marks[key]
        if target_marks:
            removed[dst] = target_marks
        else:
            removed.pop(dst, None)
    stored["profiles"] = profiles
    stored["removed"] = removed
    stored["gone"] = gone
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))


def delete_profile(data_dir, name):
    """Drop a profile, its progress, and its picture. The last one stays."""
    if not _stem(name):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    profiles = stored.get("profiles")
    if not isinstance(profiles, dict) or name not in profiles:
        raise ValueError("That profile does not exist.")
    if len([item for item in profiles if _stem(item)]) <= 1:
        raise ValueError("The last profile can not be deleted.")
    del profiles[name]
    removed, gone = _flags(stored)
    removed.pop(name, None)
    gone = [item for item in gone if item != name]
    gone.append(name)
    stored["profiles"] = profiles
    stored["removed"] = removed
    stored["gone"] = gone
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg", "pic"):
        try:
            os.remove(os.path.join(folder, "%s.%s" % (name, ext)))
        except OSError:
            pass


def profile_picture(data_dir, name):
    if not _stem(name):
        return None
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg"):
        path = os.path.join(folder, "%s.%s" % (name, ext))
        if os.path.isfile(path):
            return path
    return None


def save_profile_picture(data_dir, name, data, ext):
    if not _stem(name) or ext not in ("png", "jpg"):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    folder = profiles_dir(data_dir)
    for old in ("png", "jpg"):
        path = os.path.join(folder, "%s.%s" % (name, old))
        try:
            os.remove(path)
        except OSError:
            pass
    _write(os.path.join(folder, "%s.%s" % (name, ext)), data)
    ready_face(data_dir, name)


FACE_BYTES = 184 // 8 * 276


def _face_path(data_dir, name):
    return os.path.join(profiles_dir(data_dir), "%s.pic" % name)


def ready_face(data_dir, name):
    """The 184x276 cover bitmap for this profile, converted from its png or jpg.

    A picture already on disk is converted here, and again when a new one is saved.
    The web page still serves the original. None means there is no picture.
    False means the picture is there and the conversion failed.
    """
    if not _stem(name):
        return None
    src = profile_picture(data_dir, name)
    dest = _face_path(data_dir, name)
    if src is None:
        try:
            os.remove(dest)
        except OSError:
            pass
        return None
    try:
        if os.path.getsize(dest) == FACE_BYTES and os.path.getmtime(dest) >= os.path.getmtime(src):
            return dest
    except OSError:
        pass
    try:
        import gateway.books as books
        block = books.make_cover(src)
    except (OSError, RuntimeError, ImportError) as exc:
        log.error("profile picture conversion failed: %s", type(exc).__name__)
        return False
    if len(block) < 8 + FACE_BYTES or not block.startswith(b"EPCV"):
        log.error("profile picture conversion failed")
        return False
    bits = block[8:8 + FACE_BYTES]
    if len(bits) != FACE_BYTES:
        log.error("profile picture conversion failed")
        return False
    _write(dest, bits)
    return dest


def load_codes(data_dir):
    return _read_json(codes_path(data_dir))


def save_codes(data_dir, codes):
    _write(codes_path(data_dir), json.dumps(codes).encode("utf-8"))


def load_readers(data_dir):
    return _read_json(readers_path(data_dir))


def web_path(data_dir):
    return os.path.join(data_dir, "web.json")


def load_web(data_dir):
    return _read_json(web_path(data_dir))


def save_web(data_dir, obj):
    _write(web_path(data_dir), json.dumps(obj).encode())


def jobs_path(data_dir):
    return os.path.join(data_dir, "jobs.json")


def load_jobs(data_dir):
    return _read_json(jobs_path(data_dir))


def save_jobs(data_dir, obj):
    _write(jobs_path(data_dir), json.dumps(obj).encode("utf-8"))


def save_readers(data_dir, readers):
    _write(readers_path(data_dir), json.dumps(readers).encode("utf-8"))


def mint(data_dir, now=None, code=None):
    """One-time code. It expires ten minutes after it is printed."""
    if code is None:
        code = os.urandom(4).hex()
    current = int(time.time() if now is None else now)
    codes = load_codes(data_dir)
    codes[code] = {"expires": current + 600, "used": False}
    save_codes(data_dir, codes)
    return code, current + 600


def redeem(data_dir, code, device_id, now=None):
    """Swap a code for a new per-reader key. Expired and reused codes fail."""
    current = int(time.time() if now is None else now)
    codes = load_codes(data_dir)
    row = codes.get(code)
    if not row:
        return None, "unknown"
    if row.get("used"):
        return None, "used"
    if int(row.get("expires", 0)) < current:
        return None, "expired"
    row["used"] = True
    key = os.urandom(32).hex()
    readers = load_readers(data_dir)
    readers[device_id] = key
    save_readers(data_dir, readers)
    save_codes(data_dir, codes)
    return key, "ok"


def user_code(data_dir):
    """The secret the user wrote. The reader types the same text."""
    path = os.path.join(data_dir, "code")
    try:
        handle = open(path, "rb")
    except OSError:
        return None
    try:
        text = handle.read().strip()
    finally:
        handle.close()
    return text or None


def reader_key(data_dir, device=None):
    del device
    raw = user_code(data_dir)
    if not raw:
        raise SystemExit("code missing")
    return raw


def logs_dir(data_dir):
    return os.path.join(data_dir, "logs")


def prepare_logs(data_dir):
    """Create logs and prove this process can write a file there."""
    folder = logs_dir(data_dir)
    os.makedirs(folder, exist_ok=True)
    probe = os.path.join(folder, ".writable")
    handle = open(probe, "ab")
    try:
        handle.write(b"\n")
    finally:
        handle.close()
    try:
        os.remove(probe)
    except OSError:
        pass


def save_log(data_dir, stream, length, now):
    """Write one uploaded log. The body is read in small pieces, never all at once."""
    if isinstance(length, bool) or not isinstance(length, int) or length < 1 or length > LOG_MAX:
        raise ValueError("size")
    folder = logs_dir(data_dir)
    os.makedirs(folder, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(int(now)))
    name = "reader-%s.log" % stamp
    dest = os.path.join(folder, name)
    extra = 2
    while os.path.exists(dest):
        name = "reader-%s-%d.log" % (stamp, extra)
        dest = os.path.join(folder, name)
        extra += 1
    tmp = dest + ".tmp"
    left = length
    handle = open(tmp, "wb")
    try:
        while left > 0:
            chunk = stream.read(4096 if left > 4096 else left)
            if not chunk:
                raise OSError("short")
            handle.write(chunk)
            left -= len(chunk)
        handle.close()
        handle = None
        os.chmod(tmp, 0o600)
        os.replace(tmp, dest)
        os.chmod(dest, 0o600)
    finally:
        if handle is not None:
            handle.close()
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
    return dest


def append_report(data_dir, body):
    path = reports_path(data_dir)
    os.makedirs(data_dir, exist_ok=True)
    with open(path, "ab") as handle:
        handle.write(body.strip() + b"\n")
    os.chmod(path, 0o600)
