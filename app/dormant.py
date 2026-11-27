# Wake RP2350 from the MicroPython 1.29 dormant sleep.
#
# machine.lightsleep() with no arguments calls xosc_dormant()
# (micropython v1.29.0 ports/rp2/modmachine.c). The only GPIO that file
# enables is CYW43_PIN_WL_HOST_WAKE. machine.deepsleep() is that call plus
# a reset, so a caller that must keep running uses lightsleep().
#
# pico-sdk gpio_set_dormant_irq_enabled (hardware_gpio/gpio.c) writes the
# dormant_wake enable, after clearing the raw edge in INTR. Damien George's
# lightsleep note (pull 8832) says a raw register write is how a GPIO leaves
# that sleep. No custom firmware.
#
# RP2350 datasheet, IO bank table: base 0x40028000, INTR0 at 0x230,
# DORMANT_WAKE_INTE0 at 0x2d8. Eight GPIOs per register, four bits each,
# low to high: level low, level high, edge fall, edge rise.
# The set and clear aliases are the address with 0x2000 or 0x3000.
# Pad pull-ups live in PADS_BANK0 and are not cleared by xosc_dormant.

IO_BANK0 = 0x40028000
INTR0 = IO_BANK0 + 0x230
DORMANT_INTE0 = IO_BANK0 + 0x2D8
ALIAS_SET = 0x2000
ALIAS_CLR = 0x3000
EDGE_FALL = 0x4
EDGE_RISE = 0x8


def wake_event(level):
    """Edge that leaves the current level. High arms a fall, low arms a rise."""
    if level:
        return EDGE_FALL
    return EDGE_RISE


def arm(pin_levels, mem):
    """pin_levels is (gpio, level) pairs. level 1 is the pull-up idle."""
    for gpio, level in pin_levels:
        index = gpio // 8
        shift = (gpio % 8) * 4
        mem[INTR0 + 4 * index] = (EDGE_FALL | EDGE_RISE) << shift
        mem[DORMANT_INTE0 + 4 * index + ALIAS_CLR] = 0xF << shift
        mem[DORMANT_INTE0 + 4 * index + ALIAS_SET] = wake_event(level) << shift


def disarm(gpios, mem):
    for gpio in gpios:
        index = gpio // 8
        shift = (gpio % 8) * 4
        mem[DORMANT_INTE0 + 4 * index + ALIAS_CLR] = 0xF << shift
        mem[INTR0 + 4 * index] = (EDGE_FALL | EDGE_RISE) << shift
