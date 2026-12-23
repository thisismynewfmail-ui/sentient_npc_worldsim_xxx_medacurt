"""Generation 4's worlds (docs/generation4.md): the land, the towns laid on it, and whether people can live there.

    python tests/test_world_g4.py            (about a minute, three processes)

Makes one small world and walks through towns of every kind in it as people do (ai/nav.py): from the square to every door, up
every street, out to every road.  Water must lie still, streets climb by steps one can walk up, things stand on something.
"""
import collections
import multiprocessing
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sentient.ai import nav                                      # noqa: E402
from sentient.build.city4 import TownPlanner4                    # noqa: E402
from sentient.sim.towns import town_directory                    # noqa: E402
from sentient.world import blocks as B, gen as G                 # noqa: E402
from sentient.world.chunk import H                               # noqa: E402

SEED, SIZE = 11, 2048
WATER, AIR = B.BY_NAME["water"], 0
FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class Place:
    """The generated chunks round a town, answering what ai/nav.py asks of a world."""

    def __init__(self, ctx, x0, z0, x1, z1):
        self.chunks = {(cx, cz): G.generate(ctx, cx, cz) for cx in range(x0 >> 4, (x1 >> 4) + 1) for cz in range(z0 >> 4, (z1 >> 4) + 1)}
        self.nav_cache = None

    def get(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        return None if ch is None or y < 0 or y >= H else ch.ids[(((x & 15) << 4) | (z & 15)) * H + y]

    def get_meta(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        return ch.meta[(((x & 15) << 4) | (z & 15)) * H + y] if ch is not None and 0 <= y < H else 0


CTX = None


def _start(seed, feats, towns):
    global CTX
    CTX = (seed, G.make_context(seed, feats, towns), {t["id"]: t for t in towns})


def town_checks(tid):
    seed, ctx, towns = CTX
    t = towns[tid]
    t0 = time.time()
    p = TownPlanner4(t, seed)
    plan = p.plan()
    sy, st, lvl = plan["sy"], plan["streets"], p.street_level
    xs, zs = [c[0] for c in st] + [t["x"]], [c[1] for c in st] + [t["z"]]
    for pl in plan["plots"]:
        xs += [pl["x0"], pl["x1"]]
        zs += [pl["z0"], pl["z1"]]
    x0, x1, z0, z1 = int(min(xs)) - 6, int(max(xs)) + 6, int(min(zs)) - 6, int(max(zs)) + 6
    w = Place(ctx, x0, z0, x1, z1)
    busy = {(f["x"] + q[0], f["z"] + q[2]) for f in plan["features"] for q in (f.get("b") or [(0, 0, 0)])}
    # what stands in the street makes room for its own foot (a lamp on a flight of steps): steps are judged where one walks
    steep = [(c, n) for c in st if lvl.get(c, -9) >= 0 and c not in busy for n in ((c[0] + 1, c[1]), (c[0], c[1] + 1))
             if lvl.get(n, -9) >= 0 and n not in busy and abs(sy[c] - sy[n]) > 1]
    # the streets are where the plan says: solid underfoot, open overhead
    railed = {c for c in st if B.SHAPE[w.get(c[0], (sy[c] >> 1) + 1, c[1]) or 0] == "kit"}       # (a rail along a drop)
    busy |= railed
    sunk = [c for c in st if c not in busy and lvl.get(c, -9) >= 0 and (not B.SOLID[w.get(c[0], sy[c] >> 1, c[1]) or 0]
                                                                       or nav.node_ok(w, c[0], (sy[c] >> 1) + 1, c[1]) is None)]
    # everyone can get everywhere: flood from the square
    s0 = min((c for c in st if lvl.get(c, -9) >= 0 and c not in busy and nav.node_ok(w, c[0], (sy[c] >> 1) + 1, c[1])),
             key=lambda c: (c[0] - t["x"]) ** 2 + (c[1] - t["z"]) ** 2)
    ps = nav.PathSearch(w, (s0[0], (sy[s0] >> 1) + 1, s0[1]), (s0[0], -4000, s0[1]), max_nodes=400000, allow_swim=False)
    ps.h = lambda x, y, z: 0.0
    ps.run()
    been = {(c[0], c[2]): c[1] for c in ps.came}
    flat = set(ps.came)
    off = [c for c in st if lvl.get(c, -9) >= 0 and c not in busy and c not in been]
    _, entries = town_directory(t, seed)
    shut, inside = [], []
    doors = beds = 0
    for e in entries:
        if e.get("status") not in (None, "built") or not e.get("door"):
            continue
        d = e["door"]
        doors += 1
        if (d[0], d[1], d[2]) not in flat:
            shut.append((e.get("arch") or e.get("kind"), e.get("kind"), tuple(d)))
            continue
        for a in e["anchors"]:
            if a["k"] == "bed" and a.get("s"):
                beds += 1
                if tuple(int(v) for v in a["s"]) not in flat:
                    inside.append((e.get("arch") or e.get("kind"), a["k"], tuple(a["s"])))
    # still water, and nothing of the ground hanging in the air
    runs = []
    for (cx, cz), ch in w.chunks.items():
        ids = ch.ids
        i = -1
        while True:
            i = _find(ids, WATER, i + 1)
            if i < 0:
                break
            y = i % H
            lx, lz = (i // H) >> 4, (i // H) & 15
            X, Z = cx * 16 + lx, cz * 16 + lz
            for dx, dy, dz in ((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
                if w.get(X + dx, y + dy, Z + dz) == AIR:
                    runs.append((X, y, Z))
                    break
    gates = [g for g in t.get("gates") or () if not any((int(g[0]) + dx, int(g[1]) + dz) in been for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2))]
    return {"name": t["name"], "type": t["type"], "culture": t["culture"], "plots": len(plan["plots"]), "doors": doors, "beds": beds, "steep": steep, "sunk": sunk, "off": off,
            "shut": shut, "inside": inside, "runs": runs, "gates": gates, "ngates": len(t.get("gates") or ()), "streets": len(st), "s": time.time() - t0}


def _find(ids, v, i):
    """The next cell of a chunk that holds a block, from i on (-1: none)."""
    try:
        return ids.index(v, i)
    except ValueError:
        return -1


def main():
    from sentient.world.genesis import create_world
    t0 = time.time()
    wm, hist, _ = create_world(SEED, SIZE, version=4)
    towns = list(hist.towns.values()) if isinstance(hist.towns, dict) else list(hist.towns)
    feats = wm.to_features()
    print("a world of %d towns in %.1fs" % (len(towns), time.time() - t0))
    by = collections.defaultdict(list)
    for t in sorted(towns, key=lambda q: (q["r"], q["id"])):
        by[t["type"]].append(t)
    pick = []
    for ty, ts in by.items():
        pick += ts[:1] + (ts[-1:] if ty in ("village", "town", "hamlet", "fishing", "mining") and len(ts) > 1 else [])
    if "--all" in sys.argv:
        pick = towns
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    if names:                                                  # (only these towns)
        pick = [t for t in towns if t["name"] in names]
    pick.sort(key=lambda q: -q["r"])
    with multiprocessing.get_context("fork").Pool(3, _start, (SEED, feats, towns)) as pool:
        res = pool.map(town_checks, [t["id"] for t in pick], chunksize=1)
    for r in res:
        print("   %-14s %-11s %-9s plots %3d doors %3d beds %3d streets %5d  %.0fs   steep %d sunk %d cut off %d shut %d beds shut %d running %d gates %d/%d" % (
            r["name"], r["type"], r["culture"], r["plots"], r["doors"], r["beds"], r["streets"], r["s"], len(r["steep"]), len(r["sunk"]), len(r["off"]), len(r["shut"]),
            len(r["inside"]), len(r["runs"]), r["ngates"] - len(r["gates"]), r["ngates"]))
    n = lambda k: sum(len(r[k]) for r in res)                                                        # noqa: E731
    show = lambda k: [(r["name"], r[k][:3]) for r in res if r[k]][:5]                                # noqa: E731
    cells, doors, beds = sum(r["streets"] for r in res), sum(r["doors"] for r in res), sum(r["beds"] for r in res)
    check(n("steep") == 0, "streets climb by half steps only (%d steeper) %s" % (n("steep"), show("steep")))
    check(n("sunk") <= cells * 0.002, "streets are solid underfoot and open overhead (%d of %d not) %s" % (n("sunk"), cells, show("sunk")))
    check(n("off") <= cells * 0.002, "every street is joined to the square (%d of %d cells not) %s" % (n("off"), cells, show("off")))
    check(n("shut") == 0, "every door can be walked to from the square (%d of %d not) %s" % (n("shut"), doors, show("shut")))
    check(n("inside") <= beds * 0.01, "every bed can be walked to from the square (%d of %d not) %s" % (n("inside"), beds, show("inside")))
    check(n("runs") == 0, "water lies still (%d cells open to the air) %s" % (n("runs"), show("runs")))
    check(n("gates") == 0, "the roads of the country run into the streets (%d ends do not) %s" % (n("gates"), show("gates")))
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
