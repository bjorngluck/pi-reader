"""Page <-> character offset, including two sizes of one book."""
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

BOOK_ID = b"\x11" * 16


def _page(n):
    raw = bytearray(bookfmt.PAGE_BYTES)
    raw[0] = n + 1
    return bytes(raw)


def _write(path, starts):
    pages = [( _page(i), start, start) for i, start in enumerate(starts)]
    bookfmt.write_book(
        path, pages, [], {"renderer": "test"},
        bookfmt.CODEC_PACKBITS, bookfmt.POLARITY_BLACK_IS_1, BOOK_ID,
    )


class PageLookupTests(unittest.TestCase):
    def test_both_ways_and_across_sizes(self):
        small_starts = [0, 10, 30, 80]
        large_starts = [0, 50, 120]
        with tempfile.TemporaryDirectory() as tmp:
            small_path = os.path.join(tmp, "demo.s12.epbk")
            large_path = os.path.join(tmp, "demo.s28.epbk")
            _write(small_path, small_starts)
            _write(large_path, large_starts)
            small = book.Book(small_path)
            large = book.Book(large_path)
            self.assertEqual(small.book_id_hex(), large.book_id_hex())
            for opened, starts in ((small, small_starts), (large, large_starts)):
                for index, start in enumerate(starts):
                    self.assertEqual(opened.char_for_page(index), start)
                    self.assertEqual(opened.page_for_char(start), index)
                    if index + 1 < len(starts):
                        self.assertEqual(opened.page_for_char(starts[index + 1] - 1), index)
            # 60 sits on the third small page (start 30) and the second large page (start 50).
            self.assertEqual(small.page_for_char(60), 2)
            self.assertEqual(large.page_for_char(60), 1)
            self.assertEqual(small.char_for_page(small.page_for_char(60)), 30)
            self.assertEqual(large.char_for_page(large.page_for_char(60)), 50)


if __name__ == "__main__":
    unittest.main()
