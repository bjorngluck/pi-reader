#!/usr/bin/env python3
"""v0.4k bridge check. Runs openscad on the case, reads BRIDGE| / BRBOX| (solid boxes of each open hook) and WPT| (wire polylines).
Reports wires inside each bridge opening and any wire closer to bridge plastic than its radius + 0.05.
Usage: bridgecheck.py [scad]"""
import tempfile
import json, math, os, re, subprocess, sys
scad = sys.argv[1] if len(sys.argv) > 1 else "pi_reader_case.scad"
out = subprocess.run(["openscad", "-D", 'part="none"', "-o", os.path.join(tempfile.gettempdir(), "_bc%d.stl" % os.getpid()), scad], capture_output=True, text=True)
txt = out.stdout + out.stderr
wires = {m.group(1): (float(m.group(2)), json.loads(m.group(3))) for m in re.finditer(r'ECHO: "WPT\|(\w+)\|([\d.]+)\|(\[.*?\]\])"', txt)}
spec = {}
for m in re.finditer(r'ECHO: "BRIDGE\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^x]+)x([^|]+)\|([^|]+)\|([^"]+)"', txt):
    spec[m.group(1)] = dict(along=m.group(2), cx=float(m.group(3)), cy=float(m.group(4)), ow=float(m.group(5)), oh=float(m.group(6)), side=m.group(7), L=float(m.group(8)))
boxes = {}
for m in re.finditer(r'ECHO: "BRBOX\|([^|]+)\|(\[.*?\])"', txt):
    boxes.setdefault(m.group(1), []).append(json.loads(m.group(2)))
def samples(p, q, step=0.25):
    n = max(1, int(math.ceil(math.dist(p, q) / step)))
    return [[p[k] + (q[k] - p[k]) * i / n for k in range(3)] for i in range(n + 1)]
def dist_box(s, b):
    c = [min(max(s[k], b[k]), b[k + 3]) for k in range(3)]
    return math.dist(s, c)
def opening(n):
    b = spec[n]; z0, z1 = 1.2, 1.2 + b["oh"]
    if b["side"] == "bar": return [137.35, b["cy"] - b["L"] / 2, z0, 140.55, b["cy"] + b["L"] / 2, z1]
    if b["along"] == "y": return [b["cx"] - b["ow"] / 2, b["cy"] - b["L"] / 2, z0, b["cx"] + b["ow"] / 2, b["cy"] + b["L"] / 2, z1]
    return [b["cx"] - b["L"] / 2, b["cy"] - b["ow"] / 2, z0, b["cx"] + b["L"] / 2, b["cy"] + b["ow"] / 2, z1]
hits, through = [], {n: set() for n in spec}
for wid, (d, pts) in wires.items():
    r = d / 2
    for i in range(len(pts) - 1):
        S = samples(pts[i], pts[i + 1])
        for n in spec:
            o = opening(n)
            if any(dist_box(s, o) == 0 for s in S): through[n].add(wid)
            for b in boxes.get(n, []):
                dm = min(dist_box(s, b) for s in S)
                if dm < r + 0.05: hits.append((wid, n, round(dm, 3), r))
print(f"bridges {len(spec)}, wires {len(wires)}")
for n, b in spec.items():
    ids = sorted(through[n])
    print(f"  {n:9s} {b['along']} open {b['ow']}x{b['oh']} len {b['L']} leg {b['side']} at ({b['cx']},{b['cy']}): {len(ids)} wires {','.join(ids)}")
seen = set(); uniq = [h for h in hits if not ((h[0], h[1]) in seen or seen.add((h[0], h[1])))]
print("plastic hits:", len(uniq))
for h in uniq: print("  HIT", h)
empty = [n for n in spec if not through[n]]
if empty: print("empty bridges:", empty)
sys.exit(2 if uniq else 0)
