"""File diff for the bench flash, and no credentials in the file list."""

import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import flash


class FlashTests(unittest.TestCase):
    def test_diff_copies_missing_and_resized(self):
        changed = flash.files_to_copy(
            {"main.py": 10, "book.py": 4, "same.py": 3},
            {"book.py": 9, "same.py": 3, "remote_only.py": 8},
        )
        self.assertEqual(changed, ["book.py", "main.py"])

    def test_parse_ls(self):
        text = "12 main.py\nnot-a-size note\n4 boot.py\n"
        self.assertEqual(flash.parse_mpremote_ls(text), {"main.py": 12, "boot.py": 4})

    def test_credentials_are_not_flash_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(tmp, "app")
            os.makedirs(os.path.join(app, "ca"))
            for name in ("main.py", "reader.json", "wifi.json", "device.key"):
                with open(os.path.join(app, name), "wb") as handle:
                    handle.write(b"x")
            with open(os.path.join(app, "ca", "isrg-root-x1.pem"), "wb") as handle:
                handle.write(b"pem")
            pico = os.path.join(tmp, "bench", "pico")
            os.makedirs(pico)
            with open(os.path.join(pico, "sdcard.py"), "wb") as handle:
                handle.write(b"driver")
            names = flash.local_flash_files(tmp)
            self.assertIn("app/main.py", names)
            self.assertIn("app/ca/isrg-root-x1.pem", names)
            self.assertIn("bench/pico/sdcard.py", names)
            dests = [flash.device_name(name) for name in names]
            self.assertIn("sdcard.py", dests)
            self.assertIn("ca/isrg-root-x1.pem", dests)
            self.assertEqual(
                flash.source_path(tmp, "ca/isrg-root-x1.pem"),
                os.path.join(app, "ca", "isrg-root-x1.pem"),
            )
            self.assertEqual(
                flash.source_path(tmp, "sdcard.py"),
                os.path.join(pico, "sdcard.py"),
            )
            blob = " ".join(names)
            self.assertNotIn("reader.json", blob)
            self.assertNotIn("wifi.json", blob)
            self.assertNotIn(".key", blob)

    def test_dry_run_lists_files_and_skips_tests_and_bench(self):
        script = os.path.join(ROOT, "flash.sh")
        subprocess.check_call(
            ["shellcheck", script, os.path.join(ROOT, "tools", "flash.sh")],
        )
        out = subprocess.check_output(
            [script, "--dry-run", "--port", "/dev/ttyACM0"],
            cwd=ROOT, text=True)
        self.assertIn("BOOTSEL", out)
        self.assertIn("UF2", out)
        self.assertIn("connect /dev/ttyACM0", out)
        self.assertIn("Credentials are not copied.", out)
        self.assertIn("app/main.py -> main.py", out)
        self.assertIn("bench/pico/sdcard.py -> sdcard.py", out)
        self.assertIn("skips the tests directory and the bench scripts", out)
        self.assertNotIn("01_panel.py", out)
        self.assertNotIn("02_sd_stream.py", out)


if __name__ == "__main__":
    unittest.main()
