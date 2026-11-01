#!/usr/bin/env python3
"""Measure the pre-render pipeline on a full novel and write results/bench.json + results/bench.md.

  python bench.py input/pg1342-images.epub input/pg1342.txt
"""
import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
import zlib

import bookfmt
import render

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable


def ns(**kw):
    base = dict(font="dejavu", size=17, bdf_size=20, line_spacing=1.4, margins="36,40,28,40",
                ragged=False, images="dither", portrait=False, orientation="landscape",
                polarity=bookfmt.POLARITY_BLACK_IS_1, mode="d", codec="packbits",
                hs_window=8, hs_lookahead=4, output=None)
    base.update(kw)
    return argparse.Namespace(**base)


def mmm(xs):
    s = sorted(xs)
    return {"min": s[0], "median": s[len(s) // 2], "max": s[-1], "mean": round(sum(s) / len(s), 1)}


def time_decode(book, reps=1):
    ts = []
    for i in range(book.page_count):
        t0 = time.perf_counter()
        for _ in range(reps):
            book.page(i, verify=False)
        ts.append((time.perf_counter() - t0) / reps * 1000)
    return {k: round(v, 3) for k, v in mmm(ts).items()}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def bench_input(path, outdir, hs_variants):
    name = os.path.splitext(os.path.basename(path))[0]
    res = {"input": os.path.basename(path)}
    args = ns(input=path, output=os.path.join(outdir, f"{name}.packbits.epbk"))
    r = render.build(args)
    raws = r["raws"]
    n = r["pages"]
    toc = r["toc"]
    ch_pages = [(toc[i + 1][0] if i + 1 < len(toc) else n) - toc[i][0] for i in range(len(toc))]
    res["pages"] = n
    res["chapters"] = len(toc)
    res["pages_per_chapter"] = [{"title": t, "first_page": p + 1, "pages": c}
                                for (p, t), c in zip(toc, ch_pages)]
    story = [c for (p, t), c in zip(toc, ch_pages) if t.upper().startswith("CHAPTER")]
    res["pages_per_story_chapter"] = mmm(story) if story else None
    rt = [t * 1000 for t in r["render_times"]]
    res["render_ms_per_page"] = {k: round(v, 2) for k, v in mmm(rt).items()}
    res["parse_s"] = round(r["t_parse"], 2)
    res["layout_s_incl_image_dither"] = round(r["t_layout"], 2)
    res["raw_total_bytes"] = n * bookfmt.PAGE_BYTES

    codecs = {}
    variants = [("raw", bookfmt.CODEC_RAW, 8, 4), ("packbits", bookfmt.CODEC_PACKBITS, 8, 4)]
    variants += [(f"heatshrink_w{w}_l{l}", bookfmt.CODEC_HEATSHRINK, w, l) for w, l in hs_variants]
    for label, codec, w, l in variants:
        out = os.path.join(outdir, f"{name}.{label}.epbk")
        t0 = time.perf_counter()
        sizes, fsize = bookfmt.write_book(out, raws, toc, r["params"], codec, args.polarity,
                                          b"\0" * bookfmt.BOOK_ID_LEN, w, l)
        enc = time.perf_counter() - t0
        book = bookfmt.Book(out)
        for i in range(n):  # full verification: every page decodes alone and matches crc
            book.page(i, verify=True)
        codecs[label] = {"file_bytes": fsize, "page_bytes": mmm(sizes),
                         "ratio_vs_raw": round(n * bookfmt.PAGE_BYTES / fsize, 2),
                         "encode_s_total": round(enc, 2),
                         "py_decode_ms_per_page": time_decode(book),
                         "decoder_window_bytes": (1 << w) if codec == bookfmt.CODEC_HEATSHRINK else 0}
    z = [len(zlib.compress(raw, 9)) for raw, *_rest in raws]
    codecs["zlib9_reference_only"] = {"file_bytes_pages_only": sum(z), "page_bytes": mmm(z),
                                      "note": "not in format v0; needs 32 KB window to decode"}
    res["codecs"] = codecs
    # text-only vs image pages for packbits
    pb = bookfmt.Book(os.path.join(outdir, f"{name}.packbits.epbk"))
    res["packbits_largest_pages"] = sorted(((e[1], i + 1) for i, e in enumerate(pb.entries)),
                                           reverse=True)[:5]
    return res


def determinism(path, outdir):
    out = {}
    for codec in ["packbits", "heatshrink"]:
        hashes = []
        for k in range(2):
            o = os.path.join(outdir, f"det_{codec}_{k}.epbk")
            subprocess.run([PY, os.path.join(HERE, "render.py"), "build", path, "-o", o,
                            "--codec", codec, "--orientation", "landscape"],
                           check=True, capture_output=True)
            hashes.append(sha(o))
        out[codec] = {"run1": hashes[0], "run2": hashes[1], "identical": hashes[0] == hashes[1]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", default=os.path.join(HERE, "out", "books"))
    ap.add_argument("--no-det", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    hs = [(8, 4), (10, 4), (11, 4)]
    results = {"renderer": render.RENDERER_VERSION, "inputs": []}
    for p in a.inputs:
        print("bench", p, file=sys.stderr)
        results["inputs"].append(bench_input(p, a.out, hs))
    if not a.no_det:
        print("determinism", a.inputs[0], file=sys.stderr)
        results["determinism"] = determinism(a.inputs[0], a.out)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "bench.json"), "w") as f:
        json.dump(results, f, indent=1)
    print(json.dumps({k: v for k, v in results.items()}, indent=1)[:200000])


if __name__ == "__main__":
    main()
