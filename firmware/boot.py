# Setup when the home network or the reader key is missing. Then the book starts.

try:
    import setup_ap
    setup_ap.run()
except Exception:
    print("setup failed")
