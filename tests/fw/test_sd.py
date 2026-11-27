"""SPI0 baud fallback, and one CMD18 for a multi-sector read."""
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "bench", "pico"))

import book


def _load_sdcard():
    mp = types.ModuleType("micropython")
    mp.const = lambda value: value
    sys.modules["micropython"] = mp
    import time
    if not hasattr(time, "sleep_ms"):
        time.sleep_ms = lambda _ms: None
    import sdcard
    return sdcard


class _SPI:
    def __init__(self):
        self.bauds = []

    def init(self, baudrate, polarity=0, phase=0):
        self.bauds.append(baudrate)
        self.polarity = polarity
        self.phase = phase


class _Card:
    """Sector 0 is clean only at the bauds in `good`."""

    def __init__(self, spi, good):
        self.spi = spi
        self.good = set(good)

    def readblocks(self, block, buf):
        self.last = (block, len(buf))
        if self.spi.bauds[-1] not in self.good:
            raise OSError("noise")
        for index in range(510):
            buf[index] = 0
        buf[510] = 0x55
        buf[511] = 0xAA


class BaudTests(unittest.TestCase):
    def test_fallback_order_is_20_then_10_then_5(self):
        spi = _SPI()
        card = _Card(spi, good=(5000000,))
        baud = book.raise_sd_baud(spi, card)
        self.assertEqual(spi.bauds, [20000000, 10000000, 5000000])
        self.assertEqual(baud, 5000000)
        self.assertEqual(card.last, (0, 512))
        self.assertEqual(book.SD_BAUDS, (20000000, 10000000, 5000000))

    def test_first_clean_rate_wins(self):
        spi = _SPI()
        baud = book.raise_sd_baud(spi, _Card(spi, good=(20000000, 10000000, 5000000)))
        self.assertEqual(spi.bauds, [20000000])
        self.assertEqual(baud, 20000000)

    def test_mismatched_sector_is_not_clean(self):
        spi = _SPI()

        class Flip:
            def __init__(self):
                self.n = 0

            def readblocks(self, block, buf):
                for index in range(510):
                    buf[index] = 0
                if spi.bauds[-1] != 5000000:
                    buf[510] = self.n
                    self.n += 1
                    buf[511] = 0
                    return
                buf[510] = 0x55
                buf[511] = 0xAA

        baud = book.raise_sd_baud(spi, Flip())
        self.assertEqual(spi.bauds, [20000000, 10000000, 5000000])
        self.assertEqual(baud, 5000000)

    def test_ten_megahertz_skips_the_slower_rate(self):
        spi = _SPI()
        baud = book.raise_sd_baud(spi, _Card(spi, good=(10000000, 5000000)))
        self.assertEqual(spi.bauds, [20000000, 10000000])
        self.assertEqual(baud, 10000000)

    def test_bench_and_app_share_the_order(self):
        with open(os.path.join(ROOT, "bench", "pico", "02_sd_stream.py"), encoding="utf-8") as handle:
            bench = handle.read()
        with open(os.path.join(ROOT, "app", "board.py"), encoding="utf-8") as handle:
            board = handle.read()
        self.assertIn("SD_BAUDS = (20000000, 10000000, 5000000)", bench)
        mount = board[board.find("card = sdcard.SDCard"):]
        self.assertLess(mount.find("SDCard"), mount.find("raise_sd_baud"))
        self.assertLess(mount.find("raise_sd_baud"), mount.find("os.mount"))
        self.assertIn('print("read ms %d" % read_ms)', bench)
        self.assertIn('print("decode ms %d" % decode_ms)', bench)
        self.assertIn('print("crc %08x" % (crc & 0xFFFFFFFF))', bench)


class _CmdSPI:
    def __init__(self):
        self.cmds = []
        self.queue = []

    def write(self, buf):
        if len(buf) == 6 and (buf[0] & 0x40) and buf[0] != 0xFF:
            cmd = buf[0] & 0x3F
            self.cmds.append(cmd)
            if cmd == 12:
                self.queue = [0xFF, 0x00]
            else:
                self.queue = [0x00]

    def readinto(self, buf, val=0xFF):
        if self.queue:
            buf[0] = self.queue.pop(0)
        else:
            buf[0] = 0xFE

    def write_readinto(self, src, dst):
        for index in range(len(dst)):
            dst[index] = 0


class _CS:
    def __call__(self, value):
        self.value = value


class MultiBlockTests(unittest.TestCase):
    def test_readinto_of_56_sectors_is_one_cmd18_and_cmd12(self):
        sdcard = _load_sdcard()
        spi = _CmdSPI()
        card = sdcard.SDCard.__new__(sdcard.SDCard)
        card.spi = spi
        card.cs = _CS()
        card.cmdbuf = bytearray(6)
        card.tokenbuf = bytearray(1)
        card.dummybuf = bytearray(b"\xff" * 512)
        card.dummybuf_memoryview = memoryview(card.dummybuf)
        card.cdv = 1
        card.readblocks(10, bytearray(56 * 512))
        self.assertEqual(spi.cmds, [18, 12])
        self.assertNotIn(17, spi.cmds)


class _InitSPI:
    def __init__(self):
        self.cs_level = 1
        self.writes = []
        self.pending = []
        self.cmds = []
        self.cmd0 = 0
        self.cmd58 = 0

    def init(self, baudrate, polarity=0, phase=0):
        self.baud = baudrate

    def write(self, buf):
        data = bytes(buf)
        self.writes.append((self.cs_level, data))
        if len(data) == 6 and data[0] & 0xC0 == 0x40:
            self._command(data[0] & 0x3F)

    def readinto(self, buf, val=0xFF):
        if self.pending:
            buf[0] = self.pending.pop(0)
        else:
            buf[0] = 0xFF

    def write_readinto(self, src, dst):
        for index in range(len(dst)):
            dst[index] = 0
        if len(dst) >= 10:
            dst[0] = 0x40

    def _command(self, cmd):
        self.cmds.append(cmd)
        if cmd == 12:
            self.pending = [0xFF, 0x00]
        elif cmd == 0:
            self.cmd0 += 1
            self.pending = [0x01 if self.cmd0 >= 3 else 0x00]
        elif cmd == 58:
            self.cmd58 += 1
            if self.cmd58 == 1:
                self.pending = [0x00]
            else:
                self.pending = [0x00, 0xC0]
        elif cmd == 8:
            self.pending = [0x01]
        elif cmd == 9:
            self.pending = [0x00, 0xFE]
        else:
            self.pending = [0x00]


class _InitCS:
    def __init__(self, spi):
        self.spi = spi
        self.OUT = 1

    def init(self, mode, value=1):
        self.spi.cs_level = value

    def __call__(self, value):
        self.spi.cs_level = value


class InitRecoveryTests(unittest.TestCase):
    def test_soft_reset_clocks_then_cmd12_then_cmd0_retries(self):
        sdcard = _load_sdcard()
        spi = _InitSPI()
        sdcard.SDCard(spi, _InitCS(spi))
        clocks = 0
        for cs, data in spi.writes:
            if len(data) == 6 and data[0] & 0xC0 == 0x40:
                break
            if cs == 1:
                clocks += len(data) * 8
        self.assertGreaterEqual(clocks, 74)
        self.assertEqual(spi.cmds[0], 12)
        self.assertEqual(spi.cmds[1:4], [0, 0, 0])
        self.assertEqual(spi.cmd0, 3)


if __name__ == "__main__":
    unittest.main()
