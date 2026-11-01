# lightsleep, wake on the four buttons and the reed, then show the next page.
# Prints press-to-page-shown ms. That interval starts in the pin handler and
# ends when the full refresh has released BUSY, so it includes panel init.
#
# Buttons, to GND, internal pull-ups: prev GP14, next GP15, menu GP20, back GP21.
# Reed (cover) GP7, to GND, internal pull-up. A change of the reed wakes too.
#
# machine.lightsleep() with no timeout enters dormant mode. On current
# MicroPython that path only arms the wireless host-wake pin, so the buttons
# would not wake it. A long timed lightsleep still returns on a GPIO edge.
# If the hour elapses with no press, this script sleeps again and does not
# turn the page.

import framebuf
import time
from machine import Pin
import machine

import epd75

BUTTONS = (
    (14, "prev"),
    (15, "next"),
    (20, "menu"),
    (21, "back"),
)
REED = (7, "reed")
SLEEP_MS = 3600000

pressed = {"t": None, "name": None}


def on_edge(name):
    def handler(_pin):
        if pressed["t"] is None:
            pressed["t"] = time.ticks_ms()
            pressed["name"] = name
    return handler


def make_pins():
    pins = []
    for gp, name in BUTTONS:
        pin = Pin(gp, Pin.IN, Pin.PULL_UP)
        pin.irq(on_edge(name), Pin.IRQ_FALLING)
        pins.append(pin)
    gp, name = REED
    pin = Pin(gp, Pin.IN, Pin.PULL_UP)
    pin.irq(on_edge(name), Pin.IRQ_FALLING | Pin.IRQ_RISING)
    pins.append(pin)
    return pins


def disarm(pins):
    for pin in pins:
        pin.irq(handler=None)


def show(epd, n, source):
    buf = bytearray(epd.buf_bytes)
    fb = framebuf.FrameBuffer(buf, epd.width, epd.height, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.rect(8, 8, epd.width - 16, epd.height - 16, 0)
    fb.text("page %d" % n, 40, 200, 0)
    fb.text(source, 40, 220, 0)
    epd.display(buf)


def meter_prompt():
    print("Sleep current: software cannot measure it. Read a USB meter or an inline meter.")
    print("Measure on the cell side. Put the meter in series between the cell and the gauge.")
    print("That reading includes charger and gauge draw.")
    print("Start on the mA range. Switch to uA only once the Pico is asleep, or wake current can reset it.")
    print("The cell has to be powering the Pico before you unplug USB.")
    print("With USB plugged in, lightsleep can wake on USB interrupts, so the chip is not really asleep.")
    print("Unplug USB after the asleep line. Plug it back after a wake to read the millisecond line.")
    print("The panel still updates with USB unplugged.")
    print("sleep_current_mA:")


def main():
    meter_prompt()
    epd = epd75.EPD()
    page = 0
    show(epd, page, "start")
    print("page 0 shown")
    epd.sleep()
    while True:
        pressed["t"] = None
        pressed["name"] = None
        pins = make_pins()
        print("asleep")
        time.sleep_ms(200)
        while pressed["t"] is None:
            machine.lightsleep(SLEEP_MS)
        name = pressed["name"]
        t0 = pressed["t"]
        disarm(pins)
        page += 1
        epd.init()
        show(epd, page, name)
        dt = time.ticks_diff(time.ticks_ms(), t0)
        print("press_to_page_ms %d" % dt)
        print("source %s" % name)
        epd.sleep()


main()
