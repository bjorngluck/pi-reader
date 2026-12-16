# EPBK book file format, v0

Pre-rendered book for the Pico 2 W reader. The PC does all text layout and
rendering; the device only looks up a page, decompresses it and streams it to
the panel. All integers are little-endian. Offsets are absolute file offsets.

## Page bitmap (what every page decodes to)

* 800 x 480 pixels, 1 bit per pixel, row-major, top row first.
* 100 bytes per row, MSB first (bit 7 of byte 0 is pixel x=0).
* Exactly 48000 bytes per page.
* The stored page is always this 800 x 480 panel buffer (100 bytes per row).
  The renderer default is portrait: text is laid out on a 480 x 800 page and
  rotated 90 degrees into this buffer. `--orientation landscape` lays the text
  out at 800 x 480 with no rotation. Render params record `orientation` as
  `portrait` or `landscape`.
* `--rotate` then turns that whole 800 x 480 page before packing. The default
  is 180, which is upright on the panel. `0` leaves the buffer as the
  orientation step produced it. Render params record `rotate` as `0` or `180`.
* Polarity is stored in the header. Default and recommended: `polarity = 1`,
  a set bit means BLACK.

### Why polarity 1 (black = 1)

Checked against the official Waveshare driver for the 7.5in V2 panel
(waveshareteam/e-Paper repo, files
`RaspberryPi_JetsonNano/c/lib/e-Paper/EPD_7in5_V2.c`,
`RaspberryPi_JetsonNano/python/lib/waveshare_epd/epd7in5_V2.py`,
`RaspberryPi_JetsonNano/c/lib/GUI/GUI_Paint.h`):

* The C GUI library's frame buffer is 1 = white (`#define WHITE 0xFF`,
  `#define BLACK 0x00`), same as PIL mode "1".
* But the driver does not send that buffer as-is. `EPD_7IN5_V2_Display()`
  sends the buffer to command 0x10 (OLD data), then inverts every byte
  **in place** (`blackimage[i] = ~blackimage[i]`) and sends the result to
  command 0x13 (NEW data). So the controller's NEW-data RAM is 1 = black.
* The Python driver agrees: `getbuffer()` XORs the PIL bytes with 0xFF
  (comment: "in the e-paper world 0=white and 1=black"), `display()` sends
  `~image` to 0x10 and `image` to 0x13.
* `Clear()` confirms it: 0x10 gets all 0xFF, 0x13 gets all 0x00, result is a
  white screen. Python `display_Partial()` writes 0x13 only, after inverting
  the 1=black buffer, so partial 0x13 is the inverse of full 0x13. The C
  `Display_Part` does not invert: the paint buffer is already 1=white
  (`WHITE` is 0xFF), and those bytes are what land on 0x13.

So with polarity 1 the decoded bytes go to command 0x13 with no transform.
The official full-refresh sequence also writes the bitwise inverse to 0x10;
on the Pico that is a per-byte `~b` while streaming (or a 100-byte row
buffer), not a page transform. Whether 0x10 can instead be fed the previous
page or a constant is untested; needs real hardware.

Gotcha if you port the C driver: `EPD_7IN5_V2_Display()` mutates the caller's
buffer (inverts it). Do not pass a buffer you want to reuse.

## File layout

```
+---------------------------+ 0
| header (72 bytes)         |
+---------------------------+ page_table_offset (= 72)
| page table                |  page_count x 24 bytes
+---------------------------+ toc_offset
| table of contents         |  toc_count variable-size entries
+---------------------------+ params_offset
| render params (UTF-8)     |  params_length bytes
+---------------------------+ padding to 4-byte alignment
| page 0 payload            | data_offset
| page 1 payload            |
| ...                       |
+---------------------------+ file_size
```

### Header (72 bytes)

| off | type     | field              | notes |
|-----|----------|--------------------|-------|
| 0   | char[4]  | magic              | `EPBK` |
| 4   | u16      | version            | 0 |
| 6   | u16      | header_size        | 72 |
| 8   | u16      | width              | 800, the stored panel buffer |
| 10  | u16      | height             | 480, the stored panel buffer |
| 12  | u8       | bpp                | 1 |
| 13  | u8       | polarity           | 1 = set bit is black (default), 0 = set bit is white |
| 14  | u8       | codec              | book default: 0 raw, 1 PackBits, 2 heatshrink (each page carries its own) |
| 15  | u8       | hs_window_sz2      | heatshrink window, log2 (8 = 256 B) |
| 16  | u8       | hs_lookahead_sz2   | heatshrink lookahead, log2 (4) |
| 17  | u8[3]    | reserved           | 0 |
| 20  | u32      | page_count         | |
| 24  | u32      | page_table_offset  | |
| 28  | u32      | toc_offset         | |
| 32  | u32      | toc_count          | |
| 36  | u32      | params_offset      | |
| 40  | u32      | params_length      | |
| 44  | u32      | data_offset        | 4-byte aligned |
| 48  | u32      | file_size          | whole file |
| 52  | u8[16]   | book_id            | first 16 bytes of SHA-256 of the UTF-8 normalized source text. Every font size of one book shares this id. A different text gets a different id |
| 68  | u32      | header_crc32       | CRC-32 (zlib) of bytes 0..67 |

### Normalized source text

The normalized source is the parser's heading, paragraph, and caption
strings, in order. Each block is followed by one line feed (U+000A).
Image blocks are omitted. Font, font size, and margins do not change
this string, so every size of one book shares it. Offsets below are
Unicode code points in that string, not bytes.

### Page table entry (24 bytes, one per page)

| off | type | field      | notes |
|-----|------|------------|-------|
| 0   | u32  | offset     | absolute offset of the payload |
| 4   | u32  | comp_len   | payload length in bytes |
| 8   | u32  | crc32_raw  | CRC-32 of the decoded 48000-byte page |
| 12  | u32  | anchor     | same value as `start_char` |
| 16  | u32  | start_char | code point offset of the first character on the page. Page 0 is 0. Later pages are strictly greater |
| 20  | u8   | codec      | 0 raw, 1 PackBits, 2 heatshrink |
| 21  | u8   | flags      | 0 (reserved) |
| 22  | u16  | reserved   | 0 |

The writer falls back to codec 0 for any page whose compressed form would not
be smaller than 48000 bytes, so `comp_len <= 48000` always.

### TOC entry

`u32 first_page` (0-based), `u16 title_len`, then `title_len` bytes of UTF-8
(at most 255).

### Render params

UTF-8 text, one `key=value` per line, keys sorted. v0 keys: `renderer`,
`mode`, `font`, `font_size`, `line_spacing`, `margins_trbl`, `justify`,
`images`, `orientation`, `rotate`, `pillow`, `freetype`, `source_sha256`,
`source_name`. No timestamps, so identical input and params give identical
bytes (verified by building twice and comparing sha256, see README).

## Codecs

Every page is compressed on its own, so any page can be decoded without
touching any other page.

### 1: PackBits (byte RLE)

Control byte `c`, then:

* `0..127`: copy the next `c + 1` bytes literally.
* `129..255`: repeat the next byte `257 - c` times.
* `128`: no-op (never written).

Decoder state is two bytes; the reference C stub (`c/epbk.c`) also has a
streaming variant that takes input in any chunk size and emits 100-byte rows.

### 2: heatshrink (LZSS)

Standard heatshrink bitstream with the window and lookahead from the header
(v0 default: window 2^8 = 256 B, lookahead 2^4). Measured best ratio of the
tested settings on text pages, and the smallest decoder window.

## RAM budget per page decode (target: under 64 KB)

| item | PackBits | heatshrink w8 l4 |
|------|---------:|-----------------:|
| frame buffer (if kept) | 48000 | 48000 |
| decoder state | ~2 (one-shot) / ~128 (streaming) | 256 window + input buffer (64..512) + ~40 |
| compressed input | 0 if read from XIP flash, else one 512 B SD sector | same |
| **total** | **~48.6 KB worst case** | **~49 KB worst case** |

Without a frame buffer (stream rows straight to SPI) both drop to about
1 KB. Either way well under 64 KB.

## One file per size

A book is rendered once per body size. The file name is `<title>.s<px>.epbk`
(for example `pride.s17.epbk`). All of those files share `book_id`, because
the id is a hash of the normalized source and not of the font size.

## Reading position

Reading position is a character offset into the normalized source, not a
page number. One file per person:

`/profiles/<name>.json`

The JSON object maps book-id hex (32 lowercase hex digits, the 16-byte
`book_id`) to:

| field | type | notes |
|-------|------|-------|
| offset | number | character offset into the normalized source |
| size_px | number | body size in px of the file last read |
| last_read | number | unix seconds |

```json
{
  "0123456789abcdef0123456789abcdef": {
    "offset": 1200,
    "size_px": 17,
    "last_read": 1760000000
  }
}
```

On sync, compare each book on its own. The entry with the newest
`last_read` wins. A page turned while the clock was unset is given
the time of that sync first. A later time still wins.

To switch size, open the other `<title>.s<px>.epbk` and show the last page
whose `start_char` is less than or equal to the saved offset.

## Shelf cover (optional)

A book may end with a cover block at `file_size`: `EPCV`, u16 width 184, u16 height 276, then 6348 bytes, 23 bytes a row, MSB first, 1 = white, upright portrait. The block with its header is 6356 bytes. `file_size` stays the end of the page data, so a reader that does not know the block ignores it. The header and its CRC do not change.

## Not in v0 (candidates for v1)

* Row-XOR prefilter (each row XORed with the one above) before PackBits:
  about 13% smaller on the test novel, decoder needs a 100-byte row buffer.
* Per-page dirty rectangles for partial refresh.
* Font/text-on-device path (far smaller files, much more device code).
