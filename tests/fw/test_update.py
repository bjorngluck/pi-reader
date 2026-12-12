"""The manual update check reports a result and does not install."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "firmware"))
sys.path.insert(0, ROOT)

import gateway.sign as sign
import update

KEY = b"home-code"


def _write(root, name, obj):
    with open(os.path.join(root, name), "w", encoding="utf-8") as handle:
        json.dump(obj, handle)


def _card(root, gateway="https://gateway.example:10443", reader=True):
    wifi = {
        "ssid": "home",
        "password": "secret",
        "gateway": gateway,
    }
    if reader:
        wifi["code"] = KEY.decode("utf-8")
    _write(root, "wifi.json", wifi)


def _manifest(version):
    return sign.sign_manifest({
        "version": version,
        "channel": "dev",
        "core": False,
        "files": [{"path": "main.py", "sha256": "aa", "size": 1}],
    }, KEY)


class UpdateTests(unittest.TestCase):
    def test_canonical_matches_the_gateway(self):
        manifest = _manifest("3")
        self.assertEqual(update.canonical(manifest), sign.canonical(manifest))
        self.assertEqual(
            update._request_mac(KEY, "/manifest.json"),
            sign.sign_request(KEY, "GET", "/manifest.json", b""),
        )

    def test_down_station_tries_once_and_stops(self):
        calls = []

        def connect(ssid, password):
            calls.append((ssid, password))
            return "Could not join that Wi-Fi (0)"

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(tmp, lambda: False, connect, self.fail, self.fail)
        self.assertEqual(calls, [("home", "secret")])
        self.assertEqual(lines, ["Could not join that Wi-Fi (0)"])

    def test_clock_failure_skips_the_check(self):
        fetched = []

        def clock():
            raise OSError("ntp")

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(
                tmp, lambda: True, self.fail, clock, lambda *_a: fetched.append(1))
        self.assertEqual(lines, ["Clock not set", "Check skipped"])
        self.assertEqual(fetched, [])

    def test_missing_code_does_not_call_the_gateway(self):
        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp, reader=False)
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, self.fail)
        self.assertEqual(lines, ["No code saved"])

    def test_a_newer_version_does_not_need_the_manifest_seal(self):
        manifest = _manifest("3")
        manifest["hmac"] = "0" * 64
        raw = json.dumps(manifest).encode("utf-8")

        def fetch(_url, _device, _sig):
            return 200, raw

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            before = set(os.listdir(tmp))
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, fetch, "0")
            after = set(os.listdir(tmp))
        self.assertEqual(lines, ["Update found", "3", "Not installed yet"])
        self.assertEqual(before, after)

    def test_unreadable_list_is_a_bad_update(self):
        def fetch(_url, _device, _sig):
            return 200, b"not-json"

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, fetch, "0")
        self.assertEqual(lines, ["Bad update"])

    def test_checking_is_drawn_after_the_station_is_up(self):
        order = []
        raw = json.dumps(_manifest("3")).encode("utf-8")

        def up():
            return "join" in order

        def connect(ssid, password):
            self.assertEqual((ssid, password), ("home", "secret"))
            order.append("join")
            return ""

        def clock():
            order.append("clock")

        def fetch(_url, _device, _sig):
            order.append("fetch")
            return 200, raw

        def paint(lines):
            order.append(tuple(lines))

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(
                tmp, up, connect, clock, fetch, "0", paint=paint)
        self.assertEqual(order, ["join", ("Checking",), "clock", "fetch"])
        self.assertEqual(lines, ["Update found", "3", "Not installed yet"])

    def test_same_version_is_current(self):
        raw = json.dumps(_manifest("0")).encode("utf-8")

        def fetch(_url, device, _sig):
            self.assertEqual(device, "reader")
            return 200, raw

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, fetch, "0")
        self.assertEqual(lines, ["Up to date"])

    def test_new_version_is_not_installed(self):
        raw = json.dumps(_manifest("3")).encode("utf-8")

        def fetch(_url, _device, _sig):
            return 200, raw

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            before = set(os.listdir(tmp))
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, fetch, "0")
            after = set(os.listdir(tmp))
        self.assertEqual(lines, ["Update found", "3", "Not installed yet"])
        self.assertEqual(before, after)

    def test_unreachable_gateway(self):
        def fetch(_url, _device, _sig):
            raise OSError("down")

        with tempfile.TemporaryDirectory() as tmp:
            _card(tmp)
            lines = update.lines(tmp, lambda: True, self.fail, lambda: None, fetch)
        self.assertEqual(lines, ["Gateway not reached"])


class InstallTests(unittest.TestCase):
    def _manifest(self, name, data, version="3", core=False):
        import hashlib
        body = sign.sign_manifest({
            "version": version,
            "channel": "dev",
            "core": core,
            "files": [{
                "path": name,
                "sha256": hashlib.sha256(data).hexdigest(),
                "size": len(data),
            }],
        }, KEY)
        return body

    def test_install_keeps_a_backup_and_three_boots_restore_it(self):
        new = b"print('new')\n"
        with tempfile.TemporaryDirectory() as sd, tempfile.TemporaryDirectory() as flash:
            with open(os.path.join(flash, "main.py"), "wb") as handle:
                handle.write(b"print('old')\n")
            lines = update.install(sd, flash, self._manifest("main.py", new), lambda _rel: new)
            self.assertEqual(lines[0], "Installed")
            with open(os.path.join(flash, "main.py"), "rb") as handle:
                self.assertEqual(handle.read(), new)
            self.assertEqual(update.boot(sd, flash), "trial")
            self.assertEqual(update.boot(sd, flash), "trial")
            self.assertEqual(update.boot(sd, flash), "trial")
            self.assertEqual(update.boot(sd, flash), "rolled back")
            with open(os.path.join(flash, "main.py"), "rb") as handle:
                self.assertEqual(handle.read(), b"print('old')\n")

    def test_sleep_commits_the_trial(self):
        new = b"print('new')\n"
        with tempfile.TemporaryDirectory() as sd, tempfile.TemporaryDirectory() as flash:
            with open(os.path.join(flash, "main.py"), "wb") as handle:
                handle.write(b"old")
            update.install(sd, flash, self._manifest("main.py", new), lambda _rel: new)
            with open(os.path.join(sd, "slept"), "w", encoding="utf-8") as handle:
                handle.write("1")
            self.assertEqual(update.boot(sd, flash), "committed")
            self.assertFalse(os.path.exists(os.path.join(sd, "update", "trial.json")))
            with open(os.path.join(flash, "main.py"), "rb") as handle:
                self.assertEqual(handle.read(), new)

    def test_install_rejects_a_bad_hash(self):
        good = b"print('new')\n"
        bad = b"print('bad')\n"
        with tempfile.TemporaryDirectory() as sd, tempfile.TemporaryDirectory() as flash:
            lines = update.install(
                sd, flash, self._manifest("main.py", good), lambda _rel: bad)
            self.assertEqual(lines, ["Bad file hash"])
            self.assertFalse(os.path.exists(os.path.join(flash, "main.py")))

    def test_normal_manifest_refuses_protected_files(self):
        data = b"boot"
        with tempfile.TemporaryDirectory() as sd, tempfile.TemporaryDirectory() as flash:
            lines = update.install(sd, flash, self._manifest("boot.py", data), lambda _rel: data)
            self.assertEqual(lines, ["Refused a protected file"])
            self.assertFalse(os.path.exists(os.path.join(flash, "boot.py")))
            lines = update.install(
                sd, flash, self._manifest("wifi.json", data, core=True), lambda _rel: data)
            self.assertEqual(lines, ["Refused a protected file"])

    def test_pull_books_saves_every_size(self):
        import tlsclient
        real = (tlsclient.tls_get, tlsclient.tls_save, tlsclient.tls_post, update._wait_joined, update._set_clock)
        saved = []

        def fake_post(_gateway, path, body, headers=None):
            self.assertEqual(path, "/progress")
            self.assertEqual(headers["X-Code"], "home-code")
            sent = json.loads(body.decode("utf-8"))
            reply = {"time": 1760000000, "profiles": sent["profiles"]}
            return 200, json.dumps(reply).encode("utf-8")

        def fake_get(_gateway, path, headers):
            self.assertEqual(path, "/books")
            self.assertEqual(headers["X-Code"], "home-code")
            body = json.dumps(["Pride.s17.epbk", "Pride.s24.epbk", "bad"]).encode()
            return 200, body

        def fake_save(_gateway, path, _headers, dest, progress=None):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as handle:
                handle.write(b"EPBK")
            saved.append(path)
            return 200

        tlsclient.tls_get = fake_get
        tlsclient.tls_save = fake_save
        tlsclient.tls_post = fake_post
        update._wait_joined = lambda _root, _setup: ""
        update._set_clock = lambda: True
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _card(tmp)
                os.makedirs(os.path.join(tmp, "profiles"))
                _write(tmp, "state.json", {"profile": "default"})
                _write(tmp, "profiles/default.json", {
                    "abc": {"offset": 1, "size_px": 17, "last_read": 0},
                })
                self.assertEqual(update.pull_books(tmp), ["Synced", "2"])
                self.assertEqual(sorted(os.path.basename(path) for path in saved), [
                    "Pride.s17.epbk", "Pride.s24.epbk"])
                self.assertTrue(os.path.isfile(os.path.join(tmp, "books", "Pride.s17.epbk")))
                self.assertTrue(os.path.isfile(os.path.join(tmp, "books", "Pride.s24.epbk")))
                self.assertEqual(update.pull_books(tmp), ["Up to date"])
        finally:
            tlsclient.tls_get, tlsclient.tls_save, tlsclient.tls_post, update._wait_joined, update._set_clock = real

    def test_pull_books_keeps_the_newer_place(self):
        import tlsclient
        real = (tlsclient.tls_get, tlsclient.tls_save, tlsclient.tls_post, update._wait_joined, update._set_clock)
        key = "ab" * 16
        remote = {
            "offset": 50,
            "size_px": 17,
            "page": 4,
            "last_read": 1760000000,
        }
        seen = {}

        def fake_post(_gateway, path, body, headers=None):
            sent = json.loads(body.decode("utf-8"))
            seen["sent"] = sent
            profiles = {
                "default": {key: remote},
            }
            return 200, json.dumps({"time": 1760000100, "profiles": profiles}).encode("utf-8")

        def fake_get(_gateway, path, headers):
            return 200, json.dumps([]).encode("utf-8")

        tlsclient.tls_get = fake_get
        tlsclient.tls_save = lambda *_args, **_kwargs: 200
        tlsclient.tls_post = fake_post
        update._wait_joined = lambda _root, _setup: ""
        update._set_clock = lambda: True
        previous_clock = update._set_from_gateway
        update._set_from_gateway = lambda seconds: seen.setdefault("time", seconds) == 1760000100
        try:
            with tempfile.TemporaryDirectory() as tmp:
                _card(tmp)
                os.makedirs(os.path.join(tmp, "profiles"))
                _write(tmp, "profiles/default.json", {
                    key: {"offset": 1, "size_px": 17, "page": 0, "last_read": 1700000000},
                })
                self.assertEqual(update.pull_books(tmp), ["Up to date"])
                with open(os.path.join(tmp, "profiles", "default.json"), encoding="utf-8") as handle:
                    saved = json.load(handle)
        finally:
            tlsclient.tls_get, tlsclient.tls_save, tlsclient.tls_post, update._wait_joined, update._set_clock = real
            update._set_from_gateway = previous_clock
        self.assertEqual(seen["sent"]["profiles"]["default"][key]["last_read"], 1700000000)
        self.assertEqual(saved[key], remote)
        self.assertEqual(seen["time"], 1760000100)

    def test_progress_lines_fill_the_bar(self):
        start = update.progress_lines("Pride.s17.epbk", 0, 100, 1, 2)
        self.assertEqual(start[0], "Pride.s17")
        self.assertEqual(start[1], "1 of 2")
        self.assertIn("0%", start[2])
        self.assertTrue(start[2].startswith("----------------"))
        half = update.progress_lines("Pride.s17.epbk", 50, 100, 1, 2)
        self.assertTrue(half[2].startswith("########"))
        self.assertIn("50%", half[2])
        done = update.progress_lines("Pride.s17.epbk", 100, 100, 2, 2)
        self.assertTrue(done[2].startswith("################"))
        self.assertIn("100%", done[2])
        self.assertEqual(update.progress_lines("Pride.s17.epbk", 0, 0, 1, 1)[2], "Starting")


if __name__ == "__main__":
    unittest.main()
