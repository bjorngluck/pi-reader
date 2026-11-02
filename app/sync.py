# Wifi sync is later. The hold-back-and-menu chord calls this and gets a stub.


def sync_now(root, profile):
    return {"ok": False, "reason": "wifi off"}
