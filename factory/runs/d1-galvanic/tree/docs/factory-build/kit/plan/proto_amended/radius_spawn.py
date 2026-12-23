import sys, math, random, collections
sys.path.insert(0, ".")
import check, walk
from sentient.core.rng import hash64
from sentient.ai import nav
for size in ("small", "medium", "large"):
    h = check.build(1234, "harvest", size)
    R, w = check.walks(h, verbose=False)
    r = max(math.hypot(c[0] + 0.5 - 30, c[2] + 0.5 - 30) for c in R if c[1] < 0)
    floors = {1: "surface", -14: "d1", -25: "d2", -36: "d3"}
    rng = random.Random(hash64(1234, "hollow2:spawn"))
    out = {}
    for fy, dk in floors.items():
        cand = [c for c in R if c[1] == fy and c not in h.reserved and (c[0], c[1] - 1, c[2]) not in h.reserved
                and not (fy == 1 and 22 <= c[0] <= 34 and 6 <= c[2] <= 18)
                and all((c[0] + dx, c[1], c[2] + dz) in R for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        cand.sort()
        rng.shuffle(cand)
        picked = []
        for gap in (6, 4, 3, 2, 1):
            for c in cand:
                if len(picked) >= 12:
                    break
                if c in picked:
                    continue
                if all(abs(c[0] - p[0]) + abs(c[2] - p[2]) >= gap for p in picked):
                    picked.append(c)
            if len(picked) >= 12:
                break
        out[dk] = (len(cand), len(picked), (max(p[0] for p in picked) - min(p[0] for p in picked)) if picked else 0)
    print(size, "max walkable r below ground %.1f" % r, "| spawn (candidates, picked, x spread):", out)
