# The radio stays off. A saved network is joined only for a sync or an update.
# The pause only runs with USB in, so a USB flash can interrupt boot.

from machine import Pin
import time
if Pin(6, Pin.IN).value() == 1:
    time.sleep(8)

try:
    import update
    update.boot("/sd", "/")
except Exception:
    pass

try:
    import setup_ap
    setup_ap.run()
except Exception as exc:
    import sys
    sys.print_exception(exc)
    print("setup failed")
