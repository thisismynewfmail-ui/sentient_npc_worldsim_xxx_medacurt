"""The small machines of a town and their rounds (sentient/androids/rounds.py).

    python tests/test_android_rounds.py            (two minutes)

  * a paved city has sweepers, one for each part of it, and the other machines on tracks where there is a use for them: mowers where
    there is grass, scrubbers in the great halls, barrows and carts where things are carried, couriers, carts, beat units - never an
    unpaved village, and never one without a round;
  * a sweeper really goes along the streets, on the road, all of its round, up and down whatever the town lies on;
  * what lies in the road goes into the hopper and is gone at the end of the round; blood is washed off the paving, snow pushed off the
    road, long grass mown; somebody in the way is waited for;
  * one that nobody has looked at for a while is somewhere else on its round, not where it was.
"""
import collections
import math
import os
import random
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import test_androids as T                                                 # noqa: E402

check = T.check


def main():
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="rounds_")
    app, s = T.make_world(data)
    h = T.Harness(data, s)
    from sentient.androids import catalog as K, rounds as RD
    from sentient.items import items as I
    from sentient.world import blocks as B
    m, mgr = s.androids, s.npcs
    h.tick(3.0)
    p = s.player
    p.gamemode = "creative"
    for t in s.towns:                                                # (every town has been given its own)
        pass
    recs = [mgr.load_record(a) for a in m.ids]
    on = [d for d in recs if d and d["android"].get("beat")]
    by = collections.defaultdict(collections.Counter)
    for d in on:
        by[d["town"]][K.model("tracked", d["android"]["parts"]["torso"]["m"])["key"]] += 1
    kinds = collections.Counter()
    for c in by.values():
        kinds.update(c)
    size = {t["id"]: t for t in s.towns}
    print("     %d on their rounds in %d towns: %s" % (len(on), len(by), dict(kinds)))
    for tid, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values()))[:5]:
        print("       %-16s %-11s %-9s %s" % (size[tid]["name"], size[tid]["type"], size[tid]["culture"], dict(c)))
    big = [t for t in s.towns if t["type"] in ("city", "metropolis") and t.get("culture") in RD.PAVED and float(t.get("androids") or 0) > 0.3 and not t.get("destroyed")]
    few = [t["name"] for t in big if by[t["id"]]["sweeper"] + by[t["id"]]["washer"] + by[t["id"]]["scrubber"] < 3]
    check(big and not few, "every paved city has its sweepers (%s)" % ({t["name"]: by[t["id"]]["sweeper"] for t in big} if not few else "too few in %s" % few))
    check(not [tid for tid in by if size[tid]["type"] in ("village", "farm", "hamlet", "fishing") and by[tid]["sweeper"]], "and no village has one")
    check(len(kinds) >= 9, "%d kinds of small machine are about" % len(kinds))
    check(all(len(d["android"]["beat"]) >= 2 for d in on) and all(d["android"].get("round") in RD.WORKS for d in on), "each has a round, and a trade")
    bad = []
    for d in on:
        e = s.townreg.by_key.get((d.get("job") or {}).get("key"))
        mdl = K.model("tracked", d["android"]["parts"]["torso"]["m"])["key"]
        row = next((r for r in RD.PLACES if r[0] == mdl), None)
        if row and row[3] and (e is None or not RD._is(e, row[3])):
            bad.append((mdl, e and e.get("arch")))
    check(not bad, "and stands where there is a use for it %s" % bad[:4])

    # ---- a sweeper at work
    sw = [d for d in on if d["android"]["round"] == "sweep" and size[d["town"]] in big]
    d = max(sw, key=lambda q: len(q["android"]["beat"]))
    beat = d["android"]["beat"]
    h.goto([beat[0][0] + 0.5, beat[0][1] + 0.1, beat[0][2] + 0.5], r=5)
    d["pos"] = [beat[0][0] + 0.5, beat[0][1] + 0.02, beat[0][2] + 0.5]
    n = m.bring(d["id"], at=d["pos"])
    if not check(n is not None, "a sweeper of %s comes into the world" % size[d["town"]]["name"]):
        T.leave(1)
    s.clock.t = ((s.clock.day + 11 / 24.0) - 0.25) * 1200.0
    n.body.charge = 1.0
    if hasattr(n, "ad"):
        n.ad["beat_i"] = 0
    seen, road, tot, stops, ups = [], 0, 0, set(), set()
    last, dist = list(n.pos), 0.0
    for i in range(1500):
        h.tick(0.1)
        n.body.charge = 1.0
        if i % 10 == 0:
            # the player keeps near it, off the road
            p.pos = [n.pos[0] + 5.0, n.pos[1] + 3.0, n.pos[2] + 5.0]
            br = mgr.brains[n.id].current
            seen.append(br.name if br else None)
            tot += 1
            u = RD._under(s.world, int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])))
            road += bool(u and RD._ROAD[u[0]] or u and "sidewalk" in B.BLOCKS[u[0]]["name"])
            ups.add(int(n.pos[1]))
            for k, b in enumerate(beat):
                if math.hypot(n.pos[0] - b[0], n.pos[2] - b[2]) < 9.0:
                    stops.add(k)
        dist += math.hypot(n.pos[0] - last[0], n.pos[2] - last[2])
        last = list(n.pos)
    c = collections.Counter(seen)
    check(c.get("sweep", 0) > tot * 0.5, "left to itself it sweeps (%s)" % dict(c.most_common(4)))
    check(dist > 60.0 and len(stops) >= 3, "it gets about: %.0f m in two and a half minutes, %d of its %d stops, between heights %s" % (dist, len(stops), len(beat), sorted(ups)))
    check(road > tot * 0.8, "and it keeps to the street (%d of %d looks)" % (road, tot))

    # ---- what lies in its way
    def ahead(k=1.0):
        return [n.pos[0] - math.sin(n.yaw) * k, n.pos[1] + 0.1, n.pos[2] - math.cos(n.yaw) * k]
    n.ad["hopper"] = []
    e = s.entities.drop(I.make("newspaper", 1), ahead(), (0, 0, 0), None, 0.0)
    e.age = 100.0
    q = s.entities.drop(I.make("bread", 1), ahead(0.6), (0, 0, 0), p.id, 0.0)
    q.age = 100.0
    from sentient.androids import parts as P
    limb = s.entities.drop(P.item(P.make("fembot", 2, "l_arm", 3)), ahead(0.8), (0, 0, 0), None, 0.0)
    limb.age = 100.0
    from sentient.sim import stains as ST
    now = s.clock.t
    s.stains._put(ST.DROPS, n.pos[0] + 0.4, n.pos[1], n.pos[2] + 0.3, now, ST.RED, "x", 30.0)
    st0 = len(s.stains.near(n.pos, 1.5))
    for _ in range(12):
        RD.work(n, mgr, 0.6, True)
    hop = [x["k"] for x in n.ad["hopper"]]
    check("newspaper" in hop and "android_part" in hop or len(hop) == 2, "litter goes into the hopper, an arm like anything else (%s)" % hop)
    check(q.id in s.entities.items, "but nothing that is somebody's")
    check(st0 > 0 and len(s.stains.near(n.pos, 1.5)) < st0, "blood is washed off the paving")
    k = RD.tip(n, mgr)
    check(k == len(hop) and not n.ad["hopper"] and n.ad.get("swept"), "and the hopper is tipped at the end of the round")
    def flat_road():
        """Three cells of whole road side by side, open above, near one of its stops."""
        w = s.world
        for bx, by, bz in beat:
            for r in range(0, 14):
                for dx in range(-r, r + 1):
                    for dz in (range(-r, r + 1) if abs(dx) == r else (-r, r)):
                        for y in range(by + 3, by - 4, -1):
                            row = [(bx + dx + k, y, bz + dz) for k in (-1, 0, 1)]
                            if all((a >> 4, c >> 4) in w.chunks and not w.get(a, b_, c) and not w.get(a, b_ + 1, c) and RD._ROAD[w.get(a, b_ - 1, c) or 0]
                                   and B.SHAPE[w.get(a, b_ - 1, c)] == "cube" for a, b_, c in row):
                                return row[1]
        return None
    g = flat_road() or [int(math.floor(v)) for v in n.pos]
    n.pos = [g[0] + 0.5, float(g[1]), g[2] + 0.5]
    laid = []
    for dx in (-1, 0, 1):
        c1 = (g[0] + dx, g[1], g[2])
        if not s.world.get(*c1) and RD._ROAD[s.world.get(c1[0], c1[1] - 1, c1[2]) or 0]:
            s.world.set(*c1, RD.SNOW, 0)
            laid.append(c1)
    for _ in range(3):
        RD.work(n, mgr, 0.6, True)
    check(laid and not any(s.world.get(*c1) == RD.SNOW for c1 in laid), "snow is pushed off the road (%d cells)" % len(laid))
    a = None
    from sentient.androids import acts as ACT
    for _ in range(400):
        h.tick(0.1)
        n.body.charge = 1.0
        a = mgr.brains[n.id].current
        if isinstance(a, ACT.Sweep) and a.mover is not None and math.hypot(n.vel[0], n.vel[2]) > 0.3:
            break
    p.pos = [n.pos[0] - math.sin(n.yaw) * 0.9, n.pos[1], n.pos[2] - math.cos(n.yaw) * 0.9]
    x0 = list(n.pos)
    said = None
    for _ in range(25):
        h.tick(0.1)
        said = said or n.speech
    check(isinstance(a, ACT.Sweep) and math.hypot(n.pos[0] - x0[0], n.pos[2] - x0[2]) < 0.9, "somebody in its way is waited for (%.1f m in two seconds; \"%s\")" % (math.hypot(n.pos[0] - x0[0], n.pos[2] - x0[2]), said))

    # ---- the others
    done = {}
    for kind in ("park", "clean", "carry", "post", "shop", "beat"):
        lst = [d for d in on if d["android"]["round"] == kind and size[d["town"]]["type"] in ("city", "metropolis", "town", "industrial") and d["android"]["beat"][0][1] < 190]
        random.Random(3).shuffle(lst)
        for d in lst[:3]:
            b = d["android"]["beat"][0]
            h.goto([b[0] + 6.5, b[1] + 4.0, b[2] + 6.5], r=4)
            for x in [x for x in mgr.active.values() if x.d.get("android") and x.id != d["id"]][:40]:
                pass
            x = m.bring(d["id"], at=[b[0] + 0.5, b[1] + 0.02, b[2] + 0.5])
            if x is None:
                continue
            x.body.charge = 1.0
            names, far, x0 = collections.Counter(), 0.0, list(x.pos)
            for _ in range(300):
                h.tick(0.1)
                x.body.charge = 1.0
                a = mgr.brains[x.id].current if x.id in mgr.brains else None
                names[a.name if a else None] += 1
                far = max(far, math.hypot(x.pos[0] - x0[0], x.pos[2] - x0[2]))
            if names.get("round", 0) > 100 and (far > 1.5 or kind in ("shop",)):
                done[kind] = "%s, %.0f m off in half a minute" % (K.model("tracked", x.part("torso")["m"])["name"], far)
                break
            done.setdefault("_" + kind, (K.model("tracked", x.part("torso")["m"])["name"], dict(names.most_common(3)), round(far, 1)))
    print("     ", done)
    ok = [k for k in done if not k.startswith("_")]
    check(len(ok) >= 5, "the others go about their business too: %s" % ", ".join("%s (%s)" % (k, done[k]) for k in ok))

    # ---- not looked at for a while
    d = sw[0]
    a, b = RD.where(dict(d), 1000.0), RD.where(dict(d), 1000.0 + RD.LEG * 3)
    check(a and b and math.dist(a, b) > 8.0, "one nobody is looking at gets on with it: %.0f m farther along two minutes later" % math.dist(a, b))
    print("%s (%.0f s)" % ("ALL PASSED" if not T.FAILS else "%d FAILED: %s" % (len(T.FAILS), "; ".join(T.FAILS)), time.time() - t0))
    shutil.rmtree(data, ignore_errors=True)
    T.leave(1 if T.FAILS else 0)


if __name__ == "__main__":
    main()
