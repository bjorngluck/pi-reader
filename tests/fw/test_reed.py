"""Reed bench: closed is level 0, and wake uses lightsleep on both edges."""
import builtins
import io
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(ROOT, "bench", "pico", "05_reed.py")


def _source():
    with open(SCRIPT, encoding="utf-8") as handle:
        text = handle.read()
    stripped = text.rstrip() + "\n"
    call = stripped.rfind("\nmain()\n")
    if call < 0:
        raise AssertionError("script does not end by calling main()")
    return stripped[:call] + "\n"


class _Pin:
    IN = 1
    PULL_UP = 2
    IRQ_FALLING = 4
    IRQ_RISING = 8
    made = []

    def __init__(self, number, mode=None, pull=None):
        self.number = number
        self.mode = mode
        self.pull = pull
        self.level = 1
        self.handler = None
        self.trigger = None
        self.irq_calls = []
        _Pin.made.append(self)

    def init(self, mode=None, pull=None):
        self.mode = mode
        self.pull = pull

    def value(self):
        return self.level

    def irq(self, handler=None, trigger=None):
        self.handler = handler
        self.trigger = trigger
        self.irq_calls.append((handler, trigger))


def _load(levels, answer, mode):
    """mode: skip (no sleep), early (lightsleep returns in 1 ms), edge (poll sees 0)."""
    _Pin.made = []
    queue = list(levels)

    class Pin(_Pin):
        def value(self):
            if queue:
                self.level = queue.pop(0)
            return self.level

    machine = types.ModuleType("machine")
    machine.Pin = Pin
    machine.slept = []
    machine.deepslept = []

    import time as time_mod
    saved_time = (
        getattr(time_mod, "ticks_ms", None),
        getattr(time_mod, "ticks_diff", None),
        getattr(time_mod, "sleep_ms", None),
        getattr(time_mod, "tick", None),
        getattr(time_mod, "sleeps", None),
        getattr(time_mod, "polls", None),
    )
    time_mod.tick = 1000
    time_mod.sleeps = []
    time_mod.polls = 0
    time_mod.ticks_ms = lambda: time_mod.tick
    time_mod.ticks_diff = lambda later, earlier: later - earlier

    def lightsleep(ms):
        machine.slept.append(ms)
        if mode == "full":
            time_mod.tick += ms
            pin = _Pin.made[-1]
            if pin.handler is not None:
                pin.handler(pin)
                pin.level = 0 if pin.level else 1
        else:
            # Immediate return. Do not run the pin handler.
            time_mod.tick += 1

    def sleep_ms(ms):
        time_mod.sleeps.append(ms)
        time_mod.tick += ms
        if mode == "edge" and ms == 50:
            time_mod.polls += 1
            if time_mod.polls == 3 and _Pin.made:
                _Pin.made[-1].level = 0

    def deepsleep(*_args):
        machine.deepslept.append(True)

    machine.lightsleep = lightsleep
    machine.deepsleep = deepsleep
    machine.wake_reason = lambda: 7
    time_mod.sleep_ms = sleep_ms

    saved_machine = sys.modules.get("machine")
    sys.modules["machine"] = machine
    real_input = builtins.input
    answers = [answer]

    def fake_input(prompt=""):
        return answers.pop(0)

    builtins.input = fake_input
    out = io.StringIO()
    previous = sys.stdout
    sys.stdout = out
    try:
        module = types.ModuleType("reed05")
        exec(compile(_source(), SCRIPT, "exec"), module.__dict__)
        module.main()
    finally:
        sys.stdout = previous
        builtins.input = real_input
        if saved_machine is None:
            sys.modules.pop("machine", None)
        else:
            sys.modules["machine"] = saved_machine
        (
            time_mod.ticks_ms,
            time_mod.ticks_diff,
            time_mod.sleep_ms,
            time_mod.tick,
            time_mod.sleeps,
            time_mod.polls,
        ) = saved_time
        if time_mod.ticks_ms is None:
            del time_mod.ticks_ms
        if time_mod.ticks_diff is None:
            del time_mod.ticks_diff
        if time_mod.sleep_ms is None:
            del time_mod.sleep_ms
    return module, machine, out.getvalue()


class ReedBenchTests(unittest.TestCase):
    def test_level_labels_over_the_watch(self):
        levels = []
        for index in range(100):
            if index < 40:
                levels.append(1)
            else:
                levels.append(0)
        _module, machine, text = _load(levels, "n", "skip")
        self.assertEqual(text.count("\ngp7="), 100)
        self.assertEqual(text.count("gp7=1 open"), 40)
        self.assertEqual(text.count("gp7=0 closed"), 60)
        self.assertIn("step 1 done", text)
        self.assertIn("skipped", text)
        self.assertEqual(machine.slept, [])
        self.assertEqual(machine.deepslept, [])
        pin = _Pin.made[0]
        self.assertEqual(pin.number, 7)
        self.assertEqual(pin.pull, _Pin.PULL_UP)

    def test_immediate_lightsleep_is_not_a_pin_wake(self):
        _module, machine, text = _load([1] * 100, "y", "early")
        self.assertEqual(machine.slept, [30000])
        self.assertEqual(machine.deepslept, [])
        pin = _Pin.made[0]
        armed = [call for call in pin.irq_calls if call[0] is not None]
        self.assertEqual(armed, [(armed[0][0], _Pin.IRQ_FALLING)])
        self.assertIn("armed edge falling", text)
        self.assertIn("lightsleep returned in 1 ms without a pin edge.", text)
        self.assertIn("polling every 50 ms.", text)
        self.assertIn("wake reason timeout", text)
        self.assertNotIn("wake reason pin", text)
        slept = [line for line in text.splitlines() if line.startswith("slept ms ")]
        self.assertEqual(len(slept), 1)
        self.assertGreaterEqual(int(slept[0].split()[-1]), 30000)
        self.assertLess(text.find("asleep"), text.find("wake reason timeout"))

    def test_poll_reports_a_real_edge(self):
        _module, machine, text = _load([1] * 100, "y", "edge")
        self.assertEqual(machine.slept, [30000])
        self.assertEqual(machine.deepslept, [])
        self.assertIn("wake reason pin", text)
        self.assertNotIn("wake reason timeout", text)
        self.assertIn("gp7=0 closed", text)
        slept = [line for line in text.splitlines() if line.startswith("slept ms ")]
        self.assertEqual(len(slept), 1)
        self.assertLess(int(slept[0].split()[-1]), 30000)

    def test_app_ignores_an_immediate_lightsleep(self):
        sys.path.insert(0, os.path.join(ROOT, "app"))
        import board
        import time
        saved_time = (
            getattr(time, "ticks_ms", None),
            getattr(time, "ticks_diff", None),
            getattr(time, "sleep_ms", None),
        )
        tick = {"n": 0}
        polls = []
        calls = []

        def ticks_ms():
            return tick["n"]

        def sleep_ms(ms):
            polls.append(ms)
            tick["n"] += ms
            if len(polls) == 2:
                hw._pins["next"].level = 0

        time.ticks_ms = ticks_ms
        time.ticks_diff = lambda later, earlier: later - earlier
        time.sleep_ms = sleep_ms

        class Pin:
            IN = 1
            PULL_UP = 2
            IRQ_FALLING = 4
            IRQ_RISING = 8

            def __init__(self, level):
                self.level = level
                self.trigger = None
                self.handler = None

            def init(self, mode=None, pull=None):
                self.mode = mode
                self.pull = pull

            def value(self):
                return self.level

            def irq(self, handler=None, trigger=None):
                self.handler = handler
                if trigger is not None:
                    self.trigger = trigger

        machine = types.ModuleType("machine")
        machine.Pin = Pin
        class Mem(dict):
            def __setitem__(self, key, value):
                dict.__setitem__(self, key, value & 0xFFFFFFFF)

        machine.mem32 = Mem()
        machine.lightsleep = lambda *args: calls.append(args) or tick.__setitem__("n", tick["n"] + 1)
        machine.deepsleep = lambda *_args: (_ for _ in ()).throw(AssertionError("deepsleep"))
        saved_machine = sys.modules.get("machine")
        sys.modules["machine"] = machine
        out = io.StringIO()
        previous = sys.stdout
        sys.stdout = out
        try:
            hw = board.PicoHardware()
            hw._pins = {}
            for name in board.WAKE_NAMES:
                level = 0 if name == "usb_present" else 1
                hw._pins[name] = Pin(level)
            hw._ensure = lambda: None
            hw.arm_and_sleep(200)
            self.assertEqual(calls, [()])
            self.assertNotIn("deepsleep", out.getvalue())
            self.assertEqual(polls, [50, 50])
            self.assertLess(tick["n"], 200)
            self.assertEqual(hw._pins["next"].level, 0)
            self.assertEqual(hw._pins["next"].trigger, Pin.IRQ_FALLING)
            self.assertEqual(hw._pins["reed"].trigger, Pin.IRQ_FALLING)
            self.assertEqual(hw._pins["usb_present"].trigger, Pin.IRQ_RISING)
            self.assertIn("without a pin edge", out.getvalue())
            self.assertIsNone(hw._pins["next"].handler)
        finally:
            sys.stdout = previous
            if saved_machine is None:
                sys.modules.pop("machine", None)
            else:
                sys.modules["machine"] = saved_machine
            time.ticks_ms, time.ticks_diff, time.sleep_ms = saved_time
            if time.ticks_ms is None:
                del time.ticks_ms
            if time.ticks_diff is None:
                del time.ticks_diff
            if time.sleep_ms is None:
                del time.sleep_ms


if __name__ == "__main__":
    unittest.main()
