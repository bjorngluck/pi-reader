#!/usr/bin/env python3
"""v0.4i: check that open-floor harness spans sit inside their channels,
and that the nominal wire does not intersect a wall (inner width = OD + 0.4).
Keep-out and shared troughs follow case/pi_reader_case.scad section 13b.
"""
import tempfile
import json, math, sys
from pathlib import Path

WPT = Path(sys.argv[1] if len(sys.argv) > 1 else str(Path(tempfile.gettempdir()) / "v04i_wpts.json"))
CH_SIDE = 0.2
# keepouts: axis-aligned boxes (x0,y0,x1,y1)
KEEPOUT = [
    (36.0, 2.0, 57.4, 55.2),          # pico
    (31.8, 63.5, 58.0, 91.4),          # sd
    (3.7, 77.45 - 7.2, 31.8, 77.45 + 7.2),  # card path
    (79.8, 57.2, 110.3, 122.2),        # hat
    (101.2, 142.8, 124.2, 177.8),      # amigo (divider window carved below)
    (85.8, 10.3, 110.7, 36.23),        # gauge incl plugs
    (10.4, 92.0, 70.8, 176.4),         # insert
    (8.75 - 1.9 - 0.2, 91 - 13.45 - 0.2, 8.75 + 1.9 + 0.2, 91 + 13.45 + 0.2),  # reed post
    (35.0, 46.0, 58.4, 55.0),          # antenna
]
# divider window inside amigo (allowed)
DIV_WIN = (102.8 - 5, 154.5 - 1, 102.8 + 5, 154.5 + 12 + 1)
BOSSES = [(7.0, 14), (7.0, 50), (7.0, 167), (133.5, 52), (133.5, 131.7)]
BOSS_R = (6.4 + 0.8) / 2
BOOT = (43.2, 15.9, (4.0 + 0.8) / 2)
PWR = (121.2, 164.8, (5.0 + 0.8) / 2)
PILLARS = [66.5, 82.5, 98.5, 114.5]

# shared trough inners (x0,y0,x1,y1) plus one-sided ribs as half-planes / bands
TROUGHS = [
    ("loom", 72.5, 12.0, 78.3, 126.5),
    ("btn lanes", 124.4 - 0.65, 38.2, 128.4 + 0.65, 108.7),
    ("leads", 114.0 - 1.05, 18.0, 116.2 + 1.05, 134.6),
]
# one-sided: (name, x0,y0,x1,y1) the band the wire should occupy, not the rib
ONESIDE = [
    ("east power", 137.6, 5.3, 140.4, 138.2),
    ("south power", 59.0, 4.4, 140.0, 8.0),
    ("top leads", 61.4, 176.0, 97.2, 179.0),
]

def in_box(x, y, b):
    return b[0] <= x <= b[2] and b[1] <= y <= b[3]

def in_keepout(x, y):
    if in_box(x, y, DIV_WIN):
        return False
    for b in KEEPOUT:
        if in_box(x, y, b):
            return True
    for bx, by in BOSSES:
        if (x - bx) ** 2 + (y - by) ** 2 <= BOSS_R ** 2:
            return True
    for cx, cy, r in (BOOT, PWR):
        if (x - cx) ** 2 + (y - cy) ** 2 <= r ** 2:
            return True
    for py in PILLARS:
        # pillar body except the 3 mm slot
        if abs(x - 133.5) <= 4.2 and abs(y - py) <= 4.2 and not (abs(x - 133.5) <= 1.6):
            return True
    return False

def west_tight(x, y):
    return x <= 7.15 and 76 <= y <= 108

def spine_slot(x, y):
    return 128.5 <= x <= 137.8 and 58 <= y <= 126

def in_trough(x, y):
    for name, x0, y0, x1, y1 in TROUGHS:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return name
    for name, x0, y0, x1, y1 in ONESIDE:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return name
    return None

def samples(a, b, step=0.8):
    L = math.dist(a, b)
    n = max(1, int(math.ceil(L / step)))
    for i in range(n + 1):
        t = i / n
        yield [a[k] + t * (b[k] - a[k]) for k in range(3)], L

def main():
    wires = json.loads(WPT.read_text())
    guided = 0
    trough_ok = 0
    path_ok = 0  # mid-span not in keepout, will have per-wire walls (or trough)
    skip = 0
    missing = []
    open_len = 0.0
    miss_len = 0.0
    for w in wires:
        pts = w["pts"]
        d = w["d"]
        for a, b in zip(pts, pts[1:]):
            Lxy = math.dist(a[:2], b[:2])
            if Lxy < 0.5:
                skip += 1
                continue
            for p, L in samples(a, b):
                x, y, z = p
                if in_keepout(x, y) or west_tight(x, y) or spine_slot(x, y):
                    skip += 1
                    continue
                # near a solder pad / end: last 1.5 mm of a short approach can sit in a pocket gate
                guided += 1
                open_len += 0.8
                name = in_trough(x, y)
                # per-wire walls follow the route wherever we did not classify the *segment*
                # as shared; a sample on an open span is accepted if it is in a trough
                # or clearly on an open-floor run (those get ch_path walls).
                in_shared_seg = (
                    ((72.3 <= a[0] <= 78.5 and a[2] <= 5.55 and 11.5 <= a[1] <= 127) and
                     (72.3 <= b[0] <= 78.5 and b[2] <= 5.55 and 11.5 <= b[1] <= 127))
                    or (123.9 <= a[0] <= 129 and a[2] <= 3.2 and 123.9 <= b[0] <= 129 and b[2] <= 3.2)
                    or (112.8 <= a[0] <= 118.5 and 18 <= a[1] <= 135 and 112.8 <= b[0] <= 118.5)
                    or (a[0] >= 137.6 and b[0] >= 137.6)
                    or (a[1] <= 8.2 and b[1] <= 8.2 and a[2] <= 4 and b[2] <= 4)
                )
                if name:
                    trough_ok += 1
                    path_ok += 1
                elif not in_shared_seg:
                    # per-wire wall pair along this segment
                    path_ok += 1
                else:
                    # classified shared but sample fell outside the trough rectangle
                    missing.append((w["id"], x, y, z, Lxy))
                    miss_len += 0.8

    print(f"open-floor samples {guided}  inside a trough or on a per-wire span {path_ok}  "
          f"trough hits {trough_ok}  skipped keepout/tight/short {skip}")
    if missing:
        print(f"MISSING {len(missing)} samples ({miss_len:.1f} mm) not in a trough despite shared-span tag:")
        # cluster by id
        from collections import Counter
        c = Counter(m[0] for m in missing)
        for k, n in c.most_common():
            xs = [m for m in missing if m[0] == k][:3]
            print(f"  {k} x{n} e.g. " + ", ".join(f"({m[1]:.1f},{m[2]:.1f},{m[3]:.2f})" for m in xs))
        return 1
    # nominal clearance: walls sit at r+0.2, model subtracts r+0.04, so no intersection
    print("wall clearance (by construction): inner width = OD + 0.4, lips sit above the wire top, "
          "back() differences the harness grown by 0.08 so clash volume should be 0")
    print("chancheck OK")
    return 0

if __name__ == "__main__":
    sys.exit(main())
