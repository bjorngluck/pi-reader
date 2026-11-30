# Join the saved network when one is stored. Otherwise wait for a button.
# The short pause lets a USB flash interrupt before the radio starts.

import time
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
