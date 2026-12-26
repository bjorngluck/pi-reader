"""Busy waits time out, and every refresh ends in deep sleep."""
import io
import os
import sys
import time
import types
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "firmware"))

machine = types.ModuleType("machine")
machine.Pin = object
machine.SPI = object
sys.modules["machine"] = machine

import epd
import main

PAGE = epd.BUF_BYTES


class _Pin:
    def __init__(self, level=1, log=None, name=""):
        self.level = level
        self.log = log
        self.name = name

    def value(self, level=None):
        if level is None:
            return self.level
        self.level = level
        if self.log is not None:
            self.log.append((self.name, level))

    def init(self, mode=None, value=None):
        if value is not None:
            self.value(value)


class _Busy:
    def __init__(self, low):
        self.low = low

    def value(self):
        return 0 if self.low else 1


class _Panel:
    """Real driver methods, with the wires recorded."""

    def __init__(self, low=False):
        self.width = epd.WIDTH
        self.height = epd.HEIGHT
        self.row_bytes = epd.ROW_BYTES
        self.buf_bytes = epd.BUF_BYTES
        self.partial_on = False
        self.alive = False
        self.asleep = True
        self.needs_full = False
        self.fresh = False
        self.spi = None
        self.pwr = None
        self.busy = _Busy(low)
        self.rst = _Pin(1)
        self.commands = []
        for name in (
            "reset", "init", "init_part", "refresh", "_wait_ready", "_wait_busy",
            "_rows", "display", "display_epbk", "display_partial", "sleep",
            "power_on", "power_off", "_lines_low", "_drive_low", "_spi_on",
            "_busy_in", "_fail_closed",
        ):
            setattr(self, name, getattr(epd.EPD, name).__get__(self))

    def send_command(self, command):
        self.commands.append(("c", command))

    def send_data(self, data):
        self.commands.append(("d", data))

    def send_bytes(self, buf):
        self.commands.append(("b", len(buf)))


class _Clock:
    def __init__(self):
        self.t = 0
        self.real = (
            getattr(epd.time, "ticks_ms", None),
            getattr(epd.time, "ticks_diff", None),
            getattr(epd.time, "sleep_ms", None),
        )
        epd.time.ticks_ms = lambda: self.t
        epd.time.ticks_diff = lambda a, b: a - b

        def sleep_ms(ms):
            self.t += ms

        epd.time.sleep_ms = sleep_ms

    def close(self):
        ticks, diff, sleep = self.real
        if ticks is None:
            del epd.time.ticks_ms
        else:
            epd.time.ticks_ms = ticks
        if diff is None:
            del epd.time.ticks_diff
        else:
            epd.time.ticks_diff = diff
        if sleep is None:
            del epd.time.sleep_ms
        else:
            epd.time.sleep_ms = sleep


def _tail(commands):
    return commands[-2:]


class BusyWaitTests(unittest.TestCase):
    def setUp(self):
        self.clock = _Clock()
        self._pin = epd.Pin

        class Pins:
            IN = 0
            OUT = 1
            PULL_UP = 1
            PULL_DOWN = 2

        epd.Pin = Pins

    def tearDown(self):
        epd.Pin = self._pin
        self.clock.close()

    def test_a_ready_panel_does_not_poll(self):
        panel = _Panel(False)
        self.assertTrue(epd.EPD._wait_busy(panel, epd.BUSY_READY_MS))
        self.assertEqual(panel.commands, [])
        self.assertLess(self.clock.t, 100)

    def test_stuck_busy_raises_within_the_timeout_and_still_sleeps(self):
        panel = _Panel(True)
        started = self.clock.t
        with self.assertRaises(OSError) as caught:
            epd.EPD._wait_ready(panel)
        self.assertEqual(str(caught.exception), "busy timeout")
        waited = self.clock.t - started
        self.assertGreaterEqual(waited, epd.BUSY_READY_MS)
        self.assertLessEqual(waited, epd.BUSY_READY_MS)
        self.assertIn(("c", 0x71), panel.commands)

        started = self.clock.t
        with self.assertRaises(OSError) as caught:
            epd.EPD.refresh(panel)
        self.assertEqual(str(caught.exception), "busy timeout")
        waited = self.clock.t - started
        self.assertGreaterEqual(waited, epd.BUSY_REFRESH_MS)
        self.assertLessEqual(waited, epd.BUSY_REFRESH_MS + 100)

        panel.partial_on = True
        started = self.clock.t
        epd.EPD.sleep(panel)
        self.assertLessEqual(self.clock.t - started, epd.BUSY_READY_MS)
        self.assertEqual(_tail(panel.commands), [("c", 0x07), ("d", 0xA5)])
        self.assertFalse(panel.partial_on)

    def test_power_on_timeout_retries_once_then_cuts_the_rail(self):
        panel = _Panel(True)
        tries = []

        def init():
            tries.append("init")
            raise OSError("busy timeout")

        panel.init = init
        started = self.clock.t
        epd.EPD._open(panel)
        self.assertEqual(tries, ["init", "init"])
        self.assertGreaterEqual(self.clock.t - started, epd.EPD_RECOVER_MS)
        self.assertEqual(panel.commands, [])
        self.assertFalse(panel.rail_on)
        self.assertTrue(panel.needs_full)

    def test_power_on_waits_then_inits(self):
        panel = _Panel(False)
        panel.pwr = _Pin(1)
        panel.rail_on = False
        panel.asleep = True
        seen = []
        panel._spi_on = lambda: seen.append("spi")
        panel.init = lambda: seen.append("init")
        epd.EPD.power_on(panel)
        self.assertEqual(panel.pwr.level, 0)
        self.assertGreaterEqual(self.clock.t, epd.EPD_ON_MS)
        self.assertEqual(seen, ["spi", "init"])
        self.assertTrue(panel.rail_on)
        self.assertTrue(panel.fresh)
        self.assertTrue(panel.needs_full)

    def test_power_off_drops_pins_before_the_rail(self):
        panel = _Panel(False)
        log = []
        panel.rail_on = True
        panel.asleep = False
        panel.pwr = _Pin(0, log, "pwr")
        panel.dc = _Pin(1, log, "dc")
        panel.cs = _Pin(1, log, "cs")
        panel.rst = _Pin(1, log, "rst")
        panel.clk_pin = _Pin(1, log, "clk")
        panel.din_pin = _Pin(1, log, "din")
        epd.EPD.power_off(panel)
        self.assertEqual(_tail(panel.commands), [("c", 0x07), ("d", 0xA5)])
        self.assertEqual(log[-1], ("pwr", 1))
        self.assertTrue(all(level == 0 for _name, level in log[:-1]))
        self.assertEqual(
            [pin.level for pin in (panel.dc, panel.cs, panel.rst, panel.clk_pin, panel.din_pin)],
            [0, 0, 0, 0, 0],
        )
        self.assertFalse(panel.rail_on)
        self.assertTrue(panel.needs_full)

    def test_busy_has_no_pull_while_the_rail_is_off(self):
        events = []

        class PinLog(_Pin):
            def __init__(self, level, name):
                super().__init__(level, None, name)

            def init(self, mode=None, value=None, pull=None):
                self.pull = pull
                events.append((self.name, "init", pull))
                if value is not None:
                    self.value(value)

            def value(self, level=None):
                if level is None:
                    return self.level
                self.level = level
                events.append((self.name, "value", level))

        class _Spi:
            def write(self, _buf):
                return None

        panel = _Panel(False)
        panel.rail_on = True
        panel.asleep = True
        panel.pwr = PinLog(0, "pwr")
        panel.busy = PinLog(1, "busy")
        panel.rst = PinLog(0, "rst")
        panel.dc = PinLog(0, "dc")
        panel.cs = PinLog(0, "cs")
        panel.clk_pin = PinLog(0, "clk")
        panel.din_pin = PinLog(0, "din")
        epd.EPD.power_off(panel)
        pwr_high = [i for i, ev in enumerate(events) if ev == ("pwr", "value", 1)]
        self.assertTrue(pwr_high)
        busy_off = [
            ev for ev in events[:pwr_high[-1]]
            if ev[0] == "busy" and ev[1] == "init"
        ]
        self.assertTrue(busy_off)
        self.assertIsNone(busy_off[-1][2])
        events.clear()
        panel._spi_on = lambda: setattr(panel, "spi", _Spi())
        epd.EPD.power_on(panel)
        pull_up = [
            i for i, ev in enumerate(events)
            if ev == ("busy", "init", epd.Pin.PULL_UP)
        ]
        rst_high = [
            i for i, ev in enumerate(events)
            if ev == ("rst", "value", 1)
        ]
        self.assertTrue(pull_up)
        self.assertTrue(rst_high)
        self.assertLess(pull_up[0], rst_high[0])

    def test_power_off_after_deep_sleep_sends_nothing(self):
        panel = _Panel(False)
        panel.rail_on = True
        panel.asleep = True
        panel.commands = []
        panel.pwr = _Pin(0)
        epd.EPD.power_off(panel)
        self.assertEqual(panel.commands, [])
        self.assertEqual(panel.pwr.level, 1)
        self.assertTrue(panel.needs_full)

    def test_partial_refuses_until_a_full_refresh(self):
        panel = _Panel(False)
        panel.needs_full = True
        panel.rail_on = True
        panel.alive = True
        with self.assertRaises(OSError) as caught:
            epd.EPD.display_partial(panel, b"\x00", 0, 0, 8, 1)
        self.assertEqual(str(caught.exception), "full refresh required")
        self.assertEqual(panel.commands, [])

    def test_a_dead_panel_is_not_sent_a_frame(self):
        panel = _Panel(False)
        panel.alive = False
        self.assertEqual(epd.EPD.display(panel, bytearray(PAGE)), 0)
        self.assertEqual(epd.EPD.display_epbk(panel, bytearray(PAGE)), 0)
        self.assertEqual(panel.commands, [])


class SleepAfterPaintTests(unittest.TestCase):
    def setUp(self):
        self.clock = _Clock()

    def tearDown(self):
        self.clock.close()

    def test_full_partial_and_no_sd_end_in_deep_sleep(self):
        page = bytearray(PAGE)
        page[0] = 0xA0
        full = _Panel(False)
        main.draw(full, page, 0, "full")
        self.assertNotIn(("c", 0x07), full.commands)
        self.assertFalse(full.partial_on)

        partial = _Panel(False)
        partial.asleep = False
        partial.rail_on = True
        partial.alive = True
        partial.needs_full = False
        main.draw(partial, page, 0, "partial")
        self.assertNotIn(("c", 0x07), partial.commands)
        self.assertTrue(partial.partial_on)

        missing = _Panel(False)
        missing.rail_on = True
        saved = main.mount_sd
        main.mount_sd = lambda: "sd missing"
        try:
            out = io.StringIO()
            with redirect_stdout(out):
                main.run(panel=missing)
        finally:
            main.mount_sd = saved
        self.assertIn("sd missing", out.getvalue())
        self.assertEqual(_tail(missing.commands), [("c", 0x07), ("d", 0xA5)])

    def test_display_raise_still_ends_in_deep_sleep(self):
        panel = _Panel(False)

        def display(_image):
            panel.commands.append(("c", 0x13))
            raise OSError("mid")

        panel.display = display
        with self.assertRaises(OSError) as caught:
            main.draw(panel, bytearray(PAGE), 0, "full")
        self.assertEqual(str(caught.exception), "mid")
        self.assertNotIn(("c", 0x07), panel.commands)

    def test_refresh_timeout_still_ends_in_deep_sleep(self):
        panel = _Panel(False)

        def send_command(command):
            panel.commands.append(("c", command))
            if command == 0x12:
                panel.busy.low = True

        panel.send_command = send_command
        started = self.clock.t
        with self.assertRaises(OSError) as caught:
            main.draw(panel, bytearray(PAGE), 0, "full")
        self.assertEqual(str(caught.exception), "busy timeout")
        waited = self.clock.t - started
        self.assertGreaterEqual(waited, epd.BUSY_REFRESH_MS)
        self.assertLess(waited, epd.BUSY_REFRESH_MS + epd.BUSY_READY_MS + 2000)
        self.assertNotIn(("c", 0x07), panel.commands)
        self.assertFalse(panel.partial_on)

    def test_a_cold_panel_paints_full_before_another_partial(self):
        panel = _Panel(False)
        panel.needs_full = True
        panel.rail_on = True
        seen = []
        panel.init = lambda: seen.append("init")
        main.draw(panel, bytearray(PAGE), 0, "partial")
        self.assertEqual(seen, ["init"])
        self.assertFalse(panel.needs_full)
        self.assertNotIn(("c", 0x07), panel.commands)
        self.assertNotIn(("c", 0x91), panel.commands)


    def test_init_uses_the_waveshare_soft_start(self):
        def phases(commands):
            start = commands.index(("c", 0x06))
            return [data for kind, data in commands[start:start + 5] if kind == "d"]

        full = _Panel(False)
        full.rst = _Pin(1)
        epd.EPD.init(full)
        self.assertEqual(phases(full.commands), [0x27, 0x27, 0x27, 0x17])
        self.assertLess(full.commands.index(("c", 0x06)), full.commands.index(("c", 0x04)))

        part = _Panel(False)
        part.rst = _Pin(1)
        epd.EPD.init_part(part)
        cmds = [data for kind, data in part.commands if kind == "c"]
        # Same power-on as init(): soft start 27 27 27 17 before 0x04.
        self.assertEqual(phases(part.commands), [0x27, 0x27, 0x27, 0x17])
        self.assertLess(cmds.index(0x06), cmds.index(0x04))
        self.assertEqual(cmds[cmds.index(0x04):], [0x04, 0x00, 0x61, 0x15, 0x50, 0x60, 0xE0, 0xE5])
        self.assertEqual(part.commands[-4:], [("c", 0xE0), ("d", 0x02), ("c", 0xE5), ("d", 0x6E)])
        self.assertTrue(part.partial_on)

    def test_three_pages_do_not_sleep_between_refreshes(self):
        page = bytearray(PAGE)
        panel = _Panel(False)
        panel.alive = True
        panel.fresh = True
        panel.asleep = False
        panel.rail_on = True
        panel.needs_full = False
        panel.partial_on = False
        panel.rst = _Pin(1)
        main.draw(panel, page, 0, "full")
        main.draw(panel, page, 0, "partial")
        main.draw(panel, page, 0, "partial")
        commands = [data for kind, data in panel.commands if kind == "c"]
        self.assertEqual(commands[:3], [0x10, 0x13, 0x12])
        rest = commands[3:]
        first = rest.index(0x91) - 1
        self.assertEqual(rest[:first], [0x06, 0x01, 0x04, 0x00, 0x61, 0x15, 0x50, 0x60, 0xE0, 0xE5])
        self.assertEqual(rest[first:first + 5], [0x50, 0x91, 0x90, 0x13, 0x12])
        second = rest[first + 5:]
        self.assertEqual(second[:5], [0x50, 0x91, 0x90, 0x13, 0x12])
        self.assertNotIn(0x02, commands)
        self.assertNotIn(0x07, commands)

    def test_five_minutes_without_a_key_cuts_the_rail_once(self):
        import tempfile
        clock = {"now": 0}
        previous = (
            getattr(time, "ticks_ms", None),
            getattr(time, "ticks_diff", None),
        )
        time.ticks_ms = lambda: clock["now"]
        time.ticks_diff = lambda a, b: a - b
        polls = [300000, 600000]
        saved = (main.mount_sd, main.make_pins, main.make_cover, main.poll)

        def poll(_pins, _last):
            if not polls:
                raise RuntimeError("stop")
            clock["now"] = polls.pop(0)
            if not polls:
                raise BaseException("stop")
            return None

        panel = _Panel(False)
        panel.rail_on = True
        panel.pwr = _Pin(0)
        panel.rst = _Pin(1)
        main.mount_sd = lambda: True
        main.make_pins = lambda: []
        main.make_cover = lambda: (_Pin(1), _Pin(0))
        main.poll = poll
        try:
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(BaseException):
                    main.run(root=tmp, panel=panel)
        finally:
            main.mount_sd, main.make_pins, main.make_cover, main.poll = saved
            if previous[0] is None:
                del time.ticks_ms
            else:
                time.ticks_ms = previous[0]
            if previous[1] is None:
                del time.ticks_diff
            else:
                time.ticks_diff = previous[1]
        sleep = [("c", 0x50), ("d", 0xF7), ("c", 0x02), ("c", 0x07), ("d", 0xA5)]
        found = 0
        commands = panel.commands
        for index in range(len(commands) - len(sleep) + 1):
            if commands[index:index + len(sleep)] == sleep:
                found += 1
                end = index + len(sleep)
        self.assertEqual(found, 1)
        self.assertEqual(commands[end:], [])
        self.assertEqual(panel.pwr.level, 1)
        self.assertFalse(panel.rail_on)


if __name__ == "__main__":
    unittest.main()
