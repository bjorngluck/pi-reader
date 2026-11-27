"""Full refresh first, then three partial pages, and sleep on Ctrl-C."""
import importlib.util
import os
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "renderer"))

import bookfmt


def _page(marker):
    raw = bytearray(bookfmt.PAGE_BYTES)
    raw[0] = marker
    raw[-1] = marker
    return bytes(raw)


def _write(path, markers):
    pages = [(_page(marker), 0, 0) for marker in markers]
    bookfmt.write_book(
        path, pages, [], {"renderer": "test"},
        bookfmt.CODEC_PACKBITS, bookfmt.POLARITY_BLACK_IS_1, b"\xab" * 16,
    )


class _Panel:
    def __init__(self):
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


def _load_stream():
    import time
    stub = sys.modules.get("micropython")
    if stub is not None and not hasattr(stub, "viper"):
        sys.modules.pop("micropython", None)
    if not hasattr(time, "ticks_ms"):
        time._tick = 0

        def ticks_ms():
            time._tick += 1
            return time._tick

        time.ticks_ms = ticks_ms
        time.ticks_diff = lambda later, earlier: later - earlier
    machine = types.ModuleType("machine")
    machine.Pin = object
    machine.SPI = object
    epd75 = types.ModuleType("epd75")
    epd75.BUF_BYTES = bookfmt.PAGE_BYTES
    epd75.EPD = _Panel
    sdcard = types.ModuleType("sdcard")
    saved = {}
    for name, mod in (("machine", machine), ("epd75", epd75), ("sdcard", sdcard)):
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod
    path = os.path.join(ROOT, "bench", "pico", "02_sd_stream.py")
    spec = importlib.util.spec_from_file_location("sd_stream_02", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, saved


def _restore(saved):
    for name, mod in saved.items():
        if mod is None:
            sys.modules.pop(name, None)
        else:
            sys.modules[name] = mod


class PartialTurnTests(unittest.TestCase):
    def test_first_draw_is_full_then_three_partials(self):
        module, saved = _load_stream()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "demo.epbk")
                markers = (10, 11, 12, 13, 14, 15)
                _write(path, markers)
                panel = _Panel()
                gaps = []
                start = 1
                module.play(path, start, panel, gaps.append)
            kinds = [call[0] for call in panel.calls]
            self.assertEqual(kinds, ["full", "partial", "partial", "partial"])
            self.assertEqual(panel.calls[0][1], _page(markers[start]))
            for step in range(1, 4):
                call = panel.calls[step]
                self.assertEqual(call[1:5], (0, 0, 800, 480))
                raw = _page(markers[start + step])
                self.assertEqual(call[5], bytes(b ^ 0xFF for b in raw))
            self.assertEqual(gaps, [module.TURN_MS, module.TURN_MS, module.TURN_MS])
            self.assertEqual(panel.slept, 1)
            self.assertEqual(module.PARTIAL_TURNS, 3)
        finally:
            _restore(saved)

    def test_stops_on_the_last_page(self):
        module, saved = _load_stream()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "demo.epbk")
                _write(path, (10, 11))
                panel = _Panel()
                gaps = []
                module.play(path, 0, panel, gaps.append)
                self.assertEqual([call[0] for call in panel.calls], ["full", "partial"])
                self.assertEqual(panel.calls[1][5][0], 11 ^ 0xFF)
                self.assertEqual(gaps, [module.TURN_MS])
                self.assertEqual(panel.slept, 1)

                panel = _Panel()
                gaps = []
                module.play(path, 1, panel, gaps.append)
                self.assertEqual([call[0] for call in panel.calls], ["full"])
                self.assertEqual(gaps, [])
                self.assertEqual(panel.slept, 1)
        finally:
            _restore(saved)

    def test_ctrl_c_sleeps_the_panel(self):
        module, saved = _load_stream()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "demo.epbk")
                _write(path, (10, 11, 12, 13, 14))
                panel = _Panel()

                def sleep_ms(_ms):
                    raise KeyboardInterrupt

                module.play(path, 0, panel, sleep_ms)
            self.assertEqual([call[0] for call in panel.calls], ["full"])
            self.assertEqual(panel.slept, 1)
        finally:
            _restore(saved)


if __name__ == "__main__":
    unittest.main()
