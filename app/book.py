# EPBK v0 reader. Header, page table, PackBits, page <-> character offset.
# See docs/FORMAT.md. Heatshrink pages are rejected; v0 books we ship are PackBits.

import struct
import zlib

MAGIC = b"EPBK"
HEADER = "<4sHHHHBBBBB3xIIIIIIII16sI"
ENTRY = "<IIIIIBBH"
ENTRY_SIZE = struct.calcsize(ENTRY)
PAGE_BYTES = 48000
ROW_BYTES = 100


def crc32(data):
    return zlib.crc32(data) & 0xFFFFFFFF


def packbits_encode(data):
    """Same byte PackBits as renderer/bookfmt.py."""
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        byte = data[i]
        j = i + 1
        while j < n and j - i < 128 and data[j] == byte:
            j += 1
        run = j - i
        if run >= 2:
            out.append(257 - run)
            out.append(byte)
            i = j
            continue
        start = i
        i += 1
        while i < n and i - start < 128:
            if i + 2 < n and data[i] == data[i + 1] == data[i + 2]:
                break
            i += 1
        out.append(i - start - 1)
        out += data[start:i]
    return bytes(out)


def _packbits_into(src, dst):
    """PackBits into a preallocated buffer. Slice copies for literals, a fill for runs.

    Host tests use this. On device the viper loop below does the same bytes.
    """
    i = 0
    o = 0
    n = len(src)
    out_len = len(dst)
    while i < n and o < out_len:
        control = src[i]
        i += 1
        if control < 128:
            take = control + 1
            if i + take > n:
                raise ValueError("packbits literal")
            end = o + take
            if end > out_len:
                raise ValueError("packbits length")
            dst[o:end] = src[i:i + take]
            i += take
            o = end
        elif control > 128:
            if i >= n:
                raise ValueError("packbits run")
            run = 257 - control
            end = o + run
            if end > out_len:
                raise ValueError("packbits length")
            dst[o:end] = bytes((src[i],)) * run
            i += 1
            o = end
    if o != out_len:
        raise ValueError("packbits length")


try:
    import micropython
except ImportError:
    micropython = None

if micropython is not None:
    @micropython.viper
    def _packbits_viper(src, dst) -> int:
        sp = ptr8(src)
        dp = ptr8(dst)
        n = int(len(src))
        out_len = int(len(dst))
        i = 0
        o = 0
        while o < out_len:
            if i >= n:
                break
            c = int(sp[i]) & 0xff
            i = i + 1
            if c < 128:
                take = c + 1
                end_i = i + take
                end_o = o + take
                if end_i > n:
                    return -1
                if end_o > out_len:
                    return -1
                while i < end_i:
                    dp[o] = int(sp[i]) & 0xff
                    i = i + 1
                    o = o + 1
            else:
                if c > 128:
                    if i >= n:
                        return -1
                    run = 257 - c
                    end_o = o + run
                    if end_o > out_len:
                        return -1
                    b = int(sp[i]) & 0xff
                    i = i + 1
                    while o < end_o:
                        dp[o] = b
                        o = o + 1
        if o != out_len:
            return -1
        return o
else:
    _packbits_viper = None


def packbits_decode(data, out_len=PAGE_BYTES):
    out = bytearray(out_len)
    if _packbits_viper is not None:
        if _packbits_viper(data, out) != out_len:
            raise ValueError("packbits length")
    else:
        _packbits_into(data, out)
    return bytes(out)


def _read_exact(handle, n):
    buf = b""
    while len(buf) < n:
        chunk = handle.read(n - len(buf))
        if not chunk:
            raise ValueError("short read")
        buf += chunk
    return buf


def _read_into(handle, buf):
    """One readinto of a preallocated page buffer."""
    got = handle.readinto(buf)
    if got != len(buf):
        raise ValueError("short read")
    return buf


# Tried after SDCard init, fastest first. A clean read is sector 0 twice,
# both copies matching, with the FAT boot signature at the end.
SD_BAUDS = (20000000, 10000000, 5000000)


def _sd_sector_clean(card):
    first = bytearray(512)
    second = bytearray(512)
    card.readblocks(0, first)
    card.readblocks(0, second)
    if first != second:
        return False
    return first[510] == 0x55 and first[511] == 0xAA


def raise_sd_baud(spi, card):
    """Raise SPI0 after card init. Keep the fastest rate that reads cleanly."""
    for baud in SD_BAUDS:
        spi.init(baudrate=baud, polarity=0, phase=0)
        try:
            ok = _sd_sector_clean(card)
        except OSError:
            ok = False
        if ok:
            print("sd baud %d" % baud)
            return baud
    raise OSError("sd baud")


class Book:
    def __init__(self, path):
        self.path = path
        with open(path, "rb") as handle:
            raw = _read_exact(handle, 72)
            if len(raw) != 72:
                raise ValueError("header")
            if crc32(raw[:68]) != struct.unpack_from("<I", raw, 68)[0]:
                raise ValueError("header crc")
            fields = struct.unpack(HEADER, raw)
            magic = fields[0]
            version = fields[1]
            width = fields[3]
            height = fields[4]
            bpp = fields[5]
            if magic != MAGIC or version != 0:
                raise ValueError("not EPBK v0")
            if width != 800 or height != 480 or bpp != 1:
                raise ValueError("page geometry")
            self.polarity = fields[6]
            self.page_count = fields[10]
            table_at = fields[11]
            self.book_id = fields[18]
            if self.page_count > 20000:
                raise ValueError("page count")
            handle.seek(table_at)
            table = _read_exact(handle, self.page_count * ENTRY_SIZE)
        self.entries = []
        for index in range(self.page_count):
            self.entries.append(struct.unpack_from(ENTRY, table, index * ENTRY_SIZE))

    def book_id_hex(self):
        return "".join("%02x" % byte for byte in self.book_id)

    def char_for_page(self, page):
        """Code point offset of the first character on this page."""
        if page < 0 or page >= self.page_count:
            raise ValueError("page")
        return self.entries[page][4]

    def page_for_char(self, offset):
        """Last page whose start_char is <= offset. Page 0 if offset is earlier."""
        found = 0
        for index, entry in enumerate(self.entries):
            if entry[4] <= offset:
                found = index
            else:
                break
        return found

    def decode(self, page):
        offset, comp_len, crc, _anchor, _start, codec, _flags, _reserved = self.entries[page]
        if comp_len > PAGE_BYTES:
            raise ValueError("payload")
        with open(self.path, "rb") as handle:
            handle.seek(offset)
            payload = bytearray(comp_len)
            _read_into(handle, payload)
        if codec == 0:
            raw = bytes(payload)
        elif codec == 1:
            raw = packbits_decode(payload, PAGE_BYTES)
        else:
            raise ValueError("codec")
        if len(raw) != PAGE_BYTES:
            raise ValueError("page size")
        if crc32(raw) != crc:
            raise ValueError("page crc")
        if self.polarity == 0:
            raw = bytes(byte ^ 0xFF for byte in raw)
        return raw
