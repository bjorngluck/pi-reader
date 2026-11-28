"""Every flashed module imports only the device or MicroPython 1.29 rp2."""
import ast
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import flash

ALLOW = {
    "json", "os", "sys", "time", "gc", "socket", "ssl", "struct", "zlib",
    "hashlib", "binascii", "random", "micropython", "machine", "network",
    "rp2", "select", "errno", "io", "array", "collections", "uctypes",
    "framebuf", "asyncio",
}


def _imported(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.level == 0:
                names.add(node.module.split(".")[0])
    return names


class DeviceImportTests(unittest.TestCase):
    def test_flashed_modules_import_only_the_device_or_micropython(self):
        flashed = set()
        sources = []
        for rel in flash.local_flash_files(ROOT):
            if not rel.endswith(".py"):
                continue
            device = flash.device_name(rel)
            flashed.add(device[:-3])
            sources.append(rel)
        self.assertIn("main", flashed)
        self.assertIn("sdcard", flashed)
        bad = []
        for rel in sources:
            path = os.path.join(ROOT, rel)
            with open(path, encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), filename=rel)
            for name in sorted(_imported(tree)):
                if name not in ALLOW and name not in flashed:
                    bad.append("%s imports %s" % (rel, name))
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
