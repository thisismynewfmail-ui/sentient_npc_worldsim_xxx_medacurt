"""Villages that are born (generation 4: sentient/sim/founding.py).

    python tests/test_founding.py            (three minutes)

  * the town that most wants to sends a party of grown people out, somebody who can build among them, to level dry ground nobody has;
  * they travel as an expedition does, and where they stop there is a town: a record, a camp with a bed for each, a green, people whose
    town it is; the news, the map, the chronicle, a road and a trade route know of it;
  * it grows: a lane, houses, people out of the tents and into them, children sent for, others come to live there, camp struck, hamlet
    then village;
  * chunks generated afresh - by the workers, which were started before it was - have its houses in them, and its ground is walkable;
  * all of it is there after the world is saved and loaded again.
"""
import json
import math
import os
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
    data = tempfile.mkdtemp(prefix="founding_")
    app, s = T.make_world(data)
    h = T.Harness(data, s)
    from sentient.ai import nav
    from sentient.build.city_engine import plan_town
    from sentient.sim import session as S
    from sentient.world import blocks as B
    F, X, reg, mgr, w = s.founding, s.explorers, s.townreg, s.npcs, s.world
    p = s.player
    p.gamemode, p.flying = "creative", True
    h.tick(1.0)
    s.clock.t = (s.clock.day + 9.0 / 24.0 - 0.25) * 1200.0
    n_towns = len(s.towns)
    before = {t["id"]: json.dumps({k: v for k, v in t.items() if k != "lie"}, sort_keys=True) for t in s.towns}

    # ---- they set out
    ex = F.send()
    if not check(ex is not None, "a town sends settlers out: %s" % (ex and "%d from %s to %s (%s)" % (len(ex["members"]), s.town_by_id[ex["town"]]["name"], ex["goal"]["name"], ex["goal"]["why"]))):
        T.leave(1)
    mother = s.town_by_id[ex["town"]]
    folk = [mgr.index[n] for n in ex["members"]]
    check(len(folk) >= 4 and all(q["age"] >= 18 for q in folk), "all of them grown (%s)" % sorted(int(q["age"]) for q in folk))
    print("     trades:", [q.get("prof") for q in folk])
    d = math.hypot(ex["goal"]["x"] - mother["x"], ex["goal"]["z"] - mother["z"])
    near = min(math.hypot(o["x"] - ex["goal"]["x"], o["z"] - ex["goal"]["z"]) for o in s.towns)
    check(near > 200 and d < 700, "%.0f blocks from home, %.0f from anybody" % (d, near))
    check(ex["packs"]["wood"] >= 0 and "food" in ex["packs"], "with what the town could spare")

    # ---- they travel, and stop
    p.pos = [mother["x"] + 900.0 if mother["x"] < 1000 else mother["x"] - 900.0, 150.0, float(mother["z"])]
    X.force_state(ex, "travelling")
    for k in range(400):
        s.clock.t += 60.0
        X._advance_bg(ex, s.clock.t) if ex["id"] in X.exps else None
        if ex["id"] not in X.exps:
            break
    born = F.born()
    check(len(born) == 1 and len(s.towns) == n_towns + 1, "after %d game hours on the road there is a town more" % (k * 60 / 50))
    if not born:
        print(ex["state"], ex["leg"], ex["log"][-8:])
        T.leave(1)
    t = born[0]
    st = reg.state[t["id"]]
    print("     %s, of %s: %s" % (t["name"], mother["name"], [e["text"] for e in s.hist.events[-1:]] if s.hist.events else ""))
    check(sorted(mgr.by_town[t["id"]]) == sorted(q["id"] for q in folk) and all(q["town"] == t["id"] for q in folk) and not any(q["id"] in mgr.by_town[mother["id"]] for q in folk), "its people are its people")
    check(all((mgr.load_record(q["id"]) or {}).get("town") == t["id"] for q in folk), "(in their own records too)")
    check(not any(q["id"] in e.get("residents", ()) or e.get("owner") == q["id"] for q in folk for e in reg.buildings[mother["id"]]), "and hold no bed and no counter in the town they left")
    camp = reg.by_key["%s:0" % t["id"]]
    check(camp["status"] == "built" and sum(1 for a in camp["anchors"] if a["k"] == "bed") >= 4, "a camp stands (%s)" % camp["status"])
    F._beds(t)
    check(sum(1 for q in folk if q.get("home") == camp["key"]) >= min(4, len(folk)), "with a bed for whoever there is a bed for")
    check(any(l_["kind"] == "green" for l_ in st["lanes"]), "and a green to be made")
    check(any(e.get("type") == "founding" or "founded" in e.get("text", "") for e in s.hist.events[-6:]), "the chronicle has it")
    check(any(rt["b"] == t["id"] for rt in s.hist.trade_routes) and any(q.get("to") == "town:" + t["id"] for q in reg.state[mother["id"]].get("road_plans") or ()), "a trade route, and a road planned from %s" % mother["name"])
    check(any(q["id"] == t["id"] for q in s.map_info()["towns"]), "it is on the map")
    check(all(json.dumps({k: v for k, v in q.items() if k not in ("lie", "trade")}, sort_keys=True) == json.dumps({k: v for k, v in json.loads(before[q["id"]]).items() if k != "trade"}, sort_keys=True) for q in s.towns if q["id"] in before), "and no other town is changed by it")
    check(plan_town(t, s.seed)["plots"] == [], "(its plan is bare ground)")

    # ---- seen: chunks made by workers that never heard of it
    h.goto([t["x"] + 0.5, t["h"] + 25.0, t["z"] + 0.5], r=5)
    h.tick(1.0)
    fire = [a for a in camp["anchors"] if a["k"] in ("hearth", "bed")]
    there = sum(1 for a in fire if B.BLOCKS[w.get(*[int(v) for v in a["p"]]) or 0]["furniture"] is not None or w.get(*[int(v) for v in a["p"]]))
    check(there >= len(fire) - 1, "the tents are in the world the workers made (%d of %d things)" % (there, len(fire)))
    s.roadworks.advance(t["id"], st["lanes"][0], 999)
    y = t["h"]
    lev = sum(1 for dx in range(-3, 4) for dz in range(-3, 4) if B.SOLID[w.get(t["x"] + dx, y, t["z"] + dz) or 0])
    check(lev >= 47, "the green is level (%d of 49)" % lev)
    c = nav.nearest_standable(w, t["x"], y + 1, t["z"] + 3, 2)
    bed = next(a for a in camp["anchors"] if a["k"] == "bed")
    goal = [int(v) for v in (bed.get("s") or bed["p"])]
    path = nav.PathSearch(w, tuple(c), tuple(goal), max_nodes=20000, near=1.6).run()
    check(bool(path), "one can walk from the green to a bed in a tent")

    # ---- it grows
    p.pos = [t["x"] + 900.0 if t["x"] < 1000 else t["x"] - 900.0, 150.0, float(t["z"])]
    for nid in list(mgr.by_town[t["id"]]):                   # (the player has gone: nobody stands about on the ground that is built on)
        if nid in mgr.active:
            mgr.release(nid)
    st["stock"].update({k: 9999.0 for k in st["stock"]})
    st["treasury"] = 5000.0
    grew, kinds, joined0 = [], set(), len(mgr.by_town[t["id"]])
    F.next_t = 1e18
    for day in range(16):
        for hour in (8.0, 10.0, 12.0, 15.0, 17.0):
            s.clock.t = (s.clock.day + (1 if hour == 8.0 else 0) + hour / 24.0 - 0.25) * 1200.0
            st["dev"] = max(st["dev"], 600.0)
            s.roadworks.t = 99.0
            for l_ in st["lanes"]:
                s.roadworks.advance(t["id"], l_, 30)
            reg._maybe_start_project(t, st)
            s.roadworks.finish(20)
            for proj in list(st["projects"]):
                kinds.add(proj["kind"])
                reg.advance_project(t["id"], proj, 900)
            for e2 in list(X.exps.values()):
                if not e2.get("active") and e2["kind"] == "join":
                    if not e2.get("away"):
                        X.force_state(e2, "travelling")
                    X._advance_bg(e2, s.clock.t)
            F._tend(t, s.clock.t)
        grew.append((t["type"], len(mgr.by_town[t["id"]])))
    built = [e for e in reg.buildings[t["id"]] if e["status"] == "built" and e["kind"] not in ("plaza", "camp")]
    print("     after sixteen days: %s of %d people, %d buildings (%s), %d lanes" % (t["type"], len(mgr.by_town[t["id"]]), len(built), ", ".join(sorted({(e.get("arch") or e["kind"]) for e in built})), len(st["lanes"]) - 1))
    check(len([l_ for l_ in st["lanes"] if l_["kind"] == "lane"]) >= 1 and len(built) >= 6, "it has streets and houses")
    check(t["type"] in ("village", "town"), "a camp has become a %s" % t["type"])
    check(any(e["kind"] == "field" for e in built), "with fields of its own")
    check(len(mgr.by_town[t["id"]]) > joined0, "others have come to live there (%d people where there were %d)" % (len(mgr.by_town[t["id"]]), joined0))
    # (a house may stand on the ground of the camp by now, under its old number)
    tents = [nid for nid in mgr.by_town[t["id"]] if mgr.index[nid].get("home") == camp["key"]] if camp["kind"] == "camp" else []
    check(not tents, "nobody sleeps in a tent any more")
    check(camp["kind"] != "camp", "and the camp has been struck")
    bad = []
    for e in built:
        for o in reg.buildings[t["id"]]:
            if o is not e and o["status"] in ("built", "construction") and not (o["x1"] < e["x0"] or o["x0"] > e["x1"] or o["z1"] < e["z0"] or o["z0"] > e["z1"]):
                bad.append((e["key"], o["key"]))
    check(not bad, "no two of its buildings stand on the same ground %s" % bad[:3])

    # ---- walked: from the green to every door
    h.goto([t["x"] + 0.5, t["h"] + 25.0, t["z"] + 0.5], r=7)
    h.tick(1.0)
    c = nav.nearest_standable(w, t["x"] + 1, y + 1, t["z"] + 3, 3)
    no = []
    for e in built:
        d_ = next((a for a in e["anchors"] if a["k"] == "door" and a.get("main")), None)
        if d_ is None or e["kind"] == "field":
            continue
        ins = d_.get("i") or d_["p"]
        if w.get_chunk(int(ins[0]) >> 4, int(ins[2]) >> 4) is None:
            continue
        if not nav.PathSearch(w, tuple(c), tuple(int(v) for v in ins), max_nodes=60000, near=1.5).run():
            no.append((e["key"], e.get("arch"), ins))
    check(not no, "every door of it can be walked to from the green (%d not of %d) %s" % (len(no), len(built), no[:3]))

    # ---- saved, and there again
    s.save()
    from sentient.persist import writer
    writer.flush()
    s2 = S.load_session(app, s.dir, lambda l, f: None)
    t2 = s2.town_by_id.get(t["id"])
    check(t2 is not None and t2["name"] == t["name"] and t2["type"] == t["type"] and t2.get("born") == t["born"], "after a save and a load it is still there")
    b2 = [e for e in s2.townreg.buildings[t["id"]] if e["status"] == "built"]
    check(len(b2) == len([e for e in reg.buildings[t["id"]] if e["status"] == "built"]), "with everything that was built")
    check(len(s2.npcs.by_town.get(t["id"], ())) == len(mgr.by_town[t["id"]]), "and everybody who lives there (%d)" % len(s2.npcs.by_town.get(t["id"], ())))
    check(len(s2.hist.events) >= len(s.hist.events), "and the chronicle of it (%d entries)" % len(s2.hist.events))
    print("%s (%.0f s)" % ("ALL PASSED" if not T.FAILS else "%d FAILED: %s" % (len(T.FAILS), "; ".join(T.FAILS)), time.time() - t0))
    shutil.rmtree(data, ignore_errors=True)
    T.leave(1 if T.FAILS else 0)


if __name__ == "__main__":
    main()
