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
errors = []
for name in names:
    try:
        __import__(name)
    except Exception as exc:
        errors.append("%s: %s: %s" % (name, type(exc).__name__, exc))
try:
    import tlsclient
    first = tlsclient.reserve()
    second = tlsclient.reserve()
    if first is not second:
        errors.append("tlsclient.reserve: RuntimeError: stash")
except Exception as exc:
    errors.append("tlsclient.reserve: %s: %s" % (type(exc).__name__, exc))
err = "\n".join(errors)
if err and "invalid micropython decorator" in err:
    err = (
        err
        + "\n@micropython.viper is rejected while the module compiles, "
        + "before try/except ImportError runs. This unix port has no native "
        + "emitter for the host CPU. mpy-cross -march=armv7emsp compiles the "
        + "same file for the Pico."
    )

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
