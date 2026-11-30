# Labels for the top list. The book loop stays free of the radio.

TOP = ("Continue reading", "Books", "Settings")
REFRESH_MIN = 1
REFRESH_MAX = 99


def settings_rows(joined):
    state = "joined" if joined else "not joined"
    return ("Refresh", "Wi-Fi, " + state, "Sync books", "Check for updates")


def later_line():
    return "Not on this reader yet"


def fetch_books(root="/sd"):
    """Download missing books. The panel says Syncing while that runs."""
    import setup_ap
    import update
    try:
        setup_ap._show(["Syncing"])
    except Exception:
        pass
    try:
        return update.pull_books(root)
    except Exception:
        return ["Sync failed"]


def station_up():
    import link
    return link.mode() == "up"


def offer():
    """Open the confirm screen. The setup radio starts only after house."""
    import setup_ap
    setup_ap.offer()


def check(root="/sd"):
    """Download the Python files from the gateway and restart."""
    import setup_ap
    import update
    try:
        setup_ap._show(["Checking"])
    except Exception:
        pass
    try:
        result = update.run(root)
    except Exception:
        return ["Check failed"]
    if result and result[0] == "Updated":
        try:
            setup_ap._show(["Updated"])
        except Exception:
            pass
        try:
            update.reset()
        except Exception:
            pass
    return result
