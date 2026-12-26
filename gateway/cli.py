# serve and publish. `python -m gateway publish --channel dev` is the
# container form. Secrets stay in /data and /certs, not in the environment.

import hashlib
import json
import logging
import os
import sys

import getpass

import gateway.books as books
import gateway.config as config
import gateway.jobs as jobs
import gateway.library as library
import gateway.server as server
import gateway.sign as sign
import gateway.store as store
import gateway.web as web

PROTECTED = {
    "boot.py",
    "update.py",
    "setup_ap.py",
    "tlsclient.py",
    "isrgrootx1.pem",
    "isrgrootx2.pem",
    "ca/isrg-root-x1.pem",
    "ca/isrg-root-x2.pem",
    "wifi.json",
    "reader.json",
}


def _skip_secret(rel):
    base = rel.replace("\\", "/").rsplit("/", 1)[-1]
    if base in ("reader.json", "wifi.json") or base.endswith(".key"):
        return True
    return False


def _protected(rel):
    norm = rel.replace("\\", "/").lstrip("/")
    if norm.startswith("app/"):
        norm = norm[4:]
    base = norm.rsplit("/", 1)[-1]
    return norm in PROTECTED or ("app/" + norm) in PROTECTED or base in PROTECTED


def collect(src_dir, core=True):
    found = []
    src_dir = os.path.abspath(src_dir)
    for dirpath, _dirs, names in os.walk(src_dir):
        for name in sorted(names):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, src_dir).replace("\\", "/")
            if _skip_secret(rel):
                continue
            if not (name.endswith(".py") or name.endswith(".pem")):
                continue
            if _protected(rel) and not core:
                continue
            parent = rel.rsplit("/", 1)[0] if "/" in rel else ""
            if parent == "certs" or parent.endswith("/certs"):
                rel = name
            with open(full, "rb") as handle:
                found.append((rel, handle.read()))
    found.sort(key=lambda item: item[0])
    return found


def build_manifest(entries, version, key, channel, core=False):
    files = []
    for path, data in entries:
        if _protected(path) and not core:
            raise SystemExit("protected")
        files.append({
            "path": path,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        })
    manifest = {
        "version": str(version),
        "channel": channel,
        "core": bool(core),
        "files": files,
    }
    return sign.sign_manifest(manifest, key)


def write_release(dest, entries, manifest):
    files_dir = os.path.join(dest, "files")
    os.makedirs(files_dir, exist_ok=True)
    for path, data in entries:
        out = os.path.join(files_dir, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as handle:
            handle.write(data)
    text = json.dumps(manifest)
    with open(os.path.join(dest, "manifest.json"), "w", encoding="utf-8") as handle:
        handle.write(text)
    return manifest


def default_src(cfg):
    if cfg.get("src"):
        return cfg["src"]
    payload = "/opt/gateway/payload"
    if os.path.isdir(payload):
        return payload
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(here), "app")


def _setup_log(level):
    logging.basicConfig(
        level=getattr(logging, str(level).upper(), logging.INFO),
        stream=sys.stdout,
        format="%(asctime)s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def _key_bytes(path):
    with open(path, "rb") as handle:
        data = handle.read().strip()
    try:
        text = data.decode("ascii")
        if len(text) >= 32 and len(text) % 2 == 0:
            return bytes.fromhex(text)
    except ValueError:
        pass
    return data


def cmd_publish(argv, cfg):
    channel = "dev"
    version = None
    src = None
    dest = None
    key_path = None
    device = None
    core = True
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--channel":
            channel = argv[i + 1]
            i += 2
        elif arg == "--version":
            version = argv[i + 1]
            i += 2
        elif arg == "--src":
            src = argv[i + 1]
            i += 2
        elif arg == "--dest":
            dest = argv[i + 1]
            i += 2
        elif arg == "--key":
            key_path = argv[i + 1]
            i += 2
        elif arg == "--device":
            device = argv[i + 1]
            i += 2
        elif arg == "--core":
            i += 1
        else:
            print("usage: publish --channel dev [--core]")
            return 2
    src = src or default_src(cfg)
    dest = dest or cfg["publish"]
    if version is None:
        previous = os.path.join(dest, "manifest.json")
        if os.path.isfile(previous):
            with open(previous, encoding="utf-8") as handle:
                version = str(int(json.load(handle)["version"]) + 1)
        else:
            version = "1"
    if key_path:
        key = _key_bytes(key_path)
    else:
        key = store.reader_key(cfg["data"], device)
    entries = collect(src, core=core)
    entries = [e for e in entries if e[0] != "version.py"]
    entries.append(("version.py", ('VERSION = "%s"\n' % version).encode()))
    manifest = build_manifest(entries, version, key, channel, core=core)
    write_release(dest, entries, manifest)
    print(dest)
    return 0


def _recover_covers(cfg, folder):
    """Rebuild every shelf cover from the picture kept for that title."""
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        names = []
    seen = []
    for name in names:
        parts = books.split_name(name)
        if parts is None or parts[0] in seen:
            continue
        seen.append(parts[0])
    failed = False
    for title in seen:
        path = jobs.cover_path(cfg["data"], title)
        if not path:
            continue
        try:
            with open(path, "rb") as handle:
                library.set_cover(cfg["data"], folder, title, handle.read())
        except (ValueError, OSError, RuntimeError) as exc:
            print("%s %s" % (title, str(exc) or type(exc).__name__))
            failed = True
            continue
        print("%s ok" % title)
    return 1 if failed else 0


def cmd_library(argv, cfg):
    need = {"rm": 2, "mv": 3, "cover": 3, "recover": 1}[argv[0]]
    if len(argv) != need:
        print("usage: books rm FILE | books mv OLD_TITLE NEW_TITLE | books cover TITLE IMAGE | books recover")
        return 2
    folder = books.books_dir(cfg)
    if argv[0] == "recover":
        return _recover_covers(cfg, folder)
    try:
        if argv[0] == "rm":
            library.delete(cfg["data"], folder, argv[1])
        elif argv[0] == "mv":
            library.rename(cfg["data"], folder, argv[1], argv[2])
        else:
            with open(argv[2], "rb") as handle:
                library.set_cover(cfg["data"], folder, argv[1], handle.read())
    except (ValueError, OSError, RuntimeError) as exc:
        print(str(exc) or type(exc).__name__)
        return 1
    print("ok")
    return 0


def cmd_books(argv, cfg):
    if argv and argv[0] in ("rm", "mv", "cover", "recover"):
        return cmd_library(argv, cfg)
    if len(argv) < 2 or argv[0] != "add":
        print("usage: books add FILE --size 17 [--title TITLE] [--cover IMAGE]")
        print("FILE is a .txt, .epub, or .pdf")
        return 2
    src = argv[1]
    size = 17
    title = None
    dest = None
    cover = None
    i = 2
    while i < len(argv):
        arg = argv[i]
        if arg == "--size":
            size = argv[i + 1]
            i += 2
        elif arg == "--title":
            title = argv[i + 1]
            i += 2
        elif arg == "--cover":
            cover = argv[i + 1]
            i += 2
        elif arg == "--dest":
            dest = argv[i + 1]
            i += 2
        else:
            print("usage: books add FILE --size 17 [--title TITLE] [--cover IMAGE]")
            print("FILE is a .txt, .epub, or .pdf")
            return 2
    folder = dest or books.books_dir(cfg)
    path = books.add_book(src, folder, size, title, cover=cover)
    print(os.path.basename(path))
    return 0


def cmd_serve(cfg):
    _setup_log(cfg["log_level"])
    httpd = server.serve(
        cfg["publish"], cfg["data"], cfg["cert_file"], cfg["key_file"],
        host=cfg["host"], port=cfg["port"])
    server.install_sighup(httpd)
    logging.getLogger("gateway").info("listening %s:%s", cfg["host"], cfg["port"])
    httpd.serve_forever()
    return 0


def cmd_web_passwd(cfg):
    first = getpass.getpass("Password: ")
    second = getpass.getpass("Again: ")
    if len(first) < 8 or first != second:
        print("need 8 or more characters, and both entries must match")
        return 2
    web.set_password(cfg["data"], first)
    print("saved")
    return 0


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    cfg = config.load_config()
    if not args or args[0] == "serve":
        return cmd_serve(cfg)
    if args[0] == "publish":
        return cmd_publish(args[1:], cfg)
    if args[0] == "books":
        return cmd_books(args[1:], cfg)
    if args[0] == "web-passwd":
        return cmd_web_passwd(cfg)
    print("usage: python -m gateway [serve|publish|books|web-passwd]")
    return 2
