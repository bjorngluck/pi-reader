# Reader state machine. The file is the only memory that survives sleep.
# Every wake loads it again. It is written before every sleep.

import json
import os

MODES = ("reading", "menu", "library", "sleeping")

DEFAULTS = {
    "mode": "reading",
    "profile": "default",
    "book": "",
    "page": 0,
    "partials": 10,
    "index": 0,
    "trial": "",
    "trial_boots": 0,
    "pending_confirm": 0,
    "version": "",
    "pending_sync": 0,
}


def atomic_write(path, data):
    """Write path via a temp file in the same directory, then rename over it."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    tmp = path + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(data)
    try:
        os.rename(tmp, path)
    except OSError:
        try:
            os.remove(path)
        except OSError:
            pass
        os.rename(tmp, path)


def _path(root):
    return root.rstrip("/") + "/state.json"


def load(root):
    state = dict(DEFAULTS)
    try:
        with open(_path(root), "rb") as handle:
            raw = handle.read()
    except OSError:
        return state
    try:
        data = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeError):
        return state
    if not isinstance(data, dict):
        return state
    for key in DEFAULTS:
        if key in data:
            state[key] = data[key]
    if state["mode"] not in MODES:
        state["mode"] = "reading"
    state["page"] = int(state["page"])
    state["partials"] = int(state["partials"])
    state["index"] = int(state["index"])
    state["trial"] = state["trial"] or ""
    state["trial_boots"] = int(state["trial_boots"] or 0)
    state["pending_confirm"] = int(state["pending_confirm"] or 0)
    state["version"] = str(state["version"] or "")
    state["pending_sync"] = int(state["pending_sync"] or 0)
    return state


def save(root, state):
    data = {}
    for key in DEFAULTS:
        data[key] = state.get(key, DEFAULTS[key])
    if data["mode"] not in MODES:
        data["mode"] = "reading"
    data["page"] = int(data["page"])
    data["partials"] = int(data["partials"])
    data["index"] = int(data["index"])
    data["trial"] = data["trial"] or ""
    data["trial_boots"] = int(data["trial_boots"] or 0)
    data["pending_confirm"] = int(data["pending_confirm"] or 0)
    data["version"] = str(data["version"] or "")
    data["pending_sync"] = int(data["pending_sync"] or 0)
    text = json.dumps(data)
    atomic_write(_path(root), text.encode("utf-8"))
