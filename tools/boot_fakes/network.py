# WLAN stand-in for the boot gate. The station stays down.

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
        return 0

    def connect(self, ssid, password, security=None):
        return None

    def disconnect(self):
        self._joined = False

    def config(self, *args, **kwargs):
        return None

    def scan(self):
        return []

    def deinit(self):
        self._active = False

    def ifconfig(self, *args):
        return ("0.0.0.0", "0.0.0.0", "0.0.0.0", "0.0.0.0")
