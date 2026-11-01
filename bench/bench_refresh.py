#!/usr/bin/env python3
"""Partial vs full refresh timing on a Waveshare 7.5in V2 panel (Pi Zero 2 W).

Loads pages from an EPBK book file, shows page 1 with a full refresh, then
steps through the pages with partial refresh, forcing a full refresh every
--full-every pages. Logs one csv row per page: page,mode,seconds.

Needs the Waveshare epd7in5_V2 driver on the python path (see README).
"""
import argparse
import csv
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "renderer"))
from bookfmt import Book  # noqa: E402


def load_pages(path, count):
    """Return up to count pages as Waveshare buffers (1 = white)."""
    book = Book(path)
    n = min(count, book.page_count)
    pages = []
    for i in range(n):
        raw = book.page(i)  # renderer pages: 1 = black
        pages.append(bytes(b ^ 0xFF for b in raw))  # panel buffer: 1 = white
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--book", required=True, help="renderer .epbk book file")
    ap.add_argument("--pages", type=int, default=30, help="number of pages to show")
    ap.add_argument("--full-every", type=int, default=10, help="full refresh every K pages")
    ap.add_argument("--out", default="refresh_log.csv", help="csv output path")
    args = ap.parse_args()

    pages = load_pages(args.book, args.pages)
    if not pages:
        sys.exit("book has no pages")

    from waveshare_epd import epd7in5_V2  # imported late so decode can be tested anywhere

    epd = epd7in5_V2.EPD()
    rows = []

    def timed(mode, idx, fn):
        t0 = time.monotonic()
        fn()
        dt = time.monotonic() - t0
        rows.append((idx + 1, mode, round(dt, 3)))
        print(f"page {idx + 1:3d}  {mode:8s}  {dt:6.2f} s", flush=True)

    try:
        def full(idx):
            epd.init()
            epd.display(list(pages[idx]))

        timed("full", 0, lambda: full(0))
        epd.init_part()
        for i in range(1, len(pages)):
            if args.full_every > 0 and i % args.full_every == 0:
                def do_full(i=i):
                    full(i)
                    epd.init_part()
                timed("full", i, do_full)
            else:
                timed("partial", i,
                      lambda i=i: epd.display_Partial(list(pages[i]), 0, 0, epd.width, epd.height))
    finally:
        with open(args.out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["page", "mode", "seconds"])
            w.writerows(rows)
        epd.sleep()

    part = [r[2] for r in rows if r[1] == "partial"]
    fl = [r[2] for r in rows if r[1] == "full"]
    if part:
        print(f"partial avg {sum(part) / len(part):.2f} s over {len(part)}")
    if fl:
        print(f"full avg {sum(fl) / len(fl):.2f} s over {len(fl)}")
    print(f"log written to {args.out}")


if __name__ == "__main__":
    main()
