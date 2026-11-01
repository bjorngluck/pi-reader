# Full refresh, then partial refreshes of a page counter.
# Prints BUSY time per refresh. PARTIAL_OK is what you type at the end:
# the script cannot see the panel.
#
# Partial refresh only works on panels sold after 2023-10-24. The date
# sticker is the check. Type it when asked.

import framebuf

import epd75

PARTIALS = 40
WIN_X, WIN_Y, WIN_W, WIN_H = 32, 80, 256, 40


def ask(prompt):
    print(prompt)
    return input().strip()


def pattern(epd):
    buf = bytearray(epd.buf_bytes)
    fb = framebuf.FrameBuffer(buf, epd.width, epd.height, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.rect(4, 4, epd.width - 8, epd.height - 8, 0)
    fb.hline(0, epd.height // 2, epd.width, 0)
    fb.vline(epd.width // 2, 0, epd.height, 0)
    fb.fill_rect(80, 300, 160, 80, 0)
    fb.fill_rect(560, 300, 160, 80, 0)
    fb.text("FULL", 24, 24, 0)
    fb.text("partial counter in the box", 24, 48, 0)
    return buf


def counter_window(n):
    buf = bytearray((WIN_W // 8) * WIN_H)
    fb = framebuf.FrameBuffer(buf, WIN_W, WIN_H, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.rect(0, 0, WIN_W, WIN_H, 0)
    fb.text("count %d" % n, 8, 16, 0)
    bar = (n * 12) % (WIN_W - 16)
    fb.fill_rect(8, 4, bar, 6, 0)
    return buf


def main():
    sticker = ask("Type the panel date sticker:")
    epd = epd75.EPD()
    print("full refresh")
    full_ms = epd.display(pattern(epd))
    print("full busy_ms %d" % full_ms)

    print("partial counter, %d updates" % PARTIALS)
    print("Every 5 partials the count is printed. Note when ghosting bothers you.")
    times = []
    for n in range(1, PARTIALS + 1):
        ms = epd.display_partial(counter_window(n), WIN_X, WIN_Y, WIN_W, WIN_H)
        times.append(ms)
        print("partial %d busy_ms %d" % (n, ms))
        if n % 5 == 0:
            print("count %d" % n)

    epd.sleep()
    ans = ask("PARTIAL_OK? type yes or no")
    partial_ok = "yes" if ans.lower() in ("y", "yes") else "no"
    ghost = ask("Partials before ghosting bothered you (number, or blank):")
    print("PARTIAL_OK %s" % partial_ok)
    print("-------- summary --------")
    print("date_sticker: %s" % sticker)
    print("full_busy_ms: %d" % full_ms)
    print("partial_n: %d" % len(times))
    print("partial_busy_ms_min: %d" % min(times))
    print("partial_busy_ms_max: %d" % max(times))
    print("PARTIAL_OK %s" % partial_ok)
    print("partials_before_ghosting: %s" % ghost)
    print("--------")


main()
