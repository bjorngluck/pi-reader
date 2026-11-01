#include "epbk.h"
#include <string.h>

static uint16_t rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }
static uint32_t rd32(const uint8_t *p) {
    return (uint32_t)p[0] | ((uint32_t)p[1] << 8) | ((uint32_t)p[2] << 16) | ((uint32_t)p[3] << 24);
}

uint32_t epbk_crc32(uint32_t crc, const uint8_t *p, size_t n) {
    /* bitwise CRC-32 (zlib polynomial); small and table-free */
    crc = ~crc;
    while (n--) {
        crc ^= *p++;
        for (int k = 0; k < 8; k++) crc = (crc >> 1) ^ (0xEDB88320u & (0u - (crc & 1u)));
    }
    return ~crc;
}

int epbk_parse_header(const uint8_t h[EPBK_HEADER_SIZE], epbk_header_t *o) {
    if (memcmp(h, "EPBK", 4) != 0) return -1;
    if (epbk_crc32(0, h, 68) != rd32(h + 68)) return -2;
    o->version = rd16(h + 4);
    if (o->version != 0 || rd16(h + 6) != EPBK_HEADER_SIZE) return -3;
    o->width = rd16(h + 8);
    o->height = rd16(h + 10);
    o->bpp = h[12];
    o->polarity = h[13];
    o->codec = h[14];
    o->hs_window_sz2 = h[15];
    o->hs_lookahead_sz2 = h[16];
    o->page_count = rd32(h + 20);
    o->page_table_offset = rd32(h + 24);
    o->toc_offset = rd32(h + 28);
    o->toc_count = rd32(h + 32);
    o->params_offset = rd32(h + 36);
    o->params_length = rd32(h + 40);
    o->data_offset = rd32(h + 44);
    o->file_size = rd32(h + 48);
    memcpy(o->book_id, h + 52, EPBK_BOOK_ID_LEN);
    if (o->width != EPBK_WIDTH || o->height != EPBK_HEIGHT || o->bpp != 1) return -4;
    return 0;
}

void epbk_parse_entry(const uint8_t e[EPBK_ENTRY_SIZE], epbk_entry_t *o) {
    o->offset = rd32(e);
    o->comp_len = rd32(e + 4);
    o->crc32_raw = rd32(e + 8);
    o->anchor = rd32(e + 12);
    o->start_char = rd32(e + 16);
    o->codec = e[20];
    o->flags = e[21];
}

long epbk_packbits_decode(const uint8_t *src, size_t n, uint8_t *dst, size_t cap) {
    size_t i = 0, o = 0;
    while (i < n) {
        uint8_t c = src[i++];
        if (c < 128) {
            size_t len = (size_t)c + 1;
            if (i + len > n || o + len > cap) return -1;
            memcpy(dst + o, src + i, len);
            i += len;
            o += len;
        } else if (c > 128) {
            size_t len = 257u - c;
            if (i >= n || o + len > cap) return -1;
            memset(dst + o, src[i++], len);
            o += len;
        }
    }
    return (long)o;
}

void epbk_pb_stream_init(epbk_pb_stream_t *s, epbk_row_cb cb, void *ctx) {
    memset(s, 0, sizeof *s);
    s->cb = cb;
    s->ctx = ctx;
}

static int put(epbk_pb_stream_t *s, uint8_t b) {
    if (s->rowno >= EPBK_HEIGHT) return -1;
    s->row[s->fill++] = b;
    if (s->fill == EPBK_ROW_BYTES) {
        s->cb(s->ctx, s->rowno, s->row);
        s->rowno++;
        s->fill = 0;
    }
    return 0;
}

int epbk_pb_stream_feed(epbk_pb_stream_t *s, const uint8_t *in, size_t n) {
    for (size_t i = 0; i < n; i++) {
        uint8_t b = in[i];
        if (s->mode == 0) {
            if (b < 128) { s->mode = 1; s->left = (uint8_t)(b + 1); }
            else if (b > 128) { s->mode = 2; s->left = (uint8_t)(257u - b); }
        } else if (s->mode == 1) {
            if (put(s, b)) return -1;
            if (--s->left == 0) s->mode = 0;
        } else {
            while (s->left) { if (put(s, b)) return -1; s->left--; }
            s->mode = 0;
        }
    }
    return s->rowno == EPBK_HEIGHT ? 1 : 0;
}
