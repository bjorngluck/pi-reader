# WLAN stand-in. The station stays down unless a test turns it on.

STA_IF = 0
AP_IF = 1


class WLAN:
    def __init__(self, kind):
        self.kind = kind
        self._active = False
        self._joined = False

    def active(self, flag=None):
        if flag is None:
            return self._active
        self._active = bool(flag)
        return self._active

    def isconnected(self):
        return self._joined

    def status(self):
        return 3 if self._joined else 0

    def connect(self, ssid, password, security=None):
        return None

    def disconnect(self):
        self._joined = False

    def ifconfig(self):
        return ("192.168.4.1", "255.255.255.0", "192.168.4.1", "192.168.4.1")

    def config(self, key=None, **kwargs):
        return 0

    def scan(self):
        return []
