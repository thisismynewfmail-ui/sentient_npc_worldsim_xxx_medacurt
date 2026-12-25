"""That every metropolis of a new world has its great reclamation works (docs/great-works.md, "Every one of them"), whatever the land and whoever its neighbours.

    python tests/test_metropolis.py            (about a minute, on three processes)

  * a dozen worlds as the game makes them - of several ages, crowded ones, islands, fjords, a land of rivers - and in them every metropolis: one works,
    whole, on dry and level ground that nothing else stands on, with a street at its door from which one walks to the square, and its wares in the town;
  * it has the room for that: no two towns reach into one another, and where there is any land the capitals of those who live in great cities are great cities;
  * where the ground for it was made in the water, there is no water under it, and none stands against its walls;
  * worlds made before this keep their towns: records of theirs are planned as they were, to the block.
"""
import collections
import hashlib
import json
import math
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

FAILS = []
# (seed, what is chosen on the New World screen)
WORLDS = [(7000, {"density": 1.0, "era": "future"}), (8091, {"terrain": "tropical", "era": "future"}), (8052, {"terrain": "fjords", "era": "future"}), (5000, {"era": "modern"}), (5031, {"era": "future"}),
          (8065, {"terrain": "great_rivers", "era": "modern"}), (8013, {"terrain": "archipelago", "era": "future"}), (1385, {}), (1539, {}), (1693, {}), (1000, {}), (5155, {"era": "industrial"})]
# towns of worlds made before (their "rev"), on flat land: a digest of all that is in their plans
BEFORE = {("neo", 0): "a610b54129c4", ("neo", 1): "30c735e11694", ("neo", 2): "964295cb65bf", ("meridian", 0): "0a60bad8aac8", ("meridian", 1): "a078bcc8543a", ("meridian", 2): "003f6f8a04b9"}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def works(t, seed):
    """(what is wrong with the works of a metropolis: [..], their plot)"""
    from sentient.build.city4 import TownPlanner4
    from sentient.world.lie import lie_of
    P = TownPlanner4(t, seed)
    p, lie, bad = P.plan(), lie_of(t), []
    arch = lambda pl: (pl.get("spec") or {}).get("arch")                                              # noqa: E731
    mine = [pl for pl in p["plots"] if arch(pl) == "grand_reclaim"]
    if len(mine) != 1:
        return ["it has %d" % len(mine)], None
    g, st, sy = mine[0], p["streets"], p["sy"]
    x0, z0, x1, z1 = g["x0"], g["z0"], g["x1"], g["z1"]
    if sorted((x1 - x0 + 1, z1 - z0 + 1)) != [89, 101]:
        bad.append("it is not whole: %d by %d" % (x1 - x0 + 1, z1 - z0 + 1))
    if any(lie.wet(x, z) for x in range(x0 - 2, x1 + 3, 2) for z in range(z0 - 2, z1 + 3, 2)):
        bad.append("it stands in the water")
    hs = [lie.at(x, z) for x in range(x0, x1 + 1, 10) for z in range(z0, z1 + 1, 8)]
    if max(hs) - min(hs) > 1.5 or abs(g["y"] - sum(hs) / len(hs)) > 2.0:
        bad.append("its ground is not level (%.1f to %.1f, its floor at %d)" % (min(hs), max(hs), g["y"]))
    if any((x, z) in st for x in range(x0, x1 + 1, 3) for z in range(z0, z1 + 1, 3)) or any(o is not g and o["x0"] <= x1 and o["x1"] >= x0 and o["z0"] <= z1 and o["z1"] >= z0 for o in p["plots"]):
        bad.append("something else is on its ground")
    path = g.get("path") or []
    if path:
        c0 = min((c for c in sy if c in st), key=lambda c: (c[0] - P.cx) ** 2 + (c[1] - P.cz) ** 2)
        seen, dq = {path[0]}, collections.deque([path[0]])
        while dq and c0 not in seen:
            c = dq.popleft()
            for dx, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                n = (c[0] + dx, c[1] + dz)
                if n in st and n not in seen and n in sy and c in sy and abs(sy[n] - sy[c]) <= 1:            # (half a step at a time)
                    seen.add(n)
                    dq.append(n)
        if c0 not in seen:
            bad.append("no way from its door to the square")
    else:
        bad.append("no street at its door")
    if not any((pl.get("spec") or {}).get("made") for pl in p["plots"]):
        bad.append("its wares are nowhere in the town")
    return bad, g


def under(wm, hist, seed, t, g):
    """The ground that was made for it, block by block: water in it or against its walls, and holes beside them."""
    from sentient.world import blocks as B, gen as G
    ctx, water = G.make_context(seed, wm.to_features(), list(hist.towns)), B.bid("water")
    chunks, wet, holes = {}, [], []
    for x in range(g["x0"] - 3, g["x1"] + 4):
        for z in range(g["z0"] - 3, g["z1"] + 4):
            if g["x0"] <= x <= g["x1"] and g["z0"] <= z <= g["z1"]:
                continue
            c = (x >> 4, z >> 4)
            ch = chunks.get(c)
            if ch is None:
                ch = chunks[c] = G.generate(ctx, *c)
            col = [ch.get(x & 15, y, z & 15) for y in range(g["y"] - 10, g["y"] + 4)]
            if water in col:
                wet.append((x, z))
            if not B.SOLID[col[8] or 0]:                                                           # (two under its floor there is ground)
                holes.append((x, z))
    return len(chunks), wet, holes


def world(a):
    seed, opts = a
    from sentient.world.genesis import create_world
    t0 = time.time()
    wm, hist, _ = create_world(seed, 2048, options=opts)
    towns = [t for t in hist.towns if not t.get("destroyed")]
    out = {"what": "%d %s" % (seed, ", ".join(opts.values() if all(isinstance(v, str) for v in opts.values()) else ["%s %s" % q for q in opts.items()]) or "mixed ages"), "bad": [], "n": 0, "made": []}
    for t in towns:
        if t["type"] != "metropolis":
            continue
        bad, g = works(t, seed)
        out["n"] += 1
        if bad:
            out["bad"].append((t["name"], t["culture"], t["r"], bad))
        fill = wm.sites[t["site"]].get("fill")
        if fill and g and not out["made"] and "terrain" in opts and opts["terrain"] != "tropical":
            n, wet, holes = under(wm, hist, seed, t, g)
            out["made"].append((t["name"], n, wet[:3], holes[:3]))
    out["meet"] = [(p["name"], q["name"]) for i, p in enumerate(hist.towns) for q in hist.towns[i + 1:] if math.hypot(p["x"] - q["x"], p["z"] - q["z"]) < (p["r"] + q["r"]) * 1.115]
    out["small"] = [t["name"] for t in towns if t.get("capital") and t["culture"] in ("meridian", "neo") and t["type"] != "metropolis" and not opts.get("terrain")]
    out["s"] = time.time() - t0
    return out


def digest(cult, rev):
    from sentient.build.city4 import TownPlanner4
    t = {"id": "t%d" % (rev + 7), "x": 1000, "z": 900, "h": 64, "r": 184, "type": "metropolis", "culture": cult, "tech": 0.94, "wealth": 0.6, "gen": 4, "androids": 1.0, "name": "Old Town", "capital": True,
         "civ": "c1", "families": ["Ash"], "notables": [], "gates": [[1000, 700], [1200, 900]]}
    if rev:
        t["rev"] = rev
    p = TownPlanner4(t, 77).plan()
    q = [[pl.get("x0"), pl.get("z0"), pl.get("x1"), pl.get("z1"), pl.get("y"), pl.get("rot"), pl.get("kind"), pl.get("path"), pl.get("spec")] for pl in p["plots"]]
    return hashlib.md5(json.dumps([q, sorted(map(list, p["streets"])), sorted([list(k), v] for k, v in p["sy"].items()), [sorted(f.items()) for f in p["features"]], p["districts"]],
                                  default=str, sort_keys=True).encode()).hexdigest()[:12]


def main():
    t0 = time.time()
    if "--digests" in sys.argv:
        print({k: digest(*k) for k in BEFORE})
        return 0
    with mp.get_context("fork").Pool(3, maxtasksperchild=1) as pool:
        old = pool.starmap_async(digest, list(BEFORE))
        res = pool.map(world, WORLDS, chunksize=1)
        old = dict(zip(BEFORE, old.get()))
    for r in res:
        print("     %-34s %2d of them   %.0f s%s" % (r["what"], r["n"], r["s"], "   (ground made for %s)" % r["made"][0][0] if r["made"] else ""))
    n, bad = sum(r["n"] for r in res), [(r["what"], q) for r in res for q in r["bad"]]
    check(n >= 50 and all(r["n"] for r in res), "a dozen worlds, %d metropolises, some in each" % n)
    check(not bad, "every one of them has its great works, dry, level and with a way to their door (%d have not) %s" % (len(bad), bad[:3]))
    meet, small = [(r["what"], q) for r in res for q in r["meet"]], [(r["what"], q) for r in res for q in r["small"]]
    check(not meet, "no two towns reach into one another (%d do) %s" % (len(meet), meet[:3]))
    check(not small, "and none has been made less of for want of room, where there is land (%s)" % small[:3])
    made = [q for r in res for q in r["made"]]
    check(made and not any(q[2] or q[3] for q in made), "where the ground was made in the water it is dry and whole round the walls: %s" % made)
    check(old == BEFORE, "towns of worlds made before are planned as they were (%s)" % ([k for k in BEFORE if old.get(k) != BEFORE[k]] or "all %d the same" % len(BEFORE)))
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
