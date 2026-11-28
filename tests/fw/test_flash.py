"""The flash list is the three device files, then boot.py is removed."""
import os
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(ROOT, "flash.sh")
LINES = (
    "firmware/epd.py -> epd.py",
    "firmware/sdcard.py -> sdcard.py",
    "firmware/main.py -> main.py",
)


class FlashTests(unittest.TestCase):
    def test_dry_run_lists_the_three_files(self):
        out = subprocess.check_output(
            [SCRIPT, "--dry-run", "--port", "/dev/ttyACM0"],
            cwd=ROOT, text=True)
        arrows = [line for line in out.splitlines() if "->" in line]
        self.assertEqual(tuple(arrows), LINES)

    def test_mpremote_removes_boot_copies_three_and_resets(self):
        self._run(fail_rm=False)

    def test_rm_failure_still_resets(self):
        self._run(fail_rm=True)

    def _run(self, fail_rm):
        with tempfile.TemporaryDirectory() as tmp:
            log = os.path.join(tmp, "log")
            fake = os.path.join(tmp, "mpremote")
            with open(fake, "w", encoding="utf-8") as handle:
                handle.write(
                    "#!/bin/sh\n"
                    "printf '%s\\n' \"$*\" >> \"$MP_LOG\"\n"
                    "cat >/dev/null\n"
                    "if [ \"$FAIL_RM\" = 1 ] && [ \"$1\" = rm ]; then exit 1; fi\n"
                )
            os.chmod(fake, 0o755)
            env = os.environ.copy()
            env["PATH"] = tmp + os.pathsep + env.get("PATH", "")
            env["MP_LOG"] = log
            env["FAIL_RM"] = "1" if fail_rm else "0"
            subprocess.check_call([SCRIPT], cwd=ROOT, env=env)
            with open(log, encoding="utf-8") as handle:
                commands = [line.strip() for line in handle if line.strip()]
        self.assertEqual(commands[0], "rm :boot.py")
        self.assertEqual(commands[1], "cp %s :epd.py" % os.path.join(ROOT, "firmware", "epd.py"))
        self.assertEqual(commands[2], "cp %s :sdcard.py" % os.path.join(ROOT, "firmware", "sdcard.py"))
        self.assertEqual(commands[3], "cp %s :main.py" % os.path.join(ROOT, "firmware", "main.py"))
        self.assertEqual(commands[-1], "reset")


if __name__ == "__main__":
    unittest.main()
