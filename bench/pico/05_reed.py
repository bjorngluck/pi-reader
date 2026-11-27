# Reed on GP7. No panel.
#
# Step 1 prints the raw level every 200 ms for 20 s.
# Step 2 asks y/n, then arms a pin wake and lightsleeps.
# lightsleep, not deepsleep, so the USB REPL is still there after wake.
#
# The reed's other lead is GND. Internal pull-up. Level 0 is closed
# (magnet holding the contacts to ground). Level 1 is open.
#
# A no-argument lightsleep on this port does not arm GPIO wakes.
# A timed lightsleep still returns on an edge. Copy this file to the
# board as reed05.py, then in the REPL: Ctrl-D, import reed05.

import time
from machine import Pin
import machine

GP = 7
SAMPLE_MS = 200
WATCH_MS = 20000
# Same one-hour cap as the button bench. An edge returns sooner.
SLEEP_MS = 3600000


def label(level):
    """0 is the reed closed to ground. 1 is the pull-up, reed open."""
    if level == 0:
        return "closed"
    if level == 1:
        return "open"
    return "other"


def watch(pin, sleep_ms, emit):
    samples = WATCH_MS // SAMPLE_MS
    for _ in range(samples):
        level = pin.value()
        emit("gp7=%d %s" % (level, label(level)))
        sleep_ms(SAMPLE_MS)


def arm_and_sleep(pin):
    """Both edges, matching the cover wake in app/board.py. Returns (reason, ms, level)."""
    hit = {"edge": False}

    def handler(_pin):
        hit["edge"] = True

    pin.init(mode=Pin.IN, pull=Pin.PULL_UP)
    pin.irq(handler, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
    t0 = time.ticks_ms()
    machine.lightsleep(SLEEP_MS)
    ms = time.ticks_diff(time.ticks_ms(), t0)
    pin.irq(handler=None)
    if hit["edge"]:
        reason = "pin"
    else:
        reason = "timeout"
    return reason, ms, pin.value()


def main():
    pin = Pin(GP, Pin.IN, Pin.PULL_UP)
    print("step 1 gp7 every %d ms for %d s" % (SAMPLE_MS, WATCH_MS // 1000))
    print("closed is 0 (reed to ground). open is 1 (pull-up).")
    watch(pin, time.sleep_ms, print)
    print("step 1 done")
    print("Arm GP7 wake and lightsleep? [y/n]")
    answer = input().strip().lower()
    if answer not in ("y", "yes"):
        print("skipped")
        return
    print("asleep")
    reason, ms, level = arm_and_sleep(pin)
    print("wake reason %s" % reason)
    print("slept ms %d" % ms)
    print("gp7=%d %s" % (level, label(level)))
    if hasattr(machine, "wake_reason"):
        print("machine.wake_reason %s" % machine.wake_reason())


main()
