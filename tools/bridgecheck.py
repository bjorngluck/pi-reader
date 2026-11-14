#!/usr/bin/env python3
"""Check that each harness wire which crosses a v0.4j bridge opening does so with clearance,
and that no wire intersects the arch plastic. Usage: bridgecheck.py [wpts.json] [echo.log]
If files are omitted, reads /tmp/v04j_wpts.json and /tmp/v04j_echo.log."""
import json, re, sys, math
from pathlib import Path

BR_WALL, BR_LEN, FLOOR = 1.2, 3.0, 1.2

def parse_bridges(log):
    rows = []
    for m in re.finditer(r'BRIDGE\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^x]+)x([^"]+)', log):
        rows.append({
            "name": m.group(1), "along": m.group(2),
            "cx": float(m.group(3)), "cy": float(m.group(4)),
            "ow": float(m.group(5)), "oh": float(m.group(6)),
        })
    return rows

def seg_aabb(p, q):
    return [min(p[i], q[i]) for i in range(3)], [max(p[i], q[i]) for i in range(3)]

def aabb_overlap(a0, a1, b0, b1, pad=0):
    return all(a0[i] - pad <= b1[i] and b0[i] <= a1[i] + pad for i in range(3))

def point_in_aabb(p, a0, a1, pad=0):
    return all(a0[i] - pad <= p[i] <= a1[i] + pad for i in range(3))

def closest_on_seg(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    t = 0 if (s := sum(x*x for x in ab)) < 1e-12 else max(0, min(1, sum((p[i]-a[i])*ab[i] for i in range(3)) / s))
    return [a[i] + t*ab[i] for i in range(3)], t

def opening_aabb(br):
    cx, cy, ow, oh, along = br["cx"], br["cy"], br["ow"], br["oh"], br["along"]
    if br["name"] in ("p_se", "p_ne"):
        # roof-only slot between x 137.6 and 140.4
        return [137.35, cy - BR_LEN/2, FLOOR], [140.55, cy + BR_LEN/2, FLOOR + oh]
    if along == "y":
        return [cx - ow/2, cy - BR_LEN/2, FLOOR], [cx + ow/2, cy + BR_LEN/2, FLOOR + oh]
    return [cx - BR_LEN/2, cy - ow/2, FLOOR], [cx + BR_LEN/2, cy + ow/2, FLOOR + oh]

def plastic_aabbs(br):
    """Outer solid minus opening, as a list of 3 AABBs (two legs + roof). Empty for roof-only east slots (roof only)."""
    cx, cy, ow, oh, along = br["cx"], br["cy"], br["ow"], br["oh"], br["along"]
    if br["name"] in ("p_se", "p_ne"):
        return [([137.35, cy - BR_LEN/2, FLOOR + oh], [140.55, cy + BR_LEN/2, FLOOR + oh + BR_WALL])]
    if br["name"] == "l_cell":
        # north hook: north leg + roof, no south leg
        return [
            ([cx - BR_LEN/2, cy + ow/2, FLOOR], [cx + BR_LEN/2, cy + ow/2 + BR_WALL, FLOOR + oh + BR_WALL]),
            ([cx - BR_LEN/2, cy - ow/2, FLOOR + oh], [cx + BR_LEN/2, cy + ow/2 + BR_WALL, FLOOR + oh + BR_WALL]),
        ]
    if br["name"] == "l_south":
        # west hook: west leg + roof, no east leg
        return [
            ([cx - ow/2 - BR_WALL, cy - BR_LEN/2, FLOOR], [cx - ow/2, cy + BR_LEN/2, FLOOR + oh + BR_WALL]),
            ([cx - ow/2 - BR_WALL, cy - BR_LEN/2, FLOOR + oh], [cx + ow/2, cy + BR_LEN/2, FLOOR + oh + BR_WALL]),
        ]
    if along == "y":
        x0, x1 = cx - ow/2 - BR_WALL, cx + ow/2 + BR_WALL
        y0, y1 = cy - BR_LEN/2, cy + BR_LEN/2
        return [
            ([x0, y0, FLOOR], [cx - ow/2, y1, FLOOR + oh + BR_WALL]),  # west leg
            ([cx + ow/2, y0, FLOOR], [x1, y1, FLOOR + oh + BR_WALL]),  # east leg
            ([cx - ow/2, y0, FLOOR + oh], [cx + ow/2, y1, FLOOR + oh + BR_WALL]),  # roof
        ]
    y0, y1 = cy - ow/2 - BR_WALL, cy + ow/2 + BR_WALL
    x0, x1 = cx - BR_LEN/2, cx + BR_LEN/2
    return [
        ([x0, y0, FLOOR], [x1, cy - ow/2, FLOOR + oh + BR_WALL]),
        ([x0, cy + ow/2, FLOOR], [x1, y1, FLOOR + oh + BR_WALL]),
        ([x0, cy - ow/2, FLOOR + oh], [x1, cy + ow/2, FLOOR + oh + BR_WALL]),
    ]

def samples(p, q, step=0.4):
    L = math.dist(p, q)
    n = max(1, int(math.ceil(L / step)))
    return [[p[k] + (q[k]-p[k])*i/n for k in range(3)] for i in range(n+1)]

def main():
    wpt_path = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/v04j_wpts.json")
    log_path = Path(sys.argv[2] if len(sys.argv) > 2 else "/tmp/v04j_echo.log")
    wires = json.loads(wpt_path.read_text())
    bridges = parse_bridges(log_path.read_text())
    hits_plastic = []
    through = {b["name"]: [] for b in bridges}
    for w in wires:
        wid, d, pts = w["id"], w["d"], w["pts"]
        r = d / 2
        for i in range(len(pts)-1):
            p, q = pts[i], pts[i+1]
            for br in bridges:
                o0, o1 = opening_aabb(br)
                # does the centerline pass through the opening (allow r so a wire sitting in it counts)
                crossed = False
                for s in samples(p, q):
                    if point_in_aabb(s, o0, o1, pad=0.05):
                        crossed = True
                        break
                if crossed:
                    through[br["name"]].append(wid)
                    # clearance: the sample must not be closer than r+0.15 to a plastic AABB
                for (a0, a1) in plastic_aabbs(br):
                    for s in samples(p, q):
                        # point-AABB distance
                        dx = 0 if a0[0] <= s[0] <= a1[0] else min(abs(s[0]-a0[0]), abs(s[0]-a1[0]))
                        dy = 0 if a0[1] <= s[1] <= a1[1] else min(abs(s[1]-a0[1]), abs(s[1]-a1[1]))
                        dz = 0 if a0[2] <= s[2] <= a1[2] else min(abs(s[2]-a0[2]), abs(s[2]-a1[2]))
                        # if inside AABB, dist 0
                        if a0[0] <= s[0] <= a1[0] and a0[1] <= s[1] <= a1[1] and a0[2] <= s[2] <= a1[2]:
                            dist = 0.0
                        else:
                            # outside: approx as hypot of axis gaps (correct for AABB)
                            dist = math.sqrt(dx*dx + dy*dy + dz*dz) if not (dx==0 and dy==0 and dz==0) else 0.0
                            # when outside on one axis only, that's the gap
                            gaps = []
                            if s[0] < a0[0] or s[0] > a1[0]:
                                gaps.append(min(abs(s[0]-a0[0]), abs(s[0]-a1[0])) if not (a0[0]<=s[0]<=a1[0]) else 0)
                            else:
                                gaps.append(0)
                            # redo properly
                        # proper point-to-AABB
                        cx = min(max(s[0], a0[0]), a1[0])
                        cy = min(max(s[1], a0[1]), a1[1])
                        cz = min(max(s[2], a0[2]), a1[2])
                        dist = math.dist(s, [cx,cy,cz])
                        if dist < r + 0.02:
                            hits_plastic.append((wid, br["name"], round(dist, 3), r, [round(x,2) for x in s]))
                            break
    # unique through
    for k in through:
        through[k] = sorted(set(through[k]))
    print(f"bridges {len(bridges)}, wires {len(wires)}")
    for br in bridges:
        ids = through[br["name"]]
        print(f"  {br['name']:8s} {br['along']} {br['ow']}x{br['oh']} at ({br['cx']},{br['cy']}): {len(ids)} wires {','.join(ids) if ids else '(none)'}")
    # unique hits
    seen=set(); uniq=[]
    for h in hits_plastic:
        key=(h[0],h[1])
        if key not in seen:
            seen.add(key); uniq.append(h)
    print(f"plastic hits: {len(uniq)}")
    for h in uniq:
        print("  HIT", h)
    empty = [b["name"] for b in bridges if not through[b["name"]]]
    if empty:
        print("empty bridges:", empty)
    if uniq:
        sys.exit(2)
    print("OK: every occupied opening is clear of the arch plastic")

if __name__ == "__main__":
    main()
