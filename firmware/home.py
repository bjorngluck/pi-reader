# Labels for the top list. The book loop stays free of the radio.

TOP = ("Continue reading", "Books", "Settings")
REFRESH_MIN = 1
REFRESH_MAX = 99


def settings_rows(saved):
    state = "saved" if saved else "not set"
    return ("Refresh", "Wi-Fi, " + state, "Sync books", "Check for updates")


def later_line():
    return "Not on this reader yet"


def fetch_books(root="/sd"):
    """Download missing books. The panel names each file and fills a bar."""
    import setup_ap
    import update
    held = [None]

    def show(lines):
        try:
            setup_ap.show_lines(lines, held)
        except Exception:
            pass

    show(["Syncing"])
    try:
        return update.pull_books(root, show)
    except Exception:
        return ["Sync failed"]


def station_saved(root="/sd"):
    """True when a network is stored. The radio can still be off."""
    import setup_ap
    slash = "" if str(root).endswith("/") else "/"
    wifi = setup_ap._read_json(root + slash + "wifi.json")
    config = setup_ap._read_json(root + slash + "config.json")
    return setup_ap.wifi_credentials(wifi, config) is not None


def offer():
    """Open the confirm screen. The setup radio starts only after house."""
    import setup_ap
    setup_ap.offer()


def check(root="/sd"):
    """Download the Python files from the gateway and restart."""
    import setup_ap
    import update
    try:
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
    finally:
        setup_ap._panel_off()
