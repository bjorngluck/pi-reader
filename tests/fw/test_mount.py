"""A second mount_sd must not re-init the card."""
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))

import board
import book


class MountTests(unittest.TestCase):
    def test_mount_sd_twice_mounts_once(self):
        cards = []
        mounts = []
        mounted = {"on": False}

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
        real_stat = os.stat
        real_listdir = os.listdir
        real_mount = getattr(os, "mount", None)
        real_baud = book.raise_sd_baud
        saved_machine = sys.modules.get("machine")
        saved_sdcard = sys.modules.get("sdcard")

        def stat(path, *args, **kwargs):
            if path == "/sd":
                if mounted["on"]:
                    return (0,)
                raise OSError("missing")
            return real_stat(path, *args, **kwargs)

        def listdir(path):
            if path == "/sd":
                if mounted["on"]:
                    return []
                raise OSError("missing")
            return real_listdir(path)

        def mount(card, point):
            mounts.append(point)
            mounted["on"] = True

        os.stat = stat
        os.listdir = listdir
        os.mount = mount
        book.raise_sd_baud = lambda spi, card: 0
        sys.modules["machine"] = machine
        sys.modules["sdcard"] = sdcard
        try:
            hw = board.PicoHardware()
            hw.mount_sd()
            hw.mount_sd()
        finally:
            os.stat = real_stat
            os.listdir = real_listdir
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
        self.assertEqual(len(cards), 1)
        self.assertEqual(mounts, ["/sd"])


if __name__ == "__main__":
    unittest.main()
