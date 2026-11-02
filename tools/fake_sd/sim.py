# Run app/ on CPython against a fake SD folder. The panel frame is written as a PNG.
# Usage: python3 tools/fake_sd/sim.py /tmp/sd --press next,next --png /tmp/page.png

import argparse
import os
import shutil
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, HERE)

import board
import main
import build_image


def write_png(path, buf, width=800, height=480):
    """1-bit greyscale PNG. EPBK 1=black becomes PNG 0=black."""
    row_bytes = width // 8
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        row = buf[y * row_bytes:(y + 1) * row_bytes]
        raw.extend(byte ^ 0xFF for byte in row)

    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 1, 0, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(png)


def _set_press(hw, name):
    for pin in ("prev", "next", "menu", "back"):
        hw.pin_value(pin, 1)
    hw.pin_value("reed", 1)
    hw.set_wake(None)
    if name in ("prev", "next", "menu", "back"):
        hw.pin_value(name, 0)
    elif name == "reed_closed":
        hw.pin_value("reed", 0)
    elif name == "reed":
        hw.set_wake("reed")
    elif name in ("idle", "boot", ""):
        pass
    else:
        hw.set_wake(name)


def run_presses(sd, presses, png=None, app_directory=None):
    """presses is a list of pin names. Returns the FakeHardware after the last step.

    The default app directory is a copy, so a /next folder on the card cannot
    write into the source tree.
    """
    scratch = None
    if app_directory is None:
        scratch = tempfile.mkdtemp()
        app_directory = os.path.join(scratch, "app")
        shutil.copytree(board.app_dir(), app_directory)
    try:
        hw = board.FakeHardware(sd, app_directory)
        for name in presses:
            _set_press(hw, name)
            main.step(hw)
            hw.reset_requested = False
        if png and hw.last_image:
            write_png(png, hw.last_image)
        return hw
    finally:
        if scratch:
            shutil.rmtree(scratch)


def main_cli(argv=None):
    parser = argparse.ArgumentParser(description="Desktop simulator for the Pico reader app")
    parser.add_argument("sd", help="SD folder (created with --build if missing)")
    parser.add_argument("--build", action="store_true", help="write a demo card into sd first")
    parser.add_argument("--press", default="idle", help="comma list: next, prev, menu, back, idle")
    parser.add_argument("--png", default="", help="where to write the last panel frame")
    args = parser.parse_args(argv)
    if args.build or not os.path.isdir(args.sd):
        build_image.build(args.sd)
    presses = [part.strip() for part in args.press.split(",") if part.strip()]
    hw = run_presses(args.sd, presses, args.png or None)
    print("mode", end=" ")
    import state
    print(state.load(args.sd)["mode"], "page", state.load(args.sd)["page"])
    if hw.last_kind:
        print("refresh", hw.last_kind)
    return 0


if __name__ == "__main__":
    sys.exit(main_cli())
