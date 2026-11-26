# Four buttons and the cover reed. The pins that are still low after wake
# are the source. The first IRQ name is not. A wake with every pin high
# is ignored, so a released or mis-attributed IRQ does not turn a page.
# next is GP26 (board.PINS). Pin numbers are not stored in this module.

BUTTONS = ("prev", "next", "menu", "back")
# Order is the report order: prev, next, menu, back, then the reed.
SENSE = BUTTONS + ("reed",)
DEBOUNCE_MS = 20


def classify(levels):
    """levels: name -> 0 pressed or cover closed, 1 released. Pull-ups idle high."""
    pressed = [name for name in BUTTONS if levels.get(name) == 0]
    if "back" in pressed and "menu" in pressed:
        return "hold_back_menu"
    if len(pressed) > 1:
        return "chord"
    if len(pressed) == 1:
        return pressed[0]
    if levels.get("reed") == 0:
        return "reed_closed"
    return "idle"


def low_names(levels):
    """Names whose level is 0, in SENSE order."""
    found = []
    for name in SENSE:
        if levels.get(name) == 0:
            found.append(name)
    return found


def read_reason(hw):
    """Debounce, then classify the pins that are held low.

    The IRQ latch is cleared and not used as a button. If nothing is low
    the wake is idle and the caller sleeps again.
    """
    hw.sleep_ms(DEBOUNCE_MS)
    levels = {}
    for name in SENSE:
        levels[name] = hw.pin_value(name)
    hw.take_wake()
    if not low_names(levels):
        return "idle"
    return classify(levels)
