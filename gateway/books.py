# Turn a text file, an EPUB, or a PDF into a reader book and store it.

import hashlib
import os
import re
import struct
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RENDER = os.path.join(ROOT, "renderer", "render.py")


def safe_title(text):
    """A title that can sit in `<title>.s<px>.epbk`."""
    kept = []
    for ch in str(text).strip():
        if ch.isalnum() or ch in " -_'":
            kept.append(ch)
    title = " ".join("".join(kept).split())
    if not title or title in (".", ".."):
        raise SystemExit("title")
    return title


def book_filename(title, size):
    pixels = int(size)
    if pixels < 1:
        raise SystemExit("size")
    return "%s.s%d.epbk" % (safe_title(title), pixels)


COVER_TOTAL = 8 + 184 // 8 * 276  # 6356
_NAME = re.compile(r"^(.+)\.s(\d+)\.epbk$")


def split_name(name):
    """(title, text size) from a book file name, or None."""
    found = _NAME.match(str(name))
    if found is None or os.path.basename(name) != name:
        return None
    return found.group(1), int(found.group(2))


def books_dir(cfg):
    publish = cfg.get("publish") or ""
    if publish and os.path.isdir(publish):
        return os.path.join(publish, "books")
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "deploy", "local", "releases", "books")


def _python():
    venv = os.path.join(ROOT, "renderer", ".venv", "bin", "python")
    if os.path.isfile(venv):
        return venv
    return sys.executable


def render_book(src, dest, size, cover=None):
    """Build one PackBits book with the reader page format."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    cmd = [
        _python(), RENDER, "build", src,
        "-o", dest,
        "--size", str(int(size)),
        "--codec", "packbits",
    ]
    if cover:
        cmd += ["--cover", cover]
    subprocess.run(cmd, check=True)


_READY = []


def renderer_ready():
    """True when the renderer file is here and its python can import its libraries."""
    if not _READY:
        ok = os.path.isfile(RENDER)
        if ok:
            try:
                done = subprocess.run(
                    [_python(), "-c", "import PIL, bs4"], capture_output=True, timeout=30)
                ok = done.returncode == 0
            except (OSError, subprocess.SubprocessError):
                ok = False
        _READY.append(ok)
    return _READY[0]


def _drop(path):
    try:
        os.remove(path)
    except OSError:
        pass


def render_capture(src, dest, size, timeout=1800, cover=None):
    """Render to <dest>.part and move it into place only when it worked."""
    part = dest + ".part"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    cmd = [
        _python(), RENDER, "build", src,
        "-o", part,
        "--size", str(int(size)),
        "--codec", "packbits",
    ]
    if cover:
        cmd += ["--cover", cover]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        _drop(part)
        raise RuntimeError("timed out")
    if done.returncode != 0:
        _drop(part)
        lines = [line for line in done.stderr.strip().splitlines() if line.strip()]
        raise RuntimeError(lines[-1] if lines else "render failed")
    os.replace(part, dest)


def add_book(src, dest_dir, size, title=None, render=None, cover=None):
    """Convert `src` and write `<title>.s<px>.epbk` into `dest_dir`."""
    if not os.path.isfile(src):
        raise SystemExit("input")
    name = book_filename(title or os.path.splitext(os.path.basename(src))[0], size)
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, name)
    if render is None:
        render = render_book
    if cover:
        render(src, dest, size, cover=cover)
    else:
        render(src, dest, size)
    if not os.path.isfile(dest):
        raise SystemExit("render")
    return dest


def title_files(dest_dir, title):
    """Sorted (text size, file name) for every size of this exact title."""
    try:
        names = os.listdir(dest_dir)
    except OSError:
        return []
    found = []
    for name in names:
        parts = split_name(name)
        if parts is not None and parts[0] == title and os.path.isfile(os.path.join(dest_dir, name)):
            found.append((parts[1], name))
    found.sort()
    return found


def _end(path):
    """file_size from the header, or None when this is not a book."""
    with open(path, "rb") as handle:
        head = handle.read(72)
    if len(head) < 72 or not head.startswith(b"EPBK"):
        return None
    end = struct.unpack_from("<I", head, 48)[0]
    if end < 72 or end > os.path.getsize(path):
        return None
    return end


def cover_hash(path):
    """16 hex digits that name the cover block of a book, or "" when it has none."""
    try:
        end = _end(path)
        if end is None:
            return ""
        with open(path, "rb") as handle:
            handle.seek(end)
            tail = handle.read(COVER_TOTAL + 1)
    except OSError:
        return ""
    if len(tail) != COVER_TOTAL or not tail.startswith(b"EPCV"):
        return ""
    return hashlib.sha256(tail).hexdigest()[:16]


def make_cover(image, timeout=60):
    """The 6356 byte cover block for an image file, made by the renderer."""
    out = image + ".bin"
    cmd = [_python(), RENDER, "cover", image, "-o", out]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if done.returncode != 0:
            raise RuntimeError("cover failed")
        with open(out, "rb") as handle:
            block = handle.read()
    except subprocess.TimeoutExpired:
        raise RuntimeError("timed out")
    finally:
        _drop(out)
    if len(block) != COVER_TOTAL:
        raise RuntimeError("cover failed")
    return block


def put_cover(path, block):
    """Rewrite one book with this cover block. The pages are not touched."""
    end = _end(path)
    if end is None:
        raise ValueError("not a book")
    if len(block) != COVER_TOTAL:
        raise ValueError("cover size")
    part = path + ".part"
    try:
        with open(path, "rb") as src, open(part, "wb") as dst:
            left = end
            while left > 0:
                chunk = src.read(min(left, 65536))
                if not chunk:
                    raise ValueError("short book")
                dst.write(chunk)
                left -= len(chunk)
            dst.write(block)
        os.replace(part, path)
    finally:
        _drop(part)
