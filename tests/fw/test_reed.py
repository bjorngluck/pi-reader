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


def _load(levels, answer, fire_irq):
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

    def lightsleep(ms):
        machine.slept.append(ms)
        time_mod.tick += 250
        pin = _Pin.made[-1]
        if fire_irq and pin.handler is not None:
            pin.handler(pin)

    def deepsleep(*_args):
        machine.deepslept.append(True)

    machine.lightsleep = lightsleep
    machine.deepsleep = deepsleep
    machine.wake_reason = lambda: 7

    import time as time_mod
    time_mod.tick = 1000
    time_mod.sleeps = []
    if not hasattr(time_mod, "ticks_ms"):
        pass
    time_mod.ticks_ms = lambda: time_mod.tick
    time_mod.ticks_diff = lambda later, earlier: later - earlier

    def sleep_ms(ms):
        time_mod.sleeps.append(ms)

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
    return module, machine, out.getvalue(), time_mod


class ReedBenchTests(unittest.TestCase):
    def test_level_labels_over_the_watch(self):
        levels = []
        for index in range(100):
            if index < 40:
                levels.append(1)
            else:
                levels.append(0)
        _module, machine, text, time_mod = _load(levels, "n", False)
        self.assertEqual(time_mod.sleeps, [200] * 100)
        self.assertEqual(text.count("gp7=1 open"), 40)
        self.assertEqual(text.count("gp7=0 closed"), 60)
        self.assertIn("step 1 done", text)
        self.assertIn("skipped", text)
        self.assertEqual(machine.slept, [])
        self.assertEqual(machine.deepslept, [])
        pin = _Pin.made[0]
        self.assertEqual(pin.number, 7)
        self.assertEqual(pin.pull, _Pin.PULL_UP)

    def test_yes_lightsleeps_on_both_edges(self):
        _module, machine, text, _time_mod = _load([1] * 100 + [0], "y", True)
        self.assertEqual(machine.slept, [3600000])
        self.assertEqual(machine.deepslept, [])
        pin = _Pin.made[0]
        armed = [call for call in pin.irq_calls if call[0] is not None]
        self.assertEqual(len(armed), 1)
        self.assertEqual(armed[0][1], _Pin.IRQ_FALLING | _Pin.IRQ_RISING)
        self.assertEqual(pin.pull, _Pin.PULL_UP)
        self.assertIn("asleep", text)
        self.assertIn("wake reason pin", text)
        self.assertIn("slept ms 250", text)
        self.assertIn("gp7=0 closed", text)
        self.assertIn("machine.wake_reason 7", text)
        self.assertLess(text.find("asleep"), text.find("wake reason pin"))


if __name__ == "__main__":
    unittest.main()
