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


def packbits_decode(data, out_len=PAGE_BYTES):
    out = bytearray()
    i = 0
    n = len(data)
    while i < n and len(out) < out_len:
        control = data[i]
        i += 1
        if control < 128:
            take = control + 1
            if i + take > n:
                raise ValueError("packbits literal")
            out += data[i:i + take]
            i += take
        elif control > 128:
            if i >= n:
                raise ValueError("packbits run")
            out += bytes((data[i],)) * (257 - control)
            i += 1
    if len(out) != out_len:
        raise ValueError("packbits length")
    return bytes(out)


def _read_exact(handle, n):
    buf = b""
    while len(buf) < n:
        chunk = handle.read(n - len(buf))
        if not chunk:
            raise ValueError("short read")
        buf += chunk
    return buf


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
            payload = _read_exact(handle, comp_len)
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
