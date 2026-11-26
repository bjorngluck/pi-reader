# lightsleep, wake on the four buttons and the reed, then show the next page.
# Prints press-to-page-shown ms. That interval starts when lightsleep returns
# on the button edge and ends when the full refresh has released BUSY, so it
# includes panel init. The pin handler only records which pin. ticks_ms()
# there still reads the time sleep began, because the clock is resynced
# after the handler runs.
#
# Buttons, to GND, internal pull-ups: prev GP14, next GP15, menu GP20, back GP21.
# GP15 is also an SPI1 TX pin. It is set back to a pulled-up input before the
# falling-edge wake IRQ is armed, after the panel SPI object exists.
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
    pins = []
    for gp, name in BUTTONS:
        pins.append(arm(Pin(gp, mode=Pin.IN, pull=Pin.PULL_UP), name, Pin.IRQ_FALLING))
    gp, name = REED
    pins.append(arm(
        Pin(gp, mode=Pin.IN, pull=Pin.PULL_UP),
        name,
        Pin.IRQ_FALLING | Pin.IRQ_RISING,
    ))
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
        pressed["name"] = None
        pins = make_pins()
        print("asleep")
        time.sleep_ms(200)
        # Drop an edge from the settle window. The wake edge is the one
        # that makes lightsleep return.
        pressed["name"] = None
        while pressed["name"] is None:
            machine.lightsleep(SLEEP_MS)
        t0 = time.ticks_ms()
        name = pressed["name"]
        disarm(pins)
        page += 1
        epd.init()
        show(epd, page, name)
        dt = time.ticks_diff(time.ticks_ms(), t0)
        print("press_to_page_ms %d" % dt)
        print("source %s" % name)
        epd.sleep()


main()
