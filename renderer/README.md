# render-proto

PC-side pre-render prototype for the DIY e-reader (Waveshare 7.5in V2,
800x480, 1-bit black/white). Target: Pico 2 W that only decodes and streams
pre-rendered pages; all layout and rendering happens here.

Local files only. Nothing here talks to any server.

## Setup

```
cd render-proto
python3 -m venv .venv
.venv/bin/pip install pillow beautifulsoup4 heatshrink2 pypdf
```

Test input: Pride and Prejudice (Project Gutenberg ebook #1342, public
domain), saved in `input/` as the illustrated EPUB3 (`pg1342-images.epub`),
the no-images EPUB (`pg1342.epub`) and plain text UTF-8 (`pg1342.txt`).
Any DRM-free EPUB, `.txt`, or PDF with a text layer works. A scanned PDF that has no text is refused.

Fonts in `fonts/` (all free licenses): Literata (OFL), DejaVu Serif
(Bitstream Vera license), Terminus BDF 4.49.1 (OFL, see `fonts/Terminus-OFL.txt`).

## Run

Font/AA comparison, first 3 pages in all modes:

```
.venv/bin/python render.py preview input/pg1342-images.epub --out out/preview-front
.venv/bin/python render.py preview input/pg1342-images.epub --chapter 5 --out out/preview-ch1   # Chapter I
.venv/bin/python render.py preview input/pg1342.txt --out out/preview-txt
```

Modes: `a` TTF anti-aliased then hard threshold, `b` TTF anti-aliased then
Floyd-Steinberg (comparison only, never used for book text), `c` Terminus
bitmap font, `d` TTF rendered by FreeType in mono mode (hinted, no AA).
Per page it writes `mode-X_pNNN.png` (mode "1", native 800x480 after rotation),
`mode-X_pNNN_2x.png` (nearest-neighbour 2x for viewing) and `mode-X_pNNN.bin`
(raw packed page, exactly 48000 bytes, asserted).

Build a whole book file (format in `../docs/FORMAT.md`):

```
.venv/bin/python render.py build input/pg1342-images.epub -o out/books/pp.epbk --codec packbits
.venv/bin/python render.py build input/pg1342.txt -o out/books/pp-txt.epbk --codec heatshrink
```

Build defaults: mode `d`, DejaVu Serif 17 px, justified, margins 36/40/28/40
(top/right/bottom/left), images Floyd-Steinberg dithered (`--images
placeholder` draws a box with the alt text, `--images skip` drops them),
`--orientation portrait` (the default) lays out 480x800 and rotates into the
native 800x480 buffer. `--orientation landscape` lays out 800x480 directly.
`--rotate 180` (the default) turns that native page before packing so it is
upright on the panel. `--rotate 0` skips that turn.

Measurements and determinism check (writes `results/bench.json`, about 3 min):

```
.venv/bin/python bench.py input/pg1342-images.epub input/pg1342.txt
```

C decoder stub (no hardware here, so only host timings):

```
cd c && cc -O2 -std=c99 -Wall -o host_test host_test.c epbk.c
./host_test ../out/books/pg1342-images.packbits.epbk 61 page61.pbm
```

## Raw page buffer convention

800x480, 1 bpp, row-major, MSB first, 100 bytes per row, 48000 bytes.
**Default polarity: 1 = black.** That is the UC8179 controller's native
polarity for its NEW-data RAM (command 0x13), so the Pico sends decoded bytes
to 0x13 unchanged. Note this is the inverse of the Waveshare C GUI buffer and
PIL (1 = white); the official driver inverts that buffer before writing 0x13.
Details and source references in `../docs/FORMAT.md`. `--polarity 0` writes
1 = white instead.

## Results (box CPU, Pride and Prejudice)

Comparison modes, illustrated EPUB, Literata 19 px (a, b, d) vs Terminus 10x20 (c):

| mode | pages | render ms/page (median / max) |
|------|------:|------:|
| a threshold | 1001 | 13.1 / 30.5 |
| b dither | 1001 | 14.7 / 20.1 |
| c Terminus | 956 | 1.1 / 1.7 |
| d mono, Literata 19 | 1001 | 25.9 / 51.5 |
| d mono, DejaVu Serif 17 (build default) | 887 | 19.8 / 54.0 |

Full book files, build default (mode d, DejaVu Serif 17):

| | illustrated EPUB | plain text |
|---|---:|---:|
| pages | 887 (165 illustrations, Gutenberg front/back matter included) | 742 |
| TOC entries / story chapters | 66 / 61 | 61 / 61 |
| pages per story chapter (min / median / max) | 6 / 12 / 31 | 4 / 10 / 28 |
| render ms per page (median / max) | 19.2 / 41.0 | 20.3 / 41.2 |
| raw total (pages x 48000) | 42,576,000 B | 35,616,000 B |
| PackBits file | 12,088,159 B (3.52x) | 10,526,426 B (3.38x) |
| PackBits page bytes (min / median / max) | 1169 / 14440 / 23368 | 1160 / 14715 / 18965 |
| heatshrink w8 l4 file | 11,200,492 B (3.80x) | 9,429,725 B (3.78x) |
| heatshrink w8 l4 page bytes (min / median / max) | 5133 / 12967 / 22201 | 5117 / 12998 / 15522 |
| heatshrink w10 l4 / w11 l4 file | 11,816,516 / 12,213,343 B | 9,986,133 / 10,332,677 B |
| zlib -9 pages only (reference, not in v0) | 7,135,464 B | 6,008,509 B |
| Python decode ms/page median (PackBits pure Python / heatshrink2 C ext) | 0.30 / 0.47 | 0.30 / 0.49 |
| C PackBits decode on box, ms/page avg | 0.023 | 0.021 |

Every page of every file is decoded and CRC-checked by `bench.py`, and the C
stub decodes all pages (one-shot and streaming in 37-byte chunks) with zero
mismatches.

Determinism: two separate `render.py build` runs of the illustrated EPUB give
identical files (sha256 PackBits `ab0f04e6...a5ad32891`, heatshrink
`6b073161...892a8a5652`, full hashes in `results/bench.json`). Those runs were
landscape. The CLI default is now portrait, so pass `--orientation landscape`
to reproduce them.

Flash takeaway: a full novel is 9.4 to 12 MB compressed, so it will not fit in
the Pico 2 W's 4 MB flash next to firmware. Plan on a microSD card (the page
table plus streaming decode needs only a 512 B sector buffer), or roughly 250
to 300 pages per 4 MB if flash-only.

## Files

* `render.py` parsing (EPUB via zipfile + BeautifulSoup, txt), layout, rendering, CLI
* `bookfmt.py` EPBK v0 writer/reader, PackBits and heatshrink codecs
* `bench.py` measurements + determinism check
* `c/epbk.h`, `c/epbk.c` portable PackBits decoder (one-shot and streaming) and header/table parsing
* `c/host_test.c` host test harness
* `../docs/FORMAT.md` book file format v0, polarity findings, reading-position state file

## Known rough edges

* Plain text chapter detection is regex based; one Gutenberg illustration
  caption swallows "Chapter I." in the txt TOC title.
* No hyphenation, no widow/orphan control, italics are dropped (txt `_x_`
  markers stripped).
* Terminus via PIL covers Latin-1 only; typographic quotes and dashes are
  mapped to ASCII in mode c.
* Mode d with Literata needed per-glyph drawing: Pillow shifted whole words
  by 1 px when a glyph's mono bitmap was shorter than its AA one.
