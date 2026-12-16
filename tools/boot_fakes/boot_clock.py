# Stand-in for time.sleep_ms. The unix port will not let the gate replace it.

import machine

sleeps = 0


def sleep_ms(ms):
    global sleeps
    sleeps += 1
    machine.tick(ms)
    if sleeps > 80 * (len(machine.refreshes) + 1):
        machine.stop = "spin"
        raise SystemExit
