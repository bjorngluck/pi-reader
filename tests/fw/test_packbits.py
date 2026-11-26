"""PackBits matches renderer/bookfmt.py, and a written page round-trips."""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "renderer"))

import book
import bookfmt


def _raw(seed):
    return bytes((index * seed) & 0xFF for index in range(bookfmt.PAGE_BYTES))


class PackbitsTests(unittest.TestCase):
    def test_encode_matches_renderer(self):
        samples = (
            _raw(3),
            bytes(48000),
            bytes([0xFF]) * 48000,
            _raw(1)[:1000] + bytes(47000),
        )
        for raw in samples:
            self.assertEqual(book.packbits_encode(raw), bookfmt.packbits_encode(raw))
            encoded = bookfmt.packbits_encode(raw)
            decoded = book.packbits_decode(encoded)
            self.assertEqual(decoded, raw)
            self.assertEqual(decoded, bookfmt.packbits_decode(encoded))
            self.assertEqual(bookfmt.packbits_decode(book.packbits_encode(raw)), raw)
            into = bytearray(book.PAGE_BYTES)
            book._packbits_into(encoded, into)
            self.assertEqual(bytes(into), bookfmt.packbits_decode(encoded))

    def test_book_page_matches_renderer(self):
        raw = _raw(9)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "demo.s17.epbk")
            bookfmt.write_book(
                path, [(raw, 0, 0)], [], {"renderer": "test"},
                bookfmt.CODEC_PACKBITS, bookfmt.POLARITY_BLACK_IS_1, b"\xab" * 16,
            )
            opened = book.Book(path)
            other = bookfmt.Book(path)
            self.assertEqual(opened.decode(0), other.page(0))
            self.assertEqual(opened.decode(0), raw)
            encoded = bookfmt.packbits_encode(raw)
            seen = []
            real = book._read_into

            def wrapped(handle, buf):
                seen.append(len(buf))
                return real(handle, buf)

            book._read_into = wrapped
            try:
                self.assertEqual(opened.decode(0), raw)
            finally:
                book._read_into = real
            self.assertEqual(seen, [opened.entries[0][1]])

    def test_bench_keeps_read_and_decode_timing_lines(self):
        path = os.path.join(ROOT, "bench", "pico", "02_sd_stream.py")
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        self.assertIn('print("read ms %d" % read_ms)', text)
        self.assertIn('print("decode ms %d" % decode_ms)', text)
        self.assertIn("f.readinto(payload)", text)
        self.assertIn("@micropython.viper", text)
        self.assertIn("def _packbits_into(", text)


if __name__ == "__main__":
    unittest.main()
