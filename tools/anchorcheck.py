#!/usr/bin/env python3
"""v0.4s zip tie anchor check. Runs openscad on the case twice: the echo tables (ANCHOR| / ANCHORZ| / WPT|) and the
obstacle plan (part="obst_plan", with_guides=false: tray walls, pockets, bosses, hooks, insert and every part, no harness).
Per anchor it reports: block footprint gap to the nearest obstacle (must be >= 0.5), free floor in front of each slot end
(a za_band wide strip centred on the slot, must be >= za_clear), the wires lying over the block, and any overlap with
another anchor or its slot strips. Also checks the slot leaves the floor intact and the roof is >= 0.8.
Usage: anchorcheck.py [scad]   (run from case/). Exit 2 on any failure."""
import json, math, os, re, subprocess, sys, tempfile
from shapely.geometry import Polygon, box, LineString
from shapely.prepared import prep
scad = sys.argv[1] if len(sys.argv) > 1 else "pi_reader_case.scad"
tmp = tempfile.mkdtemp()
txt = subprocess.run(["openscad", "-D", 'part="none"', "-o", os.path.join(tmp, "n.stl"), scad], capture_output=True, text=True)
txt = txt.stdout + txt.stderr
svg = os.path.join(tmp, "o.svg")
subprocess.run(["openscad", "-D", 'part="obst_plan"', "-D", "with_guides=false", "-o", svg, scad], capture_output=True, text=True)
geo = None
for d in re.findall(r'd="([^"]+)"', open(svg).read()):
    for sub in re.split(r'(?=M )', d.strip()):
        pts = re.findall(r'(-?[\d.e+-]+),(-?[\d.e+-]+)', sub)
        if len(pts) < 3: continue
        P = Polygon([(float(a), -float(b)) for a, b in pts]).buffer(0)
        geo = P if geo is None else geo.symmetric_difference(P)
G = prep(geo)
zf, sh, roof, ztop, sw, clr, band = map(float, re.search(r'ECHO: "ANCHORZ\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^"]+)"', txt).groups())
an = []
for m in re.finditer(r'ECHO: "ANCHOR\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|(\[[^|]+\])\|(\[[^|]+\])\|([^"]*)"', txt):
    an.append(dict(n=m.group(1), al=m.group(2), a=float(m.group(3)), c=float(m.group(4)), W=float(m.group(5)), L=float(m.group(6)), fp=json.loads(m.group(7)), held=m.group(9)))
wires = {m.group(1): (float(m.group(2)), json.loads(m.group(3))) for m in re.finditer(r'ECHO: "WPT\|(\w+)\|([\d.]+)\|(\[.*?\]\])"', txt)}
def strip(x, side, d, w):   # free strip in front of one slot end, d deep, w wide (along the wire)
    if x["al"] == "x":
        y = x["c"] + side * x["W"] / 2
        return box(x["a"] - w / 2, min(y, y + side * d), x["a"] + w / 2, max(y, y + side * d))
    xx = x["c"] + side * x["W"] / 2
    return box(min(xx, xx + side * d), x["a"] - w / 2, max(xx, xx + side * d), x["a"] + w / 2)
def free_depth(x, side, w, maxd=30.0):
    if not G.intersects(strip(x, side, maxd, w)): return maxd
    lo, hi = 0.0, maxd
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if not G.intersects(strip(x, side, m, w)) else (lo, m)
    return lo
fail = []
if abs((zf + sh + roof) - ztop) > 1e-6 or roof < 0.8 - 1e-9: fail.append("roof / height")
print(f"anchors {len(an)}: slot {sw} x {sh} from the floor top z {zf} (floor not cut), roof {roof}, block top z {ztop}; rule: {clr} free in front of each slot end, strip {band} wide")
mins = []
for x in an:
    f = box(*x["fp"])
    gap = geo.distance(f)
    d = [free_depth(x, s, band) for s in (-1, 1)]
    d4 = [free_depth(x, s, sw) for s in (-1, 1)]
    over = []
    for wid, (dia, pts) in wires.items():
        ls = LineString([(p[0], p[1]) for p in pts])
        if ls.distance(f) < dia / 2: over.append(wid)
    ok = gap >= 0.5 - 1e-9 and min(d) >= clr - 1e-9
    if not ok: fail.append(x["n"])
    mins.append(min(d))
    cen = (x["a"], x["c"]) if x["al"] == "x" else (x["c"], x["a"])
    print(f"  {x['n']:7s} wires along {x['al']} at ({cen[0]:.2f}, {cen[1]:.2f}) block {x['L']:.0f} x {x['W']:.0f}  gap {gap:.2f}  slot ends free {d[0]:.2f} / {d[1]:.2f} (4.0 strip {d4[0]:.2f} / {d4[1]:.2f})  {'OK' if ok else 'FAIL'}  over it: {','.join(over)}  (holds {x['held']})")
for i in range(len(an)):
    for j in range(len(an)):
        if i == j: continue
        A, B = an[i], an[j]
        zone = box(*A["fp"]).union(strip(A, -1, clr, band)).union(strip(A, 1, clr, band))
        if zone.intersects(box(*B["fp"])): fail.append(f"{A['n']} zone x {B['n']}"); print("  OVERLAP", A["n"], "zone x", B["n"], "block")
print(f"min slot end clearance {min(mins):.2f}")
print("FAIL: " + ", ".join(fail) if fail else "all anchors pass")
sys.exit(2 if fail else 0)
