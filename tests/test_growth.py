"""How places grow over the land (generation 4: sentient/build/growth.py, sentient/sim/roadworks.py, sentient/ai/roadgang.py).

    python tests/test_growth.py            (three minutes)

  * a lane staked out at a town's edge leaves one of its streets, climbs no more than half a step a pace where it can, and has lots
    along it that lie dry, face it, and lie on nobody's ground;
  * laid, it can be walked from end to end; trees come down, dips are filled, what somebody built is left standing;
  * a chunk that was away gets its part when it is loaded, and all of it is there after a save;
  * the town's own builders walk out and make it, together, and the overlay shows what they are about to lay, who with and why;
  * a house is raised on one of its lots - chosen for reasons - and its door can be walked to from the lane; it teaches the town;
  * a high road from one town to the next is laid out over hill and water and can be walked, bridges and all;
  * a town that has run out of a material goes on in the next best.
"""
import json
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
    data = tempfile.mkdtemp(prefix="growth_")
    app, s = T.make_world(data)
    h = T.Harness(data, s)
    from sentient.ai import nav
    from sentient.build import growth as G
    from sentient.sim import roadworks as RWM
    from sentient.world import blocks as B
    RW, reg, mgr, w = s.roadworks, s.townreg, s.npcs, s.world
    p = s.player
    p.gamemode = "creative"
    h.tick(1.0)
    check(RW.enabled and s.wm.worldgen >= 4, "the world is one of generation 4")

    # ---- staking lanes
    towns = [t for t in s.towns if not t.get("destroyed") and not t.get("hidden") and not reg.is_dormant(t["id"])]
    random.Random(4).shuffle(towns)
    towns.sort(key=lambda t: t["type"] not in ("village", "hamlet", "farm", "fishing", "mining"))
    good = []
    for t in towns[:9]:
        st = reg.state[t["id"]]
        if RW.want_lots(t, st):
            RW.finish(40)
        if st.get("lanes"):
            good.append((t, st, st["lanes"][-1]))
    check(len(good) >= 7, "%d of 9 towns staked out a lane: %s" % (len(good), ", ".join("%s (%s)" % (l_["name"], t["name"]) for t, _s, l_ in good)))
    bad = []
    for t, st, l_ in good:
        net = RW.net(t["id"])
        c = l_["c"]
        if (c[0][0], c[0][1]) not in net:
            bad.append((t["name"], "does not leave a street"))
        if any(max(abs(c[i][0] - c[i - 1][0]), abs(c[i][1] - c[i - 1][1])) != 1 for i in range(1, len(c))):
            bad.append((t["name"], "is not one line"))
        if any(abs(c[i][2] - c[i - 1][2]) > 2 for i in range(1, len(c))):
            bad.append((t["name"], "is steeper than a stair"))
        ways = G.spread(l_)
        for k in l_["lots"]:
            e = reg.by_key[k]
            if any((x, z) in ways or (x, z) in net for x in range(e["x0"], e["x1"] + 1) for z in range(e["z0"], e["z1"] + 1)):
                bad.append((t["name"], k, "lies on a street"))
            for o in reg.buildings[t["id"]]:
                if o is not e and not (o["x1"] < e["x0"] or o["x0"] > e["x1"] or o["z1"] < e["z0"] or o["z0"] > e["z1"]):
                    bad.append((t["name"], k, "on top of", o["key"]))
            if any(RW._land()(x, z)[1] for x in (e["x0"], e["x1"]) for z in (e["z0"], e["z1"])):
                bad.append((t["name"], k, "is wet"))
            dx, dz = G.NEIGH[e["rot"]]
            fx = (e["x0"] + e["x1"]) // 2 if not dx else (e["x1"] if dx > 0 else e["x0"])
            fz = (e["z0"] + e["z1"]) // 2 if not dz else (e["z1"] if dz > 0 else e["z0"])
            if not any((fx + dx * j, fz + dz * j) in ways for j in range(1, 7)):
                bad.append((t["name"], k, "does not face the lane"))
    check(not bad, "every lane leaves a street and its lots lie dry, free and facing it %s" % bad[:4])
    check(all(l_.get("why") for _t, _s, l_ in good), "each with its reasons (%s)" % "; ".join(sorted({l_["why"] for _t, _s, l_ in good})[:3]))

    # ---- laid in the world, a pace at a time, by people
    pick = None
    for t, st, l_ in good:
        folk = [nid for nid in mgr.by_town.get(t["id"], ()) if (mgr.index[nid].get("prof") in RWM.TRADES or mgr.index[nid].get("age", 0) > 20) and 18 <= mgr.index[nid].get("age", 0) <= 65 and mgr.index[nid].get("alive")]
        if len(folk) >= 3:
            pick = (t, st, l_, folk)
            if any(mgr.index[nid].get("prof") in RWM.TRADES for nid in folk):
                break
    t, st, l_, folk = pick
    c = l_["c"]
    mid = c[len(c) // 2]
    h.goto([mid[0] + 0.5, mid[2] / 2.0 + 12, mid[1] + 0.5], r=6)
    p.pos = [c[2][0] + 0.5, c[2][2] / 2.0 + 14, c[2][1] + 0.5]
    p.flying = True
    s.clock.t = (s.clock.day + 9.0 / 24.0 - 0.25) * 1200.0
    # something of somebody's stands in the way, and a tree
    i0 = len(c) // 2
    own = (c[i0][0], (c[i0][2] >> 1) + 1, c[i0][1])
    gy = w.surface_y(own[0], own[2])
    box = (own[0], gy + 1, own[2])
    w.set(box[0], box[1], box[2], B.bid("planks_oak"), 0, ("player", p.id))
    j = i0 + 6
    ty = w.surface_y(c[j][0], c[j][1])
    for k in range(1, 6):
        w.set(c[j][0], ty + k, c[j][1], B.LOG["oak"], 0, None)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if not w.get(c[j][0] + dx, ty + 6, c[j][1] + dz):
                w.set(c[j][0] + dx, ty + 6, c[j][1] + dz, B.LEAVES["oak"], 0, None)
    crew = []
    for k, nid in enumerate(folk):
        if len(crew) >= 3:
            break
        a = [c[0][0] + 0.5 + k % 2, (c[0][2] >> 1) + 1.1, c[0][1] + 0.5]
        n = mgr.active.get(nid) or mgr.activate(nid, at=a)
        if n is None or n.d.get("exp") or n.age < 18:
            continue
        n.d["profession"] = n.d.get("profession") if n.d.get("profession") in RWM.TRADES else "builder"
        n.pos = list(a)
        n.body.energy = 1.0
        crew.append(n)
    from sentient.ai import roadgang as RG
    n0 = l_["n"]
    seen, view, together = 0, None, 0
    for r in range(260):
        for n in crew:
            n.body.energy, n.body.hunger, n.body.thirst, n.body.bladder = 1.0, 0.0, 0.0, 0.0
            br = mgr.brains[n.id]
            if br.current is None or br.current.name != "roadwork":
                got = []
                RG.candidate(br, mgr, n, lambda sc, cls, why, **kw: got.append((sc, cls, why, kw)), {"working": True})
                if got:
                    br.switch(got[0][1](**got[0][3]), mgr)
            if br.current is not None and br.current.name == "roadwork":
                seen += 1
                v = mgr._build_view(n, br)
                if v and v["crew"] and view is None:
                    view = v
        together = max(together, len(RW.gang(l_)))
        h.tick(0.5)
        if l_["n"] >= 14 and view:
            break
    check(l_["n"] - n0 >= 10 and seen > 20, "%d people of %s went out and laid %d paces of %s" % (len(crew), t["name"], l_["n"] - n0, l_["name"]))
    check(together >= min(2, len(crew)), "several at a time (%d)" % together)
    check(view and view["next"] and view["crew"] and view["why"], "the overlay shows what comes next, who with and why: %s" % (view and {k: view[k] for k in ("kind", "state", "why", "plan")}))
    RW.advance(t["id"], l_, 999)
    check(l_["status"] == "done", "and it was finished")
    check(w.get(*box) == B.bid("planks_oak"), "what the player had built in its way was left standing")
    check(w.get(c[j][0], (c[j][2] >> 1) + 2, c[j][1]) in (0, RWM.SNOW) and not any(w.get(c[j][0], ty + k, c[j][1]) in RWM.LOGS for k in range(1, 6)), "the tree in its way was felled")
    w.set(box[0], box[1], box[2], 0, 0, ("player", p.id))
    RW.lay(t["id"], l_, 0, len(c))

    def walk(a, b_, what):
        path = nav.PathSearch(w, a, b_, max_nodes=30000, near=1.5).run()
        return bool(path), len(path or ())
    a = (c[1][0], (c[1][2] >> 1) + 1 + (c[1][2] & 1 and 0), c[1][1])
    b_ = (c[-2][0], (c[-2][2] >> 1) + 1, c[-2][1])
    ok, L = walk(tuple(nav.nearest_standable(w, *a, 2)), tuple(nav.nearest_standable(w, *b_, 2)), "lane")
    check(ok and L < len(c) * 1.5, "it can be walked from end to end (%d steps for %d paces)" % (L, len(c)))
    off = []
    for (x, z), (hh, i, d, br) in G.spread(l_).items():
        y = hh >> 1
        e = reg.building_at(x, z)
        if e is not None and e["status"] != "lot":
            continue
        if not B.SOLID[w.get(x, y, z) or 0] or w.get(x, y + 1 + (hh & 1), z) not in (0, RWM.SNOW) or w.get(x, y + 2 + (hh & 1), z):
            if (x, z) not in RW.net(t["id"]):
                off.append(((x, y, z), [B.BLOCKS[w.get(x, y + k, z) or 0]["name"] for k in range(0, 4)]))
    check(len(off) <= 2, "solid underfoot and open overhead (%d of %d cells not) %s" % (len(off), len(G.spread(l_)), off[:3]))

    # ---- a chunk that was away
    t2, st2, l2 = next(q for q in good if q[2] is not l_ and w.get_chunk(q[2]["c"][len(q[2]["c"]) // 2][0] >> 4, q[2]["c"][len(q[2]["c"]) // 2][1] >> 4) is None)
    m2 = l2["c"][len(l2["c"]) // 2]
    RW.advance(t2["id"], l2, 999)
    h.goto([m2[0] + 0.5, m2[2] / 2.0 + 12, m2[1] + 0.5], r=4)
    h.tick(1.0)
    y = m2[2] >> 1
    got = w.get(m2[0], y, m2[1])
    check(got is not None and (got in RWM._WAY or B.BLOCKS[got]["name"] in ("sandstone", "sandstone_bricks", "stone_bricks", "cracked_earth")), "a lane made while nobody was there is there when one comes (%s)" % (B.BLOCKS[got]["name"] if got else got))

    # ---- a house on one of its lots
    st["stock"].update({k: 9999.0 for k in ("wood", "stone", "goods", "ore", "cloth", "food")})
    st["treasury"] = 99999.0
    h.goto([mid[0] + 0.5, mid[2] / 2.0 + 12, mid[1] + 0.5], r=6)
    for e in reg.buildings[t["id"]]:
        if e["status"] == "lot" and not e.get("lane"):
            e["status"] = "none"
    st["projects"], st["dev"] = [], 9999.0
    st["homeless"] = 6
    for _ in range(12):
        reg._maybe_start_project(t, st)
        if st["projects"] and st["projects"][0].get("kind") != "addition":
            break
        st["projects"], st["dev"] = [], 9999.0
    proj = st["projects"][0] if st["projects"] else None
    if check(proj is not None and proj["key"] in l_["lots"], "the town builds on the new lane: %s" % (proj and "%s - %s" % (proj["spec"].get("arch"), proj.get("site_why", {}).get("why")))):
        lot = reg.by_key[proj["key"]]
        n_before = st["sites_n"] = reg.sites[t["id"]].n if hasattr(reg, "sites") and t["id"] in reg.sites else 0
        # (the crew's site work, done at once)
        from sentient.sim import sitework as SW
        for _ in range(400):
            job = SW.next_job(reg, t["id"], proj, crew[0], s.clock.t)
            if not isinstance(job, dict):
                break
            SW.do(reg, t["id"], proj, job, crew[0])
        for n in crew:                                      # (nobody stands in the walls)
            n.pos = [c[0][0] + 0.5, (c[0][2] >> 1) + 1.1, c[0][1] + 0.5]
        for _ in range(60):
            if proj not in st["projects"]:
                break
            reg.advance_project(t["id"], proj, 400)
        check(lot["status"] == "built" and lot.get("door"), "%s stands on it" % (lot.get("name") or lot.get("label")))
        check(reg.sites[t["id"]].n > n_before, "and has taught the town something about its ground")
        sp = l_["spurs"].get(lot["key"])
        check(sp, "its doorstep reaches the lane (%s cells)" % (sp and len(sp)))
        h.tick(0.5)
        i = lot["lane_i"]
        a = nav.nearest_standable(w, c[i][0], (c[i][2] >> 1) + 1, c[i][1], 2)
        d_ = next(q for q in lot["anchors"] if q["k"] == "door" and q.get("main"))
        ins = d_.get("i") or d_["p"]
        ok, L = walk(tuple(a), (int(ins[0]), int(ins[1]), int(ins[2])), "door")
        check(ok, "one can walk in from the lane (%d steps)" % L)

    # ---- what runs out
    st["stock"].update({"stone": 1.0})
    lx = json.loads(json.dumps(l_))
    lx.update({"id": "x", "n": 0.0, "status": "planned", "mats": [[0, "cobble_road"]]})
    for i in range(12):
        RW._stuff(t["id"], lx, i)
    check(lx["mats"][-1][1] in ("path", "gravel") and len(lx["mats"]) > 1, "when the stone runs out they go on in what there is (%s)" % lx["mats"])

    # ---- a high road
    best = None
    for a_ in towns:
        for b2 in s.towns:
            d = math.hypot(a_["x"] - b2["x"], a_["z"] - b2["z"])
            if b2 is a_ or b2.get("destroyed") or b2.get("hidden") or not a_["r"] + b2["r"] + 60 < d < 420:
                continue
            if best is None or d < best[0]:
                best = (d, a_, b2)
    d, ta, tb = best
    X = s.explorers
    plan = X.plan_road(ta["id"], {"key": "town:" + tb["id"], "kind": "town", "id": tb["id"], "name": tb["name"], "x": tb["x"], "z": tb["z"]})
    RW.finish(60)
    check(plan and plan.get("c") and plan["status"] == "planned", "a road from %s to %s, %.0f blocks off: %d paces, %d of them bridge" % (ta["name"], tb["name"], d, len((plan or {}).get("c") or ()), sum(q[3] for q in (plan or {}).get("c") or ())))
    if plan and plan.get("c"):
        cc = plan["c"]
        up = [abs(cc[i][2] - cc[i - 1][2]) for i in range(1, len(cc))]
        check(max(up) <= 2 and sum(1 for v in up if v > 1) < len(up) * 0.12, "no steeper than a stair anywhere, and mostly not that (%d of %d paces climb a whole block)" % (sum(1 for v in up if v > 1), len(up)))
        reg.state[ta["id"]]["stock"].update({"stone": 9999.0, "wood": 9999.0})
        RW.advance(ta["id"], plan, 9999)
        # walked in pieces, as the chunks are loaded
        fails, k = [], 2
        while k < len(cc) - 3:
            e = min(len(cc) - 3, k + 40)
            m = cc[(k + e) // 2]
            h.goto([m[0] + 0.5, m[2] / 2.0 + 10, m[1] + 0.5], r=3)
            h.tick(0.1)
            a = nav.nearest_standable(w, cc[k][0], (cc[k][2] >> 1) + 1, cc[k][1], 2)
            b_ = nav.nearest_standable(w, cc[e][0], (cc[e][2] >> 1) + 1, cc[e][1], 2)
            ok, L = walk(tuple(a), tuple(b_), "road") if a and b_ else (False, 0)
            if not ok or L > (e - k) * 1.7 + 6:
                fails.append((k, e, L, cc[k][:3], cc[e][:3]))
            k = e
        check(not fails, "the whole of it can be walked %s" % fails[:3])
        check(any(r.get("name") == tb["name"] for r in s.map_info()["roads"]), "and it is on the map")

    # ---- saved, and there again
    s.save()
    d2 = json.load(open(os.path.join(s.dir, "towns", "%s.json" % t["id"])))
    check(d2["state"]["lanes"][0]["name"] == l_["name"] and any(e.get("lane") for e in d2["buildings"]), "lanes and their lots are saved with the town")
    bm = json.load(open(os.path.join(s.dir, "towns", "buildmind.json")))
    check(t["id"] in (bm.get("sites") or {}), "and what the town has learned of its ground")
    from sentient.ai import buildmind4 as BM4
    m = BM4.SiteNet.from_json(bm["sites"][t["id"]])
    f = l_["f"]
    check(abs(m.lane(f)[0] - reg.sites[t["id"]].lane(f)[0]) < 1e-6, "(the same judgement read back)")
    print("%s (%.0f s)" % ("ALL PASSED" if not T.FAILS else "%d FAILED: %s" % (len(T.FAILS), "; ".join(T.FAILS)), time.time() - t0))
    shutil.rmtree(data, ignore_errors=True)
    T.leave(1 if T.FAILS else 0)


if __name__ == "__main__":
    main()
