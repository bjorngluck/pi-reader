# Read-only radio state for the corner mark. The book does not join or start a radio.


def mode():
    """'ap' while the setup radio is up, 'up' when the station is on a network."""
    try:
        import network
    except ImportError:
        return ""
    try:
        ap = network.WLAN(network.AP_IF)
        if ap.active():
            return "ap"
    except Exception:
        pass
    try:
        sta = network.WLAN(network.STA_IF)
        if not sta.active():
            return ""
        if sta.isconnected():
            return "up"
        if sta.status() in (1, 2, 3):
            return "up"
    except Exception:
        pass
    return ""
