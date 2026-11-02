# Books on /books and per-person positions in /profiles/<name>.json.
# Position is a character offset. The newest last_read wins a merge.

import json
import os

import book
import state


def join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def _isdir(path):
    try:
        return (os.stat(path)[0] & 0x4000) != 0
    except OSError:
        return False


def parse_filename(name):
    """'demo.s17.epbk' -> ('demo', 17). Size is None when the name has no .sN."""
    base = name
    lower = name.lower()
    if lower.endswith(".epbk"):
        base = name[:-5]
    title = base
    size = None
    mark = base.rfind(".s")
    if mark > 0 and base[mark + 2:].isdigit():
        title = base[:mark]
        size = int(base[mark + 2:])
    return title, size


def list_books(root):
    folder = join(root, "books")
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    found = []
    for name in names:
        if not name.lower().endswith(".epbk"):
            continue
        path = join(folder, name)
        if _isdir(path):
            continue
        try:
            opened = book.Book(path)
        except (OSError, ValueError):
            continue
        title, size = parse_filename(name)
        found.append({
            "name": name,
            "path": path,
            "title": title,
            "size_px": size,
            "book_id": opened.book_id_hex(),
        })
    found.sort(key=lambda item: (item["title"], item["size_px"] or 0, item["name"]))
    return found


def pick_file(files, book_id, size_px):
    """File for this book id closest to size_px. Exact size wins."""
    same = [item for item in files if item["book_id"] == book_id]
    if not same:
        same = list(files)
    if not same:
        return None
    if size_px is None:
        return same[0]
    exact = [item for item in same if item["size_px"] == size_px]
    if exact:
        return exact[0]

    def distance(item):
        if item["size_px"] is None:
            return 100000
        return abs(item["size_px"] - size_px)

    return min(same, key=distance)


def load_profile(root, name):
    path = join(join(root, "profiles"), name + ".json")
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return data


def save_profile(root, name, profile):
    folder = join(root, "profiles")
    try:
        os.mkdir(folder)
    except OSError:
        pass
    text = json.dumps(profile)
    state.atomic_write(join(folder, name + ".json"), text.encode("utf-8"))


def remember(profile, book_id, offset, size_px, when):
    profile[book_id] = {
        "offset": int(offset),
        "size_px": int(size_px),
        "last_read": int(when),
    }
    return profile


def merge_profiles(local, other):
    """Per book, the entry with the newest last_read wins. A tie keeps other."""
    keys = []
    for source in (local, other):
        for key in source:
            if key not in keys:
                keys.append(key)
    merged = {}
    for key in keys:
        left = local.get(key)
        right = other.get(key)
        if not isinstance(left, dict):
            merged[key] = right
        elif not isinstance(right, dict):
            merged[key] = left
        elif int(right.get("last_read", 0)) >= int(left.get("last_read", 0)):
            merged[key] = right
        else:
            merged[key] = left
    return merged


def last_read_list(profile):
    """(book_id, entry) newest first."""
    rows = []
    for key, entry in profile.items():
        if isinstance(entry, dict):
            rows.append((key, entry))
    rows.sort(key=lambda item: int(item[1].get("last_read", 0)), reverse=True)
    return rows
