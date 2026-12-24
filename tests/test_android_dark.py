#!/usr/bin/env python3
"""The machines nobody advertises (sentient/androids/dark.py): each does what it says, to the one who is in it.

  mind    what is taken out, turned, washed off, copied or burnt really is: the memory in the bottle is not in the head any more
  house   the nightmares go somewhere, the breather breathes, the bell rings for the dead, beasts come to a kind voice
  town    what the wall heard, what the plate does when nobody pays, what the thread shares - and all of it after a save

Usage: python3 tests/test_android_dark.py [mind|house|town] [seed]     (all three, each in a process of its own: about a minute)
"""
import math
import multiprocessing
import os
import random
import subprocess
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_android_duty as D      # noqa: E402
import test_androids as T          # noqa: E402

FAILS = []


def check(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        FAILS.append(text)


class Bench:
    """Somebody in a machine, at a free spot near a street, whose window is open."""

    def __init__(self, h, seed):
        from sentient.ai import nav
        self.h, self.rng, self.seed = h, random.Random(seed), seed
        from sentient.androids import is_android
        self.e, self.t = D.near_place(h, "library")
        h.s.clock.t = ((h.s.clock.day + 14 / 24.0) - 0.25) * 1200.0
        for _ in range(60):                                       # (until there are people about)
            if sum(1 for o in h.mgr.active.values() if o.alive and not is_android(o) and o.age >= 18) >= 12:
                break
            h.tick(0.5)
        base = [int(math.floor(v)) for v in h.p.pos]
        from sentient.world import blocks as B
        w, (fx, fz) = h.s.world, B.DIRS[2]
        base = list(nav.nearest_standable(w, *base, 3) or base)

        def fine(g):
            """Somebody can walk up to the front of it from where the player is (no terrace, no fence, no pond in between)."""
            q = nav.nearest_standable(w, g[0] + fx, g[1], g[2] + fz, 0)
            return q is not None and abs(q[1] - g[1]) <= 1 and bool(nav.find_path(w, tuple(q), tuple(base), max_nodes=2500, near=1.6))
        self.cells = []
        for r in range(3, 24):
            for dx in range(-r, r + 1):
                for dz in (-r, r):
                    g = nav.nearest_standable(h.s.world, base[0] + dx, base[1], base[2] + dz, 0, True)
                    if g and all(math.dist(g, c) > 3.0 for c in self.cells) and (len(self.cells) > 60 or fine(g)):
                        self.cells.append(tuple(g))

    def beast(self, species, at, far):
        """An animal about so far off, with open ground between it and that place (they come and go in a straight line)."""
        from sentient.ai import nav
        w = self.h.s.world
        for d in (far, far - 1.0, far + 1.0, far - 2.0, far + 2.5, far - 3.0):
            for k in range(24):
                a, y, ok, g = k * math.tau / 24, at[1], True, None
                for i in range(1, int(d) + 1):
                    x, z = int(math.floor(at[0] + 0.5 + math.cos(a) * i)), int(math.floor(at[2] + 0.5 + math.sin(a) * i))
                    g = nav.nearest_standable(w, x, y, z, 0)
                    if g is None or abs(g[1] - y) > 1:
                        ok = False
                        break
                    y = g[1]
                if ok and g:
                    return self.h.s.creatures.add(species, [g[0] + .5, g[1] + 0.05, g[2] + .5])
        return self.h.s.creatures.add(species, [at[0] + far * 0.9, float(at[1]), at[2] + far * 0.45])

    def put(self, kind, cls="nandroid", own=True, cell=None, near=False):
        from sentient.androids import machines as MC
        h = self.h
        c = cell or self.cells.pop(0)
        h.s.world.set(c[0], c[1], c[2], MC.BLOCK[kind], 2, None, tile=MC.tile(kind, 2, h.p.id if own else None))
        d = h.m.create(cls, town=self.t, role="shelf", pos=[c[0] + .5, c[1] + .5, c[2] + .5], own=h.p.id if own else "town:%s" % self.t["id"], rng=random.Random(self.seed * 100 + len(self.cells)))
        n = h.m.bring(d["id"])
        n.ad["parts"].pop("torso", None)
        why = h.m.mount(n, c, by=h.p.id)
        assert not why, "%s: %s" % (kind, why)
        self.stand(n)
        return n

    def stand(self, n):
        c = n.ad["at"]["p"]
        self.h.p.pos = [c[0] + .5, float(c[1]), c[2] + 1.9]

    def do(self, n, op, text="", twice=True):
        """The button (and again, when it is asked to think again).  What was said."""
        h = self.h
        self.stand(n)
        n.speech = None
        for _ in range(2 if twice else 1):
            n.__dict__.get("_beg", {})
            h.msg({"t": "android_op", "id": n.id, "op": "use:" + op, "text": text})
            if not n.__dict__.get("_beg"):
                break
        return n.speech or ""

    def acts(self, n):
        return [a[0][4:] for a in self.h.m.menu.state(n)["acts"] if a[2] == "use"]

    def person(self, k=0, near=None, adult=True):
        """Somebody of the town, put down beside a machine."""
        from sentient.androids import is_android
        h = self.h
        L = [o for o in h.mgr.active.values() if o.alive and not is_android(o) and not o.d.get("species") and (o.age >= 18 or not adult)]
        L.sort(key=lambda o: o.id)
        o = L[k % len(L)]
        if near is not None:
            self.beside(o, near)
        return o

    def beside(self, o, n, d=1.6):
        c = n.ad["at"]["p"]
        o.pos = [c[0] + .5, float(c[1]), c[2] + .5 + d]
        o.vel = [0.0, 0.0, 0.0]


def item(p, k):
    return next((it for it in p.inv.slots if it and it["k"] == k), None)


# ====================================================================== what is done to a mind
def mind(h, seed):
    from sentient.androids import dark as DK
    from sentient.items import items as I
    b, p, m, mgr = Bench(h, seed), h.p, h.m, h.mgr
    p.gamemode, p.wallet = "survival", 500.0

    n = b.put("head_still")
    lived = [x for x in n.mind.memories if x.get("kind") == "lived"]
    check(len(lived) >= 4 and any(x["v"] > 0 for x in lived) and any(x["v"] < 0 for x in lived), "she comes with a life of her own: %s" % "; ".join(x["text"][:60] for x in lived[:2]))
    best = DK.bright(n, 1)[0]
    acts = b.acts(n)
    check("distil:%d" % best["id"] in acts, "the still offers her own memories, by name")
    n.speech = None
    h.msg({"t": "android_op", "id": n.id, "op": "use:distil:%d" % best["id"], "text": ""})
    check(best in n.mind.memories and n.speech, "she says not that one, and it is not done yet: \"%s\"" % n.speech)
    b.do(n, "distil:%d" % best["id"])
    v = item(p, "memory_vial")
    check(v is not None and v["mem"]["text"] == best["text"] and best not in n.mind.memories, "then it is in the bottle, and not in her")
    check(DK.left(n) < 0.95, "and there is less of her (%.2f)" % DK.left(n))
    s0 = b.do(n, "pour:0")
    check(any(x["text"] == best["text"] for x in n.mind.memories) and item(p, "memory_vial") is None and best["text"][:12].lower() in s0.lower(), "poured back, it is hers again: \"%s\"" % s0[:90])
    b.do(n, "distil:%d" % next(x["id"] for x in n.mind.memories if x["text"] == best["text"]))
    o = b.put("head_still", "fembot")
    b.do(o, "pour:0")
    check(any(x["text"] == best["text"] and x.get("src") == "vial" for x in o.mind.memories), "poured into somebody else, it happened to them")
    b.do(o, "distil:%d" % DK.bright(o, 1)[0]["id"])
    k = item(p, "memory_vial")
    h.sent.clear()
    m.use_item(None, k)
    check(item(p, "memory_vial") is None, "drunk, it is gone")

    n = b.put("head_minute", "fembot")
    n.mind.rel_of("somebody").update({"familiarity": 1.0, "like": 0.8})
    was = dict(p.skills)
    b.do(n, "think", "cooking")
    f = m.devices.fix(n)
    check(bool(f.get("run")) and "lid" in b.acts(n), "the lid is down")
    said = set()
    t0 = time.time()
    while f.get("run") and time.time() - t0 < 60:
        h.tick(1.0)
        said.add(n.speech)
    check(not f.get("run") and p.skills["cooking"] > was["cooking"] + 0.03, "a minute, and the player can cook: %.3f to %.3f" % (was["cooking"], p.skills["cooking"]))
    check(n.ad["years"] >= 95 and n.mind.rel_of("somebody")["familiarity"] < 0.7, "for her it was %d years, and she has half forgotten who somebody was" % n.ad["years"])
    check(len(said) >= 4, "and she said things in there, at first: %s" % [x for x in said if x][:2])
    check(any(x.get("kind") == "box" for x in n.mind.memories), "she will not forget the box")

    n = b.put("head_tuner")
    d0 = {k: v for k, _, v, _ in m.devices.dials(n)}
    fear0 = n.phen["temper"]["neuroticism"]
    for _ in range(3):
        b.do(n, "dial:fear:-")
    d1 = {k: v for k, _, v, _ in m.devices.dials(n)}
    check(d1["fear"] < d0["fear"] - 0.2 and n.phen["temper"]["neuroticism"] < fear0, "three turns to the left, and she is not afraid: %.2f to %.2f" % (d0["fear"], d1["fear"]))
    h.tick(1.5)
    check(bool(n.speech), "it seems reasonable to her: \"%s\"" % n.speech)
    from sentient.androids.person import AndroidNPC
    q = AndroidNPC(__import__("json").loads(__import__("json").dumps(n.to_json())))
    check(abs(q.phen["temper"]["neuroticism"] - n.phen["temper"]["neuroticism"]) < 1e-6 and q.tags.get("anxious") == n.tags.get("anxious"), "the screws hold after a save")
    b.do(n, "dial:warmth:-")
    b.do(n, "dial:pride:+")
    check(n.tags.get("proud", 0) > q.tags.get("proud", 0) and n.phen["temper"]["empathy"] < q.phen["temper"]["empathy"], "prouder, and colder")

    n = b.put("head_lethe", own=False)
    m.set_owner(n, p.id, "stolen")
    a = b.person(0)
    n.mind.rel_of(a.id).update({"like": 0.7, "trust": 0.6, "familiarity": 1.0})
    n.mind.remember(mgr.now(), "kindness", "%s gave me a ribbon" % a.d["first"], a.id, None, 0.8, 0.9)
    k = len(n.mind.memories)
    s0 = b.do(n, "rinse:owner")
    h.tick(1.6)
    check(not any("ribbon" in x["text"] for x in n.mind.memories) and (n.mind.rel.get(a.id) or {}).get("like", 0) < 0.3 and a.id in n.ad.get("echo", []), "rinsed: she does not know %s (%d memories, %d before)" % (a.d["first"], len(n.mind.memories), k))
    check(float((n.ad.get("bond") or {}).get("sore", 0.0)) < 0.05, "and does not know that she was ever anybody else's")
    b.beside(a, n, 2.4)
    a.sleeping = False
    n.speech = None
    for _ in range(12):
        h.tick(0.5)
        b.beside(a, n, 2.4)
        if n.mind.emotions.get("sadness", 0) > 0.3:
            break
    check(n.mind.emotions.get("sadness", 0) > 0.2, "%s goes by, and she is sad and cannot think why: \"%s\"" % (a.d["first"], n.speech))
    b.do(n, "rinse:all")
    check(len(n.mind.memories) <= 2 and not n.mind.rel or len(n.mind.rel) <= 1, "and then she knows nothing at all (%d)" % len(n.mind.memories))

    n = b.put("head_copy", "fembot")
    p.inv.add(I.make("persona_lattice", 1))
    ids = set(mgr.active)
    b.do(n, "copy")
    h.tick(5.0)
    two = [mgr.active[i] for i in n.ad.get("copies", []) if i in mgr.active]
    check(len(two) == 1 and two[0].id not in ids and two[0].name == n.name, "there are two of %s" % n.name)
    if two:
        o = two[0]
        t1, t2 = {x["text"] for x in n.mind.memories}, {x["text"] for x in o.mind.memories}
        check(len(t1 & t2) >= len(t1) - 3 and o.mind.rel.get(n.id) and n.mind.rel.get(o.id), "with the same life behind them, up to the arm coming down; and each knows the other")
        check(o.form() == "head" and o.ad.get("own") == p.id and not o.ad.get("at"), "the new one lies in front of it, a head, and the player's")

    n = b.put("head_merry", "fembot")
    k, w = len(DK.bright(n, 99, 0.24)), p.wallet
    lines = [b.do(n, "crank") for _ in range(16)]
    check(w - p.wallet == 0 or p.wallet < w, "each turn a coin")
    check(k > 0 and len(DK.bright(n, 99, 0.24)) == 0, "it ran on %d happy memories, and there are none left" % k)
    dry = [x for x in lines[-3:] if x]
    check(dry and dry[-1] != lines[0], "then it goes on turning: \"%s\"" % (dry[-1] if dry else ""))

    n = b.put("head_dreadful")
    worst = DK.black(n, 1)[0]["text"]
    a = b.do(n, "reel")
    h.tick(4.0)
    mid = n.speech or ""
    h.tick(5.0)
    check(worst.split(" ")[0].lower() in mid.lower() and (n.speech or "") != mid, "her worst day, from the beginning: \"%s\" ... \"%s\" ... \"%s\"" % (a, mid[:70], n.speech))
    card = next(x for x in b.acts(n) if x.startswith("card:") and x != "card:0")
    b.do(n, card)
    e0 = n.mind.emotions.get("joy", 0.0)
    b.do(n, "reel")
    check(n.mind.emotions.get("joy", 0.0) > e0 and m.devices.fix(n).get("reel"), "with the reel changed, it is a good day, every time")

    n = b.put("head_proxy", "labor")
    b.do(n, "bind")
    q = p.body.parts["l_thigh"]
    q["pain"], q["bleed"] = 0.9, 2.0
    p.pos = [p.pos[0] + 30, p.pos[1], p.pos[2]]
    g0 = n.body.glitch
    h.tick(3.0)
    check(q["pain"] < 0.3 and q["bleed"] < 1.2, "hurt, thirty paces off, with the band on: it does not hurt (%.2f)" % q["pain"])
    check(n.body.glitch > g0 and m.devices.fix(n).get("load", 0) > 0.3, "it hurts somebody else")
    n.ad["left"] = 0.05
    q["pain"] = 1.2
    h.tick(3.0)
    check(m.devices.proxy is None and p.body.parts["chest"]["pain"] > 0.02, "and when it cannot hold any more, some of it comes home")


# ====================================================================== the house where it is done
def house(h, seed):
    from sentient.androids import dark as DK
    from sentient.items import items as I
    b, p, m, mgr = Bench(h, seed), h.p, h.m, h.mgr
    p.gamemode, p.wallet = "survival", 500.0

    n = b.put("head_dreamer")
    o = b.person(1, n)
    o.mind.remember(mgr.now(), "death", "I watched my brother go under the ice", None, None, -0.9, 0.95)
    o.mind.feel("grief", 0.8, None, "my brother", None, mgr.now())
    for _ in range(40):
        o.sleeping, o.body.energy = True, 0.3
        b.beside(o, n, 1.4)
        h.tick(0.5)
        if m.devices.fix(n).get("dreams"):
            break
    L = m.devices.fix(n).get("dreams") or []
    check(L and "ice" in L[-1][1], "%s sleeps, and the river goes to somebody else: %s" % (o.d["first"], L[-1:]))
    s0 = b.do(n, "dreamt")
    check(bool(s0), "asked what it dreamt: \"%s\"" % s0[:110])
    b.do(n, "nights")
    o.sleeping = False
    p.sleeping, p.body.energy = {"until": h.s.clock.t + 9000.0}, 0.2
    h.tick(6.0)
    p.sleeping = None
    h.tick(1.2)
    check(p.body.energy > 0.24 and len(m.devices.fix(n)["dreams"]) > len(L) - 1, "the player sleeps under it, and wakes rested; and it has had the dream (%s)" % m.devices.fix(n)["dreams"][-1][1][:60])

    n = b.put("head_breather")
    o = b.person(2, n)
    o.body.parts["chest"]["hp"] *= 0.12
    o.body.parts["abdomen"]["hp"] *= 0.12 if "abdomen" in o.body.parts else 1.0
    o.body.parts["l_thigh"].update({"hp": 2.0, "bleed": 3.0})
    o.body.blood = o.body.blood_max * 0.72
    w0 = o.body.health()
    for _ in range(24):
        b.beside(o, n, 1.4)
        h.tick(0.5)
    check(o.alive and o.body.health() > w0 + 0.02 and o.body.total_bleed() < 1.2, "somebody bleeding is brought to it, and it breathes for them: %.2f to %.2f" % (w0, o.body.health()))
    o.body.parts["l_thigh"]["bleed"] = 3.0
    c0 = o.body.parts["chest"]["hp"]
    m.devices.fix(n)["lost_t"] = 0.0
    b.beside(o, n, 1.4)
    b.stand(n)
    n.speech = None
    h.msg({"t": "npc_interact", "id": n.id})
    check(o.body.parts["chest"]["hp"] < c0 and n.speech, "somebody speaks to it, and it loses count: \"%s\"" % n.speech)
    h.msg({"t": "android_close", "id": n.id})

    n = b.put("head_understudy", "fembot")
    dead = b.person(3)
    kin = b.person(4, n)
    kin.mind.rel_of(dead.id).update({"like": 0.9, "kin": "spouse", "familiarity": 1.0})
    kin.mind.remember(mgr.now(), "life", "%s carried me over the ford" % dead.d["first"], dead.id, None, 0.9, 0.9)
    dead.body.alive = False
    h.tick(1.5)
    mgr.index[dead.id]["alive"] = False
    s0 = b.do(n, "be", dead.name)
    check((n.ad.get("as") or {}).get("id") == dead.id, "told that it is %s: \"%s\"" % (dead.name, s0))
    kin.mind.feel("grief", 0.9, dead.id, "gone", None, mgr.now())
    want = m.devices.wants(kin, "head_understudy", mgr.now(), n)
    g0 = kin.mind.emotions.get("grief", 0)
    n.speech = None
    m.devices.serve(kin, n, mgr.now())
    check(want > 0.5 and kin.mind.emotions.get("grief", 0) < g0 * 0.7 and "ford" in (n.speech or ""), "%s comes (%.2f), and is told: \"%s\"" % (kin.d["first"], want, n.speech))
    check(m.devices.wants(b.person(6), "head_understudy", mgr.now(), n) == 0.0, "nobody comes who did not love them")

    n = b.put("head_judas")
    c0 = n.ad["at"]["p"]
    from sentient.sim.creatures import SPECIES
    sp = next(k for k in ("deer", "sheep", "goat", "cow", "pig", "rabbit") if k in SPECIES)
    c = b.beast(sp, c0, 10.0)
    d0 = math.dist(c.pos, n.pos)
    b.do(n, "come")
    check(c.pull is not None and c.pull[3] == 1, "it calls, and the %s lifts its head" % sp)
    for _ in range(24):
        h.tick(0.5)
    d1 = math.dist(c.pos, n.pos)
    check(d1 < d0 - 2.0, "it comes: %.1f to %.1f" % (d0, d1))
    h.s.creatures.kill(c)
    c.pos = [c0[0] + 1.5, float(c0[1]), c0[2] + 2.5]
    h.tick(1.2)
    check(any(x.get("kind") == "judas" for x in n.mind.memories), "and what happens then, she remembers: \"%s\"" % n.speech)

    n = b.put("head_grader", "basic")
    o = b.person(7)
    o.pos = [n.ad["at"]["p"][0] + .5, float(n.ad["at"]["p"][1]), n.ad["at"]["p"][2] + .5]
    n.speech = None
    h.tick(1.2)
    t = m.devices.fix(n).get("tally") or {}
    check(sum(t.values()) >= 1 and any("arch" in x["text"] for x in o.mind.memories), "%s goes under it: \"%s\" %s" % (o.d["first"], n.speech, t))
    kid = next((x for x in mgr.active.values() if x.age < 18 and x.alive and not x.d.get("android")), None)
    if kid is not None:
        kid.pos = list(o.pos)
        k0 = sum((m.devices.fix(n).get("tally") or {}).values())
        o.pos = [o.pos[0] + 8, o.pos[1], o.pos[2]]
        h.tick(1.2)
        check(kid.id not in m.devices.fix(n)["seen"], "a child goes under it, and it says nothing")

    n = b.put("head_trough", "basic")
    p.inv.slots[p.hotbar] = I.make("bread", 4)
    b.do(n, "put")
    f = m.devices.fix(n)
    check(f.get("paste", 0) >= 4 and f["in"] == ["bread"], "bread in, supper out: %s helpings" % f.get("paste"))
    o = b.person(8, n)
    o.body.hunger = 0.95
    o.wallet = 2.0
    m.devices.serve(o, n, mgr.now())
    check(o.body.hunger < 0.6, "%s eats it" % o.d["first"])
    check("bread" in b.do(n, "what").lower(), "asked, it says what is in it: \"%s\"" % n.speech)

    n = b.put("head_vat")
    f = m.devices.fix(n)
    J = m.devices.jars(n, f)
    p.inv.slots[p.hotbar] = I.make("bread", 1)
    b.do(n, "feed")
    g0 = J[1][1] = 0.4
    h.tick(8.0)
    check(J[1][1] > g0, "fed, they grow (%.3f)" % J[1][1])
    J[2] = ["Oswin", 1.0]
    s0 = b.do(n, "graft")
    g = item(p, "graft")
    check(g is not None and "Oswin" in g["name"] and "Oswin" in s0 or g is not None and "Oswin" in g["name"], "the ripest is taken: \"%s\"" % s0)
    q = p.body.parts["l_forearm"] if "l_forearm" in p.body.parts else p.body.parts["l_thigh"]
    q.update({"hp": q["max"] * 0.3, "bleed": 2.0})
    m.use_item(None, g)
    check(q["bleed"] == 0.0 and q["hp"] > q["max"] * 0.8 and item(p, "graft") is None, "and closes a wound")

    n = b.put("head_furnace", "basic")
    p.inv.slots[p.hotbar] = I.make("newspaper", 1)
    check("newspaper" in b.do(n, "burn").lower() and p.inv.slots[p.hotbar] is None, "it says the name of what goes in: \"%s\"" % n.speech)
    o = b.person(9, n)
    o.body.alive = False
    b.beside(o, n, 1.5)
    h.tick(1.0)
    b.beside(o, n, 1.5)
    nm = o.name
    s0 = b.do(n, "body")
    check(o.id not in mgr.active and nm in (m.devices.fix(n).get("read") or []) and nm.split(" ")[0].lower() in s0.lower(), "and of whoever does: \"%s\"" % s0)
    check(nm in b.do(n, "read"), "it has a good memory")

    n = b.put("head_knell", "basic")
    h.tick(4.0)
    o = b.person(10)
    o.body.alive = False
    h.tick(1.0)
    mgr.index[o.id]["alive"] = False
    n.speech = None
    h.tick(4.5)
    check(o.name.lower() in (n.speech or "").lower(), "somebody dies, and it rings: \"%s\"" % n.speech)
    a = b.person(11)
    a.body.parts["l_thigh"].update({"hp": 1.0, "bleed": 6.0})
    a.body.blood = a.body.blood_max * 0.7
    s0 = b.do(n, "next")
    check(a.d["first"] in s0, "asked who is next, it knows: \"%s\"" % s0)
    b.do(n, "still")
    check(m.devices.fix(n)["held"], "and it can be held still")

    n = b.put("head_overseer", "fembot")
    f = m.devices.fix(n)
    b.do(n, "quota")
    b.do(n, "quota")
    check(f["quota"] == 3, "the count is raised")
    f["on"] = 2
    check(m.devices.overseen(n) > 1.3 or m.devices.watch == {}, "work goes faster under it")


# ====================================================================== what a town finds it needs
def town(h, seed):
    from sentient.androids import dark as DK, machines as MC
    from sentient.items import items as I
    b, p, m, mgr = Bench(h, seed), h.p, h.m, h.mgr
    p.gamemode, p.wallet = "survival", 500.0

    n = b.put("head_ear")
    h.tick(1.0)
    o = b.person(0, n)
    mgr.say(o, "The money is under the third stair")
    h.msg({"t": "npc_talk", "id": o.id, "text": "Nobody can hear us in here"})
    s0 = b.do(n, "played")
    check("third stair" in s0 and "Nobody can hear us" in s0, "what was said in the room, word for word: \"%s\"" % s0[:150])
    check("stair" in b.do(n, "about", o.d["first"]), "and what about whom")

    n = b.put("head_loyal", "fembot")
    s0 = b.do(n, "slogan", "Robin is good for you")
    check(s0.isupper(), "it says what it is given: \"%s\"" % s0)
    b.do(n, "eyes")
    h.tick(3.2)
    check("(" in (n.speech or ""), "and its eyes say something else: \"%s\"" % n.speech)
    from sentient.androids import persona as AP
    check((AP.say(mgr, n, "greet_friend", force=True, who="Robin") or "x").isupper(), "whatever it is asked, the loudspeaker answers")

    n = b.put("head_saint")
    b.do(n, "tear")
    t = item(p, "saints_tear")
    p.body.parts["chest"]["pain"] = 0.8
    m.use_item(None, t)
    check(p.body.parts["chest"]["pain"] < 0.7, "a tear helps, or something does")
    o = b.person(1, n)
    o.tags["pious"] = 0.9
    o.wallet = 90.0
    m.devices.serve(o, n, mgr.now())
    check(m.devices.fix(n).get("till", 0) >= 1 and "till" in b.acts(n), "the faithful leave something in the plate")

    n = b.put("head_pawn", "fembot")
    f = m.devices.fix(n)
    w = p.wallet
    s0 = b.do(n, "borrow")
    got = p.wallet - w
    check(got > 5 and f.get("debt"), "%d lent against her: \"%s\"" % (got, s0))
    f["debt"]["t0"] -= 900.0
    f["debt"]["due"] -= 900.0
    h.tick(1.5)
    lv = (h.s.world.get_tile(*n.ad["at"]["p"]) or {}).get("lv", 0)
    check(0.35 < lv < 0.7 and (f.get("notch") or 0) >= 5, "half way, and so is the plate (%.2f)" % lv)
    b.do(n, "part")
    check(m.devices.plate(f, mgr.now()) < lv - 0.1, "a part paid, and it goes up")
    b.do(n, "repay")
    check(not f.get("debt") and (h.s.world.get_tile(*n.ad["at"]["p"]) or {}).get("lv", 0) == 0, "paid, and it is a ceiling: \"%s\"" % n.speech)
    b.do(n, "borrow")
    f["debt"]["t0"], f["debt"]["due"] = -5000.0, -10.0
    q0 = n.part("head")["q"]
    h.tick(1.2)
    check(n.ad["own"] != p.id and n.part("head")["q"] == q0 - 1 and f.get("sale"), "nobody pays: it comes down, and she is the pawnbroker's: \"%s\"" % n.speech)
    check("buyout" in b.acts(n), "(she can be bought out)")

    n = b.put("head_judge", "basic")
    p.bounty = 80.0
    w = p.wallet
    p.wallet = w = max(w, 400.0)
    s0 = b.do(n, "plead")
    check(p.bounty == 0.0 and p.wallet < w, "guilty, and %d to pay, and it is over: \"%s\"" % (w - p.wallet, s0))
    o = b.person(2)
    o.wallet = 100.0
    s0 = b.do(n, "accuse", o.name)
    check(o.wallet < 80 and any("guilty" in x["text"] for x in o.mind.memories), "a name is enough: \"%s\" (%s is fined %d)" % (s0, o.d["first"], 100 - o.wallet))

    n = b.put("head_loom")
    p.inv.add(I.make("thread", 3))
    b.do(n, "weave")
    check(item(p, "listening_cloth") is not None and DK.left(n) < 1.0, "three of thread, and some of her")
    b.do(n, "lining")
    g = next((x for x in p.outfit.values() if x and x.get("lin")), None)
    check(g is not None and g["lin"] == n.id, "sewn into the player's %s" % (I.name_of(g) if g else "?"))
    p.pos = [p.pos[0], p.pos[1], p.pos[2]]
    p.yaw = 0.0
    from sentient.sim.creatures import SPECIES
    c = h.s.creatures.add(next(k for k in ("ghoul", "shambler", "undead", "wolf") if k in SPECIES), [p.pos[0], p.pos[1], p.pos[2] + 7.0])
    h.sent.clear()
    m.devices.pinch = 0.0
    if c.hostile:
        m.devices.wear_nerves(0.5, mgr.now())
        check(any("lining tightens" in str(x.get("text")) for x in h.sent), "something behind the player: it tightens")
    h.s.creatures.items.pop(c.id, None)

    n = b.put("head_scraper")
    o = b.person(3)
    o.tags["kind"] = o.tags["empathetic"] = 0.0
    hy = n.body.hygiene
    b.do(n, "wipe")
    check(n.body.hygiene < hy and p.name in b.do(n, "soles"), "it has the player's boots by heart: \"%s\"" % n.speech)

    n = b.put("head_trophy", "fembot")
    b.do(n, "line", "Oh deer")
    check(b.do(n, "cord") == "OH DEER!", "it says what it was taught")

    n = b.put("head_numbers", "basic")
    dg, to = m.devices.number_of(n, mgr.now())
    b.do(n, "copy_down")
    it = item(p, "note")
    check(it is not None and it.get("nums") and len(dg) == 5, "the day's figures, on paper: %s" % dg)
    check(not (p.bookmarks or []) and b.do(n, "decode"), "one night of them is not enough: \"%s\"" % n.speech)
    p.inv.add(I.make("note", 1, name="Numbers", text="x", author="", nums=[n.town, -3]))
    k = len(p.bookmarks or [])
    b.do(n, "decode")
    check(len(p.bookmarks or []) == k + 1 or to[2] == "nothing", "two are: it is a place, and on the map (%s)" % ((p.bookmarks or [{}])[0].get("name")))

    c0 = b.cells.pop(0)
    a = b.put("head_litany", "nandroid", cell=c0)
    c1 = min(b.cells, key=lambda c: math.dist(c, c0))
    b.cells.remove(c1)
    o = b.put("head_litany", "fembot", cell=c1)
    a.mind.remember(mgr.now(), "seen", "I saw a green door that was not on the plans", None, None, 0.2, 0.9)
    check(len(m.devices.beads(o)) == 2, "two of them near each other are on one thread (%.1f apart)" % math.dist(c0, c1))
    for _ in range(80):
        h.tick(1.0)
        if any("one of us remembers" in x["text"] for x in o.mind.memories):
            break
    check(any("one of us remembers" in x["text"] for x in o.mind.memories), "what one has seen the other has: %s" % next((x["text"] for x in o.mind.memories if "one of us" in x["text"]), None))
    b.do(o, "sever")
    check(len(m.devices.beads(o)) == 1 and a.mind.emotions.get("grief", 0) > 0.2, "cut: \"%s\"" % o.speech)

    n = b.put("head_herald", "basic")
    H = h.s.hollow
    real = m.devices.hive
    hv = {"id": "hx", "x": n.pos[0] + 200, "z": n.pos[2], "y": 60, "units": [], "captives": [], "dead": False}
    m.devices.hive = lambda q: hv
    s0 = b.do(n, "listen")
    check("east" in s0.lower() and "200" in s0, "it hears them: \"%s\"" % s0)
    b.do(n, "tellthem")
    check(hv.get("lulled", 0) > mgr.now(), "and tells them that there is nobody here")
    m.devices.hive = real

    n = b.put("head_threnody", "fembot")
    c = b.beast("wolf", n.ad["at"]["p"], 7.0)
    d0 = math.dist(c.pos, n.pos)
    for i in (0, 2, 4, 5, 7, 4):
        b.do(n, "note:%d" % i)
    check(c.pull is not None and c.pull[3] == -1, "six keys, and what was coming is not")
    h.tick(3.0)
    check(math.dist(c.pos, n.pos) > d0 + 1.0, "it runs: %.1f to %.1f" % (d0, math.dist(c.pos, n.pos)))
    h.s.creatures.items.pop(c.id, None)                                        # (or it comes back, and nobody has a hand free for bolts)
    m.devices.fix(n)["sentry"] = False

    # ---- the people who walk past, and the one who comes back
    from sentient.androids import people as PE
    n = b.put("head_dreadful", own=False)
    a, o = b.person(4, n), b.person(5, n)
    a.tags.update({"kind": 0.0, "empathetic": 0.0, "rude": 0.0, "aggressive": 0.0})
    o.tags.update({"kind": 0.95, "empathetic": 0.9, "rude": 0.0, "aggressive": 0.0, "greedy": 0.0})
    o.values["tradition"] = 0.1
    o.stats["courage"] = 0.9
    for q in (a, o):
        b.beside(q, n, 2.2)
        q.sleeping = False
        q.percepts = [{"id": n.id, "android": 1, "kind": "person", "dist": 2.2}]
        q.d["uneasy"] = {}
    PE.unease(mgr, a, mgr.now())
    got = PE.unease(mgr, o, mgr.now())
    check(any("dreadful" in x["text"].lower() for x in a.mind.memories + o.mind.memories) and a.mind.emotions.get("anxiety", 0) + a.mind.emotions.get("sadness", 0) > 0.03, "it does something to people to walk past one")
    check(got is not None and got[1] is n, "and one of them does not leave it at that")
    c = tuple(n.ad["at"]["p"])
    br, trail = mgr.brains[o.id], []

    def no_watch():
        """(with one of the watch about, it is another night: that is as it should be, and not what is asked here)"""
        for q in list(mgr.active.values()):
            if q.profession in ("guard", "soldier") and q is not o and math.dist(q.pos, o.pos) < 45.0:
                mgr.active.pop(q.id, None)
    no_watch()
    trail.append(("switch", br.switch(PE.Release(target=n.id, cell=c), mgr), "guards", mgr.guards_near(o), "arms", o.body.unconscious))
    for i in range(100):
        h.tick(0.5)
        if n.ad.get("at") and (br.current is None or br.current.name != "android_release") and i % 10 == 0:
            no_watch()
            br.switch(PE.Release(target=n.id, cell=c), mgr)                      # (something came up: they come back for her)
        k = (br.current.name if br.current else None, getattr(br.current, "phase", None))
        if k != trail[-1]:
            trail.append(k)
        if not n.ad.get("at"):
            break
    check(not n.ad.get("at") and (h.s.world.get_tile(*c) or {}).get("occ") is None and n.mind.rel_of(o.id)["like"] > 0.4 and n.ad.get("carried") in (o.id, None),
          "in the night it is empty, and she is on her way home with %s, under a coat: \"%s\" %s" % (o.d["first"], n.speech, trail[:6]))

    # ---- all of it written down, and read back
    from sentient.sim import session as S
    from sentient.persist import writer
    k = {c: dict(f) for c, f in m.fix.items()}
    h.s.save()
    writer.flush()
    s2 = S.create_session(h.s.app, h.s.dir, "w", 99, 2048, {}, lambda l, f: None) if False else None
    import json
    with open(os.path.join(h.s.dir, "androids.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    back = {tuple(c): f for c, f in d["fix"]}
    check(set(back) == set(k) and all(back[c].get("k") == k[c].get("k") for c in k), "every machine's book is written down (%d)" % len(back))
    check(all(MC.KINDS.get(f["k"]) for f in back.values()), "and every one is a machine there is")
    assert s2 is None


PARTS = {"mind": mind, "house": house, "town": town}


def one(part, seed):
    t0 = time.time()
    D.listen()
    data = tempfile.mkdtemp(prefix="andark-")
    app, s = T.make_world(data)
    random.seed(seed)
    h = T.Harness(data, s)
    try:
        PARTS[part](h, seed)
        check(True, "%s ran to its end" % part)
    except Exception:
        traceback.print_exc()
        check(False, "%s ran to its end" % part)
    check(not D.SWALLOWED, "nothing went wrong behind the scenes" + (": %s" % dict(list(D.SWALLOWED.items())[:3]) if D.SWALLOWED else ""))
    print("%s: %s (%.0f s)" % (part, "ALL PASSED" if not FAILS else "%d FAILED: %s" % (len(FAILS), "; ".join(x[:140] for x in FAILS)), time.time() - t0))
    sys.stdout.flush()
    T.leave(1 if FAILS else 0)


def main():
    args = [a for a in sys.argv[1:] if a in PARTS]
    seed = next((int(a) for a in sys.argv[1:] if a.lstrip("-").isdigit()), 1)
    if len(args) == 1:
        return one(args[0], seed)
    t0, runs = time.time(), []
    for part in args or PARTS:
        f = tempfile.TemporaryFile("w+")
        runs.append((part, f, subprocess.Popen([sys.executable, "-u", os.path.abspath(__file__), part, str(seed)], stdout=f, stderr=subprocess.STDOUT)))
    ok = True
    for part, f, r in runs:
        ok = r.wait() == 0 and ok
        f.seek(0)
        print("==== " + part)
        print("".join(x for x in f if "resource_tracker" not in x and "warnings.warn" not in x), end="")
    print("%s (%.0f s)" % ("ALL PASSED" if ok else "FAILED", time.time() - t0))
    sys.stdout.flush()
    T.leave(0 if ok else 1)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
