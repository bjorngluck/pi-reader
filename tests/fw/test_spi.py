"""SPI(1) must not claim GP8. That pin is panel DC."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def _call(text, start):
    """Source of one call beginning at start, including nested parentheses."""
    depth = 0
    for index in range(start, len(text)):
        ch = text[index]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    raise AssertionError("unclosed call")


class SpiPinTests(unittest.TestCase):
    def test_dc_is_constructed_after_spi_with_miso_none(self):
        epd = open(os.path.join(ROOT, "bench", "pico", "epd75.py"), encoding="utf-8").read()
        spi_at = epd.find("self.spi = SPI(1")
        self.assertGreaterEqual(spi_at, 0)
        spi_call = _call(epd, epd.find("SPI(1", spi_at))
        self.assertIn("miso=None", spi_call)
        dc_at = epd.find("Pin(DC, Pin.OUT")
        self.assertGreater(dc_at, spi_at)

        board = open(os.path.join(ROOT, "app", "board.py"), encoding="utf-8").read()
        panel_at = board.find("self._spi = SPI(")
        self.assertGreaterEqual(panel_at, 0)
        panel_call = _call(board, board.find("SPI(", panel_at))
        self.assertIn("miso=None", panel_call)
        self.assertIn("\n            1,", panel_call)
        dc_at = board.find('Pin(PINS["panel_dc"]')
        self.assertGreater(dc_at, panel_at)

        sd_at = board.find("\n        spi = SPI(")
        sd_call = _call(board, board.find("SPI(", sd_at))
        self.assertIn('PINS["sd_miso"]', sd_call)
        self.assertNotIn("miso=None", sd_call)


if __name__ == "__main__":
    unittest.main()
