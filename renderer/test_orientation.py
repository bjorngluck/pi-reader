#!/usr/bin/env python3
"""Default render is portrait 480x800. Landscape stays 800x480. Both store 800x480."""
import os
import subprocess
import sys
import tempfile

import bookfmt
import render

HERE = os.path.dirname(os.path.abspath(__file__))
PRIDE = os.path.join(HERE, "testdata", "pride-ch1-2.txt")
HOST = os.environ.get("HOST_TEST", os.path.join(HERE, "c", "host_test"))


def page_image(args, blocks):
    lay, _fonts = render.make_layout(args, args.mode)
    pages, _toc = lay.paginate(blocks, {})
    if not pages:
        raise SystemExit("no pages")
    img = lay.render(pages[0], 1, len(pages), args.mode)
    return lay, img


def main():
    blocks, _images = render.load_input(PRIDE)
    with tempfile.TemporaryDirectory() as tmp:
        out_p = os.path.join(tmp, "default.epbk")
        args = render.parse_args(["build", PRIDE, "-o", out_p, "--images", "skip"])
        if args.orientation != "portrait":
            raise SystemExit("default orientation is %s, expected portrait" % args.orientation)
        lay, img = page_image(args, blocks)
        if (lay.pw, lay.ph) != (480, 800) or img.size != (480, 800):
            raise SystemExit("default render page is %s, expected 480x800" % (img.size,))
        native = render.to_native(img, True)
        if native.size != (800, 480):
            raise SystemExit("portrait native buffer is %s" % (native.size,))
        built = render.build(args)
        if built["params"]["orientation"] != "portrait":
            raise SystemExit("params orientation %s" % built["params"]["orientation"])
        book = bookfmt.Book(out_p)
        if (book.width, book.height) != (800, 480):
            raise SystemExit("stored buffer %sx%s" % (book.width, book.height))
        if len(book.page(0)) != bookfmt.PAGE_BYTES:
            raise SystemExit("page byte length")

        out_l = os.path.join(tmp, "land.epbk")
        args_l = render.parse_args(
            ["build", PRIDE, "-o", out_l, "--images", "skip", "--orientation", "landscape"])
        lay_l, img_l = page_image(args_l, blocks)
        if (lay_l.pw, lay_l.ph) != (800, 480) or img_l.size != (800, 480):
            raise SystemExit("landscape page is %s, expected 800x480" % (img_l.size,))
        built_l = render.build(args_l)
        if built_l["params"]["orientation"] != "landscape":
            raise SystemExit("landscape params")
        book_l = bookfmt.Book(out_l)
        if (book_l.width, book_l.height) != (800, 480):
            raise SystemExit("landscape stored buffer")
        if book.page_count == book_l.page_count and book.page(0) == book_l.page(0):
            raise SystemExit("portrait and landscape produced the same first page")

        if not os.path.isfile(HOST):
            raise SystemExit("missing host_test binary: %s" % HOST)
        proc = subprocess.run([HOST, out_p], check=False, capture_output=True, text=True)
        sys.stdout.write(proc.stdout)
        sys.stderr.write(proc.stderr)
        if proc.returncode != 0 or "bad=0" not in proc.stdout:
            raise SystemExit("host_test on default portrait book failed")
    print("ok default 480x800")


if __name__ == "__main__":
    main()
