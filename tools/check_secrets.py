# Spec 4.4. Report hostnames, IPv4, and long tokens in firmware/, docs/,
# gateway/, tools/, wiki/, README.md, CONTRIBUTING.md, SECURITY.md,
# AGENTS.md, CODE_OF_CONDUCT.md, and mkdocs.yml.
# Does not edit those files. Exit 1 when it finds a hit.

import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCAN = (
    os.path.join(ROOT, "firmware"),
    os.path.join(ROOT, "docs"),
    os.path.join(ROOT, "gateway"),
    os.path.join(ROOT, "tools"),
    os.path.join(ROOT, "wiki"),
    os.path.join(ROOT, "README.md"),
    os.path.join(ROOT, "CONTRIBUTING.md"),
    os.path.join(ROOT, "SECURITY.md"),
    os.path.join(ROOT, "AGENTS.md"),
    os.path.join(ROOT, "CODE_OF_CONDUCT.md"),
    os.path.join(ROOT, "mkdocs.yml"),
)
EXAMPLE_SUFFIXES = (".example.com", ".example.org", ".example.net")
ALLOWED_HOSTS = {
    "example.com",
    "example.org",
    "example.net",
    "localhost",
    "github.com",
    "pi-reader-docs.hacknow.info",
    "img.shields.io",
    "micropython.org",
    "python.org",
    "buymeacoffee.com",
    "contributor-covenant.org",
    "pool.ntp.org",
    "time.cloudflare.com",
    "pishop.co.za",
    "netram.co.za",
    "goblinhobbies.co.za",
    "latifelectronics.com",
    "mantech.co.za",
}
ALLOWED_IPV4 = {"0.0.0.0", "127.0.0.1", "192.0.2.10", "192.168.4.1"}
HASH_FILES = {
    "gateway/Dockerfile",
    "tools/gate.py",
    "tools/panel_lock.json",
    "tools/safe_lock.json",
}
HOST = re.compile(
    r"(?<![A-Za-z0-9_@])(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+"
    r"(?:com|org|net|info|io|za|uk|de|edu|gov|app|dev|cloud|xyz|me|co|us|eu)\b"
)
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
HEX = re.compile(r"\b[0-9a-fA-F]{32,}\b")
B64 = re.compile(r"\b[A-Za-z0-9+/]{40,}={0,2}\b")
SKIP_SUFFIX = (".pem", ".png", ".jpg", ".ttf", ".stl")


def _ipv4_ok(text):
    parts = text.split(".")
    if len(parts) != 4:
        return False
    try:
        nums = [int(part) for part in parts]
    except ValueError:
        return False
    return all(0 <= n <= 255 for n in nums)


def _host_ok(name):
    lower = name.lower().rstrip(".")
    if lower in ALLOWED_HOSTS:
        return True
    if any(lower.endswith("." + host) for host in ALLOWED_HOSTS):
        return True
    return any(lower.endswith(suffix) for suffix in EXAMPLE_SUFFIXES)


def scan_file(path):
    hits = []
    try:
        text = open(path, encoding="utf-8").read()
    except (OSError, UnicodeError):
        return hits
    rel = os.path.relpath(path, ROOT)
    for line_no, line in enumerate(text.splitlines(), 1):
        for match in HOST.finditer(line):
            if match.end() < len(line) and line[match.end()] == "(":
                continue
            if not _host_ok(match.group(0)):
                hits.append((rel, line_no, "hostname", match.group(0)))
        for match in IPV4.finditer(line):
            if _ipv4_ok(match.group(0)) and match.group(0) not in ALLOWED_IPV4:
                hits.append((rel, line_no, "ipv4", match.group(0)))
        for match in HEX.finditer(line):
            token = match.group(0)
            path = rel.replace("\\", "/")
            if path == "docs/FORMAT.md" and len(token) == 32:
                continue
            if path in HASH_FILES:
                continue
            hits.append((rel, line_no, "hex", "%d hex chars" % len(token)))
        for match in B64.finditer(line):
            token = match.group(0)
            if token.lower().startswith("http"):
                continue
            if re.fullmatch(r"[0-9a-fA-F]+", token):
                continue
            hits.append((rel, line_no, "base64", "%d base64 chars" % len(token)))
    return hits


def main():
    hits = []
    for base in SCAN:
        if os.path.isfile(base):
            hits.extend(scan_file(base))
            continue
        for dirpath, dirnames, names in os.walk(base):
            dirnames[:] = [
                d
                for d in dirnames
                if d not in ("__pycache__", "local", ".venv", ".venv-docs", "site")
            ]
            for name in sorted(names):
                if name == ".env" or name.endswith(SKIP_SUFFIX):
                    continue
                hits.extend(scan_file(os.path.join(dirpath, name)))
    for rel, line_no, kind, detail in hits:
        print("%s:%s %s %s" % (rel, line_no, kind, detail))
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
