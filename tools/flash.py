# Decide which Pico files mpremote should copy. ./flash.sh calls this.
# Credentials are never part of a flash. The bench copies code and the public CAs.

import os
import sys

_SKIP = {"reader.json", "wifi.json"}


def parse_mpremote_ls(text):
    """Map file name to size from `mpremote ls` text."""
    found = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) < 2:
            continue
        size, name = parts[0], parts[-1]
        if not size.isdigit():
            continue
        if name in (":", "ls", "ls:"):
            continue
        found[name] = int(size)
    return found


def is_credential(name):
    base = name.replace("\\", "/").rsplit("/", 1)[-1]
    if base in _SKIP or base.endswith(".key"):
        return True
    return False


def device_name(rel):
    rel = rel.replace("\\", "/")
    if rel == "bench/pico/sdcard.py":
        return "sdcard.py"
    if rel.startswith("app/"):
        return rel[4:]
    return rel


def source_path(root, device):
    """Repo path for a device name. CA PEMs land in :ca/, sdcard.py at the root."""
    device = device.replace("\\", "/")
    if device == "sdcard.py":
        return os.path.join(root, "bench", "pico", "sdcard.py")
    app_path = os.path.join(root, "app", device)
    if os.path.isfile(app_path):
        return app_path
    return os.path.join(root, device)


def local_flash_files(root):
    """Repo-relative paths to copy. No reader config and no key files."""
    names = []
    app = os.path.join(root, "app")
    if os.path.isdir(app):
        for name in sorted(os.listdir(app)):
            if name.endswith(".py") and not is_credential(name):
                names.append("app/" + name)
        ca = os.path.join(app, "ca")
        if os.path.isdir(ca):
            for name in sorted(os.listdir(ca)):
                if name.endswith(".pem") and not is_credential(name):
                    names.append("app/ca/" + name)
    sdcard = os.path.join(root, "bench", "pico", "sdcard.py")
    if os.path.isfile(sdcard):
        names.append("bench/pico/sdcard.py")
    boot = os.path.join(root, "boot.py")
    if os.path.isfile(boot):
        names.append("boot.py")
    return [name for name in names if not is_credential(device_name(name))]


def copy_targets(root):
    """Every file to copy. mpremote skips one when the hash already matches."""
    return [(rel, device_name(rel)) for rel in local_flash_files(root)]


def main(argv):
    if len(argv) >= 2 and argv[1] == "list":
        root = argv[2] if len(argv) > 2 else "."
        for rel, dev in copy_targets(root):
            print("%s %s" % (rel, dev))
        return 0
    print("usage: flash.py list [ROOT]")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
