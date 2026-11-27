# lightsleep, then read the buttons. The first IRQ name is not the source.
#
# After lightsleep returns, wait about 20 ms and read GP14, GP26, GP20, GP21,
# and GP7. Every pin that is low (value 0) is the source. If none are low,
# print the IRQ name with an irq_only tag and sleep again. Do not turn a page.
# press_to_page_ms starts when lightsleep returns and ends when BUSY releases.
# A ticks_ms() sample inside the pin handler still reads the time sleep began.
#
# Buttons, to GND, internal pull-ups: prev GP14, next GP26, menu GP20, back GP21.
# Next is physical pin 31. Reed (cover) GP7, to GND, internal pull-up.
# A low reed is reported too.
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
    (26, "next"),
    (20, "menu"),
    (21, "back"),
)
REED = (7, "reed")
# Printed on every return from lightsleep, in this order.
RAW_PINS = (14, 26, 20, 21, 7)
DEBOUNCE_MS = 20
SLEEP_MS = 3600000
PRESS_MS = 20000
PRESS_POLL_MS = 20

pressed = {"name": None}


def on_edge(name):
    def handler(_pin):
        if pressed["name"] is None:
            pressed["name"] = name
    return handler


def arm(pin, name, trigger):
    # Input and pull-up after any SPI claim, then the wake IRQ.
    pin.init(mode=Pin.IN, pull=Pin.PULL_UP)
    pin.irq(on_edge(name), trigger=trigger)
    return pin


def make_pins():
    """List of (gp, name, pin). The pin objects stay alive across lightsleep."""
    items = []
    for gp, name in BUTTONS:
        items.append((gp, name, arm(Pin(gp, mode=Pin.IN, pull=Pin.PULL_UP), name, Pin.IRQ_FALLING)))
    gp, name = REED
    items.append((gp, name, arm(
        Pin(gp, mode=Pin.IN, pull=Pin.PULL_UP),
        name,
        Pin.IRQ_FALLING | Pin.IRQ_RISING,
    )))
    return items


def disarm(items):
    for _gp, _name, pin in items:
        pin.irq(handler=None)


def read_levels(items):
    by_gp = {}
    for gp, _name, pin in items:
        by_gp[gp] = pin.value()
    return by_gp


def low_names(values):
    found = []
    for gp, name in BUTTONS + (REED,):
        if values[gp] == 0:
            found.append(name)
    return found


def format_pins(values):
    return "gp14=%d gp26=%d gp20=%d gp21=%d gp7=%d" % (
        values[14], values[26], values[20], values[21], values[7],
    )


def show(epd, n, source):
    buf = bytearray(epd.buf_bytes)
    fb = framebuf.FrameBuffer(buf, epd.width, epd.height, framebuf.MONO_HLSB)
    fb.fill(0xFF)
    fb.rect(8, 8, epd.width - 16, epd.height - 16, 0)
    fb.text("page %d" % n, 40, 200, 0)
    fb.text(source, 40, 220, 0)
    epd.display(buf)


def watch_presses(pins, sleep_ms, ticks_ms, ticks_diff, emit):
    """Print each new low edge for PRESS_MS. No lightsleep, so USB stays up."""
    last = {}
    for gp, _name, pin in pins:
        last[gp] = pin.value()
    t0 = ticks_ms()
    while ticks_diff(ticks_ms(), t0) < PRESS_MS:
        for gp, name, pin in pins:
            level = pin.value()
            if last[gp] != 0 and level == 0:
                emit("press %s" % name)
            last[gp] = level
        sleep_ms(PRESS_POLL_MS)
    emit("press window done")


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
    print("mode press or sleep [press]")
    mode = input().strip().lower()
    if mode in ("", "press", "p"):
        print("press names for %d s. no sleep." % (PRESS_MS // 1000))
        pins = []
        for gp, name in BUTTONS:
            pins.append((gp, name, Pin(gp, mode=Pin.IN, pull=Pin.PULL_UP)))
        watch_presses(pins, time.sleep_ms, time.ticks_ms, time.ticks_diff, print)
        return
    meter_prompt()
    epd = epd75.EPD()
    page = 0
    show(epd, page, "start")
    print("page 0 shown")
    epd.sleep()
    while True:
        pressed["name"] = None
        items = make_pins()
        print("asleep")
        time.sleep_ms(200)
        # Drop an edge from the settle window. It is not a wake source.
        pressed["name"] = None
        machine.lightsleep(SLEEP_MS)
        t0 = time.ticks_ms()
        irq_name = pressed["name"]
        time.sleep_ms(DEBOUNCE_MS)
        values = read_levels(items)
        print("pins %s" % format_pins(values))
        lows = low_names(values)
        disarm(items)
        if not lows:
            if irq_name:
                print("source %s irq_only" % irq_name)
            continue
        source = "+".join(lows)
        page += 1
        epd.init()
        show(epd, page, source)
        dt = time.ticks_diff(time.ticks_ms(), t0)
        print("press_to_page_ms %d" % dt)
        print("source %s" % source)
        epd.sleep()


main()
