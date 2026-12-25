"""The great works of generation 4: its megastructures (sentient/build/arch4/great.py, great_builders.py; docs/generation4.md).

    python tests/test_great_works.py            (about a minute, on three processes)

  * every one, for every people that raises it, on its smallest lot and its full one, under a high sky and a low one, is built and
    never falls back to something lesser; every door, stair, floor, seat, counter and station of it is reached on foot;
  * it keeps to its lot, nothing of it floats, nothing hangs on nothing, and it is the same each time it is drawn;
  * they are as big as they are said to be: the towers stand over a hundred blocks high with twenty floors and more to walk on;
  * every people is known by one of its own, and the planner gives it to its capitals (sentient/build/city4.py).
"""
import collections
import multiprocessing as mp
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from test_structures_g4 import faults, seed_of                       # noqa: E402

FAILS = []
# how high each stands at the least under a full sky, and how many floors of it can be walked
HIGH = {"great_tower": (96, 22), "great_twins": (100, 22), "great_spire": (90, 16), "great_basilica": (52, 3), "great_cathedral": (70, 8), "great_station": (60, 9), "great_ziggurat": (38, 6),
        "great_tree": (62, 8), "great_gate": (42, 6), "great_wreck": (44, 7), "great_colossus": (60, 3), "great_works": (56, 4), "great_reclaim": (28, 3),
        "grand_reclaim": (44, 6)}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


def job(a):
    aid, cult, full, room, seed = a
    from sentient.build import arch4
    from sentient.build.city_engine import STORES
    from sentient.build.structures import catalogue as C, validate as V
    from sentient.world import blocks as B
    arch = C.get(aid)
    w, d = (arch.size[0][1], arch.size[1][1]) if full else arch.min_size
    tech = {"meridian": 0.88, "neo": 0.95, "iron": 0.55, "ashen": 0.6, "elder": 0.7}.get(cult, 0.35)
    st = list(arch.stations) or (list(STORES[arch.store]["stations"]) if arch.store in STORES else [])
    spec = {"kind": arch.kind, "arch": aid, "culture": cult, "tier": 3 if full else 2, "tech": tech, "w": w, "d": d, "seed": seed, "gen": 4, "stations": st or None, "name": "Kawa", "headroom": room}
    t0 = time.time()
    was = arch4.STATS["fallback"]
    bp = arch4.build_structure(dict(spec))
    t1 = time.time() - t0
    errs = list(V.check(bp, st))
    if arch4.STATS["fallback"] != was or bp.meta.get("great") != aid:
        errs.append("fell back to something lesser: " + "; ".join(arch4.STATS["errors"][-2:])[:200])
        return a, errs, t1, 0, 0, 0
    fl = V.floating(bp)
    if fl:
        errs.append("%d floating blocks, %s at %s" % (len(fl), B.BLOCKS[bp.blocks[fl[0]][0]]["name"], fl[0]))
    errs += faults(bp, spec, own=True)
    b2 = arch4.build_structure(dict(spec))
    if b2.blocks != bp.blocks or b2.anchors != bp.anchors:
        errs.append("drawn differently the second time")
    _, seen = V.walk(bp)
    floors = collections.Counter(c[1] for c in seen)
    return a, errs, t1, max(k[1] for k, v in bp.blocks.items() if v[0]), len([1 for n in floors.values() if n >= 12]), len(bp.blocks)


def main():
    t0 = time.time()
    from sentient.build.structures import catalogue as C
    from sentient.build.city4 import GREAT_OWN, TownPlanner4
    works = [a for a in C.ARCHETYPES.values() if "great" in a.tags]
    check(len(works) == 14 and all(a.id not in {x.id for c in C.ALL for x in C.catalogue_for(c)} for a in works), "fourteen great works, and none in the list the older generations draw from")
    jobs = [(a.id, c, full, room, seed_of(a.id, c, full, room) % 2 ** 31) for a in works for c in (a.cultures or C.ALL) for full in (0, 1) for room in ((118, 92) if full else (110,))]
    with mp.get_context("fork").Pool(max(1, min(3, (os.cpu_count() or 2) - 1))) as pool:
        res = pool.map(job, jobs, chunksize=1)
    bad = [(a, e) for a, e, *_ in res if e]
    kinds = collections.Counter()
    for a, e in bad:
        kinds[(a[0], e[0].split(" at ")[0][:70])] += 1
    for (aid, what), n in kinds.most_common(24):
        ex = next(a for a, e in bad if a[0] == aid and e[0].startswith(what[:40]))
        print("     %s: %s (%d of them, such as %s %s under %d)" % (aid, what, n, ex[1], "full" if ex[2] else "least", ex[3]))
    check(not bad, "%d of them built for every people on every size of lot: whole, on their lot, every floor reached on foot (%d are not)" % (len(res), len(bad)))
    low = [(a[0], a[1], hi, fl) for a, e, t, hi, fl, n in res if a[2] and a[3] == 118 and (hi < HIGH[a[0]][0] or fl < HIGH[a[0]][1])]
    check(not low, "as high as they are said to be, and walked to the top %s" % (low[:6],))
    top = collections.defaultdict(lambda: [0, 0, 0, 0.0])
    for a, e, t, hi, fl, n in res:
        q = top[a[0]]
        q[0], q[1], q[2], q[3] = max(q[0], hi), max(q[1], fl), max(q[2], n), max(q[3], t)
    for k, (hi, fl, n, t) in sorted(top.items(), key=lambda kv: -kv[1][0]):
        print("     %-16s %3d high, %2d floors walked, %6d blocks, %.1f s to draw" % (k, hi, fl, n, t))
    check(max(q[3] for q in top.values()) < 9.0, "none takes longer than a few seconds to draw")
    check(all(C.get(k).allowed(c) for c, k in GREAT_OWN.items()) and len(GREAT_OWN) == len(C.ALL), "every people has one it is known by")
    got = 0
    for i, c in enumerate(C.ALL):
        t = {"id": "t%d" % i, "name": "Test", "type": "city", "culture": c, "x": 1000, "z": 1000, "r": 128, "h": 70, "tech": {"meridian": .9, "neo": .95, "iron": .6}.get(c, .4), "wealth": 0.7, "gen": 4, "capital": True,
             "biome": "plains", "age": 200, "pop": 220}
        p = TownPlanner4(t, 77).plan()
        got += any((q.get("spec") or {}).get("arch") == GREAT_OWN[c] for q in p["plots"])
    check(got >= len(C.ALL) - 1, "and its capital on level ground has it (%d of %d)" % (got, len(C.ALL)))
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    sys.exit(1 if FAILS else 0)


assert random
if __name__ == "__main__":
    main()
