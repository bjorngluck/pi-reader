# Four buttons and the cover reed. Levels are sampled at wake.
# A short press that has already been released is reported by the wake latch.

BUTTONS = ("prev", "next", "menu", "back")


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


def read_reason(hw):
    levels = {}
    for name in BUTTONS + ("reed",):
        levels[name] = hw.pin_value(name)
    reason = classify(levels)
    latched = hw.take_wake()
    if reason == "idle" and latched:
        return latched
    return reason
