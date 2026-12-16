# Spec 3. Writes gate/<candidate firmware tree hash>.json.
# A missing unix-port binary fails the gate. There is no skip flag.

import ast
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIRMWARE = os.path.join(ROOT, "firmware")
CONVENTIONS = os.path.join(ROOT, "docs", "CONVENTIONS.md")
FAKES = os.path.join(ROOT, "tests", "hw_fakes")
SIM = os.path.join(ROOT, "tests", "hw_sim.py")
PANEL_LOCK = os.path.join(os.path.dirname(__file__), "panel_lock.json")
SAFE_LOCK = os.path.join(os.path.dirname(__file__), "safe_lock.json")
BOOT_SIM = os.path.join(os.path.dirname(__file__), "boot_sim.py")
BOOT_FAKES = os.path.join(os.path.dirname(__file__), "boot_fakes")
EPD_PATH = os.path.join(FIRMWARE, "epd.py")
SAFE_FILES = ("firmware/boot.py", "firmware/update.py", "firmware/guard.py")
KNOWN_GOOD = "07f641a6c9c61c209344444b1e44f8a9f6b12ef8"
HEAP_EXPECTED = 457076
PANEL_CALLS = (
    "init",
    "init_part",
    "display",
    "display_epbk",
    "display_partial",
    "refresh",
    "_rows",
)


def _treehash():
    path = os.path.join(os.path.dirname(__file__), "treehash.py")
    spec = importlib.util.spec_from_file_location("pi_reader_treehash", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.firmware_tree_hash


def heap_bytes():
    for line in open(CONVENTIONS, encoding="utf-8"):
        if line.startswith("HEAP_BYTES:"):
            return int(line.split(":", 1)[1].strip())
    raise SystemExit("HEAP_BYTES is missing from docs/CONVENTIONS.md. The gate will not run.")


def _run(argv, timeout):
    try:
        proc = subprocess.run(
            argv,
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, "timed out"
    except OSError as exc:
        return False, exc.__class__.__name__
    detail = (proc.stdout + proc.stderr).strip()
    if len(detail) > 4000:
        detail = detail[-4000:]
    return proc.returncode == 0, detail


def _step_script(script):
    ok, detail = _run([sys.executable, os.path.join(ROOT, "tools", script)], 120)
    return {"passed": ok, "detail": detail}


def _unit_tests():
    reader = _run([sys.executable, "-m", "unittest", "tests.fw.test_reader"], 180)
    gateway = _run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests/gateway"],
        180,
    )
    return {
        "passed": reader[0] and gateway[0],
        "reader": {"passed": reader[0], "detail": reader[1]},
        "gateway": {"passed": gateway[0], "detail": gateway[1]},
    }


def _cache_micropython():
    return os.path.join(os.path.expanduser("~"), ".cache", "pi-reader-gate", "micropython")


def _mpy_cross_bin():
    env = os.environ.get("MPY_CROSS")
    if env:
        return env
    path = os.path.join(_cache_micropython(), "mpy-cross", "build", "mpy-cross")
    if os.path.isfile(path) and os.access(path, os.X_OK):
        return path
    return ""


def _micropy_bin():
    env = os.environ.get("MICROPY")
    if env:
        return env
    path = os.path.join(
        _cache_micropython(), "ports", "unix", "build-standard", "micropython"
    )
    if os.path.isfile(path) and os.access(path, os.X_OK):
        return path
    return ""


def _mpy_cross():
    binary = _mpy_cross_bin()
    if not binary:
        return {
            "passed": False,
            "detail": (
                "mpy-cross is not built. Run tools/setup_gate.sh, or set MPY_CROSS. "
                "The gate compiles every firmware file with mpy-cross -march=armv7emsp."
            ),
        }
    files = []
    for dirpath, dirnames, names in os.walk(FIRMWARE):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in names:
            if name.endswith(".py"):
                files.append(os.path.join(dirpath, name))
    failed = []
    with tempfile.TemporaryDirectory() as tmp:
        for path in sorted(files):
            out = os.path.join(tmp, os.path.basename(path) + ".mpy")
            ok, detail = _run([binary, "-march=armv7emsp", "-o", out, path], 60)
            if not ok:
                failed.append(os.path.relpath(path, ROOT) + " " + detail)
    return {"passed": not failed, "detail": "\n".join(failed)}


def _version_ok(binary):
    ok, detail = _run([binary, "-c", "import sys; print(sys.version)"], 30)
    if not ok:
        return False, "could not read the unix port version"
    if "1.29.0" not in detail:
        return False, "unix port version string is not 1.29.0"
    return True, detail


def _strip_decorators(src_dir, dest_dir):
    """Copy a firmware tree and drop viper/native decorators in the copy.

    The unix port rejects those decorators. The real tree is left unchanged.
    mpy-cross still compiles the original files for the Pico.
    """
    shutil.copytree(src_dir, dest_dir)
    counts = {"micropython.viper": 0, "micropython.native": 0}
    tokens = tuple("@" + name for name in counts)
    for dirpath, dirnames, names in os.walk(dest_dir):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in names:
            if not name.endswith(".py"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as handle:
                lines = handle.readlines()
            kept = []
            changed = False
            for line in lines:
                parts = line.strip().split()
                head = parts[0] if parts else ""
                if head in tokens:
                    counts[head[1:]] += 1
                    changed = True
                    continue
                kept.append(line)
            if changed:
                with open(path, "w", encoding="utf-8") as handle:
                    handle.writelines(kept)
    return counts


def _sim_one(binary, heap, firmware_dir):
    with tempfile.TemporaryDirectory() as tmp:
        sim_dir = os.path.join(tmp, "firmware")
        stripped = _strip_decorators(firmware_dir, sim_dir)
        result = os.path.join(tmp, "result.txt")
        ok, detail = _run(
            [
                binary,
                "-X",
                "heapsize=%s" % heap,
                SIM,
                FAKES,
                sim_dir,
                result,
            ],
            90,
        )
        body = ""
        if os.path.isfile(result):
            body = open(result, encoding="utf-8").read().strip()
        if body.startswith("fail"):
            out = {"passed": False, "largest_free_block": None, "detail": body}
        elif not ok:
            out = {"passed": False, "largest_free_block": None, "detail": detail or body}
        else:
            out = {"passed": True, "largest_free_block": None, "detail": body or "ok"}
        out["decorators_stripped"] = stripped
        return out


def _upgrade(binary, heap, candidate):
    missing = {
        "passed": False,
        "largest_free_block": None,
        "detail": (
            "The MicroPython v1.29.0 unix port is missing. "
            "Run tools/setup_gate.sh, or set MICROPY. "
            "The upgrade simulation uses -X heapsize=%s." % heap
        ),
    }
    if not binary or not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        return missing, dict(missing)
    ok, detail = _version_ok(binary)
    if not ok:
        bad = {"passed": False, "largest_free_block": None, "detail": detail}
        return bad, dict(bad)
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(
            ["git", "archive", KNOWN_GOOD, "firmware"],
            cwd=ROOT,
            capture_output=True,
        )
        if archive.returncode != 0:
            bad = {
                "passed": False,
                "largest_free_block": None,
                "detail": "could not read firmware from known-good 07f641a",
            }
            return bad, dict(bad)
        tar = tarfile.open(fileobj=io.BytesIO(archive.stdout))
        tar.extractall(tmp, filter="data")
        from_dir = os.path.join(tmp, "firmware")
        from_hash = _treehash()(from_dir)
        first = _sim_one(binary, heap, from_dir)
        first["from_commit"] = "07f641a"
        first["from_tree"] = from_hash
        nxt = os.path.join(tmp, "candidate-plus")
        shutil.copytree(candidate, nxt)
        home = os.path.join(nxt, "home.py")
        with open(home, "a", encoding="utf-8") as handle:
            handle.write("\n# feature bump\n")
        second = _sim_one(binary, heap, nxt)
        second["tree"] = _treehash()(nxt)
        first["micropy_version"] = "1.29.0"
        second["micropy_version"] = "1.29.0"
        return first, second


def _panel_byte(node):
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return "0x%02X" % (node.value & 0xFF)
    return ast.unparse(node)


def _panel_ops(fn):
    """Command and data sends in one function, in source order.

    Reads the text only. Does not run the driver and does not rewrite the lock.
    """
    ops = []

    def walk(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            return
        if isinstance(node, ast.Call):
            func = node.func
            name = None
            if (
                isinstance(func, ast.Attribute)
                and isinstance(func.value, ast.Name)
                and func.value.id == "self"
            ):
                name = func.attr
            if name in ("send_command", "send_data", "send_bytes") and node.args:
                kind = {"send_command": "command", "send_data": "data", "send_bytes": "bytes"}[name]
                ops.append([kind, _panel_byte(node.args[0])])
            elif name in PANEL_CALLS:
                ops.append(["call", name] + [_panel_byte(arg) for arg in node.args])
        for child in ast.iter_child_nodes(node):
            walk(child)

    for stmt in fn.body:
        walk(stmt)
    return ops


def panel_sequences(source):
    tree = ast.parse(source)
    found = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == "EPD":
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name in PANEL_CALLS:
                    found[item.name] = _panel_ops(item)
    return found


def _file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        digest.update(handle.read())
    return digest.hexdigest()


def _safe_lock():
    """Fail when the safe boot layer differs from tools/safe_lock.json.

    The check never rewrites the lock. Update that file only on purpose.
    """
    locked = "safe boot layer locked, see docs/CONVENTIONS.md"
    try:
        with open(SAFE_LOCK, encoding="utf-8") as handle:
            reference = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return {"passed": False, "detail": locked}
    files = reference.get("files")
    if not isinstance(files, dict) or set(files) != set(SAFE_FILES):
        return {"passed": False, "detail": locked}
    lines = []
    for rel in SAFE_FILES:
        try:
            digest = _file_sha256(os.path.join(ROOT, rel))
        except OSError:
            lines.append("%s: %s" % (rel, locked))
            continue
        if files.get(rel) != digest:
            lines.append("%s: %s" % (rel, locked))
    if lines:
        return {"passed": False, "detail": "\n".join(lines)}
    return {"passed": True, "detail": "safe boot layer matches the lock"}


def _boot_tree(src, dest, bytecode=False):
    """Copy firmware for the unix port and use the Python page loops.

    The unix port cannot run viper. The copy drops those decorators and the
    micropython import, so main.py takes the Python loops already in the file.
    reader_main.py is the same file loaded after boot, as the port loads main.
    bytecode compiles that copy. A source import of the reader on this 64-bit
    port leaves one 48000-byte gap, which is the book screen. The profile
    boxes need a second gap, which the bytecode load still has.
    """
    _strip_decorators(src, dest)
    path = os.path.join(dest, "main.py")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    text = text.replace("import micropython", "import micropython_absent")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)
    shutil.copy(path, os.path.join(dest, "reader_main.py"))
    _redirect_sleep(dest)
    if bytecode:
        _compile_boot(dest)


def _compile_boot(dest):
    """Compile the sim copy so the profile screen can allocate both buffers.

    boot.py stays source because the sim runs it directly. The arch is the
    unix port, not armv7emsp.
    """
    binary = _mpy_cross_bin()
    if not binary:
        raise OSError("mpy-cross")
    for dirpath, dirnames, names in os.walk(dest):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in names:
            if not name.endswith(".py") or name == "boot.py":
                continue
            path = os.path.join(dirpath, name)
            out = path[:-3] + ".mpy"
            ok, detail = _run([binary, "-o", out, path], 60)
            if not ok:
                raise OSError(detail or name)
            os.remove(path)


def _redirect_sleep(dest):
    """The unix port will not replace time.sleep_ms. The copy calls boot_clock."""
    for dirpath, dirnames, names in os.walk(dest):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in names:
            if not name.endswith(".py"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            if "time.sleep_ms" not in text:
                continue
            text = "import boot_clock\n" + text.replace("time.sleep_ms", "boot_clock.sleep_ms")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)


def _boot_case(binary, heap, firmware_dir, fakes, image, kind):
    prep, prep_detail = _run([binary, BOOT_SIM, "prep", image, kind], 60)
    if not prep:
        return {"passed": False, "detail": prep_detail or "could not build the card"}
    result = image + ".txt"
    ok, detail = _run(
        [binary, "-X", "heapsize=%s" % heap, BOOT_SIM, "boot", fakes, firmware_dir, image, kind, result],
        180,
    )
    body = ""
    if os.path.isfile(result):
        with open(result, encoding="utf-8") as handle:
            body = handle.read().strip()
    if body.startswith("ok"):
        return {"passed": True, "detail": body}
    if body:
        return {"passed": False, "detail": body}
    return {"passed": False, "detail": detail or "boot did not draw"}


def _boot_screen(binary, heap, firmware_dir):
    """boot.py, then setup, then the reader, at the recorded heap.

    Passes only when the first screen draws and a press is handled, for one
    profile (the open book) and for two profiles (the profile boxes).
    """
    missing = {
        "passed": False,
        "detail": (
            "The MicroPython v1.29.0 unix port is missing. "
            "Run tools/setup_gate.sh, or set MICROPY. "
            "The boot screen uses -X heapsize=%s." % heap
        ),
    }
    if not binary or not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        return missing
    ok, detail = _version_ok(binary)
    if not ok:
        return {"passed": False, "detail": detail}
    with tempfile.TemporaryDirectory() as tmp:
        book_dir = os.path.join(tmp, "book-firmware")
        box_dir = os.path.join(tmp, "box-firmware")
        try:
            _boot_tree(firmware_dir, book_dir, bytecode=False)
            _boot_tree(firmware_dir, box_dir, bytecode=True)
        except OSError as exc:
            return {"passed": False, "detail": "could not prepare the boot copy: %s" % exc}
        book = _boot_case(binary, heap, book_dir, BOOT_FAKES, os.path.join(tmp, "book.img"), "book")
        profiles = _boot_case(
            binary, heap, box_dir, BOOT_FAKES, os.path.join(tmp, "profiles.img"), "profiles"
        )
    passed = book["passed"] and profiles["passed"]
    return {
        "passed": passed,
        "detail": "book: %s\nprofiles: %s" % (book["detail"], profiles["detail"]),
        "book": book,
        "profiles": profiles,
    }


def _panel_lock():
    """Fail when epd.py panel bytes differ from tools/panel_lock.json.

    The reference is the af0f630 sequences. This check never regenerates it.
    """
    locked = "panel sequence locked, see docs/CONVENTIONS.md"
    try:
        with open(PANEL_LOCK, encoding="utf-8") as handle:
            reference = json.load(handle)
        with open(EPD_PATH, encoding="utf-8") as handle:
            current = panel_sequences(handle.read())
    except (OSError, json.JSONDecodeError, SyntaxError):
        return {"passed": False, "detail": locked}
    sequences = reference.get("sequences")
    if not isinstance(sequences, dict) or not sequences:
        return {"passed": False, "detail": locked}
    lines = []
    for name in sequences:
        if current.get(name) != sequences[name]:
            lines.append("%s: %s" % (name, locked))
    for name in current:
        if name not in sequences:
            lines.append("%s: %s" % (name, locked))
    if lines:
        return {"passed": False, "detail": "\n".join(lines)}
    return {"passed": True, "detail": "panel sequences match af0f630"}


def main():
    heap = heap_bytes()
    if heap != HEAP_EXPECTED:
        print("HEAP_BYTES is %s, the gate expects %s" % (heap, HEAP_EXPECTED))
    tree = _treehash()(FIRMWARE)
    binary = _micropy_bin()
    steps = {
        "imports": _step_script("check_imports.py"),
        "buffers": _step_script("check_buffers.py"),
        "secrets": _step_script("check_secrets.py"),
        "panel": _panel_lock(),
        "safe": _safe_lock(),
        "boot": _boot_screen(binary, heap, FIRMWARE),
        "unit_tests": _unit_tests(),
        "mpy_cross": _mpy_cross(),
    }
    upgrade_from, upgrade_next = _upgrade(binary, heap, FIRMWARE)
    steps["upgrade_from"] = upgrade_from
    steps["upgrade_next"] = upgrade_next
    passed = all(step.get("passed") for step in steps.values())
    record = {
        "tree": tree,
        "from_tree": upgrade_from.get("from_tree"),
        "from_commit": "07f641a",
        "version": None,
        "from_version": None,
        "heap_bytes": heap,
        "largest_free_block": {
            "upgrade_from": upgrade_from.get("largest_free_block"),
            "upgrade_next": upgrade_next.get("largest_free_block"),
        },
        "decorators_stripped": {
            "upgrade_from": upgrade_from.get("decorators_stripped"),
            "upgrade_next": upgrade_next.get("decorators_stripped"),
        },
        "steps": steps,
        "passed": passed,
        "tools": {
            "python": sys.version.split()[0],
            "mpy_cross": "missing" if not steps["mpy_cross"]["passed"] else "armv7emsp",
            "micropy": upgrade_from.get("micropy_version", "missing"),
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    out_dir = os.path.join(ROOT, "gate")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, tree + ".json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(record, handle, indent=2, sort_keys=True)
        handle.write("\n")
    print("gate %s passed=%s" % (os.path.relpath(out_path, ROOT), passed))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
