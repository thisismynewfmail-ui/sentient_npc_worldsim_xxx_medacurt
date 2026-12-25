"""The great works of a metropolis (sentient/androids/plant grand.py, grandflow.py, stations2.py, staff2.py, control.py; docs/recycling.md): a hundred and twenty-four machines
on four floors round a shaft, that keep nothing and nobody, and the eight things they make of people besides cubes and bars.

    python3 tests/test_grand.py              all of it, its parts at the same time (about 70 s)
    python3 tests/test_grand.py line         the line: how big it is, that everybody goes through it and nobody stays; that all eight are made, and out of whom
    python3 tests/test_grand.py desk         the master desk: every machine from one chair; the Window by hand; somebody let down
    python3 tests/test_grand.py staff        the twelve who are only found there, and the bench they are made on
    python3 tests/test_grand.py made         the eight, out in the world: what each does where it stands, or on whoever wears it; the shelf, the wagons, who buys
    python3 tests/test_grand.py page         the browser's half: a model, a beat and a word for everything there is

SENTIENT_TEST_WORLD names a world to copy (test_androids.py), else one is made (about 40 s more for each part).
"""
import collections
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
FAILS, N = [], [0]


def check(ok, what):
    N[0] += 1
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def ground(walls=False, pods=False):
    """A works at work on a field: with its walls (walls), or only its machines.  -> (the test's androids module, harness, its entry, the plant)"""
    import plantground as G
    import test_androids as T
    data = tempfile.mkdtemp(prefix="grand")
    app, s = G.world(data)
    h = T.Harness(data, s)
    x, z = G.meadow(s, 114, 102)
    h.goto([x + 50, 100, z + 40], 5 if walls else 3)
    if walls:
        e, p = G.stand(s, x, z, yard="grand")
        return T, h, e, p
    tid = min(s.towns, key=lambda t: math.hypot(t["x"] - x, t["z"] - z))["id"]
    pod = [{"k": "amount", "mk": "android_pod", "p": [x + 62 + i * 3, 91, z + 3], "f": 2, "s": [x + 62 + i * 3, 91, z + 4]} for i in range(3)] if pods else []
    e = {"key": "%s:9100" % tid, "kind": "factory", "store": "android_recycler", "arch": "grand_reclaim", "label": "x", "name": "The Descent", "district": "industrial", "tier": 2, "rot": 0, "x0": x, "z0": z,
         "x1": x + 100, "z1": z + 88, "y": 90, "status": "built", "owner": None, "residents": [], "beauty": .4, "value": 1.0, "floors": 4, "anchors": pod, "rooms": []}
    s.townreg.add_entry(tid, e)
    s.androids.towns.setdefault(tid, {"n": 0, "t": 0.0})
    p = s.androids.plants.open(e)
    p.near = True
    return T, h, e, p


def errs():
    from sentient.core import errors
    return [str(q)[:300] for q in (errors.recent() if hasattr(errors, "recent") else getattr(errors, "LOG", []))]


# ================================================================================================ the line
def line():
    T, h, e, p = ground()
    from sentient.androids.plant import layout as LY, stations as S, stations2 as S2
    big, L = LY.get("big"), p.lay
    check(L.w * L.d * 4 >= 3 * big.w * big.d * 3, "three times the ground of a city's works, and a floor more (%d by %d on four floors, against %d by %d)" % (L.w, L.d, big.w, big.d))
    kinds = collections.Counter(q["k"] for q in L.st.values())
    pots = kinds["crucible"] + kinds["well"]
    check(len(L.st) >= 120 and len(kinds) >= 50, "%d machines of %d kinds; a city's has %d" % (len(L.st), len(kinds), len(big.st)))
    check(pots >= 5 and kinds["ladle"] >= 4, "metal runs in %d places, %d ladles go over it" % (pots, kinds["ladle"]))
    check(not kinds["vault"] and not kinds["stacker"], "there is no vault in it, and nothing to stack anybody in")
    check(len({q["h"] for q in L.st.values()}) >= 4 and len(L.ed) >= 160, "%d belts, rails, lifts and chutes between them" % len(L.ed))
    loose = [k for k, q in L.ed.items() if q.get("b") not in L.st and q.get("b") != "store" and not (q.get("join") or q.get("split") or q.get("by"))]
    check(not loose, "each of those leads somewhere %s" % loose[:4])
    check(len(S2.WARES) >= 5, "%d things are made here besides cubes and bars" % len(S2.WARES))
    # half an hour of it
    p.rng, bad, busy, since, longest = random.Random(5), [], collections.Counter(), {}, {}
    seen, t0 = {}, time.time()
    for n in range(18000):
        h.s.clock.t += 0.1
        p.near = True
        p.step(0.1)
        if n % 10:
            continue
        h.sent.clear()
        p.said = []
        t = n * 0.1
        for sid, q in p.st.items():
            if q["runs"]:
                busy[sid] += 1
        now = {c["id"]: c for c in p.c.values() if c.get("aid")}
        for cid, c in now.items():
            since.setdefault(cid, t)
            seen[cid] = c["k"]
        for cid in [k for k in since if k not in now]:
            longest[cid] = t - since.pop(cid)
        if n % 600 == 0 and p.sound():
            bad.append((t, p.sound()[:2]))
    took = time.time() - t0
    check(not bad, "whoever is in it is in one place, all of the time %s" % bad[:2])
    made = {k: p.count_.get("w_" + k, 0) for k in S2.WARES}
    check(all(made.values()), "in half an hour of it every one of them is made %s" % made)
    check(p.count_["cubes"] > 5 and p.count_["ingots"] > 30, "and cubes and bars, still (%d, %d)" % (p.count_["cubes"], p.count_["ingots"]))
    L_ = sorted(longest.values())
    old = [round(1800 - v) for k, v in since.items() if 1800 - v > 900]
    check(len(L_) > 150 and L_[int(len(L_) * 0.95)] < 900 and not old, "nobody is kept: %d went through it, nineteen of twenty in under %d minutes, and nobody has been in it for a quarter of an hour (%d)"
          % (len(L_), 1 + L_[int(len(L_) * 0.95)] // 60, len(old)))
    lazy = [k for k, q in p.st.items() if not busy[k] and q["k"] not in ("scale", "well", "lungs", "dynamo", "tank", "console", "mains", "bay", "recruit", "magpie")]
    check(not lazy, "every machine has had somebody or something in it %s" % lazy)
    check(all(p.wares[k] <= 6 * S2.WARES[k][1] for k in S2.WARES) and p.count_.get("away", 0) > 20, "the shelves are not a vault either: what there is no room for goes down the road (%d)" % p.count_.get("away", 0))
    tanks = [q["lv"] for q in p.kin["tank"]]
    check(all(6 <= v <= 100 for v in tanks), "the tanks fill and empty %s" % [round(v) for v in tanks])
    check(took < 60, "half an hour of it takes %.0f s" % took)
    # what it was when it was put away
    d = json.loads(json.dumps(p.to_json()))
    n0, w0 = len(p.c), dict(p.wares)
    p.load(d)
    check(len(p.c) == n0 and p.wares == w0 and not p.sound(), "put away and taken out again it is as it was")
    check(not errs(), "nothing went wrong %s" % errs()[:2])
    return T


# ================================================================================================ the desk
def desk():
    T, h, e, p = ground()
    from sentient.androids.plant import control as CT, stations2 as S2
    s, ps, D, pl = h.s, h.m.plants, h.m.plants.desk, h.p
    q = p.lay.st["console"]
    at = p.pl.p(q["x"] - 1.9, q["h"], q["z"])
    pl.pos, pl.gamemode = list(at), "survival"
    h.sent.clear()
    D.open(None, p)
    m = next((d for d in h.sent if d.get("t") == "plant_desk"), None)
    text = json.dumps(m)
    check(m is not None and all('"%s"' % k in text for k in p.st), "the desk has every one of the %d machines on it" % len(p.st))
    ps_ = []

    def op(what, sid="", arg=None):
        if getattr(D, "_" + what, None) is None:
            ps_.append((what, "there is no such switch"))
        try:
            getattr(D, "_" + what)(None, p, p.st.get(sid), sid, arg, pl)                # (what comes in by the line is caught and dropped: here it is not)
            if not D.op(None, p, {"op": "d_" + what, "id": sid, "arg": arg}):
                ps_.append((what, "not the desk's"))
        except Exception as ex:                                                       # noqa: BLE001
            ps_.append((what, sid, arg, repr(ex)[:120]))

    # every machine off and on, faster and slower, by hand and not
    for sid in p.st:
        op("on", sid, 0)
    off = sum(1 for k in p.st if not p.st[k]["on"])
    for sid in p.st:
        op("on", sid, 1)
        op("pace", sid, 1.7)
        op("hand", sid, 1)
        op("hand", sid, 0)
        for a, _ in CT.WAYS.get(p.st[sid]["k"], ()):
            op("way", sid, a)
        for a, _ in CT.NOW.get(p.st[sid]["k"], ()):
            op("now", sid, a)
    check(off >= len(p.st) - 4, "each can be stopped from the chair (%d of %d)" % (off, len(p.st)))
    check(sum(1 for q in p.st.values() if q["on"]) == len(p.st), "and set going")
    op("speed", "", 1.6)
    check(len(p.sp) == len(p.e), "all the belts and rails at another speed (%d)" % len(p.sp))
    op("speed", "", 1.0)
    op("floor", "12", 0)
    op("floor", "12", 1)
    op("rate", "", 2.0)
    op("call", "", "sing")
    for k in list(getattr(p, "routes", {})):
        op("routes", k, 40)
    # somebody at the Window, and what is to become of them is asked at the desk
    op("judge", "", "hand")
    asked = None
    for n in range(9000):
        s.clock.t += 0.1
        p.near = True
        p.step(0.1)
        asked = D.asking(p)
        if asked:
            break
    check(asked is not None and p.judge == "hand", "somebody is before the Window, and it waits to be told (%s)" % (asked and asked.get("nm")))
    if asked:
        aid = asked.get("aid")
        op("decide", "", "free")
        for n in range(400):
            s.clock.t += 0.1
            p.near = True
            p.step(0.1)
            if not any(c.get("aid") == aid for c in p.c.values()):
                break
        n = h.m.person(aid)
        check(not any(c.get("aid") == aid for c in p.c.values()) and n is not None and n.alive, "told to let them go, it does")
    op("judge", "", "rule")
    # and one let down off a rail, there and then
    c = next(c for c in p.c.values() if c["k"] == "unit" and c.get("aid") and c["at"][0] == "e")
    aid = c["aid"]
    op("spare", c["id"])
    check(not any(q.get("aid") == aid for q in p.c.values()), "and somebody on a rail, by name")
    # and one a machine has hold of: not while it is at it, but the moment it has done with them
    c = r = None
    for _ in range(1500):
        c = next((q for q in p.c.values() if q["k"] == "unit" and q.get("aid") and q["at"][0] == "s" and p.st[q["at"][1]]["k"] in ("assessor", "bleeder", "peeler", "oculist", "reader") and p.fast(q)), None)
        r = c and next((x for x in p.st[c["at"][1]]["runs"] if x["c"] == c["id"] and x["dur"] - x["t"] > 1.0), None)
        if r:
            break
        p.near = True
        p.step(0.1)
    aid, h.sent[:] = c["aid"], []
    op("spare", c["id"])
    said = [d for d in h.sent if d.get("a") == "let"]
    held = any(q.get("aid") == aid for q in p.c.values()) and said and not said[-1]["now"]
    left = r["dur"] - r["t"]
    for _ in range(int((left + 4.0) * 10)):
        p.near = True
        p.step(0.1)
        if not any(q.get("aid") == aid for q in p.c.values()):
            break
    n, said = h.m.person(aid), [d for d in h.sent if d.get("a") == "let" and d["now"]]
    check(held and n is not None and n.alive and said and said[-1]["aid"] == aid, "and somebody a machine has hold of: when it has done with them (%.1f s later), and the desk is told" % left)
    # and out of what leaves nothing of anybody: there and then, and it goes on with the others
    st = p.st["chandelier"]
    for _ in range(3000):
        r = next(iter(st["runs"]), None)
        if r and 4.0 < r["t"] < 9.0 and st.get("with") and all(p.c.get(k, {}).get("aid") for k in [r["c"]] + st["with"]):
            break
        if not r and len(st["hold"]) >= 3:
            st["since"] = 999.0
        p.near = True
        p.step(0.1)
    six, h.sent[:] = [r["c"]] + list(st["with"]), []
    who = [p.c[k]["aid"] for k in six[:2]]
    for k in six[:2]:                                                          # (the one the run goes by, and one that is only in it)
        op("spare", k)
    said, n = [d for d in h.sent if d.get("a") == "let"], [h.m.person(a) for a in who]
    r2 = next(iter(st["runs"]), None)
    check(len(said) == 2 and all(d["now"] == 2 for d in said) and all(q is not None and q.alive for q in n), "off the Chandelier, on the way down: there and then (%s)" % ", ".join(q.d["first"] for q in n if q))
    check(len(six) < 3 or r2 is not None and r2["c"] in six[2:] and set(st["with"]) == set(six[2:]) - {r2["c"]}, "and it goes on with the others (%d of them)" % (len(six) - 2))
    for _ in range(420):
        p.near = True
        p.step(0.1)
    check(not [k for k in six[2:] if k in p.c and p.c[k]["at"][:2] == ["s", "chandelier"]], "who are not left hanging there for it")
    check(not ps_, "no switch on it does nothing but fail %s" % ps_[:3])
    check(not p.sound() and not errs(), "it is all still in order %s %s" % (p.sound()[:2], errs()[:2]))
    return T


# ================================================================================================ the staff
def staff():
    T, h, e, p = ground(pods=True)
    from sentient.androids import catalog as K
    from sentient.androids.plant import staff as SF
    s, m, ps = h.s, h.m, h.m.plants
    from sentient.androids.plant import talk as TK
    own, there = set(K.WORKS_ONLY), {b[2] for b in SF.BEATS["grand"]}
    check(len(own) >= 12 and own <= there, "twelve sorts are posted there %s" % sorted(own))
    check(not own & {b[2] for y in ("big", "yard") for b in SF.BEATS.get(y, ())}, "... that no other works has")
    check(not [k for k in own if not any(q["key"] == k for q in K.MODELS["errand"])] and len(TK.STAFF) > 40, "each a model of its own, and with things to say (%d occasions)" % len(TK.STAFF))
    # the bench: somebody who is missing, and somebody for the window
    st = p.st["recruit"]
    for what in ("gibbon", None):
        p.gap.clear()
        if what:
            p.gap[next(b[0] for b in SF.BEATS["grand"] if b[2] == what)] = s.clock.t
        st["wait"], st["runs"] = 0, []
        got = t = None
        for n in range(500):
            s.clock.t += 0.1
            p.near = True
            p.step(0.1)
            if n == 6:
                who = (p.on_bench or {}).get("id")
            if n > 6 and who in m.ids:
                got, t = who, n * 0.1
                break
        sm = s.npcs.index.get(got) or {}
        check(got is not None and 8 < t < 45, "%s is put together on the bench, a piece at a time, and gets up as %s after %.0f s" % ("one that is missing" if what else "one for the shop's window", sm.get("first"), t or 0))
    check(not errs(), "nothing went wrong %s" % errs()[:2])
    return T


# ================================================================================================ what is made of them
def made():
    T, h, e, p = ground(walls=True)
    from sentient.ai import combat as CB
    from sentient.androids.plant import fancy as FA, stations2 as S2
    from sentient.items import clothing as CL, items as I
    from sentient.sim import made as M
    from sentient.world import blocks as B, kit as K
    s, m, mgr, pl, w, Tr = h.s, h.m, h.mgr, h.p, h.s.world, h.m.plants.trade
    MA = s.made
    # a piece of it that was kept from before its plan was changed: what one walks into stands where the machines stand now, and nothing else has been touched
    hull = {p.pl.cell(*q) for q in p.lay.solid()}
    was = {c: w.get(*c) for c in hull}
    p.__dict__.pop("fitted", None)
    h.m.plants.refit(p)
    same = all(w.get(*c) == b for c, b in was.items())
    a, b = p.pl.cell(*sorted(p.lay.hull("boilerA"))[40]), p.pl.cell(29, -12, 40)
    w.set(*a, 0, 0, ("androids", None))
    w.set(*b, B.PLANT_HULL, 0, ("androids", None))
    p.fitted.clear()
    h.m.plants.refit(p)
    check(same and w.get(*a) == B.PLANT_HULL and w.get(*b) == 0, "a building kept from before has its machines where they are now (%d cells)" % len(hull))
    v = Tr.store(p)
    check([r["key"] for r in v["wares"]] == list(S2.WARES) and all(r["price"] > 5 and r["words"] for r in v["wares"]) and not v["heads"] and not v["racked"] and not v["cubes"],
          "its shop sells all %d of them, and nobody's head" % len(S2.WARES))
    # bought by whoever is playing
    at = Tr.spot(p, "store")
    pl.pos, pl.gamemode, pl.wallet = [at[0], at[1] + .05, at[2]], "survival", 5000.0
    pl.inv.slots[:] = [None] * len(pl.inv.slots)
    for key in S2.WARES:
        p.wares[key] = max(p.wares.get(key, 0), S2.WARES[key][1])
        Tr.buy(None, p, {"what": "ware", "k": key})
    got = {q["k"]: q for q in pl.inv.slots if q}
    check(set(got) == {q[0] for q in S2.WARES.values()} and pl.wallet < 4500, "each can be had over the counter (%d left of 5000)" % pl.wallet)
    check(sum(1 for q in got.values() if q.get("who")) == len(got), "and one is told whose it was %s" % sorted({q.get("who") for q in got.values() if q.get("who")})[:3])
    # set down on open ground, outside
    x0, y0, z0 = int(e["x0"]) + 50, int(e["y"]) + 1, int(e["z0"]) - 12
    for a in range(-7, 8):
        for b in range(-7, 8):
            w.set(x0 + a, y0 - 1, z0 + b, B.bid("stone"), 0, None)
            for q in range(6):
                w.set(x0 + a, y0 + q, z0 + b, 0, 0, None)
    for a in range(-5, 6):
        for q in range(4):
            w.set(x0 + a, y0 + q, z0 + 5, B.bid("stone"), 0, None)
    pl.pos = [x0 + .5, float(y0), z0 - 3.5]
    put = lambda k, a, q, b, face=1, **kw: s.place_block(x0 + a, y0 + q, z0 + b, B.KIT_ID[k], dict(I.make("b:k_" + k), **kw), math.pi, face, ("player", pl.id), pl.pos)                # noqa: E731
    spots = {"throat_organ": (-3, 0, 3), "quorum": (3, 0, 3), "gait_engine_off": (5, 0, 0), "relief": (0, 1, 4), "grasp_rail": (0, 0, -1)}
    check(all(put(k, *c, face=2 if k == "relief" else 1, who="Ada", says="Tell her the kettle is on.") for k, c in spots.items()), "they can be set down, and hung up")
    use = s.interact.kit.use

    def at_(k):
        a, q, b = spots[k]
        pl.pos = [x0 + a + .5, float(y0), z0 + b - .7]
        h.sent.clear()
        c = (x0 + a, y0 + q, z0 + b)
        use(None, *c, w.get(*c), w.get_meta(*c), {})
        return c, [d for d in h.sent if d.get("t") == "fx" and d.get("kind") == "andr"]

    _, F = at_("throat_organ")
    check(any(d["a"] == "organ" for d in F), "the throats play when they are asked")
    MA.look()
    h.sent.clear()
    MA.hour = int(s.clock.hour) - 1
    MA._hours(1.0)
    check(any(d.get("a") == "organ" and d.get("count") for d in h.sent), "... and by themselves when the hour turns")
    _, F = at_("quorum")
    check(any(d["a"] == "quorum" for d in F) and any(d["a"] == "mumble" for d in F), "the eight in the jar have an answer (%s)" % next((d.get("text") for d in F if d["a"] == "mumble"), None))
    _, F = at_("relief")
    check(any(d["a"] == "mumble" and "kettle" in d["text"] for d in F), "the one under the glaze says what it said last")
    c, F = at_("gait_engine_off")
    check(B.BLOCKS[w.get(*c)]["kit"] == "gait_engine" and (w.get_tile(*c) or {}).get("who") == "Ada", "the legs begin to walk when they are told to, and are still whose they were")
    d = m.create("basic", 2, None, "stray", [c[0] - 1.5, y0 + .02, c[2] + .5])
    n = None
    for _ in range(60):                                      # (they come into the world a couple at a time)
        h.tick(0.1)
        n = m.person(d["id"])
        if n is not None:
            break
    n.body.charge = 0.3
    MA.look()
    for _ in range(30):
        MA._charge(1.0)
    check(n.body.charge > 0.38, "an android beside them does not run down (%.2f)" % n.body.charge)
    # a fence that has hands
    a, q, b = spots["grasp_rail"]
    MA.look()
    n.pos, n.combat = [x0 + a + .5, float(y0), z0 + b + .6], {"target": pl.id}
    MA._rails(.05)
    held = dict(MA.held)
    was = list(n.pos)
    n.pos[0] += 3.0
    MA._rails(.05)
    check(n.id in held and math.dist(n.pos, was) < 0.5, "a fence with hands takes hold of whoever comes at the one it belongs to")
    MA.t += 7.0
    MA._rails(.05)
    check(n.id not in MA.held, "... and lets go again")
    drop = s.break_block(x0, y0 + 1, z0 + 4)
    check(any(i["k"] == "b:k_relief" and i.get("who") == "Ada" for i in drop or ()), "taken up again, they are still whoever they were")
    # worn
    n.combat = None
    pl.outfit["face"] = CL.garment("second_face", random.Random(2))
    pl.outfit["face"]["who"] = "Ada"
    folk = [q for q in mgr.active.values() if not q.d.get("android") and q.alive]
    if not folk:
        for i, q in list(mgr.index.items()):
            if q.get("alive") and not q.get("android") and not q.get("cls") and q.get("pos"):
                g = mgr.activate(i, at=[x0 + 2.5, y0 + .05, z0 - 3.5])
                if g is not None and not g.d.get("android") and g.age >= 20 and not g.d.get("species"):
                    folk = [g]
                    break
    g = folk[0]
    g.pos, g.sleeping, g.yaw = [x0 + 2.5, y0 + .02, z0 - 3.5], False, math.pi / 2
    g.mind.rel.pop(pl.id, None)
    rep = dict(g.mind.rel)
    pl.pos = [x0 + .5, float(y0), z0 - 3.5]
    mgr.witness(list(pl.pos), "theft", pl.id, None)
    mem = [q for q in g.mind.memories if "face" in str(q.get("text", ""))] if hasattr(g.mind, "memories") else []
    check((g.mind.rel.get(pl.id) or {}).get("like", 0.0) >= (rep.get(pl.id) or {}).get("like", 0.0), "in somebody else's face it is not you who is seen stealing %s" % (mem[-1]["text"] if mem else ""))
    pl.outfit["jacket"] = CL.garment("carapace", random.Random(2))
    check(CB.armor_for(pl.outfit, "chest") > 0.5, "the carapace turns a blade (%.2f)" % CB.armor_for(pl.outfit, "chest"))
    # bought by the town
    at = Tr.spot(p, "store")
    n, g.wallet = g, 5000.0
    br = mgr.brains[n.id]
    pl.pos = [at[0] + 4, at[1], at[2] - 2]
    for key, slot in (("face", "face"), ("carapace", "jacket")):
        n.pos = [at[0], at[1] + .02, at[2] - 3]
        p.wares[key] = max(p.wares.get(key, 0), 1)
        br.switch(FA.Fancy(works=p.key, what=key), mgr)
        t = 0
        while t < 30 and isinstance(br.current, FA.Fancy):
            h.tick(0.1)
            t += 0.1
        check((n.outfit.get(slot) or {}).get("k") == S2.WARES[key][0], "somebody of the town comes in for a %s, and goes home in it" % S2.WARES[key][2].lower())
    shops = [b for t_, L in s.townreg.buildings.items() for b in L if b.get("store") in S2.SOLD["relief"] and b.get("status") in (None, "built")]
    if shops:
        k0, p.key = p.key, shops[0]["key"].split(":")[0] + ":9112"
        s.townreg.by_key[p.key] = dict(e, key=p.key)
        sent = any(Tr.deliver(p, "relief", {"who": ["Ada"], "says": ["I was not finished."]}) for _ in range(30))
        inv = [i for b in shops for i in (s.economy.stores.get(b["key"]) or {"inv": ()})["inv"] if i and i["k"] == "b:k_relief"]
        s.townreg.by_key.pop(p.key)
        p.key = k0
        check(sent and inv and inv[0].get("who") == "Ada", "and the wagons bring them to the shops of a town")
    # at home with one of them under an arm
    hm = next(b for L in s.townreg.buildings.values() for b in L if b.get("kind") in ("house", "townhouse", "cottage", "farmhouse") and b.get("status") in (None, "built")
              and any(q["k"] == "bed" and q.get("s") for q in b["anchors"]))
    bed = next(q for q in hm["anchors"] if q["k"] == "bed" and q.get("s"))
    h.goto([bed["s"][0] + .5, bed["s"][1], bed["s"][2] + .5], 4)
    n = next((q for q in mgr.active.values() if not q.d.get("android") and q.alive and q.age >= 18 and not q.d.get("species")), None)
    if n is not None:
        br = mgr.brains[n.id]
        n.d["home"] = {"key": hm["key"], "bed": bed["p"], "stand": bed["s"]}
        for kind in ("relief", "throat_organ"):
            n.inv.slots[:] = [None] * len(n.inv.slots)
            n.inv.add(I.make("b:k_" + kind, 1, who="Ada", says="I was not finished."))
            n.d["putup"] = {"k": "b:k_" + kind, "t": 0}
            n.pos, n.sleeping, n.sitting = [bed["s"][0] + .5, bed["s"][1] + .02, bed["s"][2] + .5], False, None
            if br.current is not None:
                br.current.interruptible = True
                br.current.group = "leisure"
            FA.home_with_it(mgr)
            t = 0
            while t < 40 and n.d.get("putup"):
                h.tick(0.1)
                t += 0.1
            a = next((q for q in hm["anchors"] if q["k"] == "prop" and q.get("placed") and q["u"] == K.BY_KIND[kind]["use"]), None)
            check(a is not None and B.BLOCKS[w.get(*a["p"])].get("kit") == kind and not any(n.inv.slots), "at home, they find a place for the %s" % K.BY_KIND[kind]["label"].lower())
            if a is not None:
                from sentient.ai.townlife_actions import UseProp
                h.sent.clear()
                used = lambda k: any(d.get("t") == "fx" and d.get("a") == ("organ" if k == "throat_organ" else "mumble") for d in h.sent)        # noqa: E731
                for _ in range(3):                                             # (something else may come first: somebody at the door, a noise)
                    br.switch(UseProp(anchor=a), mgr)
                    t = 0
                    while t < 25 and isinstance(br.current, UseProp):
                        h.tick(0.1)
                        t += 0.1
                    if used(kind):
                        break
                check(used(kind), "... and it is used in that house from then on")
    check(M.KEEP and not errs(), "nothing went wrong %s" % errs()[:2])
    return T


# ================================================================================================ the browser's half
def page():
    from sentient.androids.plant import control as CT, layout as LY, stations as S, stations2 as S2
    from sentient.world import kit as K
    L = LY.get("grand")
    D = os.path.join(ROOT, "web/js/android/plant/")
    js = """
import fs from 'node:fs'; const D = %s, W = %s, kinds = {}, words = fs.readFileSync(D + 'windows.js', 'utf8'), desk = fs.readFileSync(D + 'desk_words.js', 'utf8');
for (const f of fs.readdirSync(D).filter((q) => /^st2?_/.test(q))) { const s = fs.readFileSync(D + f, 'utf8'), i = s.lastIndexOf('export default'); if (i < 0) continue; for (const k of s.slice(i).match(/[a-z]+/g)) kinds[k] = f; }
const i = words.indexOf('const BEAT = '), BEAT = Function('return ' + words.slice(i + 13, words.indexOf('};', i) + 1))();
const { KINDS, buildKit } = await import(W + 'js/kit/model.js'); await import(W + 'js/kit/index.js'); const out = {};
for (const k of %s) { const n = []; for (let v = 0; v < 12; v++) { try { const q = buildKit(k, v, 0, true, 0, k === 'relief' ? 'pose' : 'none'); n.push((q.parts || q.F || q.faces || []).length || 1); } catch (e) { n.push(String(e)); } } out[k] = [KINDS.has(k), n]; }
console.log(JSON.stringify({ kinds, BEAT, desk: desk.length, kit: out }));
""" % (json.dumps(D), json.dumps("file://" + os.path.join(ROOT, "web/") ), json.dumps([k for k in K.MADE if not k.endswith("_off")]))
    r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, timeout=60, cwd=ROOT)
    if not check(r.returncode == 0, "the browser's files can be read %s" % r.stderr[-400:]):
        return None
    got = json.loads(r.stdout)
    have = {q["k"] for q in L.st.values()}
    miss = sorted(have - set(got["kinds"]) - {"console", "mains", "bay"})
    check(not miss, "the browser has a model of each of the %d kinds of machine %s" % (len(have), miss))
    beats = sorted(k for k in S2.KIND2 if k in have and k not in got["BEAT"] and S.WORK.get(k) is not None and getattr(S.WORK[k], "voice", 1) and k not in ("bay", "console", "mains"))
    check(not beats, "and words for what each is in the middle of %s" % beats)
    check(all(q[0] and all(isinstance(x, int) for x in q[1]) for q in got["kit"].values()), "and a model, in all its poses, of everything that is made there %s" % {k: q for k, q in got["kit"].items() if not q[0]})
    check(all(k in S.KIND for k in list(CT.WAYS) + list(CT.NOW)), "every switch on the desk belongs to a machine there is")
    check(len(L.cams) >= 20, "%d fixed lenses look at it" % len(L.cams))
    rope()
    return None


ROPE_JS = r"""
import { readFileSync } from 'node:fs'; globalThis.requestAnimationFrame = () => 0; globalThis.window = globalThis.window || { innerWidth: 800, innerHeight: 600 };
const IN = JSON.parse(readFileSync(process.argv[3], 'utf8')), SH = await import(R + 'js/shapes.js'); SH.setup(IN.blocks); const { Player } = await import(R + 'js/player.js');
const V = new Map(); for (const [x, y, z, i] of IN.cells) V.set(x + ',' + y + ',' + z, i); const world = { reg: { blocks: IN.blocks }, get: (x, y, z) => V.get(x + ',' + y + ',' + z) || 0, getMeta: () => 0, loadedAt: () => true, readyAround: () => true, lightAt: () => [15, 0] };
const K = new Set(), input = { locked: true, isDown: (a) => K.has(a), wasPressed: () => false, doublePressed: () => false, consumeMouse: () => [0, 0], consumeWheel: () => 0, keys: {} };
const p = Object.create(Player.prototype); Object.assign(p, { game: { world, input, settings: { controls: {}, gameplay: {}, graphics: {} }, hud: {}, admin: { active: false }, ui: { isOpen: () => false, notify() {} }, audio: null, link: { send() {} }, inv: { slots: [], hotbar: 0 }, androids: { noise() {} }, reg: { blocks: IN.blocks }, entities: { pick: () => null, map: new Map() } }, pos: [0, 0, 0], vel: [0, 0, 0], yaw: 0, pitch: 0, ready: true, eye: 1.62, lastJump: 0, onGround: false, fallStart: null, bobPhase: 0 });
for (const k of ['_camera', '_target', '_actions', '_stopBreak', '_send', '_report']) p[k] = () => {}; const dt = 1 / 60, go = (s, keys, yaw = p.yaw, pitch = 0) => { K.clear(); keys.forEach((k) => K.add(k)); p.yaw = yaw; p.pitch = pitch; let far = 0; for (let t = 0; t < s; t += dt) { try { p.update(dt); } catch (e) { if (!go.err) go.err = String(e.stack || e).slice(0, 300); } far = Math.max(far, Math.hypot(p.pos[0] - IN.rope[0], p.pos[2] - IN.rope[2])); } K.clear(); return far; };
const [rx, , rz] = IN.rope, to = Math.atan2(-(rx - IN.land[0]), -(rz - IN.land[2])), o = {};
p.setPos([IN.land[0], IN.floors[1], IN.land[2]]); go(0.3, []); let far = go(2.2, ['forward'], to); o.rise = p.pos[1] - IN.floors[1]; o.far = far;
far = go(12, ['jump'], to); o.top = p.pos[1]; o.far = Math.max(o.far, far); go(1.0, []); o.hold = p.pos[1]; go(20, ['crouch'], to); o.down = p.pos[1];
// up to the third floor by the jump key, and off
p.setPos([rx, IN.floors[0] + 2, rz]); let n = 0; while (p.pos[1] < IN.floors[2] + 0.3 && n++ < 60 * 20) go(dt, ['jump'], to); const back = to + Math.PI; go(1.2, ['forward'], back); go(0.6, []); o.off = [p.pos[1] - IN.floors[2], Math.hypot(p.pos[0] - IN.land[0], p.pos[2] - IN.land[2]), p.onGround];
// and nobody walks off it over nothing
p.setPos([rx, IN.floors[1] + 5, rz]); o.edge = go(2.5, ['forward', 'left'], to + 0.4); o.err = go.err || null; console.log('@@' + JSON.stringify(o)); process.exit(0);
"""


def rope():
    """Up the shaft by one of the works' own Sinew Hoists, with the browser's own legs."""
    import plantground as G
    import test_androids_client as C
    from sentient.build.arch4.reclaim2 import Descent
    from sentient.world import blocks as B
    bp = G.blueprint("meridian", "grand")
    x, z, dx, dz = Descent.ROPES[0]
    val = lambda v: v[0] if isinstance(v, tuple) else v                                                                                               # noqa: E731
    cells = [[a, b + 20, c, val(v)] for (a, b, c), v in bp.blocks.items() if abs(a - x) < 6 and abs(c - z) < 6 and val(v)]
    d = tempfile.mkdtemp(prefix="rope")
    with open(os.path.join(d, "in.json"), "w") as f:
        json.dump({"blocks": B.client_registry(), "cells": cells, "rope": [x + .5, 0, z + .5], "land": [x + dx + .5, 0, z + dz + .5], "floors": [9, 21, 33, 45]}, f)
    with open(os.path.join(d, "run.mjs"), "w") as f:
        f.write(C.HEAD_JS + ROPE_JS)
    r = subprocess.run(["node", os.path.join(d, "run.mjs"), os.path.join(ROOT, "web"), os.path.join(d, "in.json")], capture_output=True, text=True, timeout=90)
    out = [ln for ln in r.stdout.splitlines() if ln.startswith("@@")]
    if not check(bool(out), "somebody can try the rope %s" % ("" if out else r.stderr[-500:])):
        return
    o = json.loads(out[-1][2:])
    check(o["err"] is None and o["rise"] > 3 and o["far"] < 2.2, "walking off a floor on to a hoist, one is pulled up and not past it (%.1f up, never more than %.1f from it) %s" % (o["rise"], o["far"], o["err"] or ""))
    check(o["top"] > 52 and abs(o["hold"] - o["top"]) < 1.5 and o["down"] < 11.5, "to the roof, held there, and down again to the fire (%.0f, %.0f, %.0f)" % (o["top"], o["hold"], o["down"]))
    check(abs(o["off"][0]) < 0.6 and o["off"][1] < 2.6 and o["off"][2], "off at whichever floor one likes (%s)" % [round(float(q), 1) for q in o["off"][:2]])
    check(o["edge"] < 1.3, "and nobody lets go of it over nothing (%.1f)" % o["edge"])


def main():
    P = {"line": line, "desk": desk, "staff": staff, "made": made, "page": page}
    part = sys.argv[1] if len(sys.argv) > 1 else None
    if part is None:
        ps = [(q, subprocess.Popen([sys.executable, os.path.abspath(__file__), q], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for q in P]
        code = 0
        for q, r in ps:
            out, _ = r.communicate()
            print("---- %s\n%s" % (q, out), flush=True)
            code = code or r.returncode
        sys.exit(code)
    t = time.time()
    T = P[part]()
    print("%s: %d checks, %d failed (%.0f s)%s" % (part, N[0], len(FAILS), time.time() - t, "" if not FAILS else "\n  " + "\n  ".join(FAILS)), flush=True)
    if hasattr(T, "leave"):
        T.leave(1 if FAILS else 0)
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
