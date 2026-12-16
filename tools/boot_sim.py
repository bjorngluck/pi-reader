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


def _page():
    run = 128
    return bytes([257 - run, 0xA0]) * (48000 // run)


def prep():
    import json
    import os
    import struct
    image, kind = sys.argv[2], sys.argv[3]
    blocks = 256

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
    payload = _page()
    table = 72
    count = 2
    data = table + count * 24
    entries = b""
    blob = b""
    step = 0
    while step < count:
        off = data + step * len(payload)
        entries += struct.pack("<IIIIIBBH", off, len(payload), 0, 0, step * 10, 1, 0, 0)
        blob += payload
        step += 1
    ident = b"\x11" + (b"\x00" * 15)
    hdr = struct.pack(
        "<4sHHHHBBBBB3xIIIIIIII16s",
        b"EPBK", 0, 72, 800, 480, 1, 1, 0, 8, 4,
        count, table, 0, 0, 0, 0, data, data + len(blob), ident,
    )
    hdr += struct.pack("<I", 0)
    handle = open("/prep/books/Tale.s16.epbk", "wb")
    try:
        handle.write(hdr)
        handle.write(entries)
        handle.write(blob)
    finally:
        handle.close()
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
    for name in names:
        handle = open("/prep/profiles/%s.json" % name, "w")
        try:
            handle.write("{}")
        finally:
            handle.close()
    handle = open("/prep/state.json", "w")
    try:
        handle.write(json.dumps(state))
    finally:
        handle.close()
    os.umount("/prep")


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
    try:
        import reader_main
    except Exception as exc:
        _finish(outp, "fail load %s %s\n" % (type(exc).__name__, exc))
        return
    try:
        reader_main.main()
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
