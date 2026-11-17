#!/usr/bin/env python3
"""Wire-vs-wire clearance check. Usage: wirecheck.py [scad] ; runs openscad, reads WPT| lines, reports segment pairs closer than (d1+d2)/2 - 0.05.
Segments that share an endpoint (splices, a second wire on the same pad) are skipped, and so are pairs of the same net that start at a shared node."""
NODE = {'P01','H09','G01','S05'}
import tempfile
import os, re, subprocess, sys, itertools, math, json
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def segdist(p1, q1, p2, q2):
    u = sub(q1, p1); v = sub(q2, p2); w = sub(p1, p2)
    a = dot(u, u); b = dot(u, v); c = dot(v, v); d = dot(u, w); e = dot(v, w)
    D = a * c - b * b; sN, sD, tN, tD = 0, D, 0, D
    if D < 1e-9: sN, sD, tN, tD = 0.0, 1.0, e, c
    else:
        sN = b * e - c * d; tN = a * e - b * d
        if sN < 0: sN, tN, tD = 0.0, e, c
        elif sN > sD: sN, tN, tD = sD, e + b, c
    if tN < 0:
        tN = 0.0
        if -d < 0: sN = 0.0
        elif -d > a: sN = sD
        else: sN, sD = -d, a
    elif tN > tD:
        tN = tD
        if (-d + b) < 0: sN = 0.0
        elif (-d + b) > a: sN = sD
        else: sN, sD = (-d + b), a
    sc = 0.0 if abs(sN) < 1e-9 else sN / sD; tc = 0.0 if abs(tN) < 1e-9 else tN / tD
    dp = [w[i] + sc * u[i] - tc * v[i] for i in range(3)]
    return math.sqrt(dot(dp, dp))
def close(a, b): return all(abs(a[i] - b[i]) < 0.05 for i in range(3))
def load(scad="pi_reader_case.scad", extra=()):
    out = subprocess.run(["openscad", "-D", 'part="none"'] + [x for e in extra for x in ("-D", e)] + ["-o", os.path.join(tempfile.gettempdir(), "_wc%d.stl" % os.getpid()), scad], capture_output=True, text=True)
    txt = out.stdout + out.stderr
    wires = {}
    for m in re.finditer(r'ECHO: "WPT\|(\w+)\|([\d.]+)\|(\[.*?\]\])"', txt):
        wires[m.group(1)] = (float(m.group(2)), json.loads(m.group(3)))
    return wires
def check(wires):
    bad = []
    ids = list(wires)
    for A, B in itertools.combinations(ids, 2):
        d1, P = wires[A]; d2, Q = wires[B]; thr = (d1 + d2) / 2 - 0.05
        worst = None
        for i in range(len(P) - 1):
            for j in range(len(Q) - 1):
                if A in NODE and B in NODE and all(math.dist(m, (62.4, 12.7, 2.2)) < 4 for m in (P[i], Q[j])): continue   # wires bunch at the 3V3 splice
                ends = lambda W, k: [W[x] for x in (0, len(W) - 1) if x in (k, k + 1)]
                if any(math.dist(x, y) < 1.0 for x in ends(P, i) for y in ends(Q, j)): continue   # wire ends soldered to the same pad / splice / tact leg
                if any(close(x, y) for x in (P[i], P[i + 1]) for y in (Q[j], Q[j + 1])): continue
                d = segdist(P[i], P[i + 1], Q[j], Q[j + 1])
                if d < thr and (worst is None or d < worst[0]): worst = (d, i, j)
        if worst: bad.append((A, B, round(worst[0], 2), round(thr, 2), P[worst[1]], Q[worst[2]]))
    return bad

if __name__ == "__main__":
    scad = "pi_reader_case.scad"; extra = []
    for a in sys.argv[1:]:
        if a.startswith("-D"): extra.append(a[2:])
        else: scad = a
    w = load(scad, extra); bad = check(w)
    for b in bad: print("OVERLAP", *b)
    print("wires", len(w), "overlapping pairs", len(bad))
