/* EPBK v0 book file + PackBits page decoder (see ../../docs/FORMAT.md).
 *
 * Portable C99, no malloc, no libc beyond memcpy/memset. Intended to be dropped
 * into a Pico SDK project later. All multi-byte fields are little-endian.
 *
 * Page buffer: 800x480, 1 bpp, row-major, MSB first, 100 bytes per row,
 * 48000 bytes per page. With polarity 1 (the default) a set bit is BLACK, which
 * is what the UC8179 controller on the 7.5in V2 panel expects in its "new data"
 * RAM (command 0x13). Stream decoded bytes to 0x13 unchanged.
 */
#ifndef EPBK_H
#define EPBK_H

#include <stddef.h>
#include <stdint.h>

#define EPBK_WIDTH        800u
#define EPBK_HEIGHT       480u
#define EPBK_ROW_BYTES    (EPBK_WIDTH / 8u)
#define EPBK_PAGE_BYTES   (EPBK_ROW_BYTES * EPBK_HEIGHT) /* 48000 */
#define EPBK_HEADER_SIZE  72u
#define EPBK_ENTRY_SIZE   24u
#define EPBK_BOOK_ID_LEN  16u

enum { EPBK_CODEC_RAW = 0, EPBK_CODEC_PACKBITS = 1, EPBK_CODEC_HEATSHRINK = 2 };

typedef struct {
    uint16_t version, width, height;
    uint8_t  bpp, polarity, codec, hs_window_sz2, hs_lookahead_sz2;
    uint32_t page_count, page_table_offset, toc_offset, toc_count;
    uint32_t params_offset, params_length, data_offset, file_size;
    uint8_t  book_id[EPBK_BOOK_ID_LEN];
} epbk_header_t;

typedef struct {
    uint32_t offset, comp_len, crc32_raw, anchor, start_char;
    uint8_t  codec, flags;
} epbk_entry_t;

/* Returns 0 on success, negative on bad magic/version/crc. */
int epbk_parse_header(const uint8_t hdr[EPBK_HEADER_SIZE], epbk_header_t *out);
/* Parse one 24-byte page table entry. start_char is a code point offset. */
void epbk_parse_entry(const uint8_t raw[EPBK_ENTRY_SIZE], epbk_entry_t *out);
uint32_t epbk_crc32(uint32_t crc, const uint8_t *p, size_t n);

/* One-shot PackBits decode. src may point straight into XIP flash.
 * Returns number of bytes written, or negative on malformed input / overflow. */
long epbk_packbits_decode(const uint8_t *src, size_t src_len, uint8_t *dst, size_t dst_cap);

/* Streaming PackBits decoder: feed compressed bytes in any chunk size (for
 * example 512-byte SD sectors); every completed 100-byte row is handed to
 * row_cb, so the page can go to SPI without a 48 KB frame buffer.
 * RAM: sizeof(epbk_pb_stream_t) is about 110 bytes. */
typedef void (*epbk_row_cb)(void *ctx, uint32_t row, const uint8_t *data);

typedef struct {
    uint8_t  row[EPBK_ROW_BYTES];
    uint16_t fill;     /* bytes in row[] */
    uint16_t rowno;    /* rows emitted */
    uint8_t  mode;     /* 0 = expect control, 1 = literal, 2 = run value */
    uint8_t  left;     /* bytes left in current literal / run length */
    epbk_row_cb cb;
    void    *ctx;
} epbk_pb_stream_t;

void epbk_pb_stream_init(epbk_pb_stream_t *s, epbk_row_cb cb, void *ctx);
/* Returns 0 while more input is expected, 1 when the page is complete,
 * negative on overflow. */
int  epbk_pb_stream_feed(epbk_pb_stream_t *s, const uint8_t *in, size_t n);

#endif
