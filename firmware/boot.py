# The radio stays off. A saved network is joined only for a sync or an update.
# The short pause lets a USB flash interrupt boot.

import time
from machine import Pin
# GP1 high turns the panel on before anything draws.
Pin(1, Pin.OUT, value=1)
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
