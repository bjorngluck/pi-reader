# Protected boot path. A normal OTA does not replace this file.
# A missing reader.json, or one with no network or gateway, opens setup
# with no button chord. Menu and back still re-open setup and recovery.
# A trial that never reaches a good sleep is rolled back after N boots.

import json
import os

import state
import update


def _join(root, name):
    if root.endswith("/"):
        return root + name
    return root + "/" + name


def trial_limit(sd_root):
    path = _join(sd_root, "config.json")
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read().decode("utf-8"))
    except (OSError, ValueError, UnicodeError):
        return 3
    if isinstance(data, dict) and "trial_limit" in data:
        return int(data["trial_limit"])
    return 3


def _in_trial(st):
    return st.get("trial") == "trial" or int(st.get("pending_confirm") or 0) == 1


def good_sleep(sd_root):
    """First sleep that the new app actually reaches. Drops the backup."""
    st = state.load(sd_root)
    if not _in_trial(st):
        return False
    st["trial"] = ""
    st["trial_boots"] = 0
    st["pending_confirm"] = 0
    state.save(sd_root, st)
    update.clear_prev(sd_root)
    return True


def prepare(sd_root, app_dir, hw):
    """One call per boot, from boot.py, before the app runs."""
    menu = hw.pin_value("menu") == 0
    back = hw.pin_value("back") == 0
    if menu and back:
        return "setup"
    if not update.configured(app_dir):
        return "setup"
    st = state.load(sd_root)
    if not _in_trial(st):
        return "ok"
    limit = trial_limit(sd_root)
    if int(st.get("trial_boots") or 0) >= limit:
        update.restore(sd_root, app_dir)
        st["trial"] = ""
        st["pending_confirm"] = 0
        st["trial_boots"] = 0
        state.save(sd_root, st)
        update.report(sd_root, hw, "rolled_back")
        return "rollback"
    st["trial_boots"] = int(st.get("trial_boots") or 0) + 1
    state.save(sd_root, st)
    return "trial"


def run(hw=None):
    import board
    if hw is None:
        hw = board.PicoHardware()
        hw.mount_sd()
    action = prepare(hw.sd_root, hw.app_dir, hw)
    if action == "setup":
        import setup_ap
        setup_ap.serve(hw, hw.app_dir)
    return action


if __name__ == "__main__":
    run()
