"""USB flash copies the reader and the setup code, and no credentials."""
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(ROOT, "flash.sh")
LINES = (
    "firmware/boot.py -> boot.py",
    "firmware/guard.py -> guard.py",
    "firmware/setup_ap.py -> setup_ap.py",
    "firmware/tlsclient.py -> tlsclient.py",
    "firmware/update.py -> update.py",
    "firmware/certs/isrgrootx1.pem -> isrgrootx1.pem",
    "firmware/certs/isrgrootx2.pem -> isrgrootx2.pem",
    "firmware/epd.py -> epd.py",
    "firmware/sdcard.py -> sdcard.py",
    "firmware/link.py -> link.py",
    "firmware/home.py -> home.py",
    "firmware/log.py -> log.py",
    "firmware/main.py -> main.py",
)


class FlashTests(unittest.TestCase):
    def test_dry_run_lists_setup_and_reader(self):
        out = subprocess.check_output(
            [SCRIPT, "--dry-run", "--port", "/dev/ttyACM0"],
            cwd=ROOT, text=True)
        arrows = [line for line in out.splitlines() if "->" in line]
        self.assertEqual(tuple(arrows), LINES)
        self.assertNotIn("wifi.json", out)
        self.assertNotIn("reader.json", out)

    def test_mpremote_copies_setup_and_resets(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "log")
            fake = os.path.join(tmp, "mpremote")
            with open(fake, "w", encoding="utf-8") as handle:
                handle.write(
                    "#!/bin/sh\n"
                    "printf '%s\\n' \"$*\" >> \"$MP_LOG\"\n"
                    "cat >/dev/null\n"
                )
            os.chmod(fake, 0o755)
            env = os.environ.copy()
            env["PATH"] = tmp + os.pathsep + env.get("PATH", "")
            env["MP_LOG"] = log
            env["FLASH_NO_BREAK"] = "1"
            subprocess.check_call([SCRIPT], cwd=ROOT, env=env)
            with open(log, encoding="utf-8") as handle:
                text = handle.read()
        self.assertIn("cp %s :boot.py" % os.path.join(ROOT, "firmware", "boot.py"), text)
        self.assertIn("cp %s :guard.py" % os.path.join(ROOT, "firmware", "guard.py"), text)
        self.assertIn("cp %s :main.py" % os.path.join(ROOT, "firmware", "main.py"), text)
        self.assertNotIn("wifi.json", text)
        self.assertNotIn("reader.json", text)
        self.assertIn("reset", text)


if __name__ == "__main__":
    unittest.main()
