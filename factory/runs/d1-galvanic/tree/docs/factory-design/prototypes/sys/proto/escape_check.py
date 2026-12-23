import sys
sys.path.insert(0, ".")
import check, walk
from grid import B, AIR
for size in ("small", "large"):
    h = check.build(1234, "harvest", size)
    plan = check.plan_of(h)
    g = h.g
    boxx = (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)
    starts = [tuple(d["stand"]) for d in h.devices if d["kind"] in ("galley", "somnarium", "galvanic") and d["a"][1] < -30][:2]
    # doors forced: interior sap doors become air (as a slack door forced open); the gate stays locked
    saved = {}
    for d in h.doors:
        for (x, y, z) in d["cells"]:
            for yy in (y, y + 1):
                saved[(x, yy, z)] = (g.get(x, yy, z), g.get_meta(x, yy, z))
                g.set(x, yy, z, AIR)
    w = walk.World(plan)
    for s in starts:
        R = walk.nav_reach(w, s, boxx, keys=False)
        print(size, "doors forced: from", s, "-> gate inside", (29, 1, 3) in R, "(%d cells)" % len(R))
    for (x, y, z), (b, m) in saved.items():
        g.set(x, y, z, b, m)
    w = walk.World(plan)
    for s in starts:
        R = walk.nav_reach(w, s, boxx, keys=False)
        decks = sorted({c[1] for c in R})
        print(size, "doors locked: from", s, "-> gate inside", (29, 1, 3) in R, "highest feet reached", max(decks), "cells", len(R))
    hub = next(tuple(d["stand"]) for d in h.devices if d["kind"] == "carousel")
    R = walk.nav_reach(w, hub, boxx, keys=False)
    print(size, "doors locked: from the hub -> surface?", any(c[1] >= 1 for c in R), "deck 2?", any(-26 <= c[1] <= -20 for c in R))
