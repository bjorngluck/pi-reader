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
    """Compare the published version. Download and restart only after a yes."""
    import network
    import setup_ap
    import tlsclient
    import update
    import version

    def up():
        return network.WLAN(network.STA_IF).isconnected()

    def connect(ssid, password):
        setup_ap.start_saved(ssid, password)
        if setup_ap.wait_saved(20):
            return ""
        return "Wi-Fi is not up yet"

    def clock():
        if not update._set_clock():
            raise OSError("clock")

    def fetch(gateway, device, mac):
        return tlsclient.tls_get(gateway, update.PATH, {
            "X-Device": device,
            "X-Signature": mac,
        })

    def show(lines):
        try:
            setup_ap._show(lines)
        except Exception:
            pass

    def quiet():
        try:
            setup_ap.radio_off()
        except Exception:
            pass

    show(["Checking"])
    try:
        verdict = update.lines(
            root, up, connect, clock, fetch,
            version=version.VERSION, details=True)
    except Exception:
        quiet()
        return ["Check failed"]
    text = verdict[0] if isinstance(verdict, tuple) else verdict
    if not text:
        quiet()
        return ["Check failed"]
    if text[0] == "Up to date":
        line = "Current version %s" % version.VERSION
        show([line])
        quiet()
        return [line]
    if text[0] == "Update found":
        found = text[1] if len(text) > 1 else ""
        question = "New version %s available, update?" % found
        show([
            question,
            "",
            "Press home to update",
            "",
            "Press menu to read",
        ])
        try:
            yes = setup_ap._wait_choice() == "setup"
        except Exception:
            yes = False
        if not yes:
            quiet()
            return [question]
        try:
            result = update.run(root)
        except Exception:
            quiet()
            return ["Check failed"]
        if result and result[0] == "Updated":
            show(["Updated"])
            try:
                update.reset()
            except Exception:
                pass
        return result
    show(text)
    quiet()
    return text
