"""The reclamation works (sentient/androids/plant, docs/recycling.md): a building with thirty machines in it that take androids apart, and what one can do about it.

    python3 tests/test_plant.py              all of it, its four parts at the same time (about 60 s)
    python3 tests/test_plant.py build        the building, for several peoples: raised, walkable, every machine where its layout says; what the browser is given
    python3 tests/test_plant.py line         the line: nobody is ever in two places or in none; every machine has something to do; handing somebody in, having them
                                             back; the red button, one machine stopped, a hole in a belt, a hook let go; the shop; put away and taken out again
    python3 tests/test_plant.py drop         whoever there are too many of: off the hook, through the hatch, into the box; and a works from before there was one
    python3 tests/test_plant.py town         who works there and what they do about it; who comes in with an old one, for a part, or because they are sorry

SENTIENT_TEST_WORLD names a world to copy (test_androids.py), else one is made (about 40 s more).
"""
import collections
import json
import math
import os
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


# ================================================================================================ the building
def build():
    import plantground as G
    from sentient.androids.plant import layout as LY, stations as S
    from sentient.build import arch4
    from sentient.build.structures import validate as V
    from sentient.world import blocks as B
    L = LY.get("big")
    for culture in ("meridian", "neo", "iron", "hearth"):
        t = time.time()
        bp = G.blueprint(culture)
        errs, seen = V.walk(bp)
        check(not errs and not arch4.STATS["errors"], "%s: %d blocks raised in %.1f s, and one can walk about in it %s" % (culture, len(bp.blocks), time.time() - t, errs[:3]))
        bad = [q for q in L.posts if (q[1], q[2] + 1, q[3]) not in seen]
        check(not bad, "%s: everybody who works there can get to where they work %s" % (culture, bad))
        names = collections.Counter(B.BLOCKS[v[0] if isinstance(v, tuple) else v]["name"] for v in bp.blocks.values())
        check(names["plant_hull"] > 200 and names["plant_stop"] == len(L.stops), "%s: its machines are solid (%d), its red buttons are there (%d)" % (culture, names["plant_hull"], names["plant_stop"]))
        for lvl, y, least in (("the pit", -5, 120), ("the floor", 1, 900), ("the decks", 8, 400)):
            check(sum(1 for c in seen if c[1] == y) >= least, "%s: %s can be walked (%d cells)" % (culture, lvl, sum(1 for c in seen if c[1] == y)))
    # every machine there is has something in this one, and every edge leads from somewhere to somewhere
    check(len(L.st) >= 30 and set(q["k"] for q in L.st.values()) == set(S.KIND), "thirty-three machines, one of each kind (%d)" % len(L.st))
    loose = [e for e, q in L.ed.items() if q.get("b") not in L.st and q.get("b") != "store" and not q.get("join")]
    check(not loose, "every belt, hook and chute goes to a machine, onto another, or to the shop %s" % loose)
    # what the browser draws and says: a shape, a step and a beat for every one of them, words for everything they are in the middle of
    js = """
import fs from 'node:fs'; const D = %s, kinds = {}, words = fs.readFileSync(D + 'windows.js', 'utf8');
for (const f of ['st_line', 'st_sort', 'st_small', 'st_fire', 'st_unmake', 'st_drop']) { const s = fs.readFileSync(D + f + '.js', 'utf8'), m = s.slice(s.lastIndexOf('export default')); for (const k of m.match(/[a-z]+/g)) kinds[k] = 1; }
const i = words.indexOf('const BEAT = '), BEAT = Function('return ' + words.slice(i + 13, words.indexOf('};', i) + 1))(); console.log(JSON.stringify({ kinds: Object.keys(kinds), BEAT }));
""" % json.dumps(os.path.join(ROOT, "web/js/android/plant/"))
    r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, timeout=60)
    got = json.loads(r.stdout) if r.returncode == 0 else {"kinds": [], "BEAT": {}}
    miss = sorted(set(S.KIND) - set(got["kinds"]))
    check(not miss, "the browser has a model of every one of them %s%s" % (miss, r.stderr[:200]))
    return got["BEAT"]


# ================================================================================================ the line
def ground(culture="meridian", hour=11.0):
    import plantground as G
    import test_androids as T
    data = tempfile.mkdtemp(prefix="plant")
    app, s = G.world(data)
    h = T.Harness(data, s)
    x, z = G.meadow(s)
    h.goto([x + 30, 100, z + 30], 4)
    e, p = G.stand(s, x, z, culture)
    s.clock.t = ((s.clock.day + hour / 24.0) - .25) * 1200.0
    at = p.pl.p(10, 0, 7.6)
    s.player.pos, s.player.gamemode, s.player.wallet = [at[0], at[1] + .05, at[2]], "survival", 400.0
    return T, h, e, p


def go(h, p, a, y, b):
    q = p.pl.p(a, y, b)
    h.p.pos = [q[0], q[1] + .05, q[2]]


def run(h, p, secs, bad=None, dt=0.1):
    """So many seconds of the works alone (a second of it is a few milliseconds of ours)."""
    n = 0
    while n * dt < secs:
        h.s.clock.t += dt
        h.m.plants.step(dt)
        n += 1
        if bad is not None and n % 60 == 0:
            w = p.sound()
            if w:
                bad.append((round(n * dt, 1), w[:3]))


def cell_of_belt(m, p, want):
    """(a belt, a cell of it somewhere in the middle that is nothing but it)."""
    for k, q in p.lay.ed.items():
        if q["k"] == "belt" and k != "in" and q["len"] > 3 and want(k):
            for i in range(3, 14):
                (a, y, b), _ = p.lay.at(k, q["len"] * i / 16)
                c = p.pl.cell(int(math.floor(a)), int(math.floor(y - .02)), int(math.floor(b)))
                if m.plants.at(*c)[1] == ("ed", k) and m.s.world.get(*c):
                    return k, c
    raise AssertionError("no belt to be had")


def line():
    T, h, e, p = ground()
    from sentient.androids import maker as MK, parts as P
    from sentient.androids.plant import cargo as C
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.world import blocks as B
    m, s, pl, mgr = h.m, h.s, h.p, h.mgr
    town = s.town_by_id[e["key"].split(":")[0]]

    def unit(cls, i, form=None):
        d = m.create(cls, i, town=town, role="shop" if form else "maid", pos=list(pl.pos), own=pl.id, **({"form": form} if form else {}))
        n = m.bring(d["id"])
        m.stand(n, [pl.pos[0] + 1.2, pl.pos[1], pl.pos[2]])
        return n

    check(len(p.c) > 45 and not p.sound(), "it is already full when one first walks in: %d on it, each in one place" % len(p.c))
    f = p.full()
    raw = json.dumps(f)
    check(len(raw) < 400000 and len(f["lay"]["st"]) >= 30 and f["toks"], "a browser that comes by is told all of it (%d kB)" % (len(raw) // 1024))
    run(h, p, 0.4)
    # ---- the counter
    n = unit("nandroid", 1)
    hd = unit("fembot", 2, "head")
    m.pick_up(None, hd, True)
    pl.inv.add(P.item(MK.loose_part(m.rng, "l_arm")))
    pl.inv.add(I.make("scrap_metal", 12))
    cells = [p.pl.cell(a, b, c) for a in range(p.lay.w) for c in range(12) for b in (1, 2)]
    till = next((q for q in cells if B.BLOCKS[s.world.get(*q) or 0]["name"] == "k_till"), None)
    check(till is not None and m.plants.front(None, *till, s.world.get(*till)), "the till at the counter opens the intake")
    w = h.last("plant_intake")
    rows = {r["kind"]: r for r in w["yours"]}
    check({"unit", "part", "metal"} <= set(rows) and len(w["yours"]) == 4, "it lists who came along, the head in the hand, the arm and the metal: %s" % [(r["name"], r["pay"]) for r in w["yours"]])
    cash = pl.wallet
    h.msg({"t": "intake_give", "refs": [r["ref"] for r in w["yours"]]})
    asked = [q for q in h.sent if q.get("t") == "plant_sure"]
    check(len(asked) == 2 and pl.wallet > cash and not n.ad.get("pl"), "parts and metal are paid at once (%d); for whoever is awake it asks first (%s)" % (pl.wallet - cash, [q["name"] for q in asked]))
    was = (n.mind.rel.get(pl.id) or {}).get("like", 0.0)
    h.msg({"t": "intake_give", "refs": ["a:" + n.id, "a:" + hd.id], "sure": True})
    now = n.mind.rel[pl.id]["like"]
    check(n.ad.get("pl") and hd.ad.get("pl") and n.ad["own"] == "shop:" + p.key and now < was - 0.1, "handed over, they are the works', and know who did it (they liked them %.2f -> %.2f)" % (was, now))
    bad = []
    run(h, p, 40, bad)
    tk = {t["aid"]: t for t in m.plants.trade.tickets(p)}
    check(set(tk) == {n.id, hd.id} and all(t["state"] in ("line", "vault") and t["fee"] for t in tk.values()), "two stubs, and where each of them is: %s" % [(t["name"], t["where"], t["next"]) for t in tk.values()])
    c = next(q for q in p.c.values() if q.get("aid") == n.id)
    check(c.get("grade") or c["at"][1] in ("r1", "r2", "r3", "turnout", "bleeder", "rigger", "scale", "assessor"), "she is on the line: %s" % p.where(c))
    pl.wallet = 3000.0
    for t in tk.values():
        h.msg({"t": "intake_claim", "tag": t["tag"]})
    check(pl.wallet < 3000.0 and all(next(q for q in p.c.values() if q.get("aid") == a).get("for") == pl.id for a in tk), "both asked for again, at a price (%d)" % (3000 - pl.wallet))
    for _ in range(60):
        run(h, p, 5, bad)
        if n.ad["own"] == pl.id and hd.ad["own"] == pl.id and not n.ad.get("pl") and not hd.ad.get("pl"):
            break
    check(n.ad["own"] == pl.id and not n.ad.get("pl") and not n.d.get("dead"), "she is off the hook, and theirs again")
    check(hd.ad["own"] == pl.id and not hd.ad.get("pl"), "so is the head: down the tube to the counter (%s)" % hd.where() if hasattr(hd, "where") else "so is the head, out of the works")
    said = json.dumps(n.mind.memories, default=str)
    check("sold me" in said and ("came back for me" in said or "took me out" in said), "and she will not forget either half of it")
    # ---- ten minutes of it
    go(h, p, 14.5, 0, 20.5)
    seen = collections.defaultdict(set)
    beats = collections.defaultdict(set)
    n0 = 0
    t0 = time.time()
    for k in range(900):
        h.sent.clear()
        run(h, p, 1.0, None)
        for q in h.sent:
            for ev in q.get("ev", ()) if q.get("t") == "plant" else ():
                if ev[0] == "run":
                    seen[p.st[ev[1]]["k"]].add(ev[2]["name"])
                    beats[p.st[ev[1]]["k"]].update(b[1] for b in ev[2]["b"])
                    n0 += 1
        if k % 6 == 5:
            w = p.sound()
            if w:
                bad.append((k, w[:3]))
        if time.time() - t0 > 34:
            break
    check(not bad, "in %d s of it nobody was in two places at once, or in none %s" % (k + 1, bad[:3]))
    idle = sorted(set(q["k"] for q in p.st.values() if not q["n"]) - {"mains"})
    check(not idle, "every machine had something to do %s; %d runs" % (idle, n0))
    times = collections.Counter()
    for q in p.st.values():
        times[q["k"]] += q["n"]
    few = {q: len(v) for q, v in seen.items() if len(v) < 2 and times[q] >= 6 and q not in ("separator", "points", "caster", "hoist", "elevator", "forge", "tip", "burner", "magnet", "quench")}
    check(not few, "and the big ones do it more than one way each %s" % (few or {q: len(v) for q, v in sorted(seen.items(), key=lambda q: -len(q[1]))[:6]}))
    json.dump({q: sorted(v) for q, v in beats.items()}, open(os.path.join(h.data, "beats.json"), "w"))
    BE = build_words()
    miss = {q: sorted(v - set(BE.get(q, {}))) for q, v in beats.items() if v - set(BE.get(q, {}))}
    check(not miss, "there are words for every step any of them takes %s" % miss)
    check(p.count_["ended"] + p.count_["cubes"] > 5 and p.stock and p.lost, "ended %d, cubed %d, cast %s, out of pockets %d" % (p.count_["ended"], p.count_["cubes"], dict(list(p.stock.items())[:4]), len(p.lost)))
    cube = next((q for q in p.c.values() if q["k"] == "cube" and q.get("aid")), None)
    check(cube is not None and cube.get("looks") and 0.4 < cube["sz"] < 1.1, "a cube is who it was made of: %s, %s cm" % (cube and cube["nm"], cube and round(cube["sz"] * 100)))
    # ---- the red button
    stop = p.lay.stops[0]
    go(h, p, stop[0] + .5, stop[1], stop[2] - 1.0)
    cell = p.pl.cell(*stop[:3])
    check(p.run and B.BLOCKS[s.world.get(*cell)]["name"] == "plant_stop", "there is a red button")
    m.plants.use_block(None, *cell, s.world.get(*cell))
    was = {q["id"]: list(q["at"]) for q in p.c.values()}
    ts = [r["t"] for q in p.st.values() for r in q["runs"]]
    run(h, p, 6)
    check(not p.run and was == {q["id"]: list(q["at"]) for q in p.c.values()} and ts == [r["t"] for q in p.st.values() for r in q["runs"]], "pressed: everything stands where it was, for as long as it is")
    # ... and with everything still, somebody can be got down
    hung = next((q for q in p.c.values() if q.get("aid") and q.get("hung") and q["at"][0] == "e" and not q.get("for")), None)
    if check(hung is not None, "somebody is hanging there"):
        o = m.person(hung["aid"]) or m.bring(hung["aid"])
        q, _ = p.pos_of(hung)
        pl.pos = [q[0] + 1.0, q[1] - 1.0, q[2]]
        m.plants.rescue(None, o)
        check(hung["id"] not in p.c and o.ad["own"] == pl.id and o.ad.get("stolen") and not o.ad.get("pl"), "%s is got down, belongs to whoever did it - and is stolen" % o.d["first"])
        check(o.body.unconscious or o.mind.rel[pl.id]["like"] > 0.2, "and is glad of it")
    m.plants.use_block(None, *cell, s.world.get(*cell)) if math.dist(pl.pos, [v + .5 for v in cell]) < 9 else p.power(True, pl.id)
    run(h, p, 10, bad)
    check(p.run and not p.sound(), "and it all begins again")
    hung = next((q for q in p.c.values() if q.get("aid") and q.get("hung") and q["at"][0] == "e" and q["id"] in p.c), None)
    if hung:
        o = m.person(hung["aid"]) or m.bring(hung["aid"])
        q, _ = p.pos_of(hung)
        pl.pos = [q[0] + 1.0, q[1] - 1.0, q[2]]
        m.plants.rescue(None, o)
        check(hung["id"] in p.c and o.ad.get("pl"), "off a hook that is moving nobody can be got")
    # ---- one machine stopped, from the board; and a hole in a belt
    go(h, p, 21, 0, 13)
    h.msg({"t": "plant_op", "key": p.key, "id": "mains", "op": "look"})
    h.msg({"t": "plant_op", "key": p.key, "id": "arbiter", "op": "switch", "arg": 0})
    check(not p.st["arbiter"]["on"], "from the board in the control room one can stop any of them")
    k0 = p.st["arbiter"]["n"]
    run(h, p, 60, bad)
    check(p.st["arbiter"]["n"] == k0 and not p.sound() and p.st["rigger"]["on"], "the Arbiter stands, the line fills up behind it, nobody is lost")
    h.msg({"t": "plant_op", "key": p.key, "id": "arbiter", "op": "switch", "arg": 1})
    run(h, p, 30, bad)
    check(p.st["arbiter"]["n"] > k0, "and it goes on")
    h.msg({"t": "plant_op", "key": p.key, "id": "arbiter", "op": "policy", "k": "poor", "v": "press"})
    go(h, p, 23.5, 0, 38)
    h.msg({"t": "plant_op", "key": p.key, "id": "arbiter", "op": "policy", "k": "poor", "v": "press"})
    check(p.policy["poor"] == "press", "it can be told what to do with the poor ones")
    ed, c = cell_of_belt(m, p, lambda k: len(p.e[k]) >= 1)
    s.break_block(*c, cause=("player", pl.id))
    check(p.cut.get(ed) is not None and any(q[5] == "ed" for q in p.holes), "a hole in belt %s: it ends there (%s m along)" % (ed, p.cut.get(ed)))
    run(h, p, 40, bad)
    check(not p.sound(), "what comes to it goes no further, or falls; nobody is lost %s" % p.sound()[:3])
    # ---- the shop
    go(h, p, 45, 0, 7.6)
    m.plants.trade.show(None, p, "store")
    w = h.last("plant_store")
    check(w["heads"] and w["parts"] and w["metal"] and w["lost"], "the shop has %d heads off the shelves, %d limbs, %d kinds of metal, %d things out of pockets, %d whole ones, %d cubes" % tuple(len(w[k]) for k in ("heads", "parts", "metal", "lost", "units", "cubes")))
    pl.wallet = 5000.0
    free = sum(1 for q in pl.inv.slots if q is None)
    q = w["metal"][0]
    h.msg({"t": "store_buy", "what": "metal", "k": q["k"], "n": 1})
    q = w["lost"][0]
    h.msg({"t": "store_buy", "what": "lost", "i": q["i"], "k": q["k"]})
    h.msg({"t": "store_buy", "what": "part", "ref": w["parts"][0]["ref"]})
    check(pl.wallet < 5000.0 and sum(1 for q in pl.inv.slots if q is None) <= free - 2, "bars, a lost thing and a limb are bought and carried")
    head = next(r for r in w["heads"] if not r.get("asked"))
    h.msg({"t": "store_buy", "what": "head", "id": head["id"]})
    for _ in range(50):
        run(h, p, 4, bad)
        if head["id"] not in p.c:
            break
    o = m.person(head["aid"])
    check(head["id"] not in p.c and o is not None and o.ad["own"] == pl.id, "%s is sent down off shelf %d and theirs" % (head["nm"], head["bay"] + 1))
    m.plants.trade.show(None, p, "store")
    w = h.last("plant_store")
    cb = next((r for r in w["cubes"] if not r.get("asked")), None)
    if check(cb is not None, "there is a cube to be had"):
        h.msg({"t": "store_buy", "what": "head", "id": cb["id"]})
        o = m.person(cb["aid"])
        check(o is not None and o.ad["own"] == pl.id and o.form() == "cube" and not o.ad.get("pl"), "%s, a cube, is wheeled round" % cb["nm"])
        app = o.appearance()
        check(app.get("cube", {}).get("of") and "cube" in m.persona_words(o) if hasattr(m, "persona_words") else bool(app.get("cube", {}).get("of")), "whoever sees it sees what it is made of")
    if w["units"]:
        u = w["units"][0]
        h.msg({"t": "store_buy", "what": "unit", "id": u["id"]})
        o = m.person(u["id"])
        check(o.ad["own"] == pl.id and not o.d.get("pod"), "%s, second-hand, comes along" % u["name"])
    # ---- into a machine by hand
    go(h, p, 42.5, 0, 34.5)
    x = unit("basic", 3)
    m.stand(x, [pl.pos[0] + 1, pl.pos[1], pl.pos[2]])
    h.sent.clear()
    h.msg({"t": "plant_op", "key": p.key, "id": "shredder", "op": "feed", "arg": x.id})
    ask = h.last("plant_sure")
    check(ask and not x.ad.get("pl"), "put in front of the Teeth, whoever it is asks not to be")
    h.msg({"t": "plant_op", "key": p.key, "id": "shredder", "op": "feed", "arg": x.id, "sure": True})
    check(bool(x.ad.get("pl")), "and goes in")
    h.msg({"t": "plant_op", "key": p.key, "id": "shredder", "op": "eject"})
    check(not x.ad.get("pl") and x.alive, "pulled out in time, it is still somebody")
    # ---- far away, and put away
    back = list(pl.pos)
    pl.pos = [back[0] + 400, back[1], back[2]]
    t = time.time()
    run(h, p, 600, bad, 0.5)
    check(not p.near and not p.sound(), "ten minutes of it with nobody by (%.1f s): still nobody lost %s" % (time.time() - t, p.sound()[:3]))
    d = json.loads(json.dumps(m.plants.to_json()))
    from sentient.androids.plant.flow import Plant
    q = Plant(m, p.key, p.name, p.lay, p.pl)
    q.load((d.get("all") or d.get("plants") or d)[p.key] if p.key in (d.get("all") or d.get("plants") or d) else next(iter(d.values())))
    check({k: v["at"] for k, v in q.c.items()} == {k: json.loads(json.dumps(v["at"])) for k, v in p.c.items()} and not q.sound() and q.policy == p.policy and q.count_ == p.count_, "saved and read again it is the same works, %d on it" % len(q.c))
    check(not bad, "in all of this nobody was lost %s" % bad[:2])
    er = errors.counts() if callable(getattr(errors, "counts", None)) else getattr(errors, "counts", {})
    check(not er, "and nothing went wrong quietly %s" % (er,))
    return T


# ================================================================================================ too many
def drop():
    T, h, e, p = ground()
    from sentient.androids.plant import layout as LY
    from sentient.androids.plant.flow import Plant
    from sentient.world import blocks as B
    m, s, pl, L = h.m, h.s, h.p, p.lay
    # ---- there is no going round and round: nothing a hook runs on leads back to where it came from
    after = collections.defaultdict(set)
    for q in L.ed.values():
        if q["k"] == "rail":
            after[q["a"] or q["id"]].add(q["b"] or L.ed[q["join"]]["b"] if q.get("join") else q["b"])

    def reach(a, seen=()):
        return any(b == t or (b not in seen and reach_to(b, t, seen + (b,))) for t in (a,) for b in after.get(a, ()))

    def reach_to(a, t, seen):
        return any(b == t or (b not in seen and reach_to(b, t, seen + (b,))) for b in after.get(a, ()))
    round_ = [k for k in after if reach(k)]
    check("w" not in L.ed and not round_, "nobody is sent round and round until there is room: no rail comes back to where it began %s" % round_)
    ends = {q["b"] for q in L.ed.values() if q["id"] == "x" or q.get("join") == "x"} - {None}
    x, d, k = L.ed["x"], L.st["drop"], L.st["compactor"]
    check(x["a"] == "arbiter" and x["b"] == "drop" and L.ed["x0"].get("join") == "x" and ends <= {"drop"}, "from the Arbiter, and from the yard at the back, one rail; and it ends over the Drop")
    check(abs(d["x"] - k["x"]) < 3 and abs(d["z"] - k["z"]) < 3 and d["h"] > k["h"] + 5 and len(L.hatch) == 6, "which hangs over a hole in the deck, with the Compactor's mouth under it")
    c0 = [p.pl.cell(*q) for q in L.hatch]
    check(all(not s.world.get(*q) for q in c0), "the hole is there")
    # ---- more than there are benches for
    bad, was, n0 = [], {}, p.count_["cubes"]
    look = collections.OrderedDict()
    fell, legs = 0, collections.Counter()
    t0 = time.time()
    for i in range(1500):
        if i % 60 == 0:
            p.over = 0.0
        run(h, p, 0.5, None)
        for q in p.c.values():
            at = tuple(str(v) for v in q["at"][:2])
            if q["at"][0] == "e" and at[1] in ("x", "x0"):
                look.setdefault(q["id"], []).append(p.now())
            if was.get(q["id"]) != at and at[0] == "s" and at[1] == "drop":
                fell += 1
                legs[q["k"]] += 1
            was[q["id"]] = at
        if i % 40 == 0 and p.sound():
            bad.append(p.sound()[:2])
        if time.time() - t0 > 40 and fell >= 8:
            break
    long = max((v[-1] - v[0] for v in look.values()), default=0)
    check(fell >= 8 and not bad, "of %d that were too many every one was let fall, and nobody was lost over it %s" % (fell, bad[:2]))
    check(p.count_["cubes"] - n0 >= 5, "and came out of the Compactor square (%d)" % (p.count_["cubes"] - n0))
    check(long < 260, "nobody hung about up there longer than it takes (%.0f s at most, from the wall to the hatch)" % long)
    # ---- one of them, all the way down
    for _ in range(30):
        c = p.overflow_of(True)
        w = p.who(c)
        if w.awake():
            break
        p.gone(c)
    p.put_on(c, "x", L.ed["x"]["len"] - 1.5)
    nm, path = w.first, []
    for _ in range(700):
        run(h, p, 0.25)
        c = next((q for q in p.c.values() if q.get("aid") == w.id), None)
        if c is None:
            break
        a = (c["at"][0], str(c["at"][1]), c["k"])
        if not path or path[-1] != a:
            path.append(a)
        if c["k"] == "cube" and c["at"][0] == "e":
            break
    st = [q[1] for q in path if q[0] == "s"]
    check(st[:2] == ["drop", "compactor"] and path[-1][2] == "cube", "%s goes: %s" % (nm, " > ".join("%s%s" % (q[1], " as a cube" if q[2] == "cube" else "") for q in path)))
    n = m.person(w.id) or m.bring(w.id)
    mem = json.dumps(n.mind.memories, default=str)
    check(n.form() == "cube" and "hole in the floor" in mem and ("shape of a box" in mem or "made into a cube" in mem), "and is still somebody, who remembers the hole in the floor, and the walls")
    # ---- it waits for the box; and what is put across the hatch goes down it too
    s.world.set(*c0[1], B.bid("planks_oak"), 0, None)
    run(h, p, 1)
    check(s.world.get(*c0[1]), "a plank across the hatch lies there ...")
    c = p.overflow_of(False)
    p.put_on(c, "x", L.ed["x"]["len"] - 1.5)
    for _ in range(400):
        run(h, p, 0.25)
        if not s.world.get(*c0[1]):
            break
    check(not s.world.get(*c0[1]), "... until somebody is dropped")
    p.st["drop"]["on"] = False
    c = p.overflow_of(True)
    p.put_on(c, "x", L.ed["x"]["len"] - 1.5)
    run(h, p, 12)
    check(c["at"][0] == "e", "stopped, it lets nobody go: they hang in front of it")
    p.st["drop"]["on"] = True
    # ---- a works from before: a loop under the roof with people on it, a deck without a hole
    d = json.loads(json.dumps(p.to_json()))
    ids = [k for k, v in d["c"].items() if v["at"][0] == "e" and v.get("hung")][:3]
    for i, k in enumerate(ids):
        for v in d["e"].values():
            if k in v:
                v.remove(k)
        d["c"][k]["at"] = ["e", "w", 3.0 + i * 2]
        d["e"].setdefault("w", []).append(k)
    d["policy"]["good"] = "hang"
    d.pop("hatched", None)
    q = Plant(m, p.key, p.name, p.lay, p.pl)
    q.load(d)
    check(len(ids) == 3 and not q.sound() and all(q.c[k]["at"][1] != "w" for k in ids) and q.policy["good"] == "unmake", "whoever was going round when it was put away is on the hooks to the Drop now: %s" % [q.c[k]["at"][:2] for k in ids])
    deck, mine = B.bid("metal_grate"), B.bid("planks_oak")
    for i, c in enumerate(c0):
        s.world.set(*c, mine if i == 4 else deck, 0, None)
    p.hatched = []
    for c in sorted({(q[0] >> 4, q[2] >> 4) for q in c0}):
        m.plants.hatch(p, c[0] * 16, c[1] * 16)
    got = [s.world.get(*c) for c in c0]
    check(got == [mine if i == 4 else 0 for i in range(6)] and len(p.hatched) == 6, "an older deck has the hole cut in it, out of its own plates and nothing else")
    s.world.set(*c0[0], deck, 0, None)
    for c in sorted({(q[0] >> 4, q[2] >> 4) for q in c0}):
        m.plants.hatch(p, c[0] * 16, c[1] * 16)
    check(s.world.get(*c0[0]) == deck, "once: what is laid there afterwards is not taken away again")
    del LY
    return T


def build_words():
    s = open(os.path.join(ROOT, "web/js/android/plant/windows.js"), encoding="utf-8").read()
    i = s.index("const BEAT = ") + 13
    r = subprocess.run(["node", "-e", "console.log(JSON.stringify((" + s[i:s.index("};", i) + 1] + ")))"], capture_output=True, text=True, timeout=30)
    return json.loads(r.stdout)


# ================================================================================================ those who work there, and those who come by
def town():
    T, h, e, p = ground()
    from sentient.androids import maker as MK, parts as P
    from sentient.androids.hooks import is_android
    from sentient.androids.plant import staff as SF, trade as TR
    from sentient.core import errors
    m, s, pl, mgr = h.m, h.s, h.p, h.mgr
    go(h, p, 21, 0, 13.5)
    h.tick(3)
    here = m.plants.staff.here(p)
    check(len(here) >= 9 and len({n.ad["works"][1] for n in here}) >= 9, "%d work there, each at a post of their own" % len(here))
    check(len({n.ad.get("manner") for n in here}) >= 4, "and not two of them alike: %s" % sorted({str(n.ad.get("manner")) for n in here}))
    h.sent.clear()
    acts, where = collections.Counter(), {n.id: tuple(n.pos) for n in here}
    for _ in range(40):
        h.tick(1.0)
        for n in here:
            acts[n.anim] += 1
    moved = sum(1 for n in here if math.dist(n.pos, where[n.id]) > 1.0)
    says = [q for q in h.sent if q.get("t") == "say"]
    mine = {n.id for n in here}
    idle = acts["idle"] / max(1, sum(acts.values()))
    check(moved >= 3 and len(acts) >= 8 and idle < 0.66, "they go about it: %d of them have been somewhere else since, %d%% of the time they stand; %s" % (moved, idle * 100, dict(acts.most_common(9))))
    check(sum(1 for q in says if q.get("id") in mine) >= 1 or len(says) > 3, "they talk, and are talked to: %d things said, such as %s" % (len(says), [q["text"] for q in says[:3]]))
    lines = [q["text"] for q in says]
    check(len(set(lines)) >= len(lines) * 0.8, "and do not say the same thing over and over (%d of %d different)" % (len(set(lines)), len(lines)))
    # ---- the line stopped: somebody comes to see about it
    p.power(False, pl.id)
    m.plants.staff.saw(p, "stopped", pl.id)
    go(h, p, 48, 7, 30)
    t = 0
    while not p.run and t < 150:
        h.tick(2.0)
        t += 2
    check(p.run, "the line stopped, one of them goes and starts it again (after %d s)" % t)
    # ---- a hole in a belt: somebody mends it
    ed, c = cell_of_belt(m, p, lambda k: p.lay.ed[k]["pts"][0][1] < 3)
    s.break_block(*c, cause=("player", pl.id))
    t = 0
    check(bool(p.cut), "somebody has been at belt %s" % ed)
    while p.holes and t < 160:
        h.tick(2.0)
        t += 2
    check(not p.holes and not p.cut, "and it is mended (after %d s)" % t)
    # ---- somebody got down off the hook in front of them: they want it back
    from sentient.androids.plant.staff import Catch
    p.power(False, pl.id)
    hung = next((q for q in p.c.values() if q.get("aid") and q.get("hung") and q["at"][0] == "e"), None)
    if check(hung is not None, "somebody hangs there"):
        o = m.person(hung["aid"]) or m.bring(hung["aid"])
        q, _ = p.pos_of(hung)
        pl.pos = [q[0] + 1.0, max(q[1] - 1.5, p.pl.p(0, 0, 0)[1] + .05), q[2]]
        m.plants.rescue(None, o)
        got = o.ad["own"] == pl.id
        chased = False
        for _ in range(40):
            h.tick(1.0)
            chased = chased or any(isinstance(getattr(mgr.brains.get(n.id), "current", None), Catch) for n in m.plants.staff.here(p))
        check(got and chased, "one taken in front of them: they come after it")
    p.power(True, pl.id)
    # ---- the people of the town
    go(h, p, 14.5, 0, 6.0)
    tid = p.key.split(":")[0]

    folk = [k for k, q in mgr.index.items() if q.get("alive") and not q.get("android") and not q.get("species") and not q.get("captive")]

    def body():
        """Somebody of the town, grown up, stood just inside the door."""
        f = p.pl.p(12, 0, 3.5)
        while folk:
            q = folk.pop(0)
            n = mgr.active.get(q) or mgr.activate(q, at=[f[0], f[1] + .05, f[2]])
            if n is None or n.age < 20 or is_android(n) or n.d.get("species"):
                continue
            n.pos[:] = [f[0], f[1] + .05, f[2]]
            n.sleeping = False
            n.d["town"] = tid
            return n
        raise AssertionError("nobody to be had")
    n = body()
    cash = n.wallet
    a0 = p.count_["in"]
    ok = mgr.brains[n.id].switch(TR.Bring(works=p.key), mgr)
    t, cur = 0, None
    while t < 70:
        h.tick(1.0)
        t += 1
        cur = getattr(mgr.brains[n.id], "current", None)
        if not isinstance(cur, TR.Bring) and t > 12:
            break
    tick = [q for q in p.tick.items() if q[1][1] == n.id]
    kept = not tick and n.wallet == cash
    check(tick and n.wallet > cash or kept, "%s comes in with an old one: %s (%d s)" % (n.d["first"], "and is paid %d" % (n.wallet - cash) if tick else "and cannot do it", t))
    if not tick:                                          # (they could not: somebody who can)
        for _ in range(3):
            n = body()
            mgr.brains[n.id].switch(TR.Bring(works=p.key), mgr)
            h.tick(45)
            tick = [q for q in p.tick.items() if q[1][1] == n.id]
            if tick:
                break
    if check(bool(tick), "one of the town has given one up (%s)" % ok):
        n.wallet = max(n.wallet, 2000)
        f = p.pl.p(12, 0, 3.5)
        n.pos[:] = [f[0], f[1] + .05, f[2]]
        aid = tick[0][1][0]
        mgr.brains[n.id].switch(TR.Regret(works=p.key, tag=tick[0][0]), mgr)
        h.tick(45)
        c = next((q for q in p.c.values() if q.get("aid") == aid), None)
        o = m.person(aid)
        check((c is not None and c.get("for") == n.id) or (o is not None and o.ad["own"] == n.id) or not (mgr.index.get(aid) or {}).get("alive"), "%s comes back for it: %s" % (n.d["first"], "it is asked for" if c is not None and c.get("for") else "has it again" if o is not None and o.ad["own"] == n.id else "too late"))
    n = body()
    d = m.create("basic", 6, town=s.town_by_id[tid], role="maid", pos=list(n.pos), own=n.id)
    o = m.bring(d["id"])
    t0 = o.part("torso")
    t0["on"]["l_arm"] = None
    m.look_changed(o)
    m.stand(o, [n.pos[0] + 1, n.pos[1], n.pos[2]])
    n.wallet = 2000
    mgr.brains[n.id].switch(TR.PartFor(works=p.key, target=o.id), mgr)
    h.tick(50)
    check(bool((o.part("torso").get("on") or {}).get("l_arm")) or n.wallet < 2000, "%s buys an arm for the one at home, and it is put on" % n.d["first"])
    w = p.sound()
    check(not w, "nobody was lost over any of it %s" % w[:3])
    er = errors.counts() if callable(getattr(errors, "counts", None)) else getattr(errors, "counts", {})
    check(not er, "and nothing went wrong quietly %s" % (er,))
    assert MK and P and SF
    return T


def main():
    part = sys.argv[1] if len(sys.argv) > 1 else None
    if part is None:
        ps = [(q, subprocess.Popen([sys.executable, os.path.abspath(__file__), q], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for q in ("build", "line", "drop", "town")]
        code = 0
        for q, r in ps:
            out, _ = r.communicate()
            print("---- %s\n%s" % (q, out), flush=True)
            code = code or r.returncode
        sys.exit(code)
    t = time.time()
    T = {"build": build, "line": line, "drop": drop, "town": town}[part]()
    print("%s: %d checks, %d failed (%.0f s)%s" % (part, N[0], len(FAILS), time.time() - t, "" if not FAILS else "\n  " + "\n  ".join(FAILS)), flush=True)
    if hasattr(T, "leave"):
        T.leave(1 if FAILS else 0)
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
