"""Multi-block SD reads stay one command. Writes clock busy a sector at a time."""
import sys
import types
import unittest

HERE_PARENT = __import__("os").path.dirname(__import__("os").path.abspath(__file__))
ROOT = __import__("os").path.abspath(__import__("os").path.join(HERE_PARENT, "..", ".."))
sys.path.insert(0, __import__("os").path.join(ROOT, "firmware"))


def _load_sdcard():
    mp = types.ModuleType("micropython")
    mp.const = lambda value: value
    sys.modules["micropython"] = mp
    import time
    if not hasattr(time, "sleep_ms"):
        time.sleep_ms = lambda _ms: None
    import sdcard
    return sdcard


class _CS:
    def __call__(self, value):
        self.value = value


class _SPI:
    def __init__(self, idle=0xFE):
        self.cmds = []
        self.queue = []
        self.idle = idle
        self.sector_waits = 0

    def write(self, buf):
        if len(buf) == 6 and (buf[0] & 0x40) and buf[0] != 0xFF:
            cmd = buf[0] & 0x3F
            self.cmds.append(cmd)
            if cmd == 12:
                self.queue = [0xFF, 0x00]
            else:
                self.queue = [0x00]

    def read(self, _n, _val=0xFF):
        return bytes((self.idle,))

    def readinto(self, buf, _val=0xFF):
        if len(buf) > 1:
            self.sector_waits += 1
            buf[0] = 0xFF
            return
        if self.queue:
            buf[0] = self.queue.pop(0)
        else:
            buf[0] = self.idle

    def write_readinto(self, _src, dst):
        for index in range(len(dst)):
            dst[index] = 0


def _card(sdcard, spi):
    card = sdcard.SDCard.__new__(sdcard.SDCard)
    card.spi = spi
    card.cs = _CS()
    card.cmdbuf = bytearray(6)
    card.tokenbuf = bytearray(1)
    card.dummybuf = bytearray(b"\xff" * 512)
    card.dummybuf_memoryview = memoryview(card.dummybuf)
    card.cdv = 1
    return card


class MultiBlockTests(unittest.TestCase):
    def test_read_of_many_sectors_is_one_command(self):
        sdcard = _load_sdcard()
        spi = _SPI()
        _card(sdcard, spi).readblocks(10, bytearray(56 * 512))
        self.assertEqual(spi.cmds, [18, 12])

    def test_write_of_many_sectors_is_one_command(self):
        sdcard = _load_sdcard()
        spi = _SPI(idle=0x05)
        _card(sdcard, spi).writeblocks(10, bytearray(16 * 512))
        self.assertEqual(spi.cmds, [25])

    def test_a_busy_card_is_clocked_by_the_sector(self):
        sdcard = _load_sdcard()
        spi = _SPI(idle=0x05)
        pending = [0x05, 0x00]

        def readinto(buf, _val=0xFF):
            if len(buf) > 1:
                spi.sector_waits += 1
                buf[0] = 0xFF
                return
            if spi.queue:
                buf[0] = spi.queue.pop(0)
                return
            if pending:
                buf[0] = pending.pop(0)
                return
            buf[0] = 0x05

        spi.readinto = readinto
        _card(sdcard, spi).writeblocks(4, bytearray(512))
        self.assertEqual(spi.cmds, [24])
        self.assertGreater(spi.sector_waits, 0)


if __name__ == "__main__":
    unittest.main()
