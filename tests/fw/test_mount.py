"""A second mount_sd must not re-init the card."""
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import book
import main
import panel


def _call_mount(statvfs, on_mount=None, calls=1):
    """Run PicoHardware.mount_sd against a fake os and card."""
    cards = []
    mounts = []

    class Pin:
        OUT = 1

        def __init__(self, *args, **kwargs):
            pass

    class SPI:
        def __init__(self, *args, **kwargs):
            pass

    machine = types.ModuleType("machine")
    machine.Pin = Pin
    machine.SPI = SPI
    sdcard = types.ModuleType("sdcard")

    class SDCard:
        def __init__(self, spi, cs):
            cards.append(spi)

    sdcard.SDCard = SDCard
    real_statvfs = getattr(os, "statvfs", None)
    real_mount = getattr(os, "mount", None)
    real_baud = book.raise_sd_baud
    saved_machine = sys.modules.get("machine")
    saved_sdcard = sys.modules.get("sdcard")

    def mount(card, point):
        mounts.append(point)
        if on_mount is not None:
            on_mount()

    os.statvfs = statvfs
    os.mount = mount
    book.raise_sd_baud = lambda spi, card: 0
    sys.modules["machine"] = machine
    sys.modules["sdcard"] = sdcard
    try:
        hw = board.PicoHardware()
        for _ in range(calls):
            hw.mount_sd()
    finally:
        if real_statvfs is None:
            del os.statvfs
        else:
            os.statvfs = real_statvfs
        if real_mount is None:
            del os.mount
        else:
            os.mount = real_mount
        book.raise_sd_baud = real_baud
        if saved_machine is None:
            sys.modules.pop("machine", None)
        else:
            sys.modules["machine"] = saved_machine
        if saved_sdcard is None:
            sys.modules.pop("sdcard", None)
        else:
            sys.modules["sdcard"] = saved_sdcard
    return cards, mounts


class MountTests(unittest.TestCase):
    def test_mount_sd_twice_mounts_once(self):
        state = {"mounted": False}

        def statvfs(path):
            if path == "/":
                return (1,)
            if path == "/sd":
                return (2,) if state["mounted"] else (1,)
            raise OSError(path)

        def flipped():
            state["mounted"] = True

        cards, mounts = _call_mount(statvfs, flipped, calls=2)
        self.assertEqual(len(cards), 1)
        self.assertEqual(mounts, ["/sd"])

    def test_plain_dir_with_the_same_statvfs_still_mounts(self):
        def statvfs(path):
            if path in ("/", "/sd"):
                return (1, 2, 3)
            raise OSError(path)

        cards, mounts = _call_mount(statvfs)
        self.assertEqual(len(cards), 1)
        self.assertEqual(mounts, ["/sd"])

    def test_different_statvfs_skips_the_card(self):
        def statvfs(path):
            if path == "/":
                return (1,)
            if path == "/sd":
                return (9,)
            raise OSError(path)

        cards, mounts = _call_mount(statvfs)
        self.assertEqual(cards, [])
        self.assertEqual(mounts, [])

    def test_raising_sdcard_draws_no_sd_card(self):
        class Pin:
            OUT = 1

            def __init__(self, *args, **kwargs):
                pass

        class SPI:
            def __init__(self, *args, **kwargs):
                pass

        class SDCard:
            def __init__(self, spi, cs):
                raise OSError("init")

        machine = types.ModuleType("machine")
        machine.Pin = Pin
        machine.SPI = SPI
        sdcard = types.ModuleType("sdcard")
        sdcard.SDCard = SDCard
        real_statvfs = getattr(os, "statvfs", None)
        real_mount = getattr(os, "mount", None)
        saved_machine = sys.modules.get("machine")
        saved_sdcard = sys.modules.get("sdcard")

        def statvfs(path):
            if path in ("/", "/sd"):
                return (1,)
            raise OSError(path)

        os.statvfs = statvfs
        os.mount = lambda card, point: None
        sys.modules["machine"] = machine
        sys.modules["sdcard"] = sdcard
        try:
            pico = board.PicoHardware()
            with tempfile.TemporaryDirectory() as tmp:
                hw = board.FakeHardware(tmp)

                def mount_sd():
                    return pico.mount_sd()

                hw.mount_sd = mount_sd
                main.run(hw)
                self.assertEqual(
                    bytes(hw.last_image),
                    bytes(panel.message_image("no sd card")),
                )
        finally:
            if real_statvfs is None:
                del os.statvfs
            else:
                os.statvfs = real_statvfs
            if real_mount is None:
                del os.mount
            else:
                os.mount = real_mount
            if saved_machine is None:
                sys.modules.pop("machine", None)
            else:
                sys.modules["machine"] = saved_machine
            if saved_sdcard is None:
                sys.modules.pop("sdcard", None)
            else:
                sys.modules["sdcard"] = saved_sdcard


if __name__ == "__main__":
    unittest.main()
