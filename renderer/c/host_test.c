/* Host-side test for epbk.c: decode every PackBits page of a book file, check
 * CRCs, cross-check the streaming decoder with odd chunk sizes, write one page
 * as PBM, and print host decode timing (box CPU only, NOT a Pico number).
 *
 *   cc -O2 -std=c99 -o host_test host_test.c epbk.c
 *   ./host_test ../out/books/pg1342-images.packbits.epbk 61 page61.pbm
 */
#define _POSIX_C_SOURCE 199309L
#include "epbk.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static uint8_t frame[EPBK_PAGE_BYTES];
static uint8_t frame2[EPBK_PAGE_BYTES];

static void row_cb(void *ctx, uint32_t row, const uint8_t *data) {
    memcpy((uint8_t *)ctx + row * EPBK_ROW_BYTES, data, EPBK_ROW_BYTES);
}

static double now_ms(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1e3 + t.tv_nsec / 1e6;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s book.epbk [page pbm]\n", argv[0]); return 2; }
    FILE *f = fopen(argv[1], "rb");
    if (!f) { perror("open"); return 1; }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *b = malloc((size_t)sz);
    if (!b || fread(b, 1, (size_t)sz, f) != (size_t)sz) { perror("read"); return 1; }
    fclose(f);

    epbk_header_t h;
    int rc = epbk_parse_header(b, &h);
    if (rc) { fprintf(stderr, "bad header %d\n", rc); return 1; }
    printf("pages=%u codec=%u polarity=%u file=%ld\n", h.page_count, h.codec, h.polarity, sz);

    double total = 0, worst = 0;
    unsigned bad = 0, done = 0;
    size_t max_comp = 0;
    uint32_t prev_start = 0;
    for (uint32_t i = 0; i < h.page_count; i++) {
        epbk_entry_t e;
        epbk_parse_entry(b + h.page_table_offset + i * EPBK_ENTRY_SIZE, &e);
        if (i == 0 && e.start_char != 0) {
            fprintf(stderr, "page 0 start_char %u, expected 0\n", e.start_char);
            bad++;
        } else if (i > 0 && e.start_char <= prev_start) {
            fprintf(stderr, "page %u start_char %u not after %u\n", i, e.start_char, prev_start);
            bad++;
        }
        prev_start = e.start_char;
        if (e.comp_len > max_comp) max_comp = e.comp_len;
        const uint8_t *src = b + e.offset;
        double t0 = now_ms();
        long n;
        if (e.codec == EPBK_CODEC_PACKBITS) n = epbk_packbits_decode(src, e.comp_len, frame, sizeof frame);
        else if (e.codec == EPBK_CODEC_RAW) { memcpy(frame, src, EPBK_PAGE_BYTES); n = EPBK_PAGE_BYTES; }
        else { fprintf(stderr, "codec %u not in this stub\n", e.codec); return 1; }
        double dt = now_ms() - t0;
        total += dt;
        if (dt > worst) worst = dt;
        if (n != (long)EPBK_PAGE_BYTES || epbk_crc32(0, frame, EPBK_PAGE_BYTES) != e.crc32_raw) bad++;

        if (e.codec == EPBK_CODEC_PACKBITS) { /* streaming path, 37-byte chunks */
            epbk_pb_stream_t s;
            epbk_pb_stream_init(&s, row_cb, frame2);
            int st = 0;
            for (size_t off = 0; off < e.comp_len; off += 37) {
                size_t k = e.comp_len - off < 37 ? e.comp_len - off : 37;
                st = epbk_pb_stream_feed(&s, src + off, k);
                if (st < 0) break;
            }
            if (st != 1 || memcmp(frame, frame2, EPBK_PAGE_BYTES) != 0) bad++;
        }
        done++;
        if (argc >= 4 && i + 1 == (uint32_t)atoi(argv[2])) {
            FILE *p = fopen(argv[3], "wb");
            fprintf(p, "P4\n%u %u\n", EPBK_WIDTH, EPBK_HEIGHT);
            /* PBM P4: 1 = black, MSB first, same as polarity 1 */
            if (h.polarity == 1) fwrite(frame, 1, EPBK_PAGE_BYTES, p);
            else for (size_t j = 0; j < EPBK_PAGE_BYTES; j++) fputc(frame[j] ^ 0xFF, p);
            fclose(p);
        }
    }
    printf("decoded=%u bad=%u max_comp_page=%zu host_ms_per_page avg=%.4f worst=%.4f\n",
           done, bad, max_comp, total / done, worst);
    printf("RAM: frame=%u stream_state=%zu bytes\n", EPBK_PAGE_BYTES, sizeof(epbk_pb_stream_t));
    free(b);
    return bad ? 1 : 0;
}
