# Spec 4.1. AST scan of firmware/, including imports inside functions.
# Fails on a module outside the allowlist, on hmac, and on .hexdigest(.

import ast
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIRMWARE = os.path.join(ROOT, "firmware")
CONVENTIONS = os.path.join(ROOT, "docs", "CONVENTIONS.md")
EXTRA = {"version"}


def allowlist():
    text = open(CONVENTIONS, encoding="utf-8").read()
    for line in text.splitlines():
        if line.startswith("Import allowlist:"):
            return {part.strip() for part in line.split(":", 1)[1].split(",") if part.strip()}
    raise SystemExit("CONVENTIONS.md has no Import allowlist line")


def project_modules():
    names = set(EXTRA)
    for name in os.listdir(FIRMWARE):
        if name.endswith(".py"):
            names.add(name[:-3])
    return names


def firmware_files():
    found = []
    for dirpath, dirnames, names in os.walk(FIRMWARE):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for name in sorted(names):
            if name.endswith(".py"):
                found.append(os.path.join(dirpath, name))
    return found


def _is_import_error(expr):
    if isinstance(expr, ast.Name):
        return expr.id == "ImportError"
    if isinstance(expr, ast.Attribute):
        return expr.attr == "ImportError"
    if isinstance(expr, ast.Tuple):
        return any(_is_import_error(elt) for elt in expr.elts)
    return False


def _host_traceback(node, parents):
    """traceback is a host fallback.

    Allowed inside try/except ImportError, or when the same block checks
    sys.print_exception before the import (if/else, or a return after the check).
    """
    for parent in parents:
        if not isinstance(parent, ast.Try):
            continue
        for handler in parent.handlers:
            if handler.type is not None and _is_import_error(handler.type):
                return True
    for parent in parents:
        if isinstance(parent, ast.Module):
            return _guarded(parent.body, node, set())
    return False


def _mentions_print_exception(node):
    for child in ast.walk(node):
        if isinstance(child, ast.Attribute) and child.attr == "print_exception":
            return True
        if (
            isinstance(child, ast.Call)
            and isinstance(child.func, ast.Name)
            and child.func.id in ("getattr", "hasattr")
            and len(child.args) >= 2
            and isinstance(child.args[1], ast.Constant)
            and child.args[1].value == "print_exception"
        ):
            return True
    return False


def _probe_names(stmt):
    value = None
    targets = ()
    if isinstance(stmt, ast.Assign):
        value = stmt.value
        targets = stmt.targets
    elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
        value = stmt.value
        targets = (stmt.target,)
    if value is None or not _mentions_print_exception(value):
        return []
    names = []
    for target in targets:
        if isinstance(target, ast.Name):
            names.append(target.id)
    return names


def _test_guards(test, probes):
    if _mentions_print_exception(test):
        return True
    for child in ast.walk(test):
        if isinstance(child, ast.Name) and child.id in probes:
            return True
    return False


def _exits(body):
    for stmt in body:
        if isinstance(stmt, (ast.Return, ast.Raise)):
            return True
    return False


def _contains(stmt, target):
    if stmt is target:
        return True
    for child in ast.walk(stmt):
        if child is target:
            return True
    return False


def _try_fallback(stmt, import_node):
    checked = any(_mentions_print_exception(part) for part in stmt.body)
    if not checked:
        return False
    if any(_contains(handler, import_node) for handler in stmt.handlers):
        return True
    return any(_contains(part, import_node) for part in stmt.orelse)


def _guarded(body, import_node, probes):
    probes = set(probes)
    exited = False
    for stmt in body:
        if _contains(stmt, import_node):
            if isinstance(stmt, (ast.Import, ast.ImportFrom)):
                return exited
            if isinstance(stmt, ast.If) and _test_guards(stmt.test, probes):
                return True
            if isinstance(stmt, ast.Try) and _try_fallback(stmt, import_node):
                return True
            return _nested_guard(stmt, import_node, probes)
        probes.update(_probe_names(stmt))
        if isinstance(stmt, ast.If) and _test_guards(stmt.test, probes) and _exits(stmt.body):
            exited = True
    return False


def _nested_guard(stmt, import_node, probes):
    bodies = []
    if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        bodies.append(stmt.body)
    elif isinstance(stmt, ast.If):
        bodies.append(stmt.body)
        bodies.append(stmt.orelse)
    elif isinstance(stmt, ast.Try):
        bodies.append(stmt.body)
        bodies.append(stmt.orelse)
        bodies.append(stmt.finalbody)
        for handler in stmt.handlers:
            bodies.append(handler.body)
    elif isinstance(stmt, (ast.For, ast.While, ast.With)):
        bodies.append(stmt.body)
        bodies.append(stmt.orelse)
    for inner in bodies:
        if _guarded(inner, import_node, probes):
            return True
    return False


def _walk(node, parents, allowed, hits):
    if isinstance(node, ast.Import):
        for alias in node.names:
            root = alias.name.split(".", 1)[0]
            if root == "traceback" and _host_traceback(node, parents):
                continue
            if root == "hmac" or root not in allowed:
                hits.append((node.lineno, "import %s" % alias.name))
    elif isinstance(node, ast.ImportFrom):
        if node.module is not None:
            root = node.module.split(".", 1)[0]
            if root == "traceback" and _host_traceback(node, parents):
                pass
            elif root == "hmac" or root not in allowed:
                hits.append((node.lineno, "from %s" % node.module))
    elif isinstance(node, ast.Attribute) and node.attr == "hexdigest":
        hits.append((node.lineno, ".hexdigest"))
    for child in ast.iter_child_nodes(node):
        _walk(child, parents + (node,), allowed, hits)


def _hits(path, allowed):
    text = open(path, encoding="utf-8").read()
    tree = ast.parse(text, filename=path)
    hits = []
    _walk(tree, (), allowed, hits)
    return hits


def main():
    allowed = allowlist() | project_modules()
    bad = False
    for path in firmware_files():
        rel = os.path.relpath(path, ROOT)
        for line, what in _hits(path, allowed):
            bad = True
            print("%s:%s %s" % (rel, line, what))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
