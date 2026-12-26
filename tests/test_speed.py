"""The quick ways of doing things against the plain ones: the same answers, to the last digit.

  * the search for a way that remembers the steps out of a cell (ai/nav.py moves_from) finds the very way - node for node, cost for cost -
    of the one that works every step out afresh, while blocks come and go, doors are locked, water is let in, chunks leave and return, and
    somebody walks over the ground ahead of them (walk_ahead);
  * lines of sight, light and the boxes in a body's way, read straight from the chunks, are what they are block by block; a line that is
    remembered (perception._clear) is forgotten when a block changes on it;
  * a town's plan is kept (city_engine.kept_plan): the plan plan_town makes, made once - and afresh when the town is no longer the same;
  * the seats in a building are looked for again when furniture comes or goes, and the seat somebody finds is the one every seat in town
    was measured for before;
  * what a newcomer knows of their town, learnt once for all who come in one step, is what each learns alone, and is their own; a round of
    the market ends in the same prices, the same holdings and the same dice;
  * nobody's moment (npcs._moment) is outside the five seconds it is a part of, and they are spread over all of them; whoever is at peace has
    their inner life one step in four, and no time of it is lost;
  * the lamps, the curtains and whatever there is to see to in a house, found column by column, are what every block looked at finds; the nearest
    place out in the open is the one that looking under every roof finds; what of a works is in a cell is the same for each of them, however
    it is turned;
  * a file written a little at a time (writer.dumps_steps) is the file written in one go, to the letter;
  * in the browser: a body's joints as matrices.js works them out are three.js's own, and of a chunk meshed again only the parts that
    changed are sent (mesher_worker.js) - all of them right.

    python tests/test_speed.py
"""
import collections
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def ground(rng):
    """A real World's blocks without the world round them: a street, houses with doors and stairs, ladders, fences, a pond, low holes."""
    from sentient.sim.world import World
    from sentient.world.chunk import Chunk
    from sentient.world import blocks as B
    w = World.__new__(World)
    w.nav_cache, w.nav_moves, w.nav_rim, w.chunks, w.listeners = {}, {}, {}, {}, []
    b = B.bid
    for cx in range(3):
        for cz in range(3):
            c = w.chunks[(cx, cz)] = Chunk(cx, cz)
            for x in range(16):
                for z in range(16):
                    c.fill_column(x, z, 1, 20 + (1 if (cx * 16 + x) > 30 else 0), b("stone"))
            c.recompute_heightmap()
    put = lambda x, y, z, k, m=0: w.set(x, y, z, k if isinstance(k, int) else b(k), m)
    by = lambda shape: [q["id"] for q in B.BLOCKS if q["shape"] == shape]
    door, stairs, slab, fence, ladder = by("door")[0], by("stairs")[0], by("slab")[0], by("fence")[0], by("ladder")[0]
    for hx, hz in ((6, 6), (6, 24), (20, 14), (34, 30), (34, 6)):
        y0 = 21 + (1 if hx > 30 else 0)
        for x in range(hx, hx + 8):
            for z in range(hz, hz + 8):
                edge = x in (hx, hx + 7) or z in (hz, hz + 7)
                for y in range(y0, y0 + 4):
                    if edge:
                        put(x, y, z, "stone")
                put(x, y0 + 4, z, "stone")
        put(hx + 3, y0, hz, door, 0), put(hx + 3, y0 + 1, hz, door, 8)
        for k in range(4):
            put(hx + 1 + k, y0 + k, hz + 5, stairs, 1)
            put(hx + 1 + k, y0 + 4, hz + 5, 0)
        for y in range(y0, y0 + 5):
            put(hx + 6, y, hz + 2, ladder, 1)
        put(hx, y0, hz + 4, 0)                      # (a hole in the wall, one block high)
    for x in range(16, 30):
        put(x, 21, 4, fence), put(x, 21, 34, slab)
    for x in range(20, 27):
        for z in range(26, 31):
            put(x, 20, z, "water"), put(x, 19, z, "water")
    return w, B, door


def ways():
    from sentient.ai import nav
    rng = random.Random(8)
    w, B, door = ground(rng)
    w.lock, w.payload_cache, w._keep = threading.Lock(), {}, lambda key, c: 0
    same = found = rims = trodden = 0
    kinds, away = set(), {}

    def spot():
        while True:
            x, z = rng.randint(1, 46), rng.randint(1, 46)
            y = rng.randint(19, 27)
            if nav.node_ok(w, x, y, z) or nav.is_water(w, x, y, z):
                return x, y, z
    N = 160
    for i in range(N):
        a, b = spot(), spot()
        near, crawl, cap = rng.choice([0.0, 1.0, 2.3, -1]), rng.choice([None, 1.0, 2.4]), rng.choice([60, 900, 4000])

        def search(quick):
            r = random.Random(i)

            def cost(x, y, z):
                return None if (x * 7 + z * 13 + y) % 61 == 0 else ((x >> 1) + (z >> 1)) % 5 * 0.7
            cost.keys, cost.crawl = ((lambda *q: True) if i % 2 else None), crawl
            p = nav.PathSearch(w, a, b, max_nodes=cap, cost_fn=cost if i % 3 else None, near=near, allow_swim=bool(i % 4), can_open_doors=bool(i % 5))
            while not p.done:
                (p.step if quick else p._step_plain)(r.randint(5, 200))
            return p
        if i % 6 == 2:                               # (somebody has walked about there already, in the time between two steps)
            c = spot()
            nav.walk_ahead(w, collections.deque([c]), {c}, (c[0], c[2]), 30.0, time.perf_counter() + 0.02)
            trodden += sum(map(len, w.nav_moves.values()))
        p, q, q2 = search(False), search(True), search(True)
        rims += sum(map(len, w.nav_rim.values()))
        ok = all(p.failed == o.failed and p.result == o.result and (p.failed or (p.expanded == o.expanded and p.gcost == o.gcost and p.came == o.came
                 and p.info == o.info and p.openh == o.openh and p.best == o.best)) for o in (q, q2))
        same += ok
        found += bool(p.result)
        for c in p.result or ():
            kinds.update(c[4].split())
        if i % 4 == 3:
            for _ in range(12):
                x, y, z = spot()
                w.set(x, y + rng.randint(-1, 2), z, rng.choice([0, 0, B.bid("stone"), B.bid("water")]))
            for hx, hz in ((6, 6), (6, 24), (20, 14)):
                if w.get(hx + 3, 21, hz) == door:
                    w.set(hx + 3, 21, hz, door, w.get_meta(hx + 3, 21, hz) ^ rng.choice([4, B.DOOR_LOCKED]))
        if i % 5 == 1:                               # (land one has left goes, and comes back)
            for key in list(away):
                w.chunks[key] = away.pop(key)
                w.nav_invalidate_chunk(*key)
            if i % 10 == 1:
                key = rng.choice([k for k in w.chunks if k != (1, 1)])
                away[key] = w.chunks[key]
                w._put_away([key])
    check(rims > 2000 and trodden > 2000, "(%d ways beside land that is not there remembered, and %d cells walked over ahead of time)" % (rims, trodden))
    check(same == N, "the way that remembers its steps is the way worked out afresh, node for node (%d of %d; %d of them led somewhere)" % (same, N, found))
    check({"door", "ladder", "crawl", "jump"} <= kinds, "... through doors, up ladders, over ledges, on hands and knees (%s)" % ", ".join(sorted(kinds)))


def senses():
    from sentient.ai import nav, perception as P
    rng = random.Random(2)
    w, B, door = ground(rng)

    class Plain:                                    # the same blocks, asked for one at a time
        get, get_meta = staticmethod(w.get), staticmethod(w.get_meta)
    plain = Plain()
    for _ in range(300):
        w.set(rng.randint(0, 47), rng.randint(21, 27), rng.randint(0, 47), rng.choice([q["id"] for q in B.BLOCKS]), rng.choice([0, 4]))
    pts = [(rng.uniform(-4, 52), rng.uniform(19, 30), rng.uniform(-4, 52)) for _ in range(90)]
    bad = [0, 0, 0, 0]
    for k in range(12000):
        a, b = rng.choice(pts), rng.choice(pts)
        bad[0] += P.raycast_visibility(w, a, b) != P.raycast_visibility(plain, a, b)
        bad[1] += P._clear(w, a, b) != P.raycast_visibility(plain, a, b)
        if k % 10 == 0:
            bad[2] += P.light_at(w, a, 0.7) != P.light_at(plain, a, 0.7)
            q = (a[0], a[1], a[2], a[0] + 0.6, a[1] + 1.8, a[2] + 0.6)
            bad[3] += nav._overlaps(w, *q) != nav._overlaps(plain, *q)
        if k % 6 == 0:
            t = rng.random()
            w.set(*[int(a[i] + (b[i] - a[i]) * t) for i in range(3)], rng.choice([0, B.bid("stone"), door]), rng.choice([0, 4]))
    check(bad[0] == 0, "a line of sight along the chunks is the one block by block (12000 lines, blocks changing)")
    check(bad[1] == 0, "... and one that is remembered is forgotten as soon as something changes on it (%d wrong)" % bad[1])
    check(bad[2] == 0 and bad[3] == 0, "the light at a place and the boxes in a body's way: the same both ways")


def plans():
    from sentient.build import city_engine as CE
    from sentient.sim.npcs import NPCManager
    t = {"id": "t1", "name": "Mill", "x": 500, "z": 500, "h": 64, "r": 40, "type": "village", "culture": "hearth", "tech": 0.4, "wealth": 0.5, "gen": 2, "families": ["Ash", "Birch"], "notables": [], "civ": None}
    made = []
    was = CE.plan_town
    CE.plan_town = lambda *a: (made.append(1), was(*a))[1]
    try:
        a, b = CE.kept_plan(t, 7), CE.kept_plan(dict(t), 7)
        check(a is b and len(made) == 1 and a == was(t, 7), "a town's plan is made once, and is the plan plan_town makes")
        CE.kept_plan(dict(t, r=48), 7), CE.kept_plan(t, 8)
        check(len(made) == 3, "a town that has grown, or another world, has a plan of its own")
        # (in a world of hundreds of towns there is always one that wants its plan: the one somebody keeps asking for stays)
        CE.plan_town = lambda q, s: {"of": q["id"]}
        key = CE.plan_key(t, 7)
        for i in range(60):
            CE.kept_plan(dict(t, id="other%d" % i), 7)
            stays = CE.has_plan(key) if i else True
        check(stays and not CE.has_plan(CE.plan_key(dict(t, id="other3"), 7)), "the plan of the town somebody is in is not thrown out for sixty others")
    finally:
        CE.plan_town = was
    A = [{"k": "seat", "p": [1, 2, 3]}, {"k": "bed", "p": [2, 2, 3]}, {"k": "seat", "p": [4, 2, 3]}]
    n0 = len(NPCManager._seats_in(A)[0])
    A.remove(A[0]), A.append({"k": "seat", "p": [9, 2, 3]})
    after = [a["p"][0] for a in NPCManager._seats_in(A)[0]]
    check(n0 == 2 and after == [4, 9], "a seat taken away and another put up: the seats are looked for again (%s)" % after)

    class N:
        def __init__(self, i):
            self.id = "n%d" % i
    m = [NPCManager._moment(N(i)) for i in range(400)]
    check(0.0 <= min(m) and max(m) < 5.0 and len({int(v * 2) for v in m}) == 10 and m[3] == NPCManager._moment(N(3)), "everybody has a moment of their own in the five seconds, always the same one")


def houses():
    """Blocks looked for a column at a time, against every one of them asked for."""
    import types
    from sentient.androids import places as PL
    from sentient.sim import townlife as TL
    from sentient.ai import nav
    from sentient.core.rng import hash64
    rng = random.Random(12)
    w, B, door = ground(rng)
    H = B.H if hasattr(B, "H") else 192
    some = [i for i, k in enumerate(PL.KIND) if k is not None]
    lamps, drapes, cubes = sorted(TL.LAMP_IDS), sorted(TL.DRAPES), [B.bid("stone"), B.bid("planks") if "planks" in B.BY_NAME else B.bid("stone")] if hasattr(B, "BY_NAME") else [B.bid("stone")]
    for _ in range(2600):
        w.set(rng.randrange(48), rng.randint(20, 34), rng.randrange(48), rng.choice([rng.choice(some), rng.choice(lamps), rng.choice(drapes), rng.choice(cubes), 0]), rng.choice([0, 1, 4, 8, 16]))
    bad = found = 0
    for _ in range(60):
        x0, z0, y0 = rng.randint(-6, 40), rng.randint(-6, 40), rng.randint(-2, 24)
        x1, z1, y1 = x0 + rng.randint(0, 24), z0 + rng.randint(0, 24), y0 + rng.randint(0, 20)
        kinds = rng.choice([TL.LAMP_IDS, TL.DRAPES])
        want = [(x, y, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for y in range(y0, y1 + 1) if w.get(x, y, z) in kinds]
        bad += want != w.where(kinds, x0, y0, z0, x1, y1, z1)
        found += len(want)
    check(bad == 0 and found > 500, "lamps and curtains, a column at a time: the very ones (%d of them in 60 houses, %d houses wrong)" % (found, bad))

    def plain(p, now):
        """Place.read, every block looked at."""
        x0, y0, z0, x1, y1, z1 = p.box
        spots, floors, whole = [], [], True
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if w.get(x, 1, z) is None:
                    whole = False
                    continue
                col = [w.get(x, y, z) for y in range(max(1, y0), y1 + 1)]
                roof = False
                for i in range(len(col) - 1, -1, -1):
                    v, y = col[i], max(1, y0) + i
                    if not v:
                        if (x - x0) % 3 == 1 and (z - z0) % 3 == 1 and i > 0 and col[i - 1] and (roof or p.e is None) and B.SOLID[col[i - 1]] and B.SHAPE[col[i - 1]] == "cube" and i + 1 < len(col) and not col[i + 1]:
                            floors.append((x, y, z))
                        continue
                    roof = roof or bool(B.SOLID[v])
                    k = PL.KIND[v]
                    if k is None or k == "door" and w.get_meta(x, y, z) & 16 or k == "bed" and w.get_meta(x, y, z) & 4:
                        continue
                    spots.append(("%s:%d,%d,%d" % (k, x, y, z), B.BLOCKS[v]["name"]))
        if len(spots) > PL.MAX_SPOTS:
            spots = random.Random(hash64(p.key, "spots")).sample(spots, PL.MAX_SPOTS)
        if len(floors) > 36:
            floors = random.Random(hash64(p.key, "floor")).sample(floors, 36)
        return spots + [("floor:%d,%d,%d" % c, "floor") for c in floors], whole
    keep = types.SimpleNamespace(s=types.SimpleNamespace(world=w), saved={})
    bad = n = 0
    for k in range(40):
        x, z = rng.randint(-4, 40), rng.randint(-4, 40)
        e = {"x0": x, "z0": z, "x1": x + rng.randint(3, 22), "z1": z + rng.randint(3, 22), "y": 21, "rooms": [], "key": "t:%d" % k}
        p = PL.Place(keep, e["key"], e=e) if k % 4 else PL.Place(keep, e["key"], at=[x, 21, z])
        p.read(w, 5.0)
        got = [(q["id"], q["n"]) for q in p.spots]
        n += len(got)
        bad += (got, p.whole) != plain(p, 5.0) or p.by != {q["k"]: [r for r in p.spots if r["k"] == q["k"]] for q in p.spots}
    check(bad == 0 and n > 800, "what there is to see to in a place, the same (%d things in 40 places, %d places wrong)" % (n, bad))

    # ---- the nearest place out in the open: nothing under a roof ever is
    def open_(x, z, y_ref, radius):
        best, cell = None, None
        for r in range(radius + 1):
            for dx in range(-r, r + 1):
                for dz in (range(-r, r + 1) if abs(dx) == r else (-r, r)):
                    d0 = math.hypot(dx, dz)
                    if best is not None and d0 >= best:
                        continue
                    qx, qz = int(math.floor(x)) + dx, int(math.floor(z)) + dz
                    top = w.surface_y(qx, qz)
                    if top is None or top == 255:
                        continue
                    floor = False
                    for y in range(min(189, top + 1), max(0, top - 40), -1):
                        if floor and (y_ref is None or y < y_ref - 4):
                            break
                        f = w.get(qx, y, qz)
                        if f and B.IS_LIQUID[f]:
                            break
                        ok = nav.node_ok(w, qx, y, qz)
                        if ok is None or ok[1] < nav.STAND_H:
                            continue
                        g = nav.on_ground(w, qx, y, qz)
                        if not g:
                            continue
                        floor = True
                        sc = d0 + (0.0 if g == 2 else 3.0)
                        if y_ref is not None:
                            sc += max(0.0, abs(ok[0] - y_ref) - 2.0) * 0.6 if abs(ok[0] - y_ref) > 2.0 else 0.0
                        else:
                            sc += (top + 1 - y) * 0.02
                        if (best is not None and sc >= best) or not nav.open_above(w, qx, y, qz, top) or not nav.walks_off(w, qx, y, qz):
                            continue
                        best, cell = sc, (qx, y, qz)
            if best is not None and best <= r + 1:
                break
        return cell
    q = [(rng.uniform(2, 46), rng.uniform(2, 46), rng.choice([None, 21, 25, 30]), rng.choice([4, 8])) for _ in range(160)]
    bad = sum(nav.nearest_ground(w, x, z, y_ref=y, radius=r) != open_(x, z, y, r) for x, z, y, r in q)
    check(bad == 0, "the nearest place out in the open is the one every floor under every roof was looked at for (160 places, %d wrong)" % bad)


def works():
    """What of a works is in which cell (androids/plant/layout.py where), against the table each of them had of its own."""
    from sentient.androids.plant import layout as LY
    rng, bad, n = random.Random(3), 0, 0
    for name in ("big", "grand"):
        lay = LY.get(name)
        for rot in range(4):
            pl, m = lay.placed(1000, 70, -2000, rot), {}
            for eid, ed in lay.ed.items():
                s = 0.0
                while ed["k"] in ("belt", "chute") and s <= ed["len"]:
                    (x, h, z), _ = lay.at(eid, s)
                    m[pl.cell(int(math.floor(x)), int(math.floor(h - 0.02)), int(math.floor(z)))] = ("ed", eid)
                    s += 0.25
            for sid in lay.st:
                m.update((pl.cell(*c), ("st", sid)) for c in lay.hull(sid))
            for sid, s in lay.st.items():
                if s["k"] in ("crucible", "well"):
                    m.update((pl.cell(*c), ("st", sid)) for c in lay.bath(sid))
                elif s["k"] == "scale":
                    m.update((pl.cell(int(s["x"]) - 2 + i, h, 13), ("st", sid)) for i in range(4) for h in range(4))
            m.update((pl.cell(int(x), h, int(z)), ("bay", i)) for i, (x, h, z) in enumerate(lay.bays.get("stacker", ())))
            m.update((pl.cell(x, h, z), ("stop", i)) for i, (x, h, z, f) in enumerate(lay.stops))
            n += len(m)
            bad += sum(pl.what(*c) != v for c, v in m.items())
            for _ in range(4000):
                c = (1000 + rng.randint(-30, lay.w + 30), 70 + rng.randint(-20, 50), -2000 + rng.randint(-30, lay.d + 30))
                bad += pl.what(*c) != m.get(c)
    check(bad == 0 and n > 40000, "what stands where in a works, whichever way it is turned (%d cells of eight of them, %d wrong)" % (n, bad))


def fixtures():
    """What androids are fixed to is kept by the chunk too: the same things in the same order as if all of them were gone through."""
    from sentient.androids.fixtures import Fixtures
    rng, F, D, bad = random.Random(8), Fixtures(), {}, 0
    cell = lambda: (rng.randrange(-90, 90), rng.randrange(40, 60), rng.randrange(-90, 90))
    for i in range(6000):
        c, r = (rng.choice(list(D)) if D and rng.random() < 0.4 else cell()), rng.random()
        if r < 0.45:
            F[c] = D[c] = {"n": i}
        elif r < 0.6:
            v = {"n": i}
            bad += F.setdefault(c, v) is not D.setdefault(c, v)
        elif r < 0.8:
            bad += F.pop(c, None) is not D.pop(c, None)
        elif r < 0.9:
            cx, cz = c[0] >> 4, c[2] >> 4
            bad += F.chunk(cx, cz) != [(k, v) for k, v in D.items() if k[0] >> 4 == cx and k[2] >> 4 == cz]
        else:
            x, z, d = c[0] + rng.random(), c[2] + rng.random(), rng.choice((7.0, 24.0, 40.0))
            near = lambda L: [(k, v) for k, v in L if math.dist((k[0] + 0.5, k[2] + 0.5), (x, z)) <= d]
            bad += near(F.near(x, z, d)) != near(D.items())
    G = Fixtures((k, v) for k, v in D.items())
    check(not bad and list(F.items()) == list(D.items()) == list(G.items()) and len(D) > 500, "what androids are fixed to is found by where it is: the same ones in the same order (%d of them, %d wrong)" % (len(D), bad))


def turns():
    """Inner life by turns (core/turns.py inside): no time of it lost, and nobody's put off who is not at peace."""
    from sentient.core import turns as TURNS
    rng, off, worst, shares = random.Random(8), 0.0, 0.0, []

    class N:
        pass
    for i in range(60):
        n, given, gone, waited, k = N(), 0.0, 0.0, 0, 0
        n.id, calm = "n%d" % i, True
        for tick in range(400):
            calm = calm if rng.random() > 0.02 else not calm
            got = TURNS.inside(n, 0.05, tick, calm)
            gone += 0.05
            given += got
            k += got > 0.0
            waited = 0 if got else waited + 1
            worst = max(worst, waited)
            if not calm:
                off = max(off, abs(given - gone))
        off = max(off, max(0.0, gone - given - 0.1500001))
        shares.append(k)
    check(off < 1e-9 and worst <= 3, "inner life by turns: all of the time goes by for everybody, a fifth of a second late at most (%.1e s missing, %d steps at most without)" % (off, worst))
    check(TURNS.inside(N(), 0.5, 1, True) == 0.5, "... and where hours pass in one go, they pass")


def writing():
    from sentient.persist import writer as W
    rng = random.Random(1)

    def some(d):
        r = rng.random()
        if d == 0 or r < 0.35:
            return rng.choice([None, True, False, 0, 1.5, -2, 'a"b', "\u00fc\u2713", 1e-9, (1, 2), [], {}, ""])
        if r < 0.7:
            return [some(d - 1) for _ in range(rng.choice((0, 1, 3, 9, 17, 40)))]
        return {rng.choice(["k%d" % i, i, str(i) + '"']): some(d - 1) for i in range(rng.choice((0, 1, 3, 9, 17, 40)))}
    bad = steps = 0
    for _ in range(700):
        o = some(4)
        g = W.dumps_steps(o, much=300)
        while True:
            try:
                next(g)
                steps += 1
            except StopIteration as e:
                bad += e.value != W.dumps(o)
                break
    check(bad == 0 and steps > 700, "written down a little at a time, it is the same file to the letter (700 of them in %d steps, %d wrong)" % (steps, bad))


def town_life():
    import copy
    import types
    from sentient.ai import society as SO
    from sentient.ai.nn import MLP
    from sentient.econ import market as MK
    from sentient.life.memory import PlaceMap
    from sentient.sim.npcs import NPCManager
    rng = random.Random(6)
    # ---- a seat: every one of them measured, against whole buildings ruled out first
    kinds = [("tavern", "inn"), ("temple", "temple"), (None, "house"), (None, "cathedral"), (None, "plaza")]
    B = []
    for k in range(70):
        store, kind = rng.choice(kinds)
        x, z = rng.randint(-160, 160), rng.randint(-160, 160)
        B.append({"key": "b%d" % k, "store": store, "kind": kind, "anchors": [{"k": rng.choice(["seat", "seat", "bed", "prop"]), "p": [x + rng.randint(-9, 9), 60 + rng.randint(0, 12), z + rng.randint(-9, 9)],
                  "worship": rng.random() < 0.5} for _ in range(rng.randint(0, 14))]})
    all_seats = [tuple(a["p"]) for e in B for a in e["anchors"] if a["k"] == "seat"]
    me = types.SimpleNamespace(active={i: types.SimpleNamespace(sitting=rng.choice(all_seats)) for i in range(25)}, _seats_in=NPCManager._seats_in,
                               s=types.SimpleNamespace(townreg=types.SimpleNamespace(buildings={"t": B}), life=types.SimpleNamespace(is_open=lambda e: int(e["key"][1:]) % 3 > 0)))
    taken = {o.sitting for o in me.active.values()}

    def plain(n, kind):
        best = None
        for e in B:
            if kind == "tavern" and (e["store"] != "tavern" or not me.s.life.is_open(e)) or kind == "worship" and e["store"] != "temple" and e["kind"] != "cathedral":
                continue
            for a in e["anchors"]:
                if a["k"] != "seat" or kind == "worship" and not a["worship"] or tuple(a["p"]) in taken:
                    continue
                d = math.dist(a["p"], n.pos)
                if d <= 80 and (best is None or d < best[0]):
                    best = (d, e["key"], a)
        return best[1:] if best else None
    wrong = none = 0
    for _ in range(1500):
        n = types.SimpleNamespace(town="t", pos=[rng.uniform(-240, 240), rng.uniform(58, 74), rng.uniform(-240, 240)])
        kind = rng.choice(["rest", "tavern", "worship"])
        a, b = plain(n, kind), NPCManager.find_seat(me, n, kind)
        wrong += (a is None) != (b is None) or a is not None and (a[0] != b[0] or a[1] is not b[1])
        none += a is None
    check(wrong == 0 and 0 < none < 1500, "the seat somebody finds is the nearest free one, whole buildings ruled out first (1500 looks, %d of them in vain, %d wrong)" % (none, wrong))
    # ---- a town's landmarks, by heart
    marks = [(rng.choice(["shop:smith", "water", "bench"]), {"p": [rng.randint(0, 200), 64, rng.randint(0, 200)], "k": rng.choice([None, "well"]), "s": rng.choice([None, [1, 64, 2]])}, rng.choice([None, "b1"])) for _ in range(230)]
    a, b, c = PlaceMap(), PlaceMap(), PlaceMap()
    SO._learn_all(a, marks, 50.0, "t"), SO._by_heart(b, marks, 50.0, "t"), SO._by_heart(c, marks, 50.0, "t")
    same = json.dumps(a.places) == json.dumps(b.places) == json.dumps(c.places)
    k = next(k for k, r in b.places.items() if r["s"] and "info" in r)
    b.places[k]["p"][0] = b.places[k]["s"][0] = -1
    b.places[k]["info"]["k"] = "?"
    check(same and json.dumps(a.places) == json.dumps(c.places), "two who come in one step know the town as one who learnt it alone (%d of %d landmarks kept), and what one of them finds out the other does not" % (len(a.places), len(marks)))
    # ---- the market
    towns = {"t%d" % i: {"happiness": rng.random(), "treasury": rng.uniform(0, 9000)} for i in range(4)}
    folk = [{"id": "n%d" % i, "strategy": rng.choice(["momentum", "value", "analyst", "insider", "panic", "whim"]), "wealth": rng.randint(300, 9000), "town": "t%d" % (i % 5)} for i in range(60)]
    E = types.SimpleNamespace(s=types.SimpleNamespace(townreg=types.SimpleNamespace(state=towns), npcs=types.SimpleNamespace(trader_pool=lambda: folk)), sentiment=0.2, traders={}, rng=random.Random(4),
                              predictor=MLP([8, 10, 1], out="linear", seed=3, lr=0.005),
                              companies=[{"t": "C%d" % i, "town": "t%d" % (i % 4), "price": rng.uniform(0.5, 90), "earn": rng.uniform(0.01, 6), "shares": 1000, "sent": rng.uniform(-1, 1), "vol": 0.1, "hist": [rng.uniform(1, 90) for _ in range(20)]} for i in range(12)])
    E._features, E._session = types.MethodType(MK.Economy._features, E), types.MethodType(MK.Economy._session, E)
    F = copy.copy(E)
    F.companies, F.predictor, F.traders, F.rng = copy.deepcopy(E.companies), copy.deepcopy(E.predictor), {}, random.Random(4)
    F._features = types.MethodType(MK.Economy._features, F)

    def written_out(self):
        clamp, rng = MK.clamp, self.rng
        good = {tid: clamp(st.get("happiness", 0.5) * 0.5 + min(1.0, st.get("treasury", 0) / 5000.0) * 0.5) for tid, st in towns.items()}
        for c in self.companies:
            f = self._features(c)
            pred, flow = self.predictor.predict(f)[0] / 10.0, 0.0
            for tr in folk:
                k = tr["strategy"]
                sig = f[0] + f[1] * 0.5 if k == "momentum" else (c["earn"] * 15 - c["price"]) / max(1.0, c["price"]) if k == "value" else pred * 20 if k == "analyst" else min(0.0, f[0] * 2 + self.sentiment) if k == "panic" \
                    else (1.0 if tr["town"] == c["town"] and good.get(c["town"], 0.5) > 0.55 else 0.0) if k == "insider" else rng.uniform(-1, 1)
                sig += rng.uniform(-0.3, 0.3)
                if abs(sig) > 0.2:
                    size = tr["wealth"] * 0.002 * (1 if sig > 0 else -1)
                    flow += size
                    pos = self.traders.setdefault(tr["id"], {})
                    pos[c["t"]] = pos.get(c["t"], 0.0) + size / max(1.0, c["price"])
            r = clamp((good.get(c["town"], 0.5) - 0.5) * 0.004 + (c["earn"] * 12 / max(1.0, c["price"]) - 1.0) * 0.002 + rng.gauss(0, 0.012) + flow / max(1.0, c["price"] * c["shares"] * 0.0004) * 0.05 + c.get("sent", 0.0) * 0.02
                      + self.sentiment * 0.003, -0.25, 0.25)
            c["price"] = round(max(0.25, c["price"] * (1 + r)), 3)
            c["vol"] = round(clamp(abs(flow) / 50.0), 3)
            c["sent"] *= 0.8
            c["hist"].append(c["price"])
            c["earn"] = round(max(0.01, c["earn"] * (1 + (good.get(c["town"], 0.5) - 0.5) * 0.01 + rng.gauss(0, 0.005))), 4)
            self.predictor.learn(f, [r * 10])
        self.sentiment *= 0.95
    for _ in range(25):
        MK.Economy.market_step(E)
        written_out(F)
    check(json.dumps([E.companies, E.traders, E.sentiment, E.predictor.to_json()]) == json.dumps([F.companies, F.traders, F.sentiment, F.predictor.to_json()]) and E.rng.getstate() == F.rng.getstate(),
          "twenty-five rounds of the market: the prices, the holdings and the dice of the round written out trader by trader")


PAGE_JS = r"""
import * as THREE from 'three';
import { settle, settled, renew, Being, Crowd, Backstage } from './matrices.mjs';
const out = {}; let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, V = (k) => (R() - 0.5) * k;
// ---- a tree of joints: every matrix as three.js has it
const grow = (p, n) => { for (let i = 0; i < 1 + R() * 3; i++) { const o = R() < 0.2 ? new THREE.SkinnedMesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial()) : new THREE.Object3D(); o.position.set(V(9), V(9), V(9)); o.rotation.set(V(6), V(6), V(6)); if (R() < 0.3) o.scale.set(R() + 0.2, R() + 0.2, R() + 0.2); if (R() < 0.1) { o.updateMatrix(); o.matrixAutoUpdate = false; } p.add(o); if (n) grow(o, n - 1); } };
let worst = 0, nodes = 0; const top = new THREE.Group(); top.position.set(3000.3, 64.2, -1800.7); top.rotation.y = 1.1;
for (let k = 0; k < 40; k++) {
  const a = new Being(); a.position.set(V(40), V(4), V(40)); a.rotation.y = V(6); grow(a, 4); top.add(a); top.updateMatrixWorld(true);
  const mine = []; a.traverse((o) => { mine.push(...o.matrixWorld.elements, ...(o.isSkinnedMesh ? o.bindMatrixInverse.elements : [])); });
  a.updateMatrixWorld = THREE.Object3D.prototype.updateMatrixWorld; a.updateMatrixWorld(true); let i = 0; a.traverse((o) => { nodes++; for (const e of [...o.matrixWorld.elements, ...(o.isSkinnedMesh ? o.bindMatrixInverse.elements : [])]) worst = Math.max(worst, Math.abs(e - mine[i++])); }); top.remove(a);
}
out.matrices = { worst, nodes };
{ // (posed: a joint moved, and done taken back, as entities.js does it)
  const b = new Being(), j = new THREE.Object3D(); b.add(j); const s = new THREE.Scene(), c = new Crowd(); s.add(c); c.add(b); const at = [], look = () => { s.updateMatrixWorld(); at.push(j.matrixWorld.elements[12]); };
  look(); j.position.x = 1; b.done = false; b.idle = true; look(); b.idle = false; look();              // out of the picture: left as it was; back in it: right again
  j.position.x = 2; b.done = false; settled(j); look();                                                  // (has settled itself: taken at its word)
  b.position.x = 5; look();                                                                              // stands somewhere else: worked out again
  c.position.x = 100; look(); look(); out.idle = at; void renew; void settle; }
{ // (whatever hangs in it, worked out as three.js does: turned and stretched, some of it looking after its own matrix, a body's skin)
  const s = new THREE.Scene(), w = new Backstage(), t = new THREE.Group(); s.add(w); s.add(t); w.position.set(5, -3, 700.5); w.rotation.y = 0.7; t.position.copy(w.position); t.rotation.copy(w.rotation); const a = [], b = []; let bad = 0, n = 0;
  for (let k = 0; k < 12; k++) { const q = new THREE.Group(); q.position.set(V(30), V(3), V(30)); grow(q, 3); q.traverse((o) => { if (R() < 0.15 && o !== q) { o.matrixAutoUpdate = false; o.matrix.makeRotationY(V(3)).setPosition(V(4), 1, V(4)); } }); const c = q.clone(true); w.add(q); t.add(c); a.push(q); b.push(c); }
  for (let f = 0; f < 6; f++) { a.forEach((q, k) => { const L = [], M = []; q.traverse((o) => L.push(o)); b[k].traverse((o) => M.push(o)); L.forEach((o, i) => { if (R() < 0.4) { o.rotation.x += 0.2; M[i].rotation.copy(o.rotation); } }); }); if (f === 3) { w.position.x += 9; t.position.x += 9; } s.updateMatrixWorld(); a.forEach((q, k) => { const L = [], M = []; q.traverse((o) => L.push(o)); b[k].traverse((o) => M.push(o)); L.forEach((o, i) => { n++; for (let e = 0; e < 16; e++) if (o.matrixWorld.elements[e] !== M[i].matrixWorld.elements[e]) { bad++; break; } }); }); }
  out.shop = [n, bad]; }
{ // (machines behind a wall: left alone, and right again in the frame they are seen in - whatever moved meanwhile, in them or under them)
  const s = new THREE.Scene(), w = new Backstage(), m = new THREE.Group(), a = new THREE.Group(), b = new THREE.Object3D(); b.position.x = 1; b.updateMatrix(); b.matrixAutoUpdate = false; a.add(b); m.add(a); w.add(m); s.add(w); const at = [], look = () => { s.updateMatrixWorld(); at.push(b.matrixWorld.elements[12]); };
  look(); m.visible = false; a.position.x = 10; m.position.x = 100; look(); w.position.x = 1000; look(); m.visible = true; look(); w.position.x = 0; look(); out.stage = at; }
// ---- a chunk meshed again
import fs from 'node:fs';
const IN = JSON.parse(fs.readFileSync(process.argv[2])); let got = null; globalThis.self = { postMessage: (m) => { got = m; } };
await import('./mesher_worker.mjs');
const tex = new Uint16Array(IN.blocks.length * 6).map((_, i) => i % 97), front = new Int32Array(IN.blocks.length).fill(-1); self.onmessage({ data: { type: 'init', blocks: IN.blocks, faces: tex, front, colors: IN.blocks.map((b) => b.color), vary: null, kit: null, kitTex: [] } });
const { WORLD_H } = await import('./shapes.mjs'), H = WORLD_H, PAD = IN.pad, W = 16 + PAD * 2, ids = new Uint16Array(W * W * H), meta = new Uint8Array(W * W * H), at = (x, y, z) => ((x + PAD) * W + z + PAD) * H + y;
for (let x = -PAD; x < 16 + PAD; x++) for (let z = -PAD; z < 16 + PAD; z++) for (let y = 0; y < 20; y++) ids[at(x, y, z)] = IN.stone;
for (let y = 20; y < 24; y++) for (let x = 2; x < 12; x++) ids[at(x, y, 6)] = IN.stone; ids[at(5, 20, 6)] = ids[at(5, 21, 6)] = IN.door; meta[at(5, 21, 6)] = 8; ids[at(9, 20, 10)] = IN.water; for (let x = 0; x < 16; x += 3) ids[at(x, 20, 13)] = IN.plant;
const PASS = ['opaque', 'cutout', 'blend', 'kit', 'kitNear', 'kitBlend', 'kitLod', 'kitBeam'], mesh = (have) => { self.onmessage({ data: { type: 'mesh', key: '0,0', cx: 0, cz: 0, pad: PAD, ids: ids.slice(), meta: meta.slice(), tiles: {}, bio: new Uint8Array(W * W).fill(4), signs: null, bare: null, version: 1, have } }); return got; }, text = (d) => JSON.stringify(Object.keys(d).sort().map((k) => (d[k] && d[k].buffer ? Array.from(d[k]) : d[k])));
const a = mesh(null); out.error = a.error || null;
if (!a.error) {
  out.reach = PASS.filter((k) => a[k]).every((k) => { const r = a[k].reach, p = a[k].pos, u = p instanceof Int16Array ? 1 / 16 : 1; for (let i = 0; i < p.length; i += 3) for (let q = 0; q < 3; q++) if (p[i + q] * u < r[q] + 0.4 || p[i + q] * u > r[q + 3] - 0.4) return false; return r[4] - r[1] < 40; });
  const first = PASS.filter((k) => a[k]), again = mesh(a.sum); out.first = first; out.nothing = [PASS.filter((k) => again[k]), Object.keys(again.same || {})];
  meta[at(5, 20, 6)] = 4; meta[at(5, 21, 6)] = 12; const part = mesh(a.sum), whole = mesh(null); out.sent = PASS.filter((k) => part[k]); out.kept = Object.keys(part.same || {});
  out.right = out.sent.every((k) => text(part[k]) === text(whole[k])) && out.kept.every((k) => a.sum[k] === whole.sum[k] && part.same[k] === whole[k].idx.length) && out.sent.length + out.kept.length === PASS.filter((k) => whole[k]).length;
}
console.log(JSON.stringify(out));
"""


def page():
    if not shutil.which("node"):
        print("(no Node.js here: the browser's part is left out)")
        return
    import clientjs
    from sentient.world import blocks as B
    tmp = tempfile.mkdtemp(prefix="speed_")
    try:
        clientjs.top(tmp)
        clientjs.folder(tmp)
        with open(os.path.join(tmp, "p.mjs"), "w", encoding="utf-8") as f:
            f.write(clientjs.mjs(PAGE_JS).replace("from 'three'", "from 'file://%s'" % clientjs.THREE))
        door = next(q["id"] for q in B.BLOCKS if q["shape"] == "door")
        with open(os.path.join(ROOT, "web", "js", "world.js"), encoding="utf-8") as f:
            pad = next(int(l.split("PAD =")[1].split(";")[0].split(",")[0]) for l in f if "PAD =" in l)
        with open(os.path.join(tmp, "in.json"), "w", encoding="utf-8") as f:
            json.dump({"blocks": B.client_registry(), "stone": B.bid("stone"), "water": B.bid("water"), "plant": B.bid("tall_grass"), "door": door, "pad": pad}, f)
        r = subprocess.run(["node", "p.mjs", "in.json"], cwd=tmp, capture_output=True, text=True, timeout=120)
        try:
            o = json.loads(r.stdout.strip().splitlines()[-1])
        except (IndexError, ValueError):
            check(False, "the browser's modules run (%s)" % (r.stderr or r.stdout)[-600:])
            return
        check(o["matrices"]["worst"] < 1e-9, "every joint is where three.js has it (%d joints, off by %.1e at most)" % (o["matrices"]["nodes"], o["matrices"]["worst"]))
        check(o["idle"] == [0, 0, 1, 1, 7, 107, 107], "a body nobody sees is left alone, and right again when somebody does; one that is settled is, until it stands somewhere else (%s)" % o["idle"])
        check(o["shop"][0] > 1000 and o["shop"][1] == 0, "whatever hangs in a group of machines is where three.js has it, to the last digit (%d joints, %d not)" % tuple(o["shop"]))
        check(o["stage"] == [1, 1, 1, 1111, 111], "a machine out of sight is left alone, and right again as soon as it is seen (%s)" % o["stage"])
        check(o["error"] is None, "a chunk is meshed (%s)" % (o["error"] or "")[:300])
        if o["error"] is None:
            check(o["reach"], "how far each part of it reaches: all of it is within, and not much else (cull.js)")
            check(len(o["first"]) >= 2 and not o["nothing"][0] and sorted(o["nothing"][1]) == sorted(o["first"]), "meshed again as it was: nothing is sent (%s)" % ", ".join(o["first"]))
            check(o["sent"] and o["kept"] and o["right"], "a door opened: only what it is part of is sent (%s; as they were: %s), and all of it is right" % (", ".join(o["sent"]), ", ".join(o["kept"])))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _rank():
    """(in a worker process) how it stands to the others: how nice it is, and whether it is of a session of its own"""
    import os
    return os.getpid(), (os.getpriority(os.PRIO_PROCESS, 0), os.getsid(0) == os.getpid()) if os.name != "nt" else None


def workers():
    """What is worked out in processes of its own while somebody plays (the land ahead, far-off towns) takes what time is left over."""
    import concurrent.futures as cf
    import multiprocessing
    import os
    from sentient.core import pools
    with cf.ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"), initializer=pools.watch_parent) as ex:
        pid, how = ex.submit(_rank).result(60)
    mine = os.getpriority(os.PRIO_PROCESS, 0) if os.name != "nt" else 0
    check(pid != os.getpid() and (how is None or how[0] == min(19, mine + 5) and (how[1] or not sys.platform.startswith("linux"))),
          "what works in the background stands a little behind the game and the browser (%s)" % ("nice %d, the game %d" % (how[0], mine) if how else "Windows"))


def shore():
    """Whoever swims looks for the nearest bank: the same one as by looking every column over, every time; and the answer is asked for anew when something changes."""
    import math
    import random
    from types import SimpleNamespace as NS
    from sentient.sim import wildlife as W
    from sentient.world import blocks as B
    from sentient.world.chunk import Chunk, H
    rng = random.Random(3)
    ids = {n: B.bid(n) for n in ("water", "stone", "grass", "campfire")}
    chunks = {}
    for cx in range(4):
        for cz in range(4):
            ch = chunks[(cx, cz)] = Chunk(cx, cz)
            for x in range(16):
                for z in range(16):
                    # (a lake with a shore here and there, of every height, some of it afire)
                    top = 60 + rng.choice((0, 1, 1, 2, 3)) if rng.random() < (0.02 if (cx + cz) % 3 else 0.0005) else 50
                    for y in range(48, top + 1):
                        ch.set(x, y, z, ids["campfire"] if y == top and rng.random() < 0.1 else ids["stone"])
                    for y in range(top + 1, 61):
                        ch.set(x, y, z, ids["water"])

    def get(x, y, z):
        c = chunks.get((x >> 4, z >> 4))
        return 0 if y < 0 or y >= H else None if c is None else c.ids[(((x & 15) << 4) | (z & 15)) * H + y]
    m = W.WildMind.__new__(W.WildMind)
    m.s = NS(world=NS(chunks=chunks, get=get))

    def plain(c, bad):
        bx, by, bz = (int(math.floor(v)) for v in c.pos)
        for up, far in ((1, 8), (1, 14), (2, 8)):
            for r in range(1, far + 1):
                for k in range(-r, r + 1):
                    for x, z in ((bx + k, bz - r), (bx + k, bz + r), (bx - r, bz + k), (bx + r, bz + k)):
                        if (x, z) not in bad:
                            f = m._floor_near(x, by + 1, z, up, 2)
                            if f is not None and get(x, f[1], z) not in W.WATERY:
                                return [x + 0.5, float(f[1]), z + 0.5]
        return None
    n = same = none = 0
    for _ in range(160):
        c, bad = NS(pos=[rng.uniform(2, 62), rng.uniform(58, 62), rng.uniform(2, 62)]), []
        for _again in range(3):
            c.shore_bad = bad
            a, b1, b2, b3 = plain(c, set(bad)), m._nearest_land(c, bad), m._land_from(c), m._land_from(c)
            n += 1
            same += a == b1 == b2 == b3
            none += a is None
            if a is None:
                break
            bad = bad + [(int(math.floor(a[0])), int(math.floor(a[2])))]
    check(same == n and 5 < none < n - 50, "the nearest bank is the one that looking every column over finds (%d of %d; in %d there is none)" % (same, n, none))
    c = next(c for c in (NS(pos=[rng.uniform(16, 48), 59.6, rng.uniform(16, 48)], shore_bad=None) for _ in range(4000)) if m._land_from(c) is None)
    x, z = int(c.pos[0]) + 3, int(c.pos[2])
    chunks[(x >> 4, z >> 4)].set(x & 15, 60, z & 15, ids["stone"])
    got = m._land_from(c)
    check(got is not None and got == plain(c, ()), "a stone laid beside one that has found none is found at the next step")


def main():
    t0 = time.time()
    workers()
    shore()
    ways()
    senses()
    plans()
    houses()
    works()
    fixtures()
    turns()
    writing()
    town_life()
    page()
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
