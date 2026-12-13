# Spec 1.3. Module-level or global-assigned buffers of 4096 bytes or more,
# or of a non-literal size, must be on the Buffer names line in CONVENTIONS.md.

import ast
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIRMWARE = os.path.join(ROOT, "firmware")
CONVENTIONS = os.path.join(ROOT, "docs", "CONVENTIONS.md")
LIMIT = 4096


def allow_names():
    text = open(CONVENTIONS, encoding="utf-8").read()
    for line in text.splitlines():
        if line.startswith("Buffer names:"):
            return {part.strip().strip("`") for part in line.split(":", 1)[1].split(",") if part.strip()}
    raise SystemExit("CONVENTIONS.md has no Buffer names line")


def _call_name(node):
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return ""


def _is_buffer(node):
    if not isinstance(node, ast.Call):
        return False
    name = _call_name(node)
    if name in ("bytearray", "memoryview", "FrameBuffer"):
        return True
    return name == "bytes" and bool(node.args)


def _size_problem(node):
    """True when the call is large or its size is not a literal under 4096."""
    name = _call_name(node)
    if name == "FrameBuffer":
        return True
    if not node.args:
        return True
    arg = node.args[0]
    if isinstance(arg, ast.Constant) and isinstance(arg.value, int):
        return arg.value >= LIMIT
    return True


def _targets(node):
    names = []
    for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
        if isinstance(target, ast.Name):
            names.append(target.id)
    return names


def _direct_globals(body):
    names = set()
    for child in body:
        if isinstance(child, ast.Global):
            names.update(child.names)
    return names


def _scan_body(body, globals_here, hits, rel):
    for node in body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            if isinstance(node, ast.AnnAssign):
                value = node.value
                names = _targets(ast.Assign(targets=[node.target], value=value))
            else:
                value = node.value
                names = _targets(node)
            if isinstance(value, ast.Call) and _is_buffer(value) and _size_problem(value):
                for name in names:
                    if name not in globals_here:
                        continue
                    hits.append((rel, node.lineno, name))
        elif isinstance(node, ast.FunctionDef):
            declared = _direct_globals(node.body)
            if declared:
                _scan_body(node.body, declared, hits, rel)
        elif isinstance(node, ast.ClassDef):
            class_names = set()
            for child in node.body:
                if isinstance(child, ast.Assign):
                    class_names.update(_targets(child))
            _scan_body(node.body, class_names, hits, rel)
        elif isinstance(node, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
            _scan_body(getattr(node, "body", []), globals_here, hits, rel)
            _scan_body(getattr(node, "orelse", []), globals_here, hits, rel)
            for handler in getattr(node, "handlers", []):
                _scan_body(handler.body, globals_here, hits, rel)
            _scan_body(getattr(node, "finalbody", []), globals_here, hits, rel)


def firmware_files():
    found = []
    for dirpath, dirnames, names in os.walk(FIRMWARE):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in sorted(names):
            if name.endswith(".py"):
                found.append(os.path.join(dirpath, name))
    return found


def main():
    allowed = allow_names()
    hits = []
    for path in firmware_files():
        rel = os.path.relpath(path, ROOT)
        tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
        module_names = set()
        for node in tree.body:
            if isinstance(node, ast.Assign):
                module_names.update(_targets(node))
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                module_names.add(node.target.id)
        _scan_body(tree.body, module_names, hits, rel)
    bad = False
    for rel, line, name in hits:
        if name in allowed:
            continue
        bad = True
        print("%s:%s %s" % (rel, line, name))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
