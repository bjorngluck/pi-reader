# Stand-in for time.sleep_ms. The unix port will not let the gate replace it.

import machine

sleeps = 0


def sleep_ms(ms):
    global sleeps
    sleeps += 1
    seen = len(machine.refreshes)
    if (seen < 1 and sleeps > 40) or (seen < 2 and sleeps > 80):
        machine.stop = "spin"
        raise SystemExit
