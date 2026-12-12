"""Book file format v0 for the e-reader (see ../docs/FORMAT.md).

Pure-Python writer, reader and codecs. Everything here is deterministic:
same pages + same params give identical bytes.
"""
import struct
import zlib

MAGIC = b"EPBK"
VERSION = 0
HEADER_SIZE = 72
BOOK_ID_LEN = 16
PAGE_ENTRY = struct.Struct("<IIIIIBBH")  # offset, comp_len, crc32, anchor, start_char, codec, flags, reserved
TOC_ENTRY_HEAD = struct.Struct("<IH")    # first_page, title_len (utf-8 bytes follow)
HEADER = struct.Struct("<4sHHHHBBBBB3xIIIIIIII16s")  # 68 bytes, then u32 crc32

CODEC_RAW = 0
CODEC_PACKBITS = 1
CODEC_HEATSHRINK = 2
CODEC_NAMES = {"raw": CODEC_RAW, "packbits": CODEC_PACKBITS, "heatshrink": CODEC_HEATSHRINK}

POLARITY_WHITE_IS_1 = 0
POLARITY_BLACK_IS_1 = 1

W, H = 800, 480
COVER_MAGIC = b"EPCV"
COVER_W, COVER_H = 184, 204
COVER_BYTES = COVER_W // 8 * COVER_H  # 4692
COVER_HEAD = struct.Struct("<4sHH")
PAGE_BYTES = W * H // 8  # 48000


# ---------------------------------------------------------------- PackBits
# Control byte c:
#   0..127   -> copy the next c+1 bytes literally (1..128)
#   129..255 -> repeat the next byte 257-c times (2..128)
#   128      -> no-op (never emitted)

def packbits_encode(data: bytes) -> bytes:
    out = bytearray()
    n = len(data)
    i = 0
    while i < n:
        b = data[i]
        j = i + 1
        while j < n and j - i < 128 and data[j] == b:
            j += 1
        run = j - i
        if run >= 2:
            out.append(257 - run)
            out.append(b)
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


def packbits_decode(data: bytes, out_len: int = PAGE_BYTES) -> bytes:
    out = bytearray()
    i = 0
    n = len(data)
    while i < n:
        c = data[i]
        i += 1
        if c < 128:
            out += data[i:i + c + 1]
            i += c + 1
        elif c > 128:
            out += bytes((data[i],)) * (257 - c)
            i += 1
    if len(out) != out_len:
        raise ValueError(f"packbits: decoded {len(out)} bytes, expected {out_len}")
    return bytes(out)


# ---------------------------------------------------------------- heatshrink

def heatshrink_encode(data, w, l):
    import heatshrink2
    return heatshrink2.compress(data, window_sz2=w, lookahead_sz2=l)


def heatshrink_decode(data, w, l, out_len=PAGE_BYTES):
    import heatshrink2
    out = heatshrink2.decompress(data, window_sz2=w, lookahead_sz2=l, input_buffer_size=256)
    if len(out) != out_len:
        raise ValueError(f"heatshrink: decoded {len(out)} bytes, expected {out_len}")
    return out


def encode_page(raw, codec, hs_w=8, hs_l=4):
    """Returns (codec_used, payload). Falls back to raw if compression does not help."""
    if codec == CODEC_PACKBITS:
        p = packbits_encode(raw)
    elif codec == CODEC_HEATSHRINK:
        p = heatshrink_encode(raw, hs_w, hs_l)
    else:
        return CODEC_RAW, raw
    if len(p) >= len(raw):
        return CODEC_RAW, raw
    return codec, p


def decode_page(payload, codec, hs_w=8, hs_l=4):
    if codec == CODEC_RAW:
        return bytes(payload)
    if codec == CODEC_PACKBITS:
        return packbits_decode(payload)
    if codec == CODEC_HEATSHRINK:
        return heatshrink_decode(payload, hs_w, hs_l)
    raise ValueError(f"unknown codec {codec}")


# ---------------------------------------------------------------- writer

def write_book(path, pages, toc, params, codec, polarity, book_id, hs_w=8, hs_l=4, cover=None):
    """pages: list of (raw_bytes, anchor, start_char). toc: list of (first_page, title).

    book_id is 16 bytes: the first 16 bytes of SHA-256 of the normalized source.
    """
    if len(book_id) != BOOK_ID_LEN:
        raise ValueError(f"book_id must be {BOOK_ID_LEN} bytes")
    n = len(pages)
    params_blob = "".join(f"{k}={params[k]}\n" for k in sorted(params)).encode("utf-8")
    toc_blob = bytearray()
    for first, title in toc:
        t = title.encode("utf-8")[:255]
        toc_blob += TOC_ENTRY_HEAD.pack(first, len(t)) + t

    page_table_off = HEADER_SIZE
    toc_off = page_table_off + n * PAGE_ENTRY.size
    params_off = toc_off + len(toc_blob)
    data_off = params_off + len(params_blob)
    data_off = (data_off + 3) & ~3  # 4-byte align page data

    table = bytearray()
    data = bytearray()
    stats = []
    for item in pages:
        if len(item) == 3:
            raw, anchor, start_char = item
        else:
            raw, anchor = item
            start_char = anchor
        assert len(raw) == PAGE_BYTES
        used, payload = encode_page(raw, codec, hs_w, hs_l)
        off = data_off + len(data)
        table += PAGE_ENTRY.pack(off, len(payload), zlib.crc32(raw), anchor, start_char, used, 0, 0)
        data += payload
        stats.append(len(payload))
    file_size = data_off + len(data)

    head = HEADER.pack(MAGIC, VERSION, HEADER_SIZE, W, H, 1, polarity, codec, hs_w, hs_l,
                       n, page_table_off, toc_off, len(toc), params_off, len(params_blob),
                       data_off, file_size, book_id)
    head += struct.pack("<I", zlib.crc32(head))
    assert len(head) == HEADER_SIZE
    pad = data_off - (params_off + len(params_blob))
    blob = bytes(head) + bytes(table) + bytes(toc_blob) + params_blob + b"\0" * pad + bytes(data)
    assert len(blob) == file_size
    with open(path, "wb") as f:
        f.write(blob)
        if cover:
            if len(cover) != COVER_BYTES:
                raise ValueError("cover size")
            f.write(COVER_HEAD.pack(COVER_MAGIC, COVER_W, COVER_H) + bytes(cover))
    return stats, file_size


# ---------------------------------------------------------------- reader

class Book:
    def __init__(self, path):
        with open(path, "rb") as f:
            self.blob = f.read()
        b = self.blob
        if zlib.crc32(b[:68]) != struct.unpack_from("<I", b, 68)[0]:
            raise ValueError("header crc mismatch")
        (magic, ver, hsize, w, h, bpp, pol, codec, hw, hl, n, pt, toc_off, toc_n,
         par_off, par_len, data_off, fsize, book_id) = HEADER.unpack_from(b, 0)
        if magic != MAGIC or ver != VERSION:
            raise ValueError("not an EPBK v0 file")
        self.width, self.height, self.polarity = w, h, pol
        self.codec, self.hs_w, self.hs_l = codec, hw, hl
        if len(book_id) != BOOK_ID_LEN:
            raise ValueError("book_id length")
        self.page_count, self.book_id = n, book_id
        self.entries = [PAGE_ENTRY.unpack_from(b, pt + i * PAGE_ENTRY.size) for i in range(n)]
        self.toc = []
        o = toc_off
        for _ in range(toc_n):
            first, ln = TOC_ENTRY_HEAD.unpack_from(b, o)
            o += TOC_ENTRY_HEAD.size
            self.toc.append((first, b[o:o + ln].decode("utf-8")))
            o += ln
        self.params = dict(line.split("=", 1) for line in
                           b[par_off:par_off + par_len].decode("utf-8").splitlines())

    def start_char(self, i):
        """Code-point offset of the first character on page i."""
        return self.entries[i][4]

    def page_for_offset(self, offset):
        """Last page whose start_char is <= offset. Page 0 if offset is earlier."""
        found = 0
        for i, entry in enumerate(self.entries):
            if entry[4] <= offset:
                found = i
            else:
                break
        return found

    def payload(self, i):
        off, ln, crc, anchor, start_char, codec, flags, _ = self.entries[i]
        return self.blob[off:off + ln], codec, crc

    def page(self, i, verify=True):
        payload, codec, crc = self.payload(i)
        raw = decode_page(payload, codec, self.hs_w, self.hs_l)
        if verify and zlib.crc32(raw) != crc:
            raise ValueError(f"page {i}: crc mismatch")
        return raw
