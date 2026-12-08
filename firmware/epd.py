# Waveshare 7.5in V2 (800x480) on a Pico 2 W.
#
# Based on Pico_ePaper-7.5.py by the Waveshare team, MIT license:
# https://github.com/waveshareteam/Pico_ePaper_Code/blob/main/python/Pico-ePaper-7.5.py
# Init, full refresh, partial window refresh, and sleep follow that driver.
# Grey-scale and the demo drawings are left out.
#
# Permission is granted, free of charge, to deal in this software without
# restriction, subject to the MIT conditions in the Waveshare repository.
# The software is provided as is, without warranty.
#
# Buffer convention: the Waveshare framebuffer is 1 = white. display()
# inverts that on the way to command 0x13, where a full refresh wants 1 = black.
# display_partial() writes its buffer straight to 0x13. In the e-Paper Python
# driver, display_Partial inverts getbuffer (already 1 = black), so the bytes
# on 0x13 are 1 = white: the inverse of a full refresh's 0x13.
# EPBK pages are already 1 = black, so display_epbk() writes them to 0x13
# unchanged.

from machine import Pin, SPI
import time

WIDTH = 800
HEIGHT = 480
ROW_BYTES = WIDTH // 8
BUF_BYTES = ROW_BYTES * HEIGHT
# A full refresh is about 2.6s. Give up so a stuck BUSY line cannot hold
# the buttons. refresh() waits longer than the power-on wait in _wait_ready().
BUSY_READY_MS = 5000
BUSY_REFRESH_MS = 15000


class EPD:
    def __init__(self, clk=10, din=11, cs=9, dc=8, rst=12, busy=13):
        self.width = WIDTH
        self.height = HEIGHT
        self.row_bytes = ROW_BYTES
        self.buf_bytes = BUF_BYTES
        self.partial_on = False
        self.cs = Pin(cs, Pin.OUT, value=1)
        self.rst = Pin(rst, Pin.OUT, value=1)
        self.busy = Pin(busy, Pin.IN, Pin.PULL_UP)
        # SPI(1) defaults MISO to GP8, which is DC. Pass miso=None, then
        # claim GP8 as an output. Creating DC first lets SPI take the pin back.
        self.spi = SPI(1, baudrate=4000000, polarity=0, phase=0,
                       sck=Pin(clk), mosi=Pin(din), miso=None)
        self.dc = Pin(dc, Pin.OUT, value=0)
        self.init()

    def send_command(self, command):
        self.dc.value(0)
        self.cs.value(0)
        self.spi.write(bytearray((command,)))
        self.cs.value(1)

    def send_data(self, data):
        self.dc.value(1)
        self.cs.value(0)
        self.spi.write(bytearray((data,)))
        self.cs.value(1)

    def send_bytes(self, buf):
        self.dc.value(1)
        self.cs.value(0)
        self.spi.write(buf)
        self.cs.value(1)

    def reset(self):
        self.rst.value(1)
        time.sleep_ms(50)
        self.rst.value(0)
        time.sleep_ms(2)
        self.rst.value(1)
        time.sleep_ms(50)

    def refresh(self):
        """Send the refresh command. Return ms from that command until BUSY releases."""
        t0 = time.ticks_ms()
        self.send_command(0x12)
        time.sleep_ms(100)
        self._wait_busy(BUSY_REFRESH_MS)
        return time.ticks_diff(time.ticks_ms(), t0)

    def init(self):
        self.partial_on = False
        self.alive = False
        self.reset()
        self.send_command(0x06)
        self.send_data(0x27)
        self.send_data(0x27)
        self.send_data(0x27)
        self.send_data(0x17)

        self.send_command(0x01)
        self.send_data(0x07)
        self.send_data(0x07)
        self.send_data(0x28)
        self.send_data(0x17)

        self.send_command(0x04)
        time.sleep_ms(100)
        # A stuck BUSY line ignores later commands, and those commands keep
        # it stuck. Stop here. The controller needs its power removed.
        if not self._wait_ready():
            self.alive = False
            return 0
        self.alive = True

        self.send_command(0x00)
        self.send_data(0x1F)

        self.send_command(0x61)
        self.send_data(0x03)
        self.send_data(0x20)
        self.send_data(0x01)
        self.send_data(0xE0)

        self.send_command(0x15)
        self.send_data(0x00)

        self.send_command(0x50)
        self.send_data(0x10)
        self.send_data(0x07)

        self.send_command(0x60)
        self.send_data(0x22)
        return 0

    def init_part(self):
        """Partial mode. Only on panels sold after 2023-10-24."""
        self.reset()
        self.alive = False
        self.send_command(0x00)
        self.send_data(0x1F)
        self.send_command(0x06)
        self.send_data(0x27)
        self.send_data(0x27)
        self.send_data(0x27)
        self.send_data(0x17)
        self.send_command(0x04)
        time.sleep_ms(100)
        if not self._wait_ready():
            self.alive = False
            return 0
        self.alive = True
        self.send_command(0xE0)
        self.send_data(0x02)
        self.send_command(0xE5)
        self.send_data(0x6E)
        self.partial_on = True
        return 0

    def _wait_ready(self):
        return self._wait_busy(BUSY_READY_MS)

    def _wait_busy(self, timeout_ms):
        """True when BUSY releases. OSError when the panel stays busy too long."""
        if self.busy.value() != 0:
            time.sleep_ms(20)
            return True
        t0 = time.ticks_ms()
        while self.busy.value() == 0:
            if time.ticks_diff(time.ticks_ms(), t0) >= timeout_ms:
                raise OSError("busy timeout")
            self.send_command(0x71)
            time.sleep_ms(20)
        time.sleep_ms(20)
        return True

    def _rows(self, image, invert):
        row = self.row_bytes
        for y in range(self.height):
            part = image[y * row:(y + 1) * row]
            if invert:
                part = bytes(b ^ 0xFF for b in part)
            self.send_bytes(part)

    def display(self, image):
        """Full refresh. image is 48000 bytes, 1 = white."""
        if not self.alive:
            return 0
        if len(image) != self.buf_bytes:
            raise ValueError("need %d bytes" % self.buf_bytes)
        self.send_command(0x10)
        self._rows(image, False)
        self.send_command(0x13)
        self._rows(image, True)
        return self.refresh()

    def display_epbk(self, image):
        """Full refresh of an EPBK page, 1 = black. 0x13 gets the bytes as stored."""
        if not self.alive:
            return 0
        if len(image) != self.buf_bytes:
            raise ValueError("need %d bytes" % self.buf_bytes)
        self.send_command(0x10)
        self._rows(image, True)
        self.send_command(0x13)
        self._rows(image, False)
        return self.refresh()

    def display_partial(self, image, x, y, w, h, previous=None):
        """Partial window. image is the window only, row-major, 1 = white.

        Those are the bytes Waveshare's Python display_Partial stores in 0x13
        after inverting getbuffer. This method does not invert again.
        x and w are pixels and must be multiples of 8. The first call switches
        the controller into partial mode (init_part). previous is the last
        page buffer; its same window is written to 0x10 before the new data.
        """
        if x % 8 or w % 8:
            raise ValueError("x and w must be multiples of 8")
        if x < 0 or y < 0 or x + w > self.width or y + h > self.height:
            raise ValueError("window outside the panel")
        wb = w // 8
        if len(image) != wb * h:
            raise ValueError("window buffer length")
        if not self.alive:
            return 0
        if not self.partial_on:
            self.init_part()
        xend = x + w
        yend = y + h
        # Same CDI byte as epd7in5_V2 display_Partial. Sent here, not in init_part.
        self.send_command(0x50)
        self.send_data(0xA9)
        self.send_data(0x07)
        self.send_command(0x91)
        self.send_command(0x90)
        self.send_data(x // 256)
        self.send_data(x % 256)
        self.send_data((xend - 1) // 256)
        self.send_data((xend - 1) % 256)
        self.send_data(y // 256)
        self.send_data(y % 256)
        self.send_data((yend - 1) // 256)
        self.send_data((yend - 1) % 256)
        self.send_data(0x01)
        if previous is not None:
            self.send_command(0x10)
            for row in range(h):
                if len(previous) == self.buf_bytes:
                    start = (y + row) * self.row_bytes + (x // 8)
                else:
                    start = row * wb
                self.send_bytes(previous[start:start + wb])
        self.send_command(0x13)
        for row in range(h):
            self.send_bytes(image[row * wb:(row + 1) * wb])
        return self.refresh()

    def sleep(self):
        """Deep sleep. A stuck BUSY line must not skip the power-off command."""
        self.send_command(0x50)
        self.send_data(0xF7)
        self.send_command(0x02)
        try:
            self._wait_ready()
        except OSError as exc:
            if not exc.args or exc.args[0] != "busy timeout":
                raise
        self.send_command(0x07)
        self.send_data(0xA5)
        self.partial_on = False
