# Run under the MicroPython unix port. Imports one firmware tree with hw_fakes.
# argv: fakes_dir firmware_dir result_path

import sys

fakes, firm, outp = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, fakes)
sys.path.insert(0, firm)

names = (
    "tlsclient",
    "update",
    "setup_ap",
    "home",
    "link",
    "epd",
    "sdcard",
    "main",
)
err = ""
try:
    for name in names:
        __import__(name)
    import tlsclient
    first = tlsclient.reserve()
    second = tlsclient.reserve()
    if first is not second:
        raise RuntimeError("stash")
except Exception as exc:
    err = "%s: %s" % (type(exc).__name__, exc)

handle = open(outp, "w")
try:
    if err:
        handle.write("fail\n%s\n" % err)
    else:
        handle.write("ok\n")
finally:
    handle.close()
if err:
    sys.exit(1)
