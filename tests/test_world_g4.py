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
from sentient.build.blueprint import rotate_xz
from sentient.sim.towns import town_directory                    # noqa: E402
from sentient.world import blocks as B, gen as G                 # noqa: E402
from sentient.world.chunk import H                               # noqa: E402
from sentient.world.terrain2 import LEAF_IDS                     # noqa: E402

SEED, SIZE = 11, 2048
WATER, AIR = B.bid("water"), 0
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
    stand = nav.node_ok                                        # (nobody goes over the crown of a tree that stands below him on the slope, and from there on to a roof)
    nav.node_ok = lambda w, x, y, z: None if (w.get(x, y - 1, z) or 0) in LEAF_IDS else stand(w, x, y, z)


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
    # (a ledge on a crag beyond the last houses is the country's, and nobody's fault)
    laid = lambda c: any(pl["x0"] - 6 <= c[0] <= pl["x1"] + 6 and pl["z0"] - 6 <= c[2] <= pl["z1"] + 6 for pl in plan["plots"]) \
        or any((c[0] + i, c[2] + j) in st for i in range(-5, 6) for j in range(-5, 6))               # noqa: E731
    traps = [q for q in pockets(w, ps, (s0[0], (sy[s0] >> 1) + 1, s0[1])) if laid(q[1])]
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
                    k = next((k for k in range(1, 40) if w.get(X + dx, y + dy - k, Z + dz) != AIR), 40)
                    if w.get(X + dx, y + dy - k, Z + dz) == WATER:
                        continue                               # (a river going down a step, a fall into its pool)
                    runs.append((X, y, Z))
                    break
    # nothing that ought to stand hangs in the air: under the foot of every pillar there is something solid, down to the street
    PIL = {B.KIT_ID[k] for k in ("column", "post", "pilaster", "buttress", "downpipe")}
    soft = ("none", "liquid", "cross", "layer", "carpet", "vine", "crop")
    hang = []
    for p in ctx.plan(t["id"])["plots"]:
        s = p.get("spec")
        if not s or s.get("ruined"):
            continue
        bp = ctx.blueprint(p["key"], p)
        for (x, y, z), v in bp.blocks.items():
            if v[0] in PIL and y >= 1:
                a, c_ = rotate_xz(x, z, bp.w, bp.d, p["rot"])
                X, Y, Z = p["x0"] + a, p["y"] + y, p["z0"] + c_
                if w.get(X, Y, Z) == v[0]:
                    u = w.get(X, Y - 1, Z)
                    if u is not None and (not u or B.SHAPE[u] in soft):
                        hang.append((s.get("arch") or s["kind"], B.BLOCKS[v[0]]["kit"], (X, Y, Z)))
    gates = [g for g in t.get("gates") or () if not any((int(g[0]) + dx, int(g[1]) + dz) in been for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2))]
    return {"name": t["name"], "type": t["type"], "culture": t["culture"], "plots": len(plan["plots"]), "doors": doors, "beds": beds, "steep": steep, "sunk": sunk, "off": off,
            "shut": shut, "inside": inside, "runs": runs, "gates": gates, "ngates": len(t.get("gates") or ()), "streets": len(st), "traps": traps, "hang": hang, "s": time.time() - t0}


def pockets(w, ps, start):
    """Where people get to (a step off a wall) and cannot leave again: [(cells, one of them)]."""
    s = {c: q[0] for c, q in ps.info.items() if c in ps.came}
    by = {}
    for (x, y, z) in s:
        by.setdefault((x, z), []).append(y)
    # (what lies at the edge of the ground made for the test leads on into the country)
    ok = {start} | {c for c in s if any(w.get(c[0] + dx, c[1], c[2] + dz) is None for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    # (and from the water's edge one swims)
    ok |= {c for c in s if any((w.get(c[0] + dx, c[1] - 1, c[2] + dz) or 0) == WATER or (w.get(c[0] + dx, c[1], c[2] + dz) or 0) == WATER for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    dq = collections.deque(sorted(ok))
    while dq:                                                  # whoever can step to a cell one can leave from can leave too
        x, y, z = c = dq.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for ay in by.get((x + dx, z + dz), ()):
                a = (x + dx, ay, z + dz)
                if a in ok:
                    continue
                rise = s[c] - s[a]
                if rise > nav.HOP_H or rise < -3.2:
                    continue
                if rise > nav.STEP + 1e-6:
                    b = w.get(x, y - 1, z) or 0
                    if B.SHAPE[b] not in ("cube", "farmland", "stairs") or B.FURNITURE[b] or B.CONTAINER[b] or B.IS_STATION[b]:
                        continue
                ok.add(a)
                dq.append(a)
        for ay in (y + 1, y - 1):                              # ladders go both ways
            a = (x, ay, z)
            if a in s and a not in ok and (nav.is_ladder(w, *a) or nav.is_ladder(w, *c)):
                ok.add(a)
                dq.append(a)
    left = {c for c in s if c not in ok}
    out = []
    while left:
        c0 = left.pop()
        part, dq = [c0], collections.deque([c0])
        while dq:
            x, y, z = dq.popleft()
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for ay in range(y - 3, y + 4):
                    a = (x + dx, ay, z + dz)
                    if a in left:
                        left.discard(a)
                        part.append(a)
                        dq.append(a)
        out.append((len(part), min(part)))
    return sorted(out, reverse=True)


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
        print("   %-14s traps %d (%d cells) %s" % (r["name"], len(r["traps"]), sum(q[0] for q in r["traps"]), r["traps"][:4]))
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
    held = sum(q[0] for r in res for q in r["traps"] if q[0] > 1)
    check(held <= 12, "there is a way back from wherever one can step down to (%d cells without) %s" % (held, [(r["name"], [q for q in r["traps"] if q[0] > 1][:3]) for r in res if any(q[0] > 1 for q in r["traps"])][:6]))
    check(n("hang") == 0, "every pillar stands on something (%d hang in the air) %s" % (n("hang"), show("hang")))
    check(n("runs") == 0, "water lies still (%d cells open to the air) %s" % (n("runs"), show("runs")))
    check(n("gates") == 0, "the roads of the country run into the streets (%d ends do not) %s" % (n("gates"), show("gates")))
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
