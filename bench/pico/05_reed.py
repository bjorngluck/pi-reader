# Reed on GP7. No panel.
#
# Step 1 prints the raw level every 200 ms for 20 s.
# Step 2 asks y/n, then arms a pin wake and lightsleeps.
# lightsleep, not deepsleep, so the USB REPL is still there after wake.
#
# The reed's other lead is GND. Internal pull-up. Level 0 is closed
# (magnet holding the contacts to ground). Level 1 is open.
#
# MicroPython 1.29 ports/rp2/modmachine.c mp_machine_lightsleep:
# a timeout argument is __wfi() plus a timer alarm. The only
# gpio_set_dormant_irq_enabled call is CYW43_PIN_WL_HOST_WAKE, and only
# when lightsleep() has no arguments (xosc_dormant). With USB mounted,
# tud_mounted() leaves the USB clock in sleep_en, and USBCTRL_IRQ returns
# from WFI at once. cyw43_poll_is_pending() returns before sleeping at all.
# Copy this file to the board as reed05.py, then: Ctrl-D, import reed05.

import time
from machine import Pin
import machine

GP = 7
SAMPLE_MS = 200
WATCH_MS = 20000
SLEEP_MS = 30000
POLL_MS = 50
# A return this fast is USB or the CYW43 poll, not the reed.
EARLY_MS = 50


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


def opposite_trigger(level):
    """Edge that leaves the level we just read. A held level is not a wake."""
    if level == 0:
        return Pin.IRQ_RISING
    return Pin.IRQ_FALLING


def arm_and_sleep(pin):
    """Wait for a real edge, or SLEEP_MS. Returns (reason, ms, level).

    reason is "pin" only when the level changes or the opposite-edge IRQ
    runs. An immediate lightsleep return is not a pin wake.
    """
    pin.init(mode=Pin.IN, pull=Pin.PULL_UP)
    level0 = pin.value()
    hit = {"edge": False}

    def handler(_pin):
        hit["edge"] = True

    # Drop a latched IRQ from before this wait, then arm one edge.
    pin.irq(handler=None)
    pin.irq(handler, trigger=opposite_trigger(level0))
    if level0 == 0:
        print("armed edge rising")
    else:
        print("armed edge falling")
    t0 = time.ticks_ms()
    use_poll = False
    while time.ticks_diff(time.ticks_ms(), t0) < SLEEP_MS:
        if use_poll:
            time.sleep_ms(POLL_MS)
        else:
            remain = SLEEP_MS - time.ticks_diff(time.ticks_ms(), t0)
            if remain <= 1:
                break
            before = time.ticks_ms()
            machine.lightsleep(remain)
            slept = time.ticks_diff(time.ticks_ms(), before)
            level = pin.value()
            if hit["edge"] or level != level0:
                pin.irq(handler=None)
                return "pin", time.ticks_diff(time.ticks_ms(), t0), level
            if slept < EARLY_MS:
                use_poll = True
                print("lightsleep returned in %d ms without a pin edge." % slept)
                print("rp2 lightsleep cannot wake on gpio while usb is attached. polling every %d ms." % POLL_MS)
                continue
        level = pin.value()
        if hit["edge"] or level != level0:
            pin.irq(handler=None)
            return "pin", time.ticks_diff(time.ticks_ms(), t0), level
    pin.irq(handler=None)
    return "timeout", time.ticks_diff(time.ticks_ms(), t0), pin.value()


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
