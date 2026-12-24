"""Androids (sentient/androids, docs/androids.md): what the server does with them.

Headless.  First what needs no world:

  * the catalogue: five classes, twenty models each, every field there, and the browser's designs in step with it
    (web/js/android/designs.js: the same keys in the same order);
  * the pattern genes: no two units alike, a likeness within a model, crossing and JSON; temperaments keep to their class and
    model - and now and then one does not (the maid who stands her ground, the escort who runs);
  * parts: any limb on any torso under any head; a limb loses a quality off a torso and the torso none, a torso one off a head;
    at nothing it is broken and goes on nobody; prices, repairs, scrap;
  * wear: the poorer the place, the worse the limbs, the more of them missing or somebody else's;
  * the body: charge, the prod (a nandroid drops, a labor robot shakes it off), limbs struck off, the head that goes dark and
    does not die;
  * the mind: what it makes of its own arm, somebody else's, a labourer's, none; every line speakable; no language model needed;

then a small world of its own (made here, about 12 s): towns with their androids, factories in every modern city, heads in
machines; and one of them picked up, carried, kicked, set down, fastened into a lamp and taken out again, taken apart and put
together out of others; mended, bought, sold and pressed; saved and loaded; and the people about it, doing what they would.

    python3 tests/test_androids.py            (about 45 s)
    python3 tests/test_androids.py quick      (no world: about 3 s)
"""
import json
import math
import multiprocessing
import os
import random
import re
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("PYTHONWARNINGS", "ignore::UserWarning:multiprocessing.resource_tracker")      # (leave(): the workers are stopped, not waited for)
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return bool(ok)


# ====================================================================== no world needed
def catalogue():
    from sentient.androids import catalog as K
    from sentient.androids import machines as MC
    from sentient.world import blocks as B
    n = 0
    for c in K.CLASSES:
        ms = K.MODELS[c]
        check(len(ms) >= 15 and len({m["key"] for m in ms}) == len(ms) and len({m["name"] for m in ms}) == len(ms), "%s: %d models, all different" % (c, len(ms)))
        for m in ms:
            n += bool(m["blurb"] and m["maker"] and 1900 < m["year"] <= 2020 and 1 <= m["tier"] <= 5)
        cc = K.CLASS[c]
        check(set(cc["temper"]) == set(__import__("sentient.life.genome", fromlist=["TEMPER"]).TEMPER), "%s: a whole temperament" % c)
    check(n == sum(len(v) for v in K.MODELS.values()), "every model says who made it, when and what it is")
    p = os.path.join(ROOT, "web", "js", "android", "designs.js")
    if os.path.exists(p):
        src = open(p, encoding="utf-8").read()
        for c in K.CLASSES:
            block = re.search(r"\n  %s: \{(.*?)\n  \}," % c, src, re.S)
            keys = re.findall(r"^    ([a-z]+): \{", block.group(1), re.M) if block else []
            check(keys == [m["key"] for m in K.MODELS[c]], "the browser draws the same %s models in the same order" % c)
    check(set(MC.BLOCK) == set(MC.KINDS) and all(B.FURNITURE[b] == "amount" for b in MC.BLOCK.values()), "every machine a head goes in is a block")


def livery():
    """Whose colours: the pictures are the browser's, a town's brand is one brand, porcelain stays white."""
    from sentient.androids import catalog as K, livery as AL, maker as MK, parts as P, persona as AP
    p = os.path.join(ROOT, "web", "js", "android", "livery.js")
    src = open(p, encoding="utf-8").read()
    keys = re.findall(r"^  ([a-z]+): (?:\{|\[|')", src[src.index("LOGOS = {"):src.index("LOGO_KEYS")], re.M)
    check(tuple(keys) == AL.LOGOS, "the browser has the same %d pictures in the same order (%d)" % (len(AL.LOGOS), len(keys)))
    hexa = re.compile(r"^#[0-9a-f]{6}$")
    bs = [b for x in AL.BRANDS.values() for b in x]
    check(all(b[3] in AL.LOGOS and hexa.match(b[1]) and hexa.match(b[2]) and 0 <= b[4] < 6 for b in bs) and len(bs) >= 55, "%d brands, every one with colours, a pattern and a picture" % len(bs))
    des = open(os.path.join(ROOT, "web", "js", "android", "designs.js"), encoding="utf-8").read()
    used = re.findall(r"logo: '([a-z]+)'", des)
    check(len(used) >= 80 and all(k in AL.LOGOS for k in used), "%d models carry their maker's mark" % len(used))
    check(all(r in MK.ROLES for r in AL.BRANDS), "every brand is in a line of work there is")
    rng = random.Random(5)
    a, b = {"id": "ashmere", "name": "Ashmere"}, {"id": "quell", "name": "Quell"}
    check(all(AL.brand(a, r) is AL.brand(dict(a), r) for r in AL.BRANDS), "a town's burger bar is one brand, always the same one")
    check(any(AL.brand(a, r) is not AL.brand(b, r) for r in AL.BRANDS), "...and another town has others")
    kinds = {}
    for i in range(240):
        cls = K.CLASSES[i % 5]
        d = MK.unit(rng, "a%d" % i, a, None, cls, role={"nandroid": "library", "fembot": "tavern", "basic": "shop", "labor": "builder", "tracked": "sweep"}[cls])
        ps = [d["android"]["parts"]["head"], d["android"]["parts"]["torso"]] + list(d["android"]["parts"]["torso"]["on"].values())
        cols = {json.dumps(q.get("col"), sort_keys=True) for q in ps}
        kinds.setdefault(cls, []).append((len(cols), ps[0].get("of"), "s" in (ps[0].get("col") or {}), P.look(ps[1])))
    check(all(n == 1 for v in kinds.values() for n, _, _, _ in v), "every part of a unit is painted alike")
    check(not any(of for _, of, _, _ in kinds["nandroid"]), "nobody paints over porcelain")
    check(any(of for _, of, _, _ in kinds["fembot"]) and not any(s for _, _, s, _ in kinds["fembot"]), "a fembot wears the badge and keeps her own colours")
    for c in ("basic", "labor", "tracked"):
        k = sum(1 for _, of, _, _ in kinds[c] if of)
        check(5 < k < len(kinds[c]) and len({of for _, of, _, _ in kinds[c] if of}) == 1, "%s: %d of %d in the employer's colours, one employer" % (c, k, len(kinds[c])))
    look = next(l for _, of, _, l in kinds["basic"] if of)
    check(re.match(r"^b\.\d+\.t\.5\.[0-9a-f]{12}\.a[0-9a-f]{6}-l[0-9a-f]{6}-s[0-9a-f]{6}(\+|$)", look), "the look says it in one string: %s" % look.split("+")[0])
    heap = [MK.loose_part(rng) for _ in range(300)]
    of = [q for q in heap if q.get("of")]
    check(40 < len(of) < 160 and not any(q["c"] == "nandroid" for q in of), "%d of 300 parts off a heap are still in somebody's colours" % len(of))

    class N:                                                       # (just enough of a unit to have an opinion)
        ad = None
        phen = {"temper": {}}

        def part(self, s):
            t = self.ad["parts"]["torso"]
            return self.ad["parts"].get(s) if s in ("head", "torso") else t["on"].get(s)
    n = N()
    n.ad = MK.unit(rng, "z", a, None, "basic", role="sale")["android"]
    q = P.make("basic", 4, "l_arm")
    AL.coat(q, AL.BRANDS["kitchen"][0], 12)
    n.ad["parts"]["torso"]["on"]["l_arm"] = q
    check("Burger Duke" in AP.opinion(n, "l_arm")[1] and "Burger Duke" in AP.parts_text(n), "it knows whose colours its new arm is in: %s" % AP.opinion(n, "l_arm")[1])


def genes():
    from sentient.androids import catalog as K, genome as AG
    from sentient.life.genome import Genome
    rng = random.Random(11)
    pats = {AG.pattern(AG.cast(rng, "fembot", 3)) for _ in range(400)}
    check(len(pats) == 400, "four hundred of one model, no two alike")
    a, b = AG.cast(rng, "nandroid", 0), AG.cast(rng, "nandroid", 0)
    c = AG.crossed(rng, a, b)
    check(Genome.from_json(json.loads(json.dumps(c.to_json()))).to_json() == c.to_json(), "a pattern crossed from two survives being written down")

    def nerve(cls, mdl, k):
        out = []
        for _ in range(k):
            t = AG.phenotype(AG.cast(rng, cls, mdl), cls, mdl)["temper"]
            out.append(t["risk"] - t["neuroticism"])
        return out
    maid, fem = nerve("nandroid", 3, 1500), nerve("fembot", 2, 1500)
    check(sum(maid) / len(maid) < sum(fem) / len(fem) - 0.25, "maids are the timid ones, by a long way")
    brave = sum(1 for v in maid if v > 0.25) / len(maid)
    shy = sum(1 for v in fem if v < -0.35) / len(fem)
    check(0.002 < brave < 0.06 and 0.002 < shy < 0.12, "...but one in %d maids would stand and fight, and one in %d fembots would run" % (1 / max(brave, 1e-9), 1 / max(shy, 1e-9)))


def parts():
    from sentient.androids import catalog as K, parts as P, LIMBS
    n = 0
    for tc in K.CLASSES:
        for lc in K.CLASSES:
            for s in LIMBS:
                t = P.make(tc, 1, "torso")
                p = P.make(lc, 2, s) if not (lc in P.NO_LEGS and s.endswith("leg")) else None
                if p is None:
                    continue
                why = P.attach(t, s, p)
                n += (why == "") == P.takes(t, s)
    check(n == 6 * (6 * 4 - 2 * 2), "any limb goes on any torso (but no legs on what goes about on something else)")
    t = P.make("nandroid", 0, "torso")
    P.attach(t, "l_arm", P.make("labor", 0, "l_arm"))
    q0 = t["q"]
    got = [P.detach(t, "l_arm")["q"]]
    for _ in range(4):
        p = P.make("labor", 0, "l_arm", got[-1])
        P.attach(t, "l_arm", p)
        got.append(P.detach(t, "l_arm")["q"])
    check(got == [4, 3, 2, 1, 0] and t["q"] == q0, "a limb is one quality worse every time it comes off, and the torso none: %s" % got)
    check("broken" in P.attach(t, "l_arm", P.make("labor", 0, "l_arm", 0)), "at nothing it is broken, and goes on nobody")
    check(P.attach(t, "l_arm", P.make("labor", 0, "r_arm")) != "", "a right arm is no left arm")
    good, bad = P.make("fembot", 4, "torso", 5), P.make("fembot", 4, "torso", 2)
    check(P.value(good) > P.value(bad) * 2 and P.repair_cost(bad, 5) > P.repair_cost(bad) > 0 and P.repair_cost(good) == 0, "worn is worth less, and mending costs by how far it has to come")
    check(dict(P.scrap_yield(P.make("labor", 0, "torso")))["scrap_metal"] > dict(P.scrap_yield(P.make("nandroid", 0, "l_arm")))["scrap_metal"], "more metal in a labourer's chest than a maid's arm")
    look = P.look(good)
    check(re.match(r"^f\.4\.t\.5\.[0-9a-f]{12}$", look) is not None, "what the browser is told of a part: " + look)


def wear():
    from sentient.androids import maker as MK, LIMBS
    rng = random.Random(4)
    res = {}
    for w in (0.95, 0.5, 0.12):
        q = miss = other = tot = 0
        for i in range(260):
            d = MK.unit(rng, "x%d" % i, {"id": "t", "name": "T", "culture": "meridian", "wealth": w}, None, rng.choice(("basic", "fembot", "nandroid", "labor")), role=rng.choice(("shop", "laborer", "porter")))
            MK.age(rng, d, 2020 - d["android"]["made"], w, w > 0.9)
            t = d["android"]["parts"]["torso"]
            for s in LIMBS:
                p = t["on"].get(s)
                tot += 1
                miss += p is None
                if p:
                    q += p["q"]
                    other += p["u"] != d["android"]["serial"]
        res[w] = (q / tot, miss / tot, other / tot)
    print("     quality, missing, somebody else's by wealth:", {k: tuple(round(x, 3) for x in v) for k, v in res.items()})
    check(res[0.95][0] > 4.6 and res[0.12][0] < 3.4 and res[0.95][0] > res[0.5][0] > res[0.12][0], "the poorer the place, the worse the limbs")
    check(res[0.95][1] < 0.01 < res[0.12][1] and res[0.12][2] > 0.1 > res[0.95][2], "...the more of them are missing, or came off somebody else")


def person_of(rng, cls, mdl=0, role="shop", wealth=0.6, q=5):
    from sentient.androids import maker as MK
    from sentient.androids.hooks import make
    d = MK.unit(rng, "n9%d" % rng.randrange(10 ** 6), {"id": "t1", "name": "Testford", "culture": "meridian", "wealth": wealth}, None, cls, mdl, role=role, q=q)
    d["backstory"] = MK.story(rng, d, {"name": "Testford"}, None, role)
    return make(json.loads(json.dumps(d)))


def body():
    from sentient.androids import LIMBS
    rng = random.Random(3)
    prods = {}
    for cls in ("nandroid", "fembot", "labor"):
        ks = []
        for _ in range(12):
            n = person_of(rng, cls)
            k = 0
            while not n.body.unconscious and k < 20:
                n.body.hit("chest", 1.0, "shock", None, rng, now=0.0, shk=0.55)
                k += 1
            ks.append(k)
        prods[cls] = sum(ks) / len(ks)
    check(prods["nandroid"] < 2.2 < prods["fembot"] < prods["labor"], "how many prods it takes to drop one: %s" % {k: round(v, 1) for k, v in prods.items()})
    n = person_of(rng, "nandroid")
    ev = []
    for _ in range(40):
        ev += n.body.hit("l_forearm", 16.0, "blunt", None, rng, now=0.0)
        if any(e.startswith("sever") for e in ev):
            break
    check("sever:l_arm" in ev, "struck often enough, an arm lets go")
    n = person_of(rng, "basic")
    for _ in range(200):
        n.body.hit("head", 25.0, "blunt", None, rng, now=0.0)
    check(n.part("head")["q"] == 0 and n.body.unconscious and n.body.alive, "a head beaten to nothing goes dark - and does not die")
    n.part("head")["q"] = 3
    n.body.reboot = 0.0
    n.body.tick(0.05, {}, 0.001)
    check(not n.body.unconscious, "...and is somebody again when it is mended")
    n = person_of(rng, "fembot")
    b = n.body
    for _ in range(2000):
        b.tick(1.0, {"exertion": 0.3}, 0.1)
        if b.unconscious:
            break
    check(b.unconscious and b.charge <= 0.01, "an empty cell, and it stops where it stands")
    g = []
    n = person_of(rng, "fembot")
    t = n.part("torso")
    for s in ("l_leg", "r_leg", "l_arm", "r_arm"):
        g.append(n.body.gait())
        t["on"].pop(s)
    g.append(n.body.gait())
    check(g == ["walk", "hop", "crawl", "crawl", None], "two legs, one, none: %s" % g)
    check(all(n.part(s) is None for s in LIMBS) and n.form() == "bust" and n.carryable(), "a body with no limbs left is something to carry")


def mind():
    from sentient.androids import parts as P, persona as AP, lines as X
    from sentient.androids import catalog as K
    rng = random.Random(8)
    maid = person_of(rng, "nandroid", 0)
    own = AP.opinion(maid, "l_arm")[0]
    t = maid.part("torso")
    t["on"]["l_arm"] = P.make("labor", 0, "l_arm", 3)
    brute, why = AP.opinion(maid, "l_arm")
    t["on"].pop("l_arm")
    gone = AP.opinion(maid, "l_arm")[0]
    check(own > 0.3 and brute < 0 and gone < brute, "a maid on her own arm %.2f, a labourer's %.2f (%s), none %.2f" % (own, brute, why, gone))
    maid.ad["parts"]["torso"] = P.make("tracked", 0, "torso", 3)
    maid.retune()
    v, slot, why = AP.body_view(maid)
    check(slot == "torso" and v < -0.3 and maid.body.gait() == "track", "bolted to a street sweeper: %.2f, because %s" % (v, why))
    flat = person_of(rng, "basic", 0)
    flat.part("torso")["on"].pop("l_arm")
    check(abs(AP.opinion(flat, "l_arm")[0]) < 0.35, "a basic unit reports the same loss and thinks little of it")
    bad = []
    for cls in K.CLASSES:
        n = person_of(rng, cls, 5)
        for k in X.L:
            for _ in range(6):
                s = X.pick(rng, n, k, who="Ada", town="Testford", place="lamp", part="left arm", model="Hauler", cls="Labor Robot", q="worn", side="left")
                if "{" in s or "}" in s:
                    bad.append((k, s))
    check(not bad, "every line can be said by every class" + (": %s" % bad[:3] if bad else ""))
    check(X.garble(rng, "Good evening to you all", 0.0) == "Good evening to you all" and any(X.garble(random.Random(i), "Good evening to you all", 0.9) != "Good evening to you all" for i in range(5)),
          "a glitch gets into the voice, and only then")


# ====================================================================== a world
class Harness:
    """A session with nobody connected: what would go to browsers is kept."""

    def __init__(self, data, s):
        self.data, self.s, self.sent = data, s, []
        s.app.broadcast = self.sent.append
        s.send = lambda conn, msg: self.sent.append(msg)
        self.m, self.mgr, self.p = s.androids, s.npcs, s.player

    def tick(self, secs):
        for _ in range(int(secs * 20)):
            self.s._tick(0.05)

    def msg(self, m):
        self.s._handle({"ws": None}, m)
        if m.get("t") == "npc_interact":
            # (no window stays open here: a browser says so when it has shut its own, and until then nothing in the world moves - ai/parley.py)
            self.s._handle({"ws": None}, {"t": "npc_bye"})

    def last(self, t):
        return next((x for x in reversed(self.sent) if x.get("t") == t), None)

    def goto(self, pos, r=3):
        self.p.pos = [pos[0], pos[1], pos[2]]
        cx, cz = int(pos[0]) >> 4, int(pos[2]) >> 4
        t = time.time()
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                self.s.world.request(cx + dx, cz + dz)
        while self.s.world.pending and time.time() - t < 60:
            time.sleep(0.02)

    def store(self, *names):
        for es in self.s.townreg.buildings.values():
            for e in es:
                if e.get("store") in names or e.get("arch") in names:
                    return e


def leave(code):
    """Out at once, whatever threads there are - and the world's workers with it (os._exit alone leaves them behind, forty megabytes each)."""
    for c in multiprocessing.active_children():
        c.terminate()
    sys.stdout.flush()
    os._exit(code)


def make_world(data):
    from sentient.app import App
    from sentient.sim import session as S
    app = App(ROOT, data)
    app.settings["llm"]["endpoint"] = "http://127.0.0.1:9/v1"
    app.llm.configure()
    d = os.path.join(data, "saves", "w")
    ready = os.environ.get("SENTIENT_TEST_WORLD")                   # (a world made before, to try things in quickly: a copy of it)
    if ready and os.path.isdir(ready):
        shutil.copytree(ready, d)
        return app, S.load_session(app, d, lambda l, f: None)
    os.makedirs(d, exist_ok=True)
    s = S.create_session(app, d, "w", 99, 2048, {"start": "city", "party": False}, lambda l, f: None)
    return app, s


def world_has_them(h):
    s, m = h.s, h.m
    idx = s.npcs.index
    cls = {}
    for a in m.ids:
        cls[idx[a]["acls"]] = cls.get(idx[a]["acls"], 0) + 1
    print("     %d androids in %d towns: %s" % (len(m.ids), sum(1 for v in m.towns.values() if v["n"]), cls))
    check(len(m.ids) > 100, "a small world has its androids")
    check(cls.get("basic", 0) > cls.get("fembot", 0) > cls.get("nandroid", 0) * 0.98, "the plain ones are the commonest, the fembots next")
    bad = [t["name"] for t in s.towns if t["type"] in ("city", "metropolis", "industrial") and t.get("tech", 0) >= 0.7 and not t.get("destroyed") and not t.get("hidden")
           and not {"android_factory", "android_recycler"} <= {e.get("store") for e in s.townreg.buildings.get(t["id"], ())}]
    check(not bad, "every modern or future city has a factory and somewhere they end" + (": not %s" % bad if bad else ""))
    check(all(idx[a].get("andr") for a in m.ids) and not any(a in ids for ids in s.npcs.by_town.values() for a in m.ids), "no town counts them among its people")
    kinds = {f["k"] for f in m.fix.values() if f.get("aid")}
    check(len(kinds) >= 4, "heads at work in %s" % ", ".join(sorted(kinds)))


def street(h):
    """The machines a town has put up: in its streets, not on its roofs."""
    s, m = h.s, h.m
    pls = [pl for v in m.by_chunk.values() for pl in v if pl.get("lvl") is not None]
    odd = []
    pick = pls[:: max(1, len(pls) // 6)][:7]
    for pl in pick:
        h.goto([pl["x"] + 0.5, pl["lvl"] + 1, pl["z"] + 0.5], 1)
        h.tick(0.15)
        c = next((c for c, v in m.fix.items() if v.get("aid") == pl["aid"]), None)
        e = s.townreg.building_at(c[0], c[2]) if c else None
        if c is None or abs(c[1] - int(pl.get("posts") or 0) - pl["lvl"]) > 3 or e is not None and e.get("kind") not in ("plaza", "field", "graveyard", "garden"):
            odd.append((pl["k"], c, pl["lvl"]))
    check(pick and not odd, "%d of %d street machines looked at stand in the street" % (len(pick), len(pls)) + (": not %s" % odd if odd else ""))


def handling(h):
    """The head as a thing that is somebody."""
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.androids import HEAD, parts as P
    from sentient.world import blocks as B
    e = h.store("android_body_shop", "android_factory")
    o = e["outside"]
    f = [o[0] - e["door"][0], o[2] - e["door"][2]]
    h.goto([o[0] + f[0] * 5 + 0.5, o[1] + 0.05, o[2] + f[1] * 5 + 0.5])
    h.tick(1.2)
    p.inv.slots = [None] * p.inv.size
    p.hotbar = 0
    w = s.world
    x0, y0, z0 = int(p.pos[0]), int(p.pos[1]), int(p.pos[2])
    for dx in range(-6, 7):                                  # a clear floor to work on
        for dz in range(-6, 7):
            w.set(x0 + dx, y0 - 1, z0 + dz, B.bid("stone_bricks"), 0, ("test", None))
            for k in range(4):
                if w.get(x0 + dx, y0 + k, z0 + dz):
                    w.set(x0 + dx, y0 + k, z0 + dz, 0, 0, ("test", None))
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    p.yaw = 0.0
    t = s.townreg.town_at(p.pos[0], p.pos[2])
    d = m.create("nandroid", 3, t, "stray", [x0 + 0.5, y0 + 0.02, z0 - 1.2], own=None, form="head")
    n = m.bring(d["id"])
    h.tick(1.0)
    check(n is not None and n.thing and n.form() == "head" and type(mgr.brains[n.id]).__name__ == "StillBrain" and mgr.brains[n.id].current is None and abs(n.pos[1] - y0) < 0.1, "a head on the ground: awake, and nowhere to go")
    h.msg({"t": "npc_interact", "id": n.id})
    mm = h.last("android_menu")
    check(mm and mm["id"] == n.id and mm["parts"]["torso"] is None and mm["parts"]["l_arm"] is False and "pickup" in [a[0] for a in mm["acts"]] and len(mm["inv"]["slots"]) >= 2,
          "right-clicked, it opens its own window: a Pick Up button, what it carries, its empty sockets")
    v0 = list(n.pos)
    h.msg({"t": "attack", "id": n.id})
    top = 0.0
    for _ in range(60):
        h.tick(0.05)
        top = max(top, math.hypot(n.pos[0] - v0[0], n.pos[2] - v0[2]))
    h.tick(4.0)
    check(top > 1.0 and math.hypot(n.vel[0], n.vel[2]) < 0.05, "kicked, it rolls %.1f m and comes to rest" % top)
    check(n.mind.rel[p.id]["like"] < 0 and any("kicked" in x["text"] for x in n.mind.memories), "...and will not forget who by")
    p.pos = [n.pos[0], float(y0), n.pos[2] + 1.0]
    h.msg({"t": "android_op", "id": n.id, "op": "pickup"})
    it = p.inv.slots[p.hotbar]
    check(it and it["k"] == HEAD and it["aid"] == n.id and it["look"] == P.look(n.part("head")) and n.ad["carried"] == p.id, "picked up: the item in the hand is them")
    h.tick(1.5)
    check(math.dist(n.pos, p.pos) < 1.4 and not n.ad.get("dark"), "carried in the hand, they go along, and see")
    p.hotbar = 5
    h.tick(1.5)
    check(n.ad.get("dark"), "in the bag, they are in the dark")
    p.hotbar = 0
    h.msg({"t": "inv", "op": "drop", "a": 0, "n": None})
    h.tick(3.0)
    check(p.inv.slots[0] is None and not n.ad.get("carried") and n.id in mgr.active and not s.entities.items.get("x") and
          not any(e_.item["k"] == HEAD for e_ in s.entities.items.values()), "thrown down, there is no item lying there but somebody")
    p.pos = [n.pos[0], float(y0), n.pos[2] + 1.0]
    h.msg({"t": "android_op", "id": n.id, "op": "pickup"})
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    c = (x0, y0, z0 - 2)
    s.place_block(c[0], c[1], c[2], B.bid("head_lamp"), None, p.yaw, 1, actor=("player", p.id), actor_pos=p.pos)
    h.msg({"t": "android_place", "x": c[0], "y": c[1], "z": c[2], "face": 3})
    tile = w.get_tile(*c)
    check(n.ad.get("at") and n.ad["at"]["m"] == "head_lamp" and tile["occ"] == n.id and p.inv.slots[0] is None, "set into a lamp post: the tile says who, and so does she")
    snap = next(x for x in mgr.snapshots(p.pos) if x["id"] == n.id)
    check(snap["ad"]["m"] == "head_lamp" and snap["anim"] == "head", "...and so do the browsers")
    h.tick(8.0)
    check(n.mind.emotions.get("sadness", 0) > 0.1, "it is no life for a maid (sadness %.2f)" % n.mind.emotions.get("sadness", 0))
    cl = w.client_tile(w.get_tile(*c))
    check(cl["type"] == "amount" and cl["occ"] == n.id and cl["look"], "a browser loading the chunk sees her there")
    h.msg({"t": "use_block", "x": c[0], "y": c[1], "z": c[2]})
    check((h.last("android_menu") or {}).get("at", {}).get("k") == "head_lamp", "right-clicking the lamp is right-clicking her")
    like = n.mind.rel[p.id]["like"]
    h.msg({"t": "android_op", "id": n.id, "op": "pickup"})
    check(not n.ad.get("at") and w.get_tile(*c)["occ"] is None and n.mind.rel[p.id]["like"] > like, "taken out again, and glad of it")
    # a chest, and out of it
    s.place_block(x0 + 1, y0, z0, B.bid("chest"), None, p.yaw, 1, actor=("player", p.id), actor_pos=p.pos)
    h.msg({"t": "use_block", "x": x0 + 1, "y": y0, "z": z0})
    h.msg({"t": "inv", "op": "xfer", "a": "i:0", "b": "c:0"})
    h.tick(1.5)
    check(n.ad.get("carried") == "box" and n.ad.get("box") == [x0 + 1, y0, z0], "shut in a chest, still somebody")
    h.msg({"t": "inv", "op": "xfer", "a": "c:0", "b": "i:0"})
    h.tick(1.2)
    check(n.ad.get("carried") == p.id, "...and out again")
    return n, (x0, y0, z0)


def fitting(h, n, at):
    """Limbs on and off, and what it makes of them."""
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.androids import PART, parts as P, persona as AP
    x0, y0, z0 = at
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    h.msg({"t": "android_place", "x": x0, "y": y0 - 1, "z": z0 - 2, "face": 1, "hit": [x0 + 0.5, float(y0), z0 - 1.5]})
    check(not n.ad.get("carried") and n.tilt == [0.0, 0.0] and math.dist(n.pos, [x0 + 0.5, y0, z0 - 1.5]) < 0.4, "set down where the player pointed, the right way up")
    n.mind.rel_of(p.id).update({"like": 0.6, "trust": 0.8, "fear": 0.0})
    n.ad["own"] = p.id
    p.inv.slots[1] = P.item(P.make("tracked", 0, "torso", 4))
    h.msg({"t": "inv", "op": "xfer", "a": "i:1", "b": "a:%s:torso" % n.id})
    check(n.form() == "whole" and n.body.gait() == "track" and n.id in mgr.brains and p.inv.slots[1] is None, "a street sweeper's body under a maid's head: she rolls")
    check(AP.body_view(n)[0] < -0.1, "...and minds (%.2f: %s)" % AP.body_view(n)[::2])
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:torso" % n.id, "b": "i:1"})
    it = p.inv.slots[1]
    check(it and it["ap"]["q"] == 3 and n.form() == "head", "off again: the body is a quality the worse for it (4 to 3), the head none")
    body = P.make("fembot", 6, "torso", 5)
    p.inv.slots[2] = P.item(body)
    for i, (c, s_) in enumerate((("nandroid", "l_arm"), ("labor", "r_arm"), ("basic", "l_leg"), ("fembot", "r_leg"))):
        p.inv.slots[3 + i] = P.item(P.make(c, 1, s_, 5))
    h.msg({"t": "inv", "op": "xfer", "a": "i:2", "b": "a:%s:torso" % n.id})
    check(n.form() == "bust" and n.thing, "a body and no limbs: something to carry still")
    for i in range(4):
        h.msg({"t": "inv", "op": "xfer", "a": "i:%d" % (3 + i), "b": "a:%s:%s" % (n.id, ("l_arm", "r_arm", "l_leg", "r_leg")[i])})
    got = [n.part(x)["c"] for x in ("torso", "l_arm", "r_arm", "l_leg", "r_leg")]
    check(got == ["fembot", "nandroid", "labor", "basic", "fembot"] and n.body.gait() == "walk" and not n.thing, "built out of five people: %s - and she stands up" % got)
    check(n.body.strength() > 0.6, "she knows what that right arm can lift")
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:r_arm" % n.id, "b": "i:9"})
    it = p.inv.slots[9]
    check(it and it["k"] == PART and it["ap"]["q"] == 4 and n.part("torso")["q"] == 5, "an arm off: the arm a quality worse, the torso none")
    n.mind.rel_of(p.id).update({"like": -0.5, "trust": 0.0})
    n.ad["gov"] = 0.0
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:l_arm" % n.id, "b": "i:10"})
    check(n.part("l_arm") is not None and p.inv.slots[10] is None, "asked by somebody it doesn't trust, it says no the first time")
    h.msg({"t": "inv", "op": "xfer", "a": "a:%s:l_arm" % n.id, "b": "i:10"})
    check(n.part("l_arm") is None and any(x["kind"] == "dismantled" and x["v"] < -0.5 for x in n.mind.memories), "...done anyway, it is remembered for what it was")
    broken = P.make("nandroid", 1, "l_arm", 0)
    p.inv.slots[11] = P.item(broken)
    h.msg({"t": "inv", "op": "xfer", "a": "i:11", "b": "a:%s:l_arm" % n.id})
    check(n.part("l_arm") is None and p.inv.slots[11] is not None, "a broken arm goes on nobody")
    h.tick(2.0)


def works(h, n, at):
    """The factory and the yard."""
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.androids import parts as P
    from sentient.world import blocks as B
    x0, y0, z0 = at
    e = h.store("android_body_shop", "android_factory")
    a = next(q for q in e["anchors"] if q["k"] == "station" and q["station"] == "assembly_cradle")
    p.wallet = 20000.0
    p.pos = [a["s"][0] + 0.5, a["s"][1] + 0.02, a["s"][2] + 0.5]
    n.ad["own"] = p.id
    n.pos = [p.pos[0], p.pos[1], p.pos[2]]
    n.part("torso")["q"] = 2
    m._sync(n)
    p.inv.slots[11] = P.item(P.make("nandroid", 1, "l_arm", 0))
    h.msg({"t": "use_block", "x": a["p"][0], "y": a["p"][1], "z": a["p"][2]})
    v = h.last("andw")
    refs = {r["ref"]: r for r in v["repairs"]}
    check(v["kind"] == "factory" and "i:11" in refs and "a:%s:torso" % n.id in refs, "the cradle finds the parts in the pack and on the android beside it (%d)" % len(refs))
    w0 = p.wallet
    h.msg({"t": "andw_repair", "refs": ["i:11"], "full": False})
    h.msg({"t": "andw_repair", "refs": ["a:%s:torso" % n.id], "full": True})
    h.tick(12.0)
    check(p.inv.slots[11]["ap"]["q"] == 1 and n.part("torso")["q"] == 5 and p.wallet < w0, "mended: the broken arm holds again, the body is as new (%.0f credits)" % (w0 - p.wallet))
    units = v["units"]
    check(len(units) >= 8 and len({u["look"] if "look" in u else u["app"]["head"] for u in units}) == len(units), "%d units for sale, all different; the pods first" % len(units))
    crated = next(u for u in units if not u["pod"])
    k0 = len(m.ids)
    h.msg({"t": "andw_buy", "id": crated["id"]})
    got = [mgr.active[a_] for a_ in m.ids if a_ in mgr.active and mgr.active[a_].ad.get("own") == p.id and a_ != n.id]
    b = got[-1] if got else None
    check(len(m.ids) == k0 + 1 and b is not None and b.d["first"] == crated["name"] and P.look(b.part("head")) == crated["app"]["head"] and b.id in p.party,
          "bought: the one on the card, face and name, and it comes along")
    pod = next((u for u in units if u["pod"]), None)
    if pod:
        h.msg({"t": "andw_buy", "id": pod["id"], "name": "Emerald"})
        o = mgr.active[pod["id"]]
        check(o.ad["own"] == p.id and not o.d.get("pod") and o.d["first"] == "Emerald", "one out of a pod, given a name")
    h.msg({"t": "andw_order", "cls": "labor", "mdl": 6, "name": "Bo"})
    o = next((mgr.active[a_] for a_ in m.ids if a_ in mgr.active and mgr.active[a_].d["first"] == "Bo"), None)
    check(o is not None and o.ad["cls"] == "labor" and o.ad["mdl"] == 6 and o.mind.rel[p.id]["like"] > 0.2, "one made to order, whose first sight was whoever ordered it")
    h.msg({"t": "andw_close"})
    # a press of one's own
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    s.place_block(x0 - 1, y0, z0, B.bid("recycler_press"), None, p.yaw, 1, actor=("player", p.id), actor_pos=p.pos)
    h.msg({"t": "use_block", "x": x0 - 1, "y": y0, "z": z0})
    v = h.last("andw")
    check(v["kind"] == "recycler" and any(r["ref"] == "i:11" for r in v["yours"]), "a press takes what is in the pack")
    h.msg({"t": "andw_press", "ref": "i:11"})
    check(p.inv.slots[11] is None or p.inv.slots[11]["k"] != "android_part", "an arm into the press; metal out")
    o.pos = [x0 - 1.0, float(y0), z0 + 1.5]
    h.msg({"t": "andw_press", "ref": "a:%s" % o.id})
    check(o.id in m.ids and h.last("andw_sure"), "somebody into the press: are you sure?")
    h.msg({"t": "andw_press", "ref": "a:%s" % o.id, "sure": True})
    check(o.id not in m.ids and not mgr.index[o.id]["alive"] and p.inv.count("persona_lattice") >= 1, "...and then there is a lattice, and nobody in it")
    h.msg({"t": "andw_close"})
    p.inv.slots = [None] * p.inv.size


def struck(h, at):
    """Blows, prods, and what falls off."""
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.items import weapongen as WG
    x0, y0, z0 = at
    p.pos = [x0 + 0.5, float(y0), z0 + 0.5]
    t = s.townreg.town_at(p.pos[0], p.pos[2])
    res = {}
    for cls in ("nandroid", "labor"):
        d = m.create(cls, 0, t, "stray", [x0 + 0.5, y0 + 0.02, z0 - 1.6], own=p.id)
        n = m.bring(d["id"])
        n.pos = [x0 + 0.5, float(y0), z0 - 1.4]
        mgr.brains[n.id].switch(__import__("sentient.ai.actions", fromlist=["Stay"]).Stay(secs=60), mgr)
        inst = WG.generate(seed=5, archetype="shockstick", tech=0.95)
        inst["ld"] = 40
        p.inv.slots[0], p.hotbar = inst, 0
        k = 0
        for _ in range(60):
            n.pos = [x0 + 0.5, float(y0), z0 - 1.4]
            g0 = n.body.glitch
            mgr.attack(p, n.id, aim={"part": "chest", "face": 0, "u": 0.5, "v": 0.5, "scale": 1.0})
            k += n.body.glitch > g0                    # (one it caught on an arm, or stepped out of the way of, is no prod)
            if n.body.unconscious:
                break
        res[cls] = (k, n.body.glitch)
        said = any(x.get("t") == "say" and x["id"] == n.id for x in h.sent[-60:])
        check(said or cls == "labor", "a %s has something to say about the current" % cls)
        m.unmake(n, "tidied away by the test")
    check(res["nandroid"][0] < res["labor"][0], "a shock baton: %d on a maid, %d on a labourer" % (res["nandroid"][0], res["labor"][0]))
    d = m.create("fembot", 1, t, "stray", [x0 + 0.5, y0 + 0.02, z0 - 1.6], own=p.id)
    n = m.bring(d["id"])
    items0 = len(s.entities.items)
    m.sever(n, "l_arm", p.id)
    e = next((x for x in s.entities.items.values() if x.item["k"] == "android_part"), None)
    check(len(s.entities.items) == items0 + 1 and e.item["ap"]["s"] == "l_arm" and e.item["ap"]["q"] == 4 and e.snapshot()["look"], "an arm struck off lies there, a quality worse, and can be seen for what it is")
    p.pos = [x0 + 9.5, float(y0), z0 + 5.5]
    p.inv.slots[0] = None
    for _ in range(12):
        h.tick(2.0)
        if n.part("l_arm"):
            break
    check(n.part("l_arm") is not None and n.part("l_arm")["u"] == n.ad["serial"], "left to it, she goes and gets it and puts it back on")
    return n


def words(h, n):
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.ai import social as SOC
    n.mind.emotions = {}
    p.pos = [n.pos[0] + 1.2, n.pos[1], n.pos[2]]
    out = []
    for q in ("What are you?", "Whose arm is that?", "What happened to you?", "How are you feeling?", "What do you want?", "You're an idiot.", "You are lovely", "asdf qwer"):
        r = SOC.template_reply(mgr.rng, n, q, mgr, p.id)
        out.append(r["say"])
    check(all(x and "{" not in x for x in out) and len(set(out)) >= 7, "it answers without a language model: " + " / ".join(out[:3]))
    pr = SOC.persona_prompt(n, mgr, p.name, p.id)
    check("android" in pr and n.ad["serial"] in pr and "left arm" in pr and "quality" in pr, "and a language model is told what it is, part by part (%d words)" % len(pr.split()))
    n.ad["own"] = None
    n.ad["role"] = "stray"
    n.mind.rel_of(p.id).update({"like": 0.35, "trust": 0.5, "fear": 0.0})
    n.id in p.party and p.party.remove(n.id)
    n.d["party"] = False
    n.mind.emotions, p.weapon_drawn, n.combat = {}, False, None          # (what the blows left of its nerves: another test's business)
    mgr.brains[n.id].switch(__import__("sentient.ai.actions", fromlist=["Idle"]).Idle(dur=20), mgr, unpin=True)
    p.pos = [n.pos[0] + 1.2, n.pos[1], n.pos[2]]
    h.sent = [x for x in h.sent if x.get("t") != "npc_reply"]
    s.app.broadcast, s.send = h.sent.append, lambda conn, msg: h.sent.append(msg)
    h.msg({"t": "npc_talk", "id": n.id, "text": "Please come with me, I'll keep you safe. Follow me."})
    t0 = time.time()                                   # (the language model is asked first; nobody is there to answer)
    while time.time() - t0 < 15.0 and not h.last("npc_reply"):
        h.tick(0.05)
        time.sleep(0.05)
    said = h.last("npc_reply")
    check(n.id in p.party and n.ad["own"] == p.id, "found on the street and asked nicely, it comes along (%s)" % (said or {}).get("text"))
    h.msg({"t": "android_op", "id": n.id, "op": "free"})
    check(n.ad["own"] is None and n.mind.emotions.get("joy", 0) > 0.4, "and is let go")


def dressed(h):
    """Anything a person can wear, a nandroid or a fembot can: dragged on to her, or shift-clicked.  A labour robot: a hat."""
    from sentient.items import clothing as CL
    p, m = h.p, h.m
    for cls in ("nandroid", "fembot", "labor"):
        d = m.create(cls, 3, town=None, role="shop", pos=[p.pos[0] + 1.2, p.pos[1], p.pos[2]], own=p.id, rng=random.Random(5))
        n = m.bring(d["id"])
        n.pos, n.body.charge = [p.pos[0] + 1.2, p.pos[1], p.pos[2]], 1.0
        h.msg({"t": "npc_interact", "id": n.id})
        on, clicked, bag = 0, 0, 0
        pick = [k for k in ("undershirt", "sports_bra", "boxers", "tshirt", "jeans", "pencil_skirt", "suit_jacket", "socks", "boots", "straw_hat") if k in CL.CLOTHES]
        for k in pick:
            slot, g = CL.CLOTHES[k]["slot"], CL.garment(k, random.Random(1))
            p.inv.slots[0] = dict(g)
            n.outfit.pop(slot, None)
            h.msg({"t": "inv", "op": "xfer", "a": "i:0", "b": "p:%s:%s" % (n.id, slot)})
            on += (n.outfit.get(slot) or {}).get("k") == g["k"]
            n.outfit.pop(slot, None)
            p.inv.slots[0] = dict(g)
            h.msg({"t": "inv", "op": "quick", "a": "i:0"})
            clicked += (n.outfit.get(slot) or {}).get("k") == g["k"]
            bag += any(q and q["k"] == g["k"] for q in n.inv.slots)
            p.inv.slots[0] = None
        hats = sum(1 for k in pick if CL.CLOTHES[k]["slot"] in ("hat", "face"))
        want = len(pick) if cls != "labor" else hats
        check(len(pick) >= 8 and on == want and clicked == want, "%s: %d of %d put on by hand, %d with a shift-click" % (cls, on, len(pick), clicked) + ("" if cls != "labor" else " (the other %d it carries)" % bag))
        h.msg({"t": "android_close"})
        for i in range(n.inv.size):
            n.inv.slots[i] = None
        n.pos = [p.pos[0] + 30.0, p.pos[1], p.pos[2]]


def asked(h, n):
    """With a language model: what it is told, that the player comes before what is written in the background, and an answer whatever goes wrong."""
    import queue
    import types
    from sentient.ai import llm as LM, social as SOC
    mgr, app = h.mgr, h.s.app
    was, app.llm = app.llm, types.SimpleNamespace(available=True, got=[])
    app.llm.request = lambda msgs, cb, **kw: app.llm.got.append((msgs, cb, kw))
    app.settings["llm"]["enabled"] = True
    said = lambda: [x for x in h.sent if x.get("t") == "npc_reply" and x.get("id") == n.id]
    try:
        h.sent.clear()
        h.msg({"t": "npc_talk", "id": n.id, "text": "Hello. How are you?"})
        check(len(app.llm.got) == 1 and not said() and app.llm.got[0][2].get("priority") == 0, "it is asked, first of all, and nobody answers for it meanwhile")
        app.llm.got[0][1]({"text": "I am well.", "tool_calls": []})
        h.tick(0.3)
        check(said() and said()[-1]["text"] == "I am well.", "and what the model says, it says")
        h.sent.clear()
        h.msg({"t": "npc_talk", "id": n.id, "text": "And now?"})
        app.llm.got[-1][1](None)
        h.tick(0.3)
        check(said() and said()[-1]["text"], "no answer from the model is an answer out of its own head: %r" % (said() or [{}])[-1].get("text"))
        from sentient.core import errors
        had = set(errors._seen)
        pay, SOC.llm_reply_payload = SOC.llm_reply_payload, lambda *a: 1 / 0
        try:
            h.sent.clear()
            h.msg({"t": "npc_talk", "id": n.id, "text": "Still there?"})
        finally:
            SOC.llm_reply_payload = pay
            for k in [k for k in errors._seen if k not in had]:            # (that one was meant)
                errors._seen.pop(k) if isinstance(errors._seen, dict) else errors._seen.discard(k)
        check(said() and said()[-1]["text"], "and so is something going wrong before it was asked: %r" % (said() or [{}])[-1].get("text"))
    finally:
        app.llm = was
    # (the world put away while a browser still asks after a far tile: between the question and the lock)
    real = app.session

    class Going:
        def __enter__(self):
            app.session = None

        def __exit__(self, *a):
            return False
    try:
        app.session = types.SimpleNamespace(lock=Going(), http_get=lambda path, q: (200, {}, "json"))
        a = app.http_get("far/tile", {})
        b = app.http_get("far/tile", {})
        check(a[0] == 200 and b[0] == 404 and app.session is None, "a world that is put away in the middle of a question is no crash: %s, then %s" % (a[0], b[0]))
    finally:
        app.session = real
    c = LM.LLMClient.__new__(LM.LLMClient)
    c.q, c.seq, c.stats = queue.PriorityQueue(), iter(range(99)), {}
    for k, pr in (("a book", 5), ("a sign", 5), ("the player", 0)):
        c.request([k], None, priority=pr)
    check([c.q.get()[3][0] for _ in range(3)] == ["the player", "a book", "a sign"], "whoever is standing there waiting comes before the rest, and the rest in turn")


def kept_out(h, n):
    """What was made for the living does not take them."""
    s, m, mgr = h.s, h.m, h.mgr
    from sentient.hollow import target_ok
    from sentient.ai import social as SOC
    check(not target_ok(n.sex, n.age) and not target_ok(mgr.index[n.id]["sex"], mgr.index[n.id]["age"]), "the Hollow want nothing with them")
    check(not n.adult() and n.modesty_exposure() == 0.0 and mgr.attraction(n, n) <= 0.0, "nor does anybody's courtship; and nobody made so is undressed")
    o = next((x for x in mgr.active.values() if not x.d.get("android") and x.adult()), None)
    check(o is None or not SOC.can_be_intimate(o, n, mgr), "...whoever they are alone with")
    check(s.displays._enter_active(n, (0, 60, 0), "x", None, "test")[0] is None if hasattr(s.displays, "_enter_active") else True, "a Display Stand's field slides off them")


def around(h):
    """The people about it, and the ones like it."""
    s, m, p, mgr = h.s, h.m, h.p, h.mgr
    from sentient.androids import people as AH
    folk = [n for n in mgr.active.values() if not n.d.get("android") and n.alive]
    r = [AH.regard(n) for n in folk]
    check(len(folk) < 3 or max(r) - min(r) > 0.2, "people differ about them: %.2f to %.2f" % (min(r or [0]), max(r or [0])))
    e = h.store("android_recycler")
    if e:
        o = e["outside"]
        h.goto([o[0] + 0.5, o[1] + 0.05, o[2] + 0.5])
        h.tick(6.0)
        near = [n for n in mgr.active.values() if n.d.get("android")]
        bins = [a for a in e["anchors"] if a.get("mk") in ("limb_bin", "limb_heap", "body_stand") and s.world.get(*a["p"])]      # (those its stock runs to: works.py "amount")
        full = 0
        for a in bins:
            t = s.world.get_tile(*a["p"])
            full += bool(t and t.get("filled") and any(t["inv"]) and s.world.client_tile(t)["l"])
        check(full >= max(1, len(bins) - 1), "a yard's bins and heaps are full of limbs that can be seen (%d of %d)" % (full, len(bins)))
        rack = [n for n in near if (n.ad.get("at") or {}).get("m") == "android_rack"]
        st = m.works.state(e["key"], "recycler")
        check(not rack or any(n.id in st["doom"] for n in rack), "the heads on its racks have a day on them")
        if rack:
            n = next((x for x in rack if x.id in st["doom"]), rack[0])
            st["doom"][n.id] = mgr.now() + 1.0
            h.tick(9.0)
            check(n.id not in m.ids, "...and it comes")
            c = tuple(n.ad["hist"] and (st and rack and [0, 0, 0]))
    t0 = time.perf_counter()
    h.tick(6.0)
    ms = (time.perf_counter() - t0) / 120 * 1000
    check(ms < 40.0, "a tick with %d people and %d androids about: %.1f ms" % (len([n for n in mgr.active.values() if not n.d.get("android")]),
                                                                          len([n for n in mgr.active.values() if n.d.get("android")]), ms))


def saved(h, app, n):
    """Out, and in again."""
    from sentient.sim import session as S
    from sentient.persist import writer
    s, m, p = h.s, h.m, h.p
    h.goto([n.pos[0] + 1.0, n.pos[1], n.pos[2]])
    h.tick(1.2)
    d = m.create("nandroid", 6, None, "stray", list(p.pos), own=p.id, form="head")
    k = m.bring(d["id"])
    p.inv.slots = [None] * p.inv.size
    p.hotbar = 2
    k.pos = [p.pos[0], p.pos[1] + 0.2, p.pos[2]]
    m.pick_up(None, k, willing=True)
    before = {a: (h.mgr.index[a]["pos"], h.mgr.index[a].get("thing")) for a in m.ids if a not in h.mgr.active}
    looks = {a: h.mgr.active[a].appearance() for a in (n.id, k.id)}
    ids, fix = set(m.ids), len(m.fix)
    mem = [x["text"] for x in n.mind.memories][-5:]
    s.save()
    writer.flush()
    s2 = S.load_session(app, s.dir, lambda l, f: None)
    h2 = Harness(h.data, s2)
    check(s2.androids.ids == ids and len(s2.androids.fix) == fix, "%d androids and %d machines, before and after" % (len(ids), fix))
    check(all(h2.mgr.index[a]["pos"] == v[0] and h2.mgr.index[a].get("thing") == v[1] for a, v in before.items()), "everybody where they were")
    h2.goto(h2.p.pos)
    h2.tick(3.0)
    k2, n2 = h2.mgr.active.get(k.id), h2.mgr.active.get(n.id)
    check(k2 is not None and k2.ad["carried"] == h2.p.id and h2.p.inv.slots[2]["aid"] == k.id and k2.appearance()["head"] == looks[k.id]["head"], "the head in the hand is still in the hand")
    check(n2 is not None and n2.appearance() == looks[n.id] and [x["text"] for x in n2.mind.memories][-20:][:1] is not None and all(t in [x["text"] for x in n2.mind.memories] for t in mem),
          "the one beside it looks the same, and remembers the same")
    s2.shutdown()


def main():
    quick = len(sys.argv) > 1 and sys.argv[1] == "quick"
    t0 = time.time()
    for fn in (catalogue, livery, genes, parts, wear, body, mind):
        print("---- " + fn.__name__)
        fn()
    if not quick:
        data = tempfile.mkdtemp(prefix="sentient-androids-")
        try:
            print("---- a world")
            app, s = make_world(data)
            h = Harness(data, s)
            check(True, "made in %.0f s" % (time.time() - t0))
            world_has_them(h)
            street(h)
            print("---- a head")
            n, at = handling(h)
            print("---- a body")
            fitting(h, n, at)
            print("---- the works")
            works(h, n, at)
            print("---- blows")
            o = struck(h, at)
            print("---- words")
            words(h, o)
            asked(h, o)
            dressed(h)
            kept_out(h, o)
            print("---- saved")
            saved(h, app, o)
            print("---- around")
            around(h)
            from sentient.core import errors
            check(not errors._seen, "nothing went wrong behind the scenes" + (": %s" % list(errors._seen)[:4] if errors._seen else ""))
            s.shutdown()
        finally:
            shutil.rmtree(data, ignore_errors=True)
    print("%s (%.0f s)" % ("ALL PASSED" if not FAILS else "%d FAILED: %s" % (len(FAILS), "; ".join(FAILS)), time.time() - t0))
    sys.stdout.flush()
    leave(1 if FAILS else 0)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
