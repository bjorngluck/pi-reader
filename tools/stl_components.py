#!/usr/bin/env python3
"""Count connected components and flag non-manifold edges in a binary or ASCII STL."""
import struct, sys
from collections import defaultdict
from pathlib import Path

def load_stl(path):
    data = Path(path).read_bytes()
    if data[:5] == b"solid" and b"\x00" not in data[:80]:
        verts = []
        text = data.decode("ascii", "replace").splitlines()
        tri = []
        for ln in text:
            ln = ln.strip()
            if ln.startswith("vertex"):
                tri.append(tuple(round(float(x), 6) for x in ln.split()[1:4]))
                if len(tri) == 3:
                    verts.append(tuple(tri)); tri = []
        return verts
    n = struct.unpack_from("<I", data, 80)[0]
    tris = []
    off = 84
    for i in range(n):
        nums = struct.unpack_from("<12fH", data, off)
        off += 50
        v = ((round(nums[3], 6), round(nums[4], 6), round(nums[5], 6)),
             (round(nums[6], 6), round(nums[7], 6), round(nums[8], 6)),
             (round(nums[9], 6), round(nums[10], 6), round(nums[11], 6)))
        tris.append(v)
    return tris

def analyze(tris):
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def uni(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    edge_count = defaultdict(int)
    comps_tris = defaultdict(list)
    for t in tris:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            uni(a, b)
            e = (a, b) if a < b else (b, a)
            edge_count[e] += 1
    for t in tris:
        comps_tris[find(t[0])].append(t)
    roots = list(comps_tris)
    nonman = sum(1 for c in edge_count.values() if c != 2)
    open_e = sum(1 for c in edge_count.values() if c == 1)
    bad_e = sum(1 for c in edge_count.values() if c > 2)
    bounds = []
    for r in roots:
        ts = comps_tris[r]
        xs = [v[0] for t in ts for v in t]
        ys = [v[1] for t in ts for v in t]
        zs = [v[2] for t in ts for v in t]
        bounds.append((len(ts), (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))))
    bounds.sort(key=lambda b: -b[0])
    return len(tris), len(parent), len(roots), nonman, open_e, bad_e, bounds

if __name__ == "__main__":
    for p in sys.argv[1:]:
        tris = load_stl(p)
        ntri, nvert, ncomp, nonman, open_e, bad_e, bounds = analyze(tris)
        print(f"{p}: triangles={ntri} vertices={nvert} components={ncomp} "
              f"nonmanifold_edges={nonman} (open={open_e}, overshared={bad_e})")
        for i, b in enumerate(bounds, 1):
            print(f"  component {i}: tris={b[0]} x={b[1]} y={b[2]} z={b[3]}")
