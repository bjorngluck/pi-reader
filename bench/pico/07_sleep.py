# No-USB sleep current. Do not copy this file to main.py.
# A deepsleep resets into main.py, so this script would not blink again.
# machine.lightsleep() with no arguments is the dormant path in
# MicroPython 1.29 ports/rp2/modmachine.c (xosc_dormant). That path enables
# only CYW43_PIN_WL_HOST_WAKE. Reed GP7 and the four buttons are armed
# below, but the port does not use those IRQs to leave dormant.
#
# Current, meter in series on the cell side, USB unplugged:
# A. During the 3 blinks: CPU and LED are on. Not the sleep number.
# B. After the panel sleep command, before dormant: panel is down, CPU still runs.
# C. While dormant: the idle current to write in docs/bench.md.
#    The architecture notes of about 1 mA and about 5 mA are averages for
#    runtime, not this dormant reading.
# If the pins do not wake the chip, power-cycle it.
#
# Copy epd75.py and this file as sleep07.py. Do not install it as main.py.
# In the REPL: Ctrl-D, import sleep07. Unplug USB during the 5 s pause.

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
REED = 7
HELD = []


def blink(count, sleep_ms, led):
    for _ in range(count):
        led.value(1)
        sleep_ms(150)
        led.value(0)
        sleep_ms(150)


def arm():
    """Keep the pin objects alive. Dormant wake still ignores them on 1.29."""
    del HELD[:]
    for gp, _name in BUTTONS:
        pin = Pin(gp, Pin.IN, Pin.PULL_UP)
        pin.irq(lambda _pin: None, trigger=Pin.IRQ_FALLING)
        HELD.append(pin)
    pin = Pin(REED, Pin.IN, Pin.PULL_UP)
    pin.irq(lambda _pin: None, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
    HELD.append(pin)


def cycle(epd, led, sleep_ms, dormant):
    blink(3, sleep_ms, led)
    epd.sleep()
    arm()
    print("current A: 3 blinks, CPU on, ignore.")
    print("current B: panel asleep, CPU still on.")
    print("current C: dormant idle, record this one.")
    print("unplug usb. dormant in 5 s.")
    sleep_ms(5000)
    dormant()
    print("wake")
    blink(5, sleep_ms, led)


def main():
    led = Pin("LED", Pin.OUT)
    epd = epd75.EPD()
    while True:
        cycle(epd, led, time.sleep_ms, machine.lightsleep)


main()
