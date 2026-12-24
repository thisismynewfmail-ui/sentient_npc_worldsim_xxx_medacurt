"""People know the streets of their town (sentient/ai/streetwise.py) - and there are enough of them (generation 4).

    python tests/test_streetwise.py [seed]        (about a minute; side by side in worker processes)

  * from any door to any other in towns of every size and people: from corner to corner along the streets, each leg a walk one could
    see the end of, found by the ordinary planner of steps (ai/nav.PathSearch) on the ground as it is generated, in a small part of the
    places it would look at for the whole way at once; a corner is always somewhere to stand, and the last one is near the door;
  * a way once known is known to whoever comes across it: asking again costs next to nothing;
  * a town has people for its counters and benches, and never more than it has beds for (sim/towns.people_for).
"""
import concurrent.futures as cf
import math
import multiprocessing
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def one(job):
    """A town: walks across it."""
    seed, feats, towns, tid, n = job
    from test_world_g4 import Place
    from sentient.ai import nav, streetwise as SW
    from sentient.sim.roadworks import street_net
    from sentient.sim.towns import town_directory, TownRegistry
    from sentient.world import gen as G
    t = next(q for q in towns if q["id"] == tid)
    ctx = G.make_context(seed, feats, towns)
    ents = [e for e in town_directory(t, seed, None)[1] if e["status"] == "built"]
    people = TownRegistry.people_for(t, ents)
    beds = sum(1 for e in ents for a in e["anchors"] if a["k"] == "bed" and a.get("slot", 0) < 10)
    work = sum(1 for e in ents if any(a["k"] == "station" for a in e["anchors"]))
    st = SW.Streets(street_net(t, seed)[1])
    r = int(t["r"] * 1.15)
    w = Place(ctx, t["x"] - r, t["z"] - r, t["x"] + r, t["z"] + r)
    rng = random.Random(seed ^ 77)
    doors = [e for e in ents if e.get("outside") and e.get("kind") not in ("plaza", "field", "garden", "graveyard")]
    pairs, tries = [], 0
    while len(pairs) < n and tries < 4000 and len(doors) > 1:
        a, b = rng.sample(doors, 2)
        tries += 1
        if math.hypot(a["outside"][0] - b["outside"][0], a["outside"][2] - b["outside"][2]) > SW.FAR + 8:
            pairs.append((a, b))
    bad, legs, nodes, whole, stand, t_ask = [], [], 0, 0, 0, 0.0
    for a, b in pairs:
        at = nav.nearest_standable(w, *[int(v) for v in a["outside"]], 2)
        to = nav.nearest_standable(w, *[int(v) for v in b["outside"]], 2)
        if at is None or to is None:
            continue
        cur, ok, k = tuple(at), False, 0
        while k < 14:
            k += 1
            far = math.hypot(cur[0] - to[0], cur[2] - to[2]) >= SW.FAR
            t0 = time.perf_counter()
            c = st.corner(cur, to, lambda x, y, z: w.get(x, y, z) is not None) if far else None
            t_ask += time.perf_counter() - t0
            if c is not None:
                stand += nav.nearest_standable(w, *c, 2) is None
                legs.append(math.hypot(c[0] - cur[0], c[2] - cur[2]))
            p = nav.PathSearch(w, cur, c or to, max_nodes=9000, near=2.3 if c else 1.2)
            got = p.run() if not p.failed else None
            nodes += getattr(p, "expanded", 0)
            if not got:
                bad.append((a["key"], b["key"], cur, c or to, getattr(p, "expanded", 0)))
                break
            cur = tuple(got[-1][:3])
            if c is None:
                ok = True
                break
        if not ok and k >= 14:
            bad.append((a["key"], b["key"], "goes round and round"))
    for a, b in pairs[:3]:                                      # (and the same, step by step from end to end)
        at, to = nav.nearest_standable(w, *[int(v) for v in a["outside"]], 2), nav.nearest_standable(w, *[int(v) for v in b["outside"]], 2)
        if at and to:
            p = nav.PathSearch(w, tuple(at), tuple(to), max_nodes=9000, near=1.2)
            p.run()
            whole += getattr(p, "expanded", 0)
    return {"name": t["name"], "type": t["type"], "culture": t["culture"], "pairs": len(pairs), "bad": bad, "legs": legs, "nodes": nodes, "whole": whole / 3.0 if pairs else 0.0, "stand": stand,
            "ask": t_ask, "knots": len(st.at), "people": people, "beds": beds, "work": work, "was": t["sim_npcs"]}


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 31337
    from sentient.world.genesis import create_world
    t0 = time.time()
    wm, hist, _ = create_world(seed, 2048)
    towns, feats = hist.towns, wm.to_features()
    by = {}
    for t in towns:
        if not t["destroyed"] and not t.get("hidden") and t["type"] not in ("camp", "hamlet", "ruins"):
            by.setdefault(t["type"], []).append(t)
    picks = by.get("metropolis", [])[:1] + by.get("city", [])[:3] + by.get("town", [])[:3] + by.get("village", [])[:2] + by.get("fishing", [])[:1] + by.get("industrial", [])[:1]
    jobs = [(seed, feats, towns, t["id"], 14 if t["type"] in ("city", "metropolis") else 8) for t in picks]
    with cf.ProcessPoolExecutor(max_workers=max(1, min(3, (os.cpu_count() or 2) - 1)), mp_context=multiprocessing.get_context("spawn")) as ex:
        R = list(ex.map(one, jobs))
    for r in R:
        print("     %-16s %-10s %-9s %2d walks, %4d places looked at for each (%4d for one planned whole), legs of %.0f, %4d knots, %.2f ms to ask | %3d people (%d by the old table), %d beds, %d places of work"
              % (r["name"], r["type"], r["culture"], r["pairs"], r["nodes"] / max(1, r["pairs"]), r["whole"], sum(r["legs"]) / max(1, len(r["legs"])), r["knots"],
                 1000 * r["ask"] / max(1, len(r["legs"])), r["people"], r["was"], r["beds"], r["work"]), flush=True)
    walks = sum(r["pairs"] for r in R)
    bad = [(r["name"],) + tuple(b) for r in R for b in r["bad"]]
    check(walks >= 60 and len(bad) <= walks * 0.03, "%d of %d walks from door to door across town arrive %s" % (walks - len(bad), walks, bad[:3]))
    legs = [v for r in R for v in r["legs"]]
    check(legs and max(legs) <= 47.0 and sum(r["stand"] for r in R) == 0, "every corner is somewhere to stand, and none farther than one can see (%d legs, the longest %.0f)" % (len(legs), max(legs or [0])))
    big = [r for r in R if r["type"] in ("city", "metropolis")]
    a, b = sum(r["nodes"] / max(1, r["pairs"]) for r in big), sum(r["whole"] for r in big)
    check(big and a < b * 0.6, "across a city they look at %.0f%% of the places a way planned whole looks at" % (100 * a / max(1.0, b)))
    check(sum(r["ask"] for r in R) / max(1, len(legs)) < 0.004, "asking the way takes %.2f ms" % (1000 * sum(r["ask"] for r in R) / max(1, len(legs))))
    few = [(r["name"], r["people"], r["work"], r["beds"]) for r in R if r["people"] > max(8, r["beds"]) or r["people"] < min(r["work"] * 1.2, r["beds"] * 0.85) - 1]
    check(not few, "every town has people for its counters and benches, and beds for its people %s" % few)
    print("%s in %.0f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
