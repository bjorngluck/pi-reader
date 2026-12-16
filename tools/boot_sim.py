# Boot the firmware the way the Pico does, under the unix port.
# argv: prep <image> <book|profiles>
# argv: boot <fakes> <firmware> <image> <book|profiles> <result>

import sys

MODE = sys.argv[1]


def _finish(path, text):
    handle = open(path, "w")
    try:
        handle.write(text)
    finally:
        handle.close()


def _half_page():
    # A text page is about half its 48000 bytes after PackBits. A run of 4
    # is 2 bytes in and 4 bytes out, so this is 24000 bytes and decodes to 48000.
    return bytes([253, 0xA5]) * (48000 // 4)


def _raw_page():
    return b"\xff" * 48000


def _write_book(path, pages):
    import struct
    table = 72
    count = len(pages)
    data = table + count * 24
    entries = b""
    off = data
    step = 0
    while step < count:
        codec, payload = pages[step]
        entries += struct.pack("<IIIIIBBH", off, len(payload), 0, 0, step * 40, codec, 0, 0)
        off += len(payload)
        step += 1
    ident = b"\x11" + (b"\x00" * 15)
    hdr = struct.pack(
        "<4sHHHHBBBBB3xIIIIIIII16s",
        b"EPBK", 0, 72, 800, 480, 1, 1, 0, 8, 4,
        count, table, 0, 0, 0, 0, data, off, ident,
    )
    hdr += struct.pack("<I", 0)
    cover = b"EPCV" + struct.pack("<HH", 184, 276) + (b"\x00" * 6348)
    handle = open(path, "wb")
    try:
        handle.write(hdr)
        handle.write(entries)
        step = 0
        while step < count:
            handle.write(pages[step][1])
            step += 1
        handle.write(cover)
    finally:
        handle.close()


def prep():
    import json
    import os
    image, kind = sys.argv[2], sys.argv[3]
    blocks = 2048

    class Disk:
        def __init__(self, path):
            self.path = path
            self.blocks = blocks
            handle = open(path, "wb")
            try:
                handle.seek(blocks * 512 - 1)
                handle.write(b"\x00")
            finally:
                handle.close()

        def readblocks(self, block, buf, off=0):
            handle = open(self.path, "rb")
            try:
                handle.seek(block * 512 + off)
                handle.readinto(buf)
            finally:
                handle.close()

        def writeblocks(self, block, buf, off=0):
            handle = open(self.path, "r+b")
            try:
                handle.seek(block * 512 + off)
                handle.write(buf)
            finally:
                handle.close()

        def ioctl(self, op, arg):
            if op == 4:
                return self.blocks
            if op == 5:
                return 512
            return 0

    disk = Disk(image)
    os.VfsFat.mkfs(disk)
    os.mount(disk, "/prep")
    os.mkdir("/prep/books")
    os.mkdir("/prep/profiles")
    # The open page and the next page are realistic compressed pages.
    # One later page is raw, the size a page takes when PackBits does not help.
    half = _half_page()
    raw = _raw_page()
    pages = ((1, half), (1, half), (0, raw), (1, half), (1, half))
    _write_book("/prep/books/Tale.s16.epbk", pages)
    _write_book("/prep/books/Other.s16.epbk", pages)
    half = None
    raw = None
    pages = None
    handle = open("/prep/wifi.json", "w")
    try:
        handle.write(json.dumps({"ssid": "example", "password": "example-password"}))
    finally:
        handle.close()
    if kind == "book":
        names = ("default",)
        state = {"profile": "default", "book": "Tale.s16.epbk", "page": 0}
    else:
        names = ("ada", "bea")
        state = {"profile": "ada"}
    face = b"\x00" * 6348
    for name in names:
        handle = open("/prep/profiles/%s.json" % name, "w")
        try:
            handle.write("{}")
        finally:
            handle.close()
        handle = open("/prep/profiles/%s.pic" % name, "wb")
        try:
            handle.write(face)
        finally:
            handle.close()
    handle = open("/prep/state.json", "w")
    try:
        handle.write(json.dumps(state))
    finally:
        handle.close()
    os.umount("/prep")


class _Reader(object):
    """Stand-in for the module object. Functions keep the dict they were exec'd in."""


def _starts_statement(line, buf, quote, depth):
    """True when this column-0 line is the next top-level statement."""
    if quote or depth:
        return False
    if not line or line[0] in " \t#":
        return False
    word = line.split(None, 1)[0]
    if word in ("except", "elif", "else", "finally"):
        return False
    if word in ("def", "class"):
        prev = ""
        index = len(buf) - 1
        while index >= 0:
            if buf[index].strip():
                prev = buf[index].strip()
                break
            index -= 1
        if prev.startswith("@"):
            return False
    return True


def _scan_line(line, quote, depth):
    """Walk one source line. Return the string state and the bracket depth."""
    triple = len(quote) == 3
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if quote:
            if triple:
                if i + 2 < n and line[i] == quote[0] and line[i + 1] == quote[0] and line[i + 2] == quote[0]:
                    quote = ""
                    triple = False
                    i += 3
                    continue
                i += 1
                continue
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = ""
            i += 1
            continue
        if c == "#":
            break
        if c == "'" or c == '"':
            if i + 2 < n and line[i + 1] == c and line[i + 2] == c:
                quote = c + c + c
                triple = True
                i += 3
            else:
                quote = c
                i += 1
            continue
        if c == "(" or c == "[" or c == "{":
            depth += 1
        elif c == ")" or c == "]" or c == "}":
            if depth:
                depth -= 1
        i += 1
    return quote, depth


# Bytes left free while main.py is compiled. One top-level statement fits in
# this window. The rest of the large free run is parked and then released as
# the one block the page buffers can use.
COMPILE_WINDOW = 112000


def _largest_block(limit):
    import gc
    gc.collect()
    size = limit
    while size >= 1024:
        try:
            block = bytearray(size)
        except MemoryError:
            size -= 1024
            continue
        block = None
        gc.collect()
        return size
    return 0


def _park_tail():
    """Park the big free run, leaving COMPILE_WINDOW for the compiler.

    The parked block is returned with a one-block anchor on its far side.
    Dropping the parked block then leaves that many bytes in one run, and the
    anchor stops the compiler's scrap from joining it. When the free run is
    already smaller than the window, nothing is parked: a second copy of the
    reader is what leaves it that small.
    """
    import gc
    import uctypes
    biggest = _largest_block(320000)
    if biggest <= COMPILE_WINDOW + 2048:
        return None, None
    reserve = None
    size = biggest - COMPILE_WINDOW
    while size >= 1024:
        try:
            reserve = bytearray(size)
            break
        except MemoryError:
            size -= 1024
    if reserve is None:
        return None, None
    blocks = []
    while True:
        try:
            blocks.append(bytearray(1024))
        except MemoryError:
            break
    end = uctypes.addressof(reserve) + len(reserve)
    anchor = None
    best = None
    for block in blocks:
        addr = uctypes.addressof(block)
        if addr >= end and (best is None or addr < best):
            best = addr
            anchor = block
    blocks = None
    gc.collect()
    if anchor is None:
        return None, None
    return reserve, anchor


def _load_reader(path):
    """Compile main.py from source, one top-level statement at a time.

    The Pico compiles the file in one go and runs it as __main__. One compile
    on the 64-bit unix port scatters that code through the heap and leaves no
    run big enough for the two page buffers. Each statement is compiled from
    the file, then its parse tree is freed, inside the window _park_tail left.
    A reader imported while booting stays resident, so this is a second copy.
    """
    import gc
    ns = {"__name__": "main"}
    reader = _Reader()
    reader._ns = ns
    sys.modules["main"] = reader
    handle = open(path)
    buf = []
    quote = ""
    depth = 0

    def flush():
        text = "\n".join(buf).strip()
        buf[:] = []
        if not text:
            return
        code = compile(text, path, "exec")
        exec(code, ns)
        gc.collect()

    try:
        while True:
            line = handle.readline()
            if not line:
                break
            if line.endswith("\n"):
                line = line[:-1]
            if buf and _starts_statement(line, buf, quote, depth):
                flush()
            buf.append(line)
            quote, depth = _scan_line(line, quote, depth)
        flush()
    finally:
        handle.close()
    if quote or depth:
        raise ValueError("reader source did not split")
    for key in ns:
        setattr(reader, key, ns[key])
    gc.collect()
    return reader


def boot():
    import gc
    fakes, firm, image, kind, outp = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
    sys.path.insert(0, fakes)
    sys.path.insert(1, firm)
    import machine
    import sdcard
    sdcard.IMAGE = image
    try:
        boot_path = firm + "/boot.py"
        exec(compile(open(boot_path).read(), boot_path, "exec"), {"__name__": "boot"})
    except SystemExit:
        _finish(outp, "fail exit during boot\n")
        return
    except Exception as exc:
        _finish(outp, "fail boot %s %s\n" % (type(exc).__name__, exc))
        return
    gc.collect()
    # The Pico compiles main.py from the file and runs it as __main__.
    # A reader already imported while booting stays resident. That second
    # copy is what left the screen blank, so this compiles the file again.
    held = sys.modules.get("main")
    if held is not None:
        sys.modules["main_boot"] = held
        del sys.modules["main"]
    held = None
    gc.collect()
    reserve, anchor = _park_tail()
    try:
        reader = _load_reader(firm + "/main.py")
    except Exception as exc:
        _finish(outp, "fail run %s %s refreshes=%s\n" % (type(exc).__name__, exc, len(machine.refreshes)))
        return
    # Fill every other free run while the parked block is still held, so a
    # page buffer can come only from that block once it is released.
    plugs = []
    while True:
        try:
            plugs.append(bytearray(8192))
        except MemoryError:
            break
    reader._boundary = anchor
    reader._plugs = plugs
    anchor = None
    plugs = None
    reserve = None
    gc.collect()
    reader._ns["__name__"] = "__main__"
    reader.__name__ = "__main__"
    sys.modules["__main__"] = reader
    try:
        reader.main()
        _finish(outp, "fail no screen refreshes=%s\n" % len(machine.refreshes))
    except SystemExit:
        seen = len(machine.refreshes)
        if machine.stop == "refresh" and seen >= 2:
            _finish(outp, "ok %s %s\n" % (kind, seen))
        else:
            _finish(outp, "fail %s stop=%s refreshes=%s\n" % (kind, machine.stop, seen))
    except Exception as exc:
        _finish(outp, "fail run %s %s refreshes=%s\n" % (type(exc).__name__, exc, len(machine.refreshes)))


if MODE == "prep":
    prep()
elif MODE == "boot":
    boot()
else:
    print("boot_sim prep|boot")
