"""Default rotate is 180: a pixel at (0, 0) lands at (799, 479)."""
import os
import sys
import types
import unittest

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def _load_render():
    fake = types.ModuleType("bs4")
    for name in ("BeautifulSoup", "NavigableString", "Comment", "Tag"):
        setattr(fake, name, object)
    sys.modules["bs4"] = fake
    renderer = os.path.join(ROOT, "renderer")
    if renderer not in sys.path:
        sys.path.insert(0, renderer)
    import render
    return render


class RotateTests(unittest.TestCase):
    def test_default_moves_origin_pixel_to_far_corner(self):
        render = _load_render()
        img = Image.new("1", (800, 480), 1)
        img.putpixel((0, 0), 0)
        out = render.page_rotate(img)
        self.assertEqual(out.size, (800, 480))
        self.assertEqual(out.getpixel((799, 479)), 0)
        self.assertEqual(out.getpixel((0, 0)), 1)
        args = render.parse_args(["build", "book.txt", "-o", "out.epbk"])
        self.assertEqual(args.rotate, 180)
        self.assertEqual(render.rotate_of(args), 180)
        via_flag = render.page_rotate(img, args.rotate)
        self.assertEqual(via_flag.getpixel((799, 479)), 0)
        self.assertEqual(via_flag.getpixel((0, 0)), 1)

    def test_rotate_zero_keeps_the_origin_pixel(self):
        render = _load_render()
        img = Image.new("1", (800, 480), 1)
        img.putpixel((0, 0), 0)
        out = render.page_rotate(img, 0)
        self.assertEqual(out.getpixel((0, 0)), 0)
        self.assertEqual(out.getpixel((799, 479)), 1)
        args = render.parse_args(["preview", "book.txt", "--rotate", "0"])
        self.assertEqual(args.rotate, 0)


if __name__ == "__main__":
    unittest.main()
