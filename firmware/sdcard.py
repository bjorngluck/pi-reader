"""SPI SD block device for os.mount.

From micropython-lib drivers/storage/sdcard (MIT):
https://github.com/micropython/micropython-lib
The permission notice in that repository applies to this file.
"""

from micropython import const
import time


_CMD_TIMEOUT = const(100)

_R1_IDLE_STATE = const(1 << 0)
# R1_ERASE_RESET = const(1 << 1)
_R1_ILLEGAL_COMMAND = const(1 << 2)
# R1_COM_CRC_ERROR = const(1 << 3)
# R1_ERASE_SEQUENCE_ERROR = const(1 << 4)
# R1_ADDRESS_ERROR = const(1 << 5)
# R1_PARAMETER_ERROR = const(1 << 6)
_TOKEN_CMD25 = const(0xFC)
_TOKEN_STOP_TRAN = const(0xFD)
_TOKEN_DATA = const(0xFE)


_bus = None
_ready = False
_busy = False
_card = None


def _bus_lock():
    """One SPI transaction at a time. The daily post and a page read share the card."""
    global _bus
    if _bus is None:
        try:
            import _thread
            _bus = _thread.allocate_lock()
        except Exception:
            _bus = False
    if not _bus:
        return None
    _bus.acquire()
    return _bus


def _crc7(buf, n):
    crc = 0
    for i in range(n):
        crc ^= buf[i]
        for j in range(8):
            crc = ((crc << 1) ^ (0x12 * (crc >> 7))) & 0xFF
    return crc


def live():
    """The mount finished. Later failures may re-init and mount again."""
    global _ready
    _ready = _card is not None


def _clock():
    """Peripheral clock back to the 48 MHz USB clock, as at the first mount."""
    try:
        import machine
        machine.freq(machine.freq(), 48000000)
    except Exception:
        return


def _note():
    """One line, and only when the card accepts it."""
    try:
        import log
        log.event("sd", "retry")
    except Exception:
        return


def _recover(card):
    """Re-init and mount again. False leaves the caller to carry on."""
    global _busy
    if _busy or card is None:
        return False
    _busy = True
    ok = False
    rate = getattr(card, "baud", 1320000)
    try:
        _clock()
        try:
            card.init_card(rate)
        except Exception:
            card.baud = rate
            return False
        import os
        try:
            os.umount("/sd")
        except OSError:
            pass
        try:
            os.mount(card, "/sd")
            ok = True
        except OSError:
            try:
                os.listdir("/sd")
                ok = True
            except OSError:
                ok = False
        if ok:
            _note()
        return ok
    except Exception:
        return False
    finally:
        _busy = False


def _transfer(card, method, args):
    """One try, then re-init and one more try. A second failure is raised."""
    lock = _bus_lock()
    failed = None
    try:
        return method(*args)
    except OSError as exc:
        if _busy:
            raise
        failed = exc
    finally:
        if lock is not None:
            lock.release()
    if not _recover(card):
        raise failed
    lock = _bus_lock()
    try:
        return method(*args)
    finally:
        if lock is not None:
            lock.release()


class SDCard:
    def __init__(self, spi, cs, baudrate=1320000):
        global _card
        _card = self
        self.spi = spi
        self.cs = cs

        self.cmdbuf = bytearray(6)
        self.dummybuf = bytearray(512)
        self.tokenbuf = bytearray(1)
        for i in range(512):
            self.dummybuf[i] = 0xFF
        self.dummybuf_memoryview = memoryview(self.dummybuf)

        # initialise the card
        self.init_card(baudrate)

    def init_spi(self, baudrate):
        self.baud = baudrate
        try:
            master = self.spi.MASTER
        except AttributeError:
            # on ESP8266
            self.spi.init(baudrate=baudrate, phase=0, polarity=0)
        else:
            # on pyboard
            self.spi.init(master, baudrate=baudrate, phase=0, polarity=0)

    def init_card(self, baudrate):
        # init CS pin
        self.cs.init(self.cs.OUT, value=1)

        # init SPI bus; use low data rate for initialisation
        self.init_spi(100000)

        # CS stays high. 16 bytes is 128 clocks, more than the 74 the card
        # needs after power-up or a soft reset.
        for i in range(16):
            self.spi.write(b"\xff")

        # A Ctrl-D leaves the card inside CMD18. CMD12 stops that transfer
        # before CMD0. An idle card may ignore it, so the result is discarded.
        self.cmd(12, 0, skip1=True)

        # CMD0: idle. Retry: the first try often loses to leftover clocks.
        for _ in range(5):
            if self.cmd(0, 0) == _R1_IDLE_STATE:
                break
        else:
            raise OSError("no SD card")

        # CMD8: determine card version
        r = self.cmd(8, 0x01AA, 4)
        if r == _R1_IDLE_STATE:
            self.init_card_v2()
        elif r == (_R1_IDLE_STATE | _R1_ILLEGAL_COMMAND):
            self.init_card_v1()
        else:
            raise OSError("couldn't determine SD card version")

        # get the number of sectors
        # CMD9: response R2 (R1 byte + 16-byte block read)
        if self.cmd(9, 0, 0, False) != 0:
            raise OSError("no response from SD card")
        csd = bytearray(16)
        self.readinto(csd, True)
        if csd[0] & 0xC0 == 0x40:  # CSD version 2.0
            self.sectors = ((csd[7] << 16 | csd[8] << 8 | csd[9]) + 1) * 1024
        elif csd[0] & 0xC0 == 0x00:  # CSD version 1.0 (old, <=2GB)
            c_size = (csd[6] & 0b11) << 10 | csd[7] << 2 | csd[8] >> 6
            c_size_mult = (csd[9] & 0b11) << 1 | csd[10] >> 7
            read_bl_len = csd[5] & 0b1111
            capacity = (c_size + 1) * (2 ** (c_size_mult + 2)) * (2**read_bl_len)
            self.sectors = capacity // 512
        else:
            raise OSError("SD card CSD format not supported")
        # print('sectors', self.sectors)

        # CMD16: set block length to 512 bytes
        if self.cmd(16, 512) != 0:
            raise OSError("can't set 512 block size")

        # set to high data rate now that it's initialised
        self.init_spi(baudrate)

    def init_card_v1(self):
        for i in range(_CMD_TIMEOUT):
            time.sleep_ms(50)
            self.cmd(55, 0)
            if self.cmd(41, 0) == 0:
                # SDSC card, uses byte addressing in read/write/erase commands
                self.cdv = 512
                # print("[SDCard] v1 card")
                return
        raise OSError("timeout waiting for v1 card")

    def init_card_v2(self):
        for i in range(_CMD_TIMEOUT):
            time.sleep_ms(50)
            self.cmd(58, 0, 4)
            self.cmd(55, 0)
            if self.cmd(41, 0x40000000) == 0:
                self.cmd(58, 0, -4)  # 4-byte response, negative means keep the first byte
                ocr = self.tokenbuf[0]  # get first byte of response, which is OCR
                if not ocr & 0x40:
                    # SDSC card, uses byte addressing in read/write/erase commands
                    self.cdv = 512
                else:
                    # SDHC/SDXC card, uses block addressing in read/write/erase commands
                    self.cdv = 1
                # print("[SDCard] v2 card")
                return
        raise OSError("timeout waiting for v2 card")

    def cmd(self, cmd, arg, final=0, release=True, skip1=False):
        self.cs(0)

        # create and send the command
        buf = self.cmdbuf
        buf[0] = 0x40 | cmd
        buf[1] = (arg >> 24) & 0xFF
        buf[2] = (arg >> 16) & 0xFF
        buf[3] = (arg >> 8) & 0xFF
        buf[4] = arg & 0xFF
        buf[5] = _crc7(buf, 5) | 0x01  # ensure stop bit is always set
        self.spi.write(buf)

        if skip1:
            self.spi.readinto(self.tokenbuf, 0xFF)

        # wait for the response (response[7] == 0)
        for i in range(_CMD_TIMEOUT):
            self.spi.readinto(self.tokenbuf, 0xFF)
            response = self.tokenbuf[0]
            if not (response & 0x80):
                # this could be a big-endian integer that we are getting here
                # if final<0 then store the first byte to tokenbuf and discard the rest
                if final < 0:
                    self.spi.readinto(self.tokenbuf, 0xFF)
                    final = -1 - final
                for j in range(final):
                    self.spi.write(b"\xff")
                if release:
                    self.cs(1)
                    self.spi.write(b"\xff")
                return response

        # timeout
        self.cs(1)
        self.spi.write(b"\xff")
        return -1

    def readinto(self, buf, release):
        self.cs(0)

        # A page read finds the token in the first few clocks. After a long
        # write the card can stay busy for a fraction of a second, so the
        # fast poll falls through to a slower wait. The slow wait yields so
        # the network stack still runs during a book download.
        for i in range(2048):
            self.spi.readinto(self.tokenbuf, 0xFF)
            if self.tokenbuf[0] == _TOKEN_DATA:
                break
        else:
            for i in range(500):
                time.sleep_ms(1)
                self.spi.readinto(self.tokenbuf, 0xFF)
                if self.tokenbuf[0] == _TOKEN_DATA:
                    break
            else:
                self.cs(1)
                raise OSError("timeout waiting for response")

        # read data
        mv = self.dummybuf_memoryview
        if len(buf) != len(mv):
            mv = mv[: len(buf)]
        self.spi.write_readinto(mv, buf)

        # read checksum
        self.spi.write(b"\xff")
        self.spi.write(b"\xff")

        if release:
            self.cs(1)
            self.spi.write(b"\xff")

    def _wait_ready(self):
        """Clock until the card leaves busy.

        One Python call per byte makes a book-sized write take minutes.
        A ready card answers on the first byte. A busy card is clocked a
        sector at a time, the same way a page read avoids a sleep per sector.
        """
        self.spi.readinto(self.tokenbuf, 0xFF)
        if self.tokenbuf[0] != 0:
            return
        buf = self.dummybuf
        for _ in range(1000):
            self.spi.readinto(buf, 0xFF)
            if buf[0] != 0:
                return
        self.cs(1)
        self.spi.write(b"\xff")
        raise OSError("timeout waiting for response")

    def write(self, token, buf, release):
        self.cs(0)

        # send: start of block, data, checksum
        self.spi.read(1, token)
        self.spi.write(buf)
        self.spi.write(b"\xff")
        self.spi.write(b"\xff")

        # check the response
        self.spi.readinto(self.tokenbuf, 0xFF)
        if (self.tokenbuf[0] & 0x1F) != 0x05:
            self.cs(1)
            self.spi.write(b"\xff")
            return

        self._wait_ready()

        if release:
            self.cs(1)
            self.spi.write(b"\xff")

    def write_token(self, token):
        self.cs(0)
        self.spi.read(1, token)
        self.spi.write(b"\xff")
        self._wait_ready()

        self.cs(1)
        self.spi.write(b"\xff")

    def readblocks(self, block_num, buf):
        if not _ready:
            lock = _bus_lock()
            try:
                return self._readblocks(block_num, buf)
            finally:
                if lock is not None:
                    lock.release()
        return _transfer(self, self._readblocks, (block_num, buf))

    def _readblocks(self, block_num, buf):
        # workaround for shared bus, required for (at least) some Kingston
        # devices, ensure MOSI is high before starting transaction
        self.spi.write(b"\xff")

        nblocks = len(buf) // 512
        assert nblocks and not len(buf) % 512, "Buffer length is invalid"
        if nblocks == 1:
            # CMD17: set read address for single block
            if self.cmd(17, block_num * self.cdv, release=False) != 0:
                # release the card
                self.cs(1)
                raise OSError(5)  # EIO
            # receive the data and release card
            self.readinto(buf, True)
        else:
            # CMD18: set read address for multiple blocks
            if self.cmd(18, block_num * self.cdv, release=False) != 0:
                # release the card
                self.cs(1)
                raise OSError(5)  # EIO
            offset = 0
            mv = memoryview(buf)
            try:
                while nblocks:
                    # receive the data, keeping the card selected until CMD12:
                    # some cards lose bit alignment if CS is released between
                    # the blocks of a multi-block read
                    self.readinto(mv[offset : offset + 512], False)
                    offset += 512
                    nblocks -= 1
            except BaseException:
                try:
                    self.cmd(12, 0, skip1=True)
                except Exception:
                    pass
                self.cs(1)
                self.spi.write(b"\xff")
                raise
            if self.cmd(12, 0, skip1=True):
                raise OSError(5)  # EIO

    def writeblocks(self, block_num, buf):
        if not _ready:
            lock = _bus_lock()
            try:
                return self._writeblocks(block_num, buf)
            finally:
                if lock is not None:
                    lock.release()
        return _transfer(self, self._writeblocks, (block_num, buf))

    def _writeblocks(self, block_num, buf):
        # workaround for shared bus, required for (at least) some Kingston
        # devices, ensure MOSI is high before starting transaction
        self.spi.write(b"\xff")

        nblocks, err = divmod(len(buf), 512)
        assert nblocks and not err, "Buffer length is invalid"
        if nblocks == 1:
            # CMD24: set write address for single block
            if self.cmd(24, block_num * self.cdv) != 0:
                raise OSError(5)  # EIO

            # send the data
            self.write(_TOKEN_DATA, buf, True)
        else:
            # CMD25: set write address for first block
            if self.cmd(25, block_num * self.cdv, release=False) != 0:
                # release the card
                self.cs(1)
                raise OSError(5)  # EIO
            # send the data, keeping the card selected until the stop token
            offset = 0
            mv = memoryview(buf)
            while nblocks:
                self.write(_TOKEN_CMD25, mv[offset : offset + 512], False)
                offset += 512
                nblocks -= 1
            self.write_token(_TOKEN_STOP_TRAN)

    def ioctl(self, op, arg):
        if op == 4:  # get number of blocks
            return self.sectors
        if op == 5:  # get block size in bytes
            return 512
