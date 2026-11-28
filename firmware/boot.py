# Setup when the home network or the reader key is missing. Then the book starts.
# The short pause lets a USB flash interrupt before the access point opens.

import time
time.sleep(8)

try:
    import setup_ap
    setup_ap.run()
except Exception as exc:
    import sys
    sys.print_exception(exc)
    print("setup failed")
