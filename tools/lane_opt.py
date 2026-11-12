#!/usr/bin/env python3
"""Local search over the loom lane vector LK (lane index per wire H01..H09, G01..G05, V03). Usage: cd case && python3 ../tools/lane_opt.py"""
import sys, random, itertools
sys.path.insert(0, "../tools")
import wirecheck as wc
def score(lk):
    w = wc.load(extra=["LK=[%s]" % ",".join(map(str, lk))])
    if len(w) < 40: return 1e9, []
    bad = wc.check(w)
    return sum(1 + (b[3] - b[2]) for b in bad), bad
def climb(lk):
    best, bad = score(lk)
    improved = True
    while improved and best > 0:
        improved = False
        moves = list(itertools.combinations(range(15), 2)) + [(i, 100 + u) for i in range(15) for u in range(20) if u not in lk]; random.shuffle(moves)
        for i, j in moves:
            c = lk[:]
            if j >= 100: c[i] = j - 100
            else: c[i], c[j] = c[j], c[i]
            if c[14] not in (7, 8, 9) or any(c[k] > 14 for k in range(9, 15)): continue
            s_, b = score(c)
            if s_ < best - 1e-9:
                lk, best, bad, improved = c, s_, b, True; break
    return lk, best, bad
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
gbest = None
POOL = list(range(20))
for r in range(int(sys.argv[2]) if len(sys.argv) > 2 else 6):
    if r == 0 and len(sys.argv) > 3:
        lk = [int(x) for x in sys.argv[3].split(",")]
    else:
      while True:
        lk = random.sample(POOL, 15)
        if lk[14] in (7, 8, 9) and all(x <= 14 for x in lk[9:]): break
    lk, best, bad = climb(lk)
    print("restart", r, lk, round(best, 2), len(bad), flush=True)
    if gbest is None or best < gbest[1]: gbest = (lk, best, bad)
    if best == 0: break
lk, best, bad = gbest
print("FINAL", lk, round(best, 2), len(bad))
for b in bad: print(*b)
