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


def _renamed(stored):
    """Old profile name to the name it has now. Only real names are kept."""
    raw = stored.get("renamed") if isinstance(stored, dict) else None
    if not isinstance(raw, dict):
        return {}
    out = {}
    for old, new in raw.items():
        if _stem(old) and _stem(new) and old != new:
            out[old] = new
    return out


def _resolve_name(name, renamed):
    seen = set()
    while name in renamed and name not in seen:
        seen.add(name)
        nxt = renamed[name]
        if not _stem(nxt):
            break
        name = nxt
    return name


def _flat_renamed(renamed, live):
    """Each old name points straight at a profile that still exists."""
    out = {}
    if not isinstance(live, dict):
        return out
    for old in renamed:
        if not _stem(old) or old in live:
            continue
        dest = _resolve_name(old, renamed)
        if _stem(dest) and dest in live and dest != old:
            out[old] = dest
    return out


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
    A post under a renamed profile's old name is merged into the current name.
    """
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    have = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    sent = incoming if isinstance(incoming, dict) else {}
    removed, gone = _flags(stored)
    renamed = _renamed(stored)
    blocked = set(name for name in gone if isinstance(name, str))
    filtered = {}
    posted = {}
    for name, books in sent.items():
        if not isinstance(name, str) or name in blocked:
            continue
        current = _resolve_name(name, renamed)
        if not _stem(current) or current in blocked:
            continue
        if current != name and current not in have:
            continue
        if isinstance(books, dict):
            drop = removed.get(current)
            if isinstance(drop, dict) and drop:
                books = {
                    key: value for key, value in books.items() if key not in drop
                }
            prior = posted.get(current)
            if isinstance(prior, dict):
                union = dict(prior)
                union.update(books)
                posted[current] = union
            else:
                posted[current] = books
        if current in filtered:
            right = books if isinstance(books, dict) else {}
            filtered[current] = _merge_books(filtered[current], right)
        else:
            filtered[current] = books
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
        sent_books = posted.get(name)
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
    obj = {
        "profiles": profiles,
        "removed": still_removed,
        "gone": still_gone,
        "renamed": _flat_renamed(renamed, profiles),
    }
    if cleaned is not None:
        obj["card"] = cleaned
    readers = stored.get("readers")
    if isinstance(readers, dict):
        obj["readers"] = readers
    _write(progress_path(data_dir), json.dumps(obj).encode("utf-8"))
    return profiles


def _reader_id(value):
    """Lowercase hex id of 8 to 32 characters, or empty when it is not usable."""
    if not isinstance(value, str):
        return ""
    text = value.strip().lower()
    if len(text) < 8 or len(text) > 32:
        return ""
    for ch in text:
        if ch not in "0123456789abcdef":
            return ""
    return text


def _reader_version(value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return 0
    return value


def reader_name_ok(name):
    if not isinstance(name, str):
        return False
    text = name.strip()
    if not text or len(text) > 32:
        return False
    for ch in text:
        if ch in "/\\" or ord(ch) < 32:
            return False
    return True


def default_reader_name(ident):
    if ident == "older":
        return "Older reader"
    return "Reader " + ident[-4:]


def _reader_rows(stored):
    readers = stored.get("readers") if isinstance(stored, dict) else None
    known = isinstance(readers, dict)
    if not known:
        readers = {}
    rows = []
    for ident, row in readers.items():
        if ident != "older" and not _reader_id(ident):
            continue
        if not isinstance(row, dict):
            continue
        card = _clean_card(row.get("card"))
        if card is None:
            card = {"free": 0, "total": 0, "files": []}
        name = row.get("name") if isinstance(row.get("name"), str) else ""
        if not reader_name_ok(name):
            name = default_reader_name(ident)
        seen = row.get("seen")
        if isinstance(seen, bool) or not isinstance(seen, int) or seen < 0:
            seen = 0
        rows.append({
            "id": ident,
            "name": name.strip(),
            "version": _reader_version(row.get("version")),
            "seen": seen,
            "card": card,
        })
    if not rows and not known:
        card = _clean_card(stored.get("card") if isinstance(stored, dict) else None)
        if card is not None:
            rows.append({
                "id": "older",
                "name": "Older reader",
                "version": 0,
                "seen": 0,
                "card": card,
            })
    rows.sort(key=lambda item: (item["id"] == "older", item["name"].lower(), item["id"]))
    return rows


def reader_rows(data_dir):
    return _reader_rows(_read_json(progress_path(data_dir)))


def reader_row(data_dir, ident):
    if ident != "older":
        ident = _reader_id(ident)
        if not ident:
            return None
    for row in reader_rows(data_dir):
        if row["id"] == ident:
            return row
    return None


def note_reader(data_dir, reader, card, now):
    """Save one reader's card, version, and gateway time. A missing id stays the older card."""
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    readers = stored.get("readers")
    if not isinstance(readers, dict):
        readers = {}
    ident = ""
    version = 0
    if isinstance(reader, dict):
        ident = _reader_id(reader.get("id"))
        version = _reader_version(reader.get("version"))
    if not ident:
        ident = "older"
        version = 0
    row = readers.get(ident)
    if not isinstance(row, dict):
        row = {}
    cleaned = _clean_card(card)
    if cleaned is not None:
        row["card"] = cleaned
    elif "card" not in row:
        row["card"] = {"free": 0, "total": 0, "files": []}
    row["version"] = version
    row["seen"] = int(now) if isinstance(now, int) and not isinstance(now, bool) else 0
    readers[ident] = row
    stored["readers"] = readers
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))


def rename_reader(data_dir, ident, name):
    if ident != "older":
        ident = _reader_id(ident)
    if not ident:
        raise ValueError("That reader is not known.")
    name = name.strip() if isinstance(name, str) else ""
    if not reader_name_ok(name):
        raise ValueError("Name must be 1 to 32 characters.")
    if reader_row(data_dir, ident) is None:
        raise ValueError("That reader is not known.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    readers = stored.get("readers")
    if not isinstance(readers, dict):
        readers = {}
    row = readers.get(ident)
    if not isinstance(row, dict):
        current = reader_row(data_dir, ident)
        row = {
            "card": current["card"],
            "version": current["version"],
            "seen": current["seen"],
        }
    row["name"] = name
    readers[ident] = row
    stored["readers"] = readers
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))


def forget_reader(data_dir, ident):
    """Drop one reader row. The next progress post from that reader stores it again."""
    if ident != "older":
        ident = _reader_id(ident)
    if not ident:
        raise ValueError("That reader is not known.")
    if reader_row(data_dir, ident) is None:
        raise ValueError("That reader is not known.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    readers = stored.get("readers")
    if not isinstance(readers, dict):
        readers = {}
    readers.pop(ident, None)
    stored["readers"] = readers
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))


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
    renamed = _renamed(stored)
    if name in profiles or (name in renamed and _resolve_name(name, renamed) in profiles):
        raise ValueError("That profile already exists.")
    if name in renamed:
        renamed.pop(name, None)
        stored["renamed"] = _flat_renamed(renamed, profiles)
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


def remove_book(data_dir, name, key):
    """Drop one book from a profile. The reader drops it on the next sync."""
    if not _stem(name):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    if not _hex_key(key):
        raise ValueError("That book is not on this profile.")
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    profiles = stored.get("profiles")
    if not isinstance(profiles, dict):
        profiles = {}
    if name not in profiles:
        raise ValueError("That profile does not exist.")
    source = profiles.get(name)
    if not isinstance(source, dict) or key not in source:
        raise ValueError("That book is not on this profile.")
    del source[key]
    removed, gone = _flags(stored)
    source_marks = removed.get(name)
    if not isinstance(source_marks, dict):
        source_marks = {}
    else:
        source_marks = dict(source_marks)
    source_marks[key] = 1
    removed[name] = source_marks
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
    renamed = _renamed(stored)
    extra = [key for key in renamed if key == name or _resolve_name(key, renamed) == name]
    for key in extra:
        renamed.pop(key, None)
    renamed.pop(name, None)
    gone = [item for item in gone if item != name and item not in extra]
    for item in extra + [name]:
        if item not in gone:
            gone.append(item)
    stored["profiles"] = profiles
    stored["removed"] = removed
    stored["gone"] = gone
    stored["renamed"] = _flat_renamed(renamed, profiles)
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg", "pic"):
        try:
            os.remove(os.path.join(folder, "%s.%s" % (name, ext)))
        except OSError:
            pass


def rename_profile(data_dir, old, new):
    """Move one profile, its places, and its picture onto a new name.

    The old name stays as an alias, so a later post under that name still
    merges into this profile.
    """
    if not _stem(old) or not _stem(new):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    if old == new:
        return
    stored = _read_json(progress_path(data_dir))
    if not isinstance(stored, dict):
        stored = {}
    profiles = stored.get("profiles")
    if not isinstance(profiles, dict) or old not in profiles:
        raise ValueError("That profile does not exist.")
    renamed = _renamed(stored)
    owner = _resolve_name(new, renamed)
    if new in profiles or (new in renamed and owner != old):
        raise ValueError("That profile already exists.")
    profiles[new] = profiles.pop(old)
    fresh = {}
    for key, dest in renamed.items():
        if key == new:
            continue
        dest = _resolve_name(dest, renamed)
        if dest == old:
            dest = new
        if key != dest:
            fresh[key] = dest
    fresh[old] = new
    fresh.pop(new, None)
    removed, gone = _flags(stored)
    marks = removed.pop(old, None)
    if isinstance(marks, dict) and marks:
        have_marks = removed.get(new)
        if not isinstance(have_marks, dict):
            have_marks = {}
        else:
            have_marks = dict(have_marks)
        for key in marks:
            have_marks[key] = 1
        removed[new] = have_marks
    gone = [item for item in gone if item != new]
    stored["profiles"] = profiles
    stored["removed"] = removed
    stored["gone"] = gone
    stored["renamed"] = _flat_renamed(fresh, profiles)
    _write(progress_path(data_dir), json.dumps(stored).encode("utf-8"))
    _move_profile_files(data_dir, old, new)


def _move_profile_files(data_dir, old, new):
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg", "pic"):
        src = os.path.join(folder, "%s.%s" % (old, ext))
        if not os.path.isfile(src):
            continue
        os.replace(src, os.path.join(folder, "%s.%s" % (new, ext)))


def live_renames(data_dir):
    """Old name to current name, for profiles that are still on the gateway."""
    stored = _read_json(progress_path(data_dir))
    profiles = stored.get("profiles") if isinstance(stored.get("profiles"), dict) else {}
    return _flat_renamed(_renamed(stored), profiles)


def profile_picture(data_dir, name):
    if not _stem(name):
        return None
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg"):
        path = os.path.join(folder, "%s.%s" % (name, ext))
        if os.path.isfile(path):
            return path
    return None


def clear_profile_picture(data_dir, name):
    """Delete the original and the converted picture. The reader then shows a letter."""
    if not _stem(name):
        raise ValueError("Name must be 1 to 32 characters with no dots or slashes.")
    folder = profiles_dir(data_dir)
    for ext in ("png", "jpg", "pic"):
        try:
            os.remove(os.path.join(folder, "%s.%s" % (name, ext)))
        except OSError:
            pass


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


def settings_path(data_dir):
    return os.path.join(data_dir, "settings.json")


def load_settings(data_dir):
    return _read_json(settings_path(data_dir))


def save_settings(data_dir, obj):
    _write(settings_path(data_dir), json.dumps(obj).encode("utf-8"))


def display_timezone(data_dir):
    raw = load_settings(data_dir).get("timezone")
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return "UTC"


def save_timezone(data_dir, name):
    obj = load_settings(data_dir)
    if not isinstance(obj, dict):
        obj = {}
    obj["timezone"] = name
    save_settings(data_dir, obj)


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
