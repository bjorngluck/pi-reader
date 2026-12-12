# Read-only radio state for the corner mark. The book does not join or start a radio.


def mode():
    """'ap' while the setup radio is up, 'up' when joined, 'wait' while connect() is retrying.

    'send' while the daily post owns the station. That path does not touch the radio.
    """
    try:
        import home
        if home.sending():
            return "send"
    except Exception:
        pass
    try:
        import network
    except ImportError:
        return ""
    try:
        sta = network.WLAN(network.STA_IF)
        if sta.active():
            status = sta.status()
            if sta.isconnected() or status in (2, 3):
                return "up"
            if status in (0, 1):
                return "wait"
            if status < 0:
                return "down"
            return ""
    except Exception:
        pass
    try:
        ap_if = getattr(network.WLAN, "IF_AP", None)
        if ap_if is None:
            ap_if = network.AP_IF
        ap = network.WLAN(ap_if)
        if ap.active():
            return "ap"
    except Exception:
        pass
    return ""
