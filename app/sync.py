# One sync: join a saved network, then fetch a signed update.
# The LED is blinked from the update path, not while a page is on screen.
# A down gateway or a failed clock sync leaves the book alone.


import tlsclient
import update


def sync_now(root, profile, hw=None):
    if hw is None:
        return {"ok": False, "reason": "wifi off"}
    cfg = update.load_reader(hw.app_dir)
    if not cfg or not cfg.get("networks") or not cfg.get("gateway"):
        return {"ok": False, "reason": "wifi off"}
    if not update.try_wifi(hw, cfg.get("networks")):
        return {"ok": False, "reason": "wifi off"}
    try:
        key = update.load_key(hw.app_dir)
    except update.UpdateError:
        return {"ok": False, "reason": "wifi off"}
    try:
        transport = update.HttpTransport(
            cfg["gateway"], key, cfg.get("device_id", "reader"),
            tlsclient.ca_paths(hw.app_dir), hw)
        hw.transport = transport
        record = update.fetch(root, transport, key, hw)
    except update.UpdateError as exc:
        reason = str(exc) or "gateway"
        if reason == "ntp":
            return {"ok": False, "reason": "ntp"}
        if reason in ("tls", "https required"):
            return {"ok": False, "reason": "tls"}
        return {"ok": False, "reason": "gateway"}
    except tlsclient.TlsError as exc:
        text = str(exc)
        if text == "ntp":
            return {"ok": False, "reason": "ntp"}
        if text == "gateway":
            return {"ok": False, "reason": "gateway"}
        return {"ok": False, "reason": "tls"}
    return {"ok": True, "version": record.get("version", "")}
