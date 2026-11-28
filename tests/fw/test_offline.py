"""An SD card with no reader.json still opens the book."""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "app"))
sys.path.insert(0, os.path.join(ROOT, "tools", "fake_sd"))

import ast
import board
import main
import panel
import state
import build_image
import sim


class OfflineBootTests(unittest.TestCase):
    def test_boot_py_is_only_the_safe_mode_check(self):
        path = os.path.join(ROOT, "app", "boot.py")
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
        tree = ast.parse(source)
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                imports.append((node.module or "").split(".")[0])
        self.assertEqual(imports, ["machine"])
        raised = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
                if isinstance(node.exc.func, ast.Name):
                    raised.append(node.exc.func.id)
        self.assertEqual(raised, ["RuntimeError"])
        names = set()
        attrs = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    names.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    attrs.add(node.func.attr)
        self.assertEqual(names, {"Pin", "RuntimeError"})
        self.assertEqual(attrs, {"value"})
        main_path = os.path.join(ROOT, "app", "main.py")
        with open(main_path, encoding="utf-8") as handle:
            main_tree = ast.parse(handle.read())
        called = []
        for node in main_tree.body:
            if isinstance(node, ast.FunctionDef) and node.name == "run":
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                        called.append(sub.func.id)
        self.assertIn("prepare", called)

    def test_missing_reader_json_is_ok_until_the_chord(self):
        with tempfile.TemporaryDirectory() as tmp:
            app = os.path.join(tmp, "app")
            sd = os.path.join(tmp, "sd")
            os.makedirs(app)
            os.makedirs(sd)
            hw = board.FakeHardware(sd, app)
            sys.modules.pop("setup_ap", None)
            self.assertEqual(main.prepare(sd, app, hw), "ok")
            self.assertNotIn("setup_ap", sys.modules)
            hw.pin_value("menu", 0)
            hw.pin_value("back", 0)
            self.assertEqual(main.prepare(sd, app, hw), "setup")

    def test_boot_then_step_shows_page_zero_then_a_partial(self):
        with tempfile.TemporaryDirectory() as tmp:
            build_image.build(tmp)
            extra = os.path.join(tmp, "books", "demo.s28.epbk")
            os.remove(extra)
            app = os.path.join(tmp, "app")
            os.makedirs(app)
            self.assertFalse(os.path.exists(os.path.join(app, "reader.json")))
            hw = board.FakeHardware(tmp, app)
            self.assertEqual(hw.pin_value("reed"), 1)
            sys.modules.pop("setup_ap", None)
            order = []
            real_sleep = hw.sleep_ms
            real_step = main.step

            def sleep_ms(ms):
                order.append("sleep")
                return real_sleep(ms)

            def step(item):
                order.append("step")
                return real_step(item)

            hw.sleep_ms = sleep_ms
            main.step = step
            try:
                main.run(hw)
            finally:
                main.step = real_step
            self.assertEqual(order[0], "sleep")
            self.assertEqual(hw.sleeps[0], 3000)
            self.assertEqual(order[1], "step")
            self.assertNotIn("setup_ap", sys.modules)
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 0)
            self.assertEqual(hw.last_kind, "full")
            self.assertIsNotNone(hw.last_image)
            sim._set_press(hw, "next")
            main.step(hw)
            self.assertEqual(state.load(tmp)["page"], 1)
            self.assertEqual(hw.last_kind, "partial")

    def test_run_draws_a_forced_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            hw = board.FakeHardware(tmp)
            original = main.step

            def boom(_hw):
                raise OSError("sd")

            main.step = boom
            out = io.StringIO()
            err = io.StringIO()
            try:
                with redirect_stdout(out), redirect_stderr(err):
                    main.run(hw)
            finally:
                main.step = original
            self.assertIn("reader start", out.getvalue())
            self.assertIn("OSError", err.getvalue())
            self.assertEqual(bytes(hw.last_image), bytes(panel.message_image("OSError sd")))
            self.assertEqual(hw.slept, 1)


if __name__ == "__main__":
    unittest.main()
