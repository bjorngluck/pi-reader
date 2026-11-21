# Host-side publish and pair. The same commands run in the gateway image.
# The per-reader key is a file or the key written at pairing. It is not in the repo.

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import gateway.cli as cli


def main(argv):
    if len(argv) > 1 and argv[1] in ("pair", "publish", "serve"):
        return cli.main(argv[1:])
    src = None
    dest = None
    version = "0"
    key_path = None
    core = False
    channel = "dev"
    i = 1
    while i < len(argv):
        arg = argv[i]
        if arg == "--src":
            src = argv[i + 1]
            i += 2
        elif arg == "--dest":
            dest = argv[i + 1]
            i += 2
        elif arg == "--version":
            version = argv[i + 1]
            i += 2
        elif arg == "--key":
            key_path = argv[i + 1]
            i += 2
        elif arg == "--channel":
            channel = argv[i + 1]
            i += 2
        elif arg == "--core":
            core = True
            i += 1
        else:
            print("usage: publish.py --src DIR --dest DIR --version V --key FILE [--core]")
            print("       publish.py pair")
            return 2
    if not src or not dest or not key_path:
        print("usage: publish.py --src DIR --dest DIR --version V --key FILE [--core]")
        return 2
    args = ["publish", "--src", src, "--dest", dest, "--version", version, "--key", key_path, "--channel", channel]
    if core:
        args.append("--core")
    return cli.main(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
