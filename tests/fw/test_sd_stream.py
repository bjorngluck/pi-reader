"""File prompt, then page prompt, then a full page and three partials."""
import builtins
import io
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "renderer"))

import bookfmt

SCRIPT = os.path.join(ROOT, "bench", "pico", "02_sd_stream.py")
CHOSEN = "/sd/f3.epbk"


def _page(marker):
    raw = bytearray(bookfmt.PAGE_BYTES)
    raw[0] = marker
    raw[-1] = marker
    return bytes(raw)


def _write(path, count):
    pages = [(_page(marker), 0, 0) for marker in range(count)]
    bookfmt.write_book(
        path, pages, [], {"renderer": "test"},
        bookfmt.CODEC_PACKBITS, bookfmt.POLARITY_BLACK_IS_1, b"\xab" * 16,
    )


class _Panel:
    made = []

    def __init__(self):
        _Panel.made.append(self)
        self.width = 800
        self.height = 480
        self.calls = []
        self.slept = 0

    def display_epbk(self, image):
        self.calls.append(("full", bytes(image)))
        return 200

    def display(self, image):
        self.calls.append(("full", bytes(image)))
        return 200

    def display_partial(self, image, x, y, w, h):
        self.calls.append(("partial", x, y, w, h, bytes(image)))
        return 80

    def sleep(self):
        self.slept += 1


def _os_proxy():
    proxy = types.ModuleType("os")

    def listdir(path):
        if path == "/sd":
            return ["f0.epbk", "f1.epbk", "f2.epbk", "f3.epbk"]
        return os.listdir(path)

    def stat(path):
        if isinstance(path, str) and path.startswith("/sd/"):
            return (0x8000,)
        return os.stat(path)

    def mount(card, point):
        proxy.mounted = point

    proxy.listdir = listdir
    proxy.stat = stat
    proxy.mount = mount
    return proxy


class _SDCard:
    def __init__(self, spi, cs):
        self.spi = spi

    def readblocks(self, block, buf):
        for index in range(510):
            buf[index] = 0
        buf[510] = 0x55
        buf[511] = 0xAA


def _source(run_main):
    with open(SCRIPT, encoding="utf-8") as handle:
        text = handle.read()
    if run_main:
        return text
    stripped = text.rstrip() + "\n"
    call = stripped.rfind("\nmain()\n")
    if call < 0:
        raise AssertionError("script does not end by calling main()")
    return stripped[:call] + "\n"


def _prepare(book_path):
    import time
    if not hasattr(time, "ticks_ms"):
        time._tick = 0

        def ticks_ms():
            time._tick += 1
            return time._tick

        time.ticks_ms = ticks_ms
        time.ticks_diff = lambda later, earlier: later - earlier
    gaps = []

    def sleep_ms(ms):
        gaps.append(ms)

    time.sleep_ms = sleep_ms
    stub = sys.modules.get("micropython")
    if stub is not None and not hasattr(stub, "viper"):
        sys.modules.pop("micropython", None)

    machine = types.ModuleType("machine")

    class Pin:
        OUT = 1

        def __init__(self, *args, **kwargs):
            pass

    class SPI:
        def __init__(self, *args, **kwargs):
            pass

        def init(self, **kwargs):
            pass

    machine.Pin = Pin
    machine.SPI = SPI
    epd75 = types.ModuleType("epd75")
    epd75.BUF_BYTES = bookfmt.PAGE_BYTES
    epd75.EPD = _Panel
    sdcard = types.ModuleType("sdcard")
    sdcard.SDCard = _SDCard
    saved_modules = {}
    proxies = {
        "machine": machine,
        "epd75": epd75,
        "sdcard": sdcard,
        "os": _os_proxy(),
    }
    for name, mod in proxies.items():
        saved_modules[name] = sys.modules.get(name)
        sys.modules[name] = mod
    real_open = builtins.open
    real_input = builtins.input

    def fake_open(path, mode="r", *args, **kwargs):
        if path == CHOSEN:
            return real_open(book_path, mode)
        return real_open(path, mode, *args, **kwargs)

    builtins.open = fake_open
    return time, gaps, saved_modules, real_open, real_input


def _restore(saved_modules, real_open, real_input):
    builtins.open = real_open
    builtins.input = real_input
    for name, mod in saved_modules.items():
        if mod is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = mod


def _exec(source, stdout):
    module = types.ModuleType("sd_stream_02")
    previous = sys.stdout
    sys.stdout = stdout
    try:
        exec(compile(source, SCRIPT, "exec"), module.__dict__)
    finally:
        sys.stdout = previous
    return module


class PromptTests(unittest.TestCase):
    def test_file_3_then_page_5_draws_5_through_8(self):
        _Panel.made = []
        with tempfile.TemporaryDirectory() as tmp:
            book = os.path.join(tmp, "demo.epbk")
            _write(book, 9)
            time, gaps, saved, real_open, real_input = _prepare(book)
            answers = ["3", "5"]

            def fake_input(prompt=""):
                return answers.pop(0)

            builtins.input = fake_input
            out = io.StringIO()
            try:
                _exec(_source(True), out)
            finally:
                _restore(saved, real_open, real_input)
        text = out.getvalue()
        file_at = text.find("which file number:")
        page_at = text.find("page N, 0-based [0]:")
        self.assertGreaterEqual(file_at, 0)
        self.assertGreater(page_at, file_at)
        self.assertEqual(len(_Panel.made), 1)
        panel = _Panel.made[0]
        kinds = [call[0] for call in panel.calls]
        self.assertEqual(kinds, ["full", "partial", "partial", "partial"])
        self.assertEqual(panel.calls[0][1], _page(5))
        for step in range(1, 4):
            call = panel.calls[step]
            self.assertEqual(call[1:5], (0, 0, 800, 480))
            self.assertEqual(call[5], bytes(b ^ 0xFF for b in _page(5 + step)))
        self.assertEqual(gaps, [10000, 10000, 10000])
        self.assertEqual(panel.slept, 1)
        self.assertLess(page_at, text.find("read ms"))

    def test_stops_on_the_last_page(self):
        _Panel.made = []
        with tempfile.TemporaryDirectory() as tmp:
            book = os.path.join(tmp, "demo.epbk")
            _write(book, 2)
            time, gaps, saved, real_open, real_input = _prepare(book)
            out = io.StringIO()
            try:
                module = _exec(_source(False), out)
                held = sys.stdout
                sys.stdout = out
                try:
                    module.show_page(book, 1)
                finally:
                    sys.stdout = held
            finally:
                _restore(saved, real_open, real_input)
        self.assertEqual([call[0] for call in _Panel.made[0].calls], ["full"])
        self.assertEqual(gaps, [])
        self.assertIn("end of book", out.getvalue())
        self.assertEqual(_Panel.made[0].slept, 1)

    def test_ctrl_c_sleeps_the_panel(self):
        _Panel.made = []
        with tempfile.TemporaryDirectory() as tmp:
            book = os.path.join(tmp, "demo.epbk")
            _write(book, 5)
            time, gaps, saved, real_open, real_input = _prepare(book)

            def sleep_ms(_ms):
                raise KeyboardInterrupt

            time.sleep_ms = sleep_ms
            out = io.StringIO()
            try:
                module = _exec(_source(False), out)
                held = sys.stdout
                sys.stdout = out
                try:
                    module.show_page(book, 0)
                finally:
                    sys.stdout = held
            finally:
                _restore(saved, real_open, real_input)
        self.assertEqual([call[0] for call in _Panel.made[0].calls], ["full"])
        self.assertIn("stopped", out.getvalue())
        self.assertEqual(_Panel.made[0].slept, 1)


class _RecordingEPD:
    """Enough of machine.Pin and SPI for epd75.EPD to run on the host."""

    class Pin:
        OUT = 1
        IN = 2
        PULL_UP = 3

        def __init__(self, number, *_args, **kwargs):
            self.number = number
            self.level = kwargs.get("value", 1)
            if number == 8:
                _RecordingEPD.SPI.dc_pin = self

        def value(self, level=None):
            if level is None:
                return self.level
            self.level = level

    class SPI:
        dc_pin = None

        def __init__(self, *_args, **_kwargs):
            self.log = []

        def write(self, buf):
            dc = self.dc_pin.value() if self.dc_pin is not None else 0
            self.log.append((dc, bytes(buf)))

    @classmethod
    def install(cls):
        import time
        if not hasattr(time, "ticks_ms"):
            time.ticks_ms = lambda: 0
            time.ticks_diff = lambda later, earlier: later - earlier
        time.sleep_ms = lambda _ms: None
        machine = types.ModuleType("machine")
        machine.Pin = cls.Pin
        machine.SPI = cls.SPI
        saved = sys.modules.get("machine")
        sys.modules["machine"] = machine
        sys.path.insert(0, os.path.join(ROOT, "bench", "pico"))
        sys.modules.pop("epd75", None)
        import epd75
        return epd75, saved


def _commands(log):
    commands = []
    current = None
    for dc, data in log:
        if dc == 0 and len(data) == 1:
            current = [data[0], bytearray()]
            commands.append(current)
        elif dc == 1 and current is not None:
            current[1].extend(data)
    return [(command, bytes(payload)) for command, payload in commands]


def _waveshare_partial(getbuffer, x, y, w, h):
    """epd7in5_V2 init_part plus display_Partial, Python driver.

    getbuffer is 1=black, the value display() writes to 0x13. display_Partial
    inverts it. The C Display_Part does not invert, because its paint buffer
    is already 1=white, and those are the same 0x13 bytes. Neither driver
    writes 0x10 or 0x92 in the partial path. For a full 800x480 window the
    Python (Xend-1) split and the C (x_end%256-1) split encode the same bytes.
    """
    xend = x + w
    yend = y + h
    wb = w // 8
    ram = bytearray()
    for row in range(h):
        src = getbuffer[row * wb:(row + 1) * wb]
        ram.extend(byte ^ 0xFF for byte in src)
    window = bytes((
        (x >> 8) & 0xFF, x & 0xFF,
        ((xend - 1) >> 8) & 0xFF, (xend - 1) & 0xFF,
        (y >> 8) & 0xFF, y & 0xFF,
        ((yend - 1) >> 8) & 0xFF, (yend - 1) & 0xFF,
        0x01,
    ))
    return [
        (0x00, b"\x1F"),
        (0x04, b""),
        (0xE0, b"\x02"),
        (0xE5, b"\x6E"),
        (0x50, b"\xA9\x07"),
        (0x91, b""),
        (0x90, window),
        (0x13, bytes(ram)),
        (0x12, b""),
    ]


class RamPolarityTests(unittest.TestCase):
    def test_partial_matches_waveshare_for_both_polarities(self):
        epd75, saved_machine = _RecordingEPD.install()
        try:
            page = bytearray(epd75.BUF_BYTES)
            for index in range(0, len(page), 7):
                page[index] = (index * 3) & 0xFF
            page = bytes(page)
            epd = epd75.EPD()
            # show_page hands display_partial a 1=white buffer: polarity 1 is
            # inverted first, polarity 0 is already 1=white.
            for polarity, handed, getbuffer in (
                (1, bytes(b ^ 0xFF for b in page), page),
                (0, page, bytes(b ^ 0xFF for b in page)),
            ):
                epd.spi.log = []
                epd.partial_on = False
                epd.display_partial(handed, 0, 0, epd.width, epd.height)
                self.assertEqual(
                    _commands(epd.spi.log),
                    _waveshare_partial(getbuffer, 0, 0, epd.width, epd.height),
                    polarity,
                )
                self.assertNotIn(0x10, [command for command, _payload in _commands(epd.spi.log)])
                self.assertNotIn(0x92, [command for command, _payload in _commands(epd.spi.log)])
        finally:
            if saved_machine is None:
                sys.modules.pop("machine", None)
            else:
                sys.modules["machine"] = saved_machine


if __name__ == "__main__":
    unittest.main()
