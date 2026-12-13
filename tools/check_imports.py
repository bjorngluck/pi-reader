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


def _host_traceback(parents):
    """traceback is a host fallback only inside try/except ImportError."""
    for parent in parents:
        if not isinstance(parent, ast.Try):
            continue
        for handler in parent.handlers:
            if handler.type is not None and _is_import_error(handler.type):
                return True
    return False


def _walk(node, parents, allowed, hits):
    if isinstance(node, ast.Import):
        for alias in node.names:
            root = alias.name.split(".", 1)[0]
            if root == "traceback" and _host_traceback(parents):
                continue
            if root == "hmac" or root not in allowed:
                hits.append((node.lineno, "import %s" % alias.name))
    elif isinstance(node, ast.ImportFrom):
        if node.module is not None:
            root = node.module.split(".", 1)[0]
            if root == "traceback" and _host_traceback(parents):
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
