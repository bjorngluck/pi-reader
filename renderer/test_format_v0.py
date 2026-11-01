#!/usr/bin/env python3
"""EPBK v0: shared book id, and character offsets that survive a size change."""
import argparse
import os
import subprocess
import sys
import tempfile

import bookfmt
import render

HERE = os.path.dirname(os.path.abspath(__file__))
PRIDE = os.path.join(HERE, "testdata", "pride-ch1-2.txt")
OTHER = os.path.join(HERE, "testdata", "ishmael.txt")
HOST = os.environ.get("HOST_TEST", os.path.join(HERE, "c", "host_test"))


def ns(**kw):
    base = dict(font="dejavu", size=17, bdf_size=20, line_spacing=1.4,
                margins="36,40,28,40", ragged=False, images="skip", portrait=False,
                orientation="landscape",
                polarity=bookfmt.POLARITY_BLACK_IS_1, mode="d", codec="packbits",
                hs_window=8, hs_lookahead=4, output=None, input=None)
    base.update(kw)
    return argparse.Namespace(**base)


def word_page(pages, offset):
    """Page index whose laid-out words contain this code point, or None."""
    for i, pg in enumerate(pages):
        for op in pg["ops"]:
            if op[0] != "line":
                continue
            words, line_off = op[2], op[6]
            pos = line_off
            for word in words:
                if pos <= offset < pos + len(word):
                    return i
                pos += len(word) + 1
    return None


def sample_offsets(pages, n=5):
    spans = []
    for i, pg in enumerate(pages):
        for op in pg["ops"]:
            if op[0] != "line":
                continue
            pos = op[6]
            for word in op[2]:
                if word.strip():
                    spans.append(pos + len(word) // 2)
                pos += len(word) + 1
    if len(spans) < n:
        raise SystemExit(f"need at least {n} word offsets, got {len(spans)}")
    picks = []
    for k in range(n):
        picks.append(spans[int(k * (len(spans) - 1) / (n - 1))])
    return picks


def build(path, size, out):
    args = ns(input=path, size=size, output=out)
    render.build(args)
    return bookfmt.Book(out)


def main():
    blocks, _images = render.load_input(PRIDE)
    source = render.normalized_source(blocks)
    if not source.startswith("It is a truth"):
        raise SystemExit("unexpected normalized source")

    with tempfile.TemporaryDirectory() as tmp:
        small = build(PRIDE, 12, os.path.join(tmp, "pride.s12.epbk"))
        large = build(PRIDE, 28, os.path.join(tmp, "pride.s28.epbk"))
        other = build(OTHER, 17, os.path.join(tmp, "ishmael.s17.epbk"))

        if small.book_id != large.book_id:
            raise SystemExit("font sizes of one book must share book_id")
        if len(small.book_id) != 16:
            raise SystemExit(f"book_id is {len(small.book_id)} bytes")
        if other.book_id == small.book_id:
            raise SystemExit("a different book must get a different book_id")
        expect = __import__("hashlib").sha256(source.encode("utf-8")).digest()[:16]
        if small.book_id != expect:
            raise SystemExit("book_id is not the leading 16 bytes of the source hash")

        if small.page_count == large.page_count:
            raise SystemExit(f"sizes did not paginate differently ({small.page_count})")

        lay_s, _ = render.make_layout(ns(input=PRIDE, size=12), "d")
        lay_l, _ = render.make_layout(ns(input=PRIDE, size=28), "d")
        pages_s, _ = lay_s.paginate(blocks, {})
        pages_l, _ = lay_l.paginate(blocks, {})
        for book, pages in ((small, pages_s), (large, pages_l)):
            starts = [book.start_char(i) for i in range(book.page_count)]
            laid = [pg["start_char"] for pg in pages]
            if starts != laid:
                raise SystemExit("file start_char does not match layout")
            if starts[0] != 0 or any(b <= a for a, b in zip(starts, starts[1:])):
                raise SystemExit(f"start offsets not strictly increasing from 0: {starts[:8]}")

        offsets = sample_offsets(pages_s, 5)
        for off in offsets:
            if not (0 <= off < len(source)) or source[off].isspace():
                raise SystemExit(f"bad sample {off}")
            for book, pages in ((small, pages_s), (large, pages_l)):
                got = book.page_for_offset(off)
                laid = word_page(pages, off)
                if laid is None:
                    raise SystemExit(f"offset {off} is not on a laid-out page")
                if got != laid:
                    raise SystemExit(f"size lookup {got} != text page {laid} at {off}")
                start = book.start_char(got)
                end = book.start_char(got + 1) if got + 1 < book.page_count else len(source)
                if not (start <= off < end) or source[off] not in source[start:end]:
                    raise SystemExit(f"page {got} text does not contain offset {off}")

        if not os.path.isfile(HOST):
            raise SystemExit(f"missing host_test binary: {HOST}")
        proc = subprocess.run([HOST, os.path.join(tmp, "pride.s12.epbk")],
                              check=False, capture_output=True, text=True)
        sys.stdout.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        if proc.returncode != 0:
            raise SystemExit(f"host_test failed: {proc.returncode}")
    print("ok", len(offsets), "offsets", small.page_count, large.page_count)


if __name__ == "__main__":
    main()
