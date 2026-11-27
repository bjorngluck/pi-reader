# No-USB dormant current. Do not copy this file to main.py.
# Copy app/dormant.py, epd75.py, and this file as sleep07.py.
# In the REPL: Ctrl-D, import sleep07. Unplug USB during the 5 s pause.
#
# The deepsleep helper in MicroPython 1.29 resets after the sleep, so this
# file would not blink again. lightsleep() with no arguments is xosc_dormant
# (ports/rp2/modmachine.c). dormant.py sets IO_BANK0 DORMANT_WAKE_INTE so
# reed GP7 and next GP26 (and the other three buttons) can leave that sleep.
# Pull-ups are pad bits. xosc_dormant does not clear them.
#
# Each real wake adds one to wake_count.txt, blinks the LED 5 times, then
# sleeps again. Power-cycle and replug to read the file. A dormant sleep
# does not wake because USB was plugged back in.
#
# Meter, in series on the cell lead, USB unplugged:
# A. During the 3 blinks: CPU and LED are on. Not the sleep number.
# B. After the panel sleep command, before dormant: panel is down, CPU still
#    runs. 2026-11-27, USB tester: about 11 mA at 5.09 V.
# C. While dormant: switch the meter to uA and record docs/bench.md.
#    The CYW43 stays powered. This can be more than a bare RP2350.
#    The 1 mA and 5 mA architecture figures are runtime averages.

import time
from machine import Pin
import machine

import dormant
import epd75

BUTTONS = (
    (14, "prev"),
    (26, "next"),
    (20, "menu"),
    (21, "back"),
)
REED = 7
COUNT = "wake_count.txt"
HELD = []


def blink(count, sleep_ms, led):
    for _ in range(count):
        led.value(1)
        sleep_ms(150)
        led.value(0)
        sleep_ms(150)


def hold_pins():
    """Pull-ups on the reed and the four buttons. Objects stay referenced."""
    del HELD[:]
    for gp, _name in ((REED, "reed"),) + BUTTONS:
        HELD.append((gp, Pin(gp, Pin.IN, Pin.PULL_UP)))
    return HELD


def load_count(read_text):
    try:
        return int(read_text().strip() or "0")
    except (OSError, ValueError):
        return 0


def enter_dormant(items, mem, lightsleep, ticks_ms, ticks_diff, emit):
    """Arm the edge that leaves the current level, then xosc dormant.

    Returns False when the call comes back in under 50 ms with no level
    change. That is cyw43_poll_is_pending(), or a stale event, not a press.
    """
    levels = [(gp, pin.value()) for gp, pin in items]
    dormant.arm(levels, mem)
    before = ticks_ms()
    lightsleep()
    slept = ticks_diff(ticks_ms(), before)
    now = [(gp, pin.value()) for gp, pin in items]
    dormant.disarm([gp for gp, _level in levels], mem)
    if slept < 50 and now == levels:
        emit("dormant returned in %d ms without a pin edge." % slept)
        return False
    return True


def cycle(epd, led, sleep_ms, enter, load, store):
    blink(3, sleep_ms, led)
    epd.sleep()
    hold_pins()
    print("current A: 3 blinks, CPU on, ignore.")
    print("current B: panel asleep, CPU on. bench saw about 11 mA at 5.09 V.")
    print("current C: dormant. meter in uA, in series on the cell lead.")
    print("unplug usb. dormant in 5 s.")
    print("wake: reed GP7 or next GP26. pull-up stays in dormant.")
    sleep_ms(5000)
    if not enter():
        print("still awake")
        return 0
    count = load() + 1
    store(count)
    print("wake %d" % count)
    blink(5, sleep_ms, led)
    return count


def _read_file():
    handle = open(COUNT)
    try:
        return handle.read()
    finally:
        handle.close()


def _write_file(count):
    handle = open(COUNT, "w")
    try:
        handle.write("%d\n" % count)
    finally:
        handle.close()


def main():
    led = Pin("LED", Pin.OUT)
    epd = epd75.EPD()
    while True:
        def enter():
            return enter_dormant(
                HELD, machine.mem32, machine.lightsleep,
                time.ticks_ms, time.ticks_diff, print,
            )

        cycle(epd, led, time.sleep_ms, enter, lambda: load_count(_read_file), _write_file)


main()
