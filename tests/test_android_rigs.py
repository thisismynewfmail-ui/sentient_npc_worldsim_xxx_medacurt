#!/usr/bin/env python3
"""What one carries with somebody's head in it (sentient/androids/rigs.py, rig_folk.py): not a block among them, and each does something.

  belt    into it and out of it; lantern, staff, pack frame, horn, dowsing fork, kite, reckoner
  dark    censer, whisperer, hostage shield, drip, man-trap (which will not close on a child), puppet
  folk    other people who have one: who, why, what it does for them, what they say to it; taking it off them; all of it after a save

Usage: python3 tests/test_android_rigs.py [belt|dark|folk] [seed]     (all three, each in a process of its own: under a minute)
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
import test_android_errands as E   # noqa: E402
import test_androids as T          # noqa: E402

FAILS = []


def check(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        FAILS.append(text)


class Belt(E.Field):
    """The meadow, and the player with things about them."""
    FOLK = 20

    def head(self, cls="nandroid", mdl=3, dx=1, dz=0, own=True):
        h, c = self.h, self.cell(dx, dz)
        d = h.m.create(cls, mdl, town=self.t, role="maid", pos=[c[0] + .5, float(c[1]), c[2] + .5], own=h.p.id if own else "town:%s" % self.t["id"], rng=random.Random(7 + mdl), form="head")
        n = h.m.bring(d["id"])
        n.body.charge, n.body.coolant = 1.0, 1.0
        n.pos = [c[0] + .5, float(c[1]), c[2] + .5]
        if own:
            n.ad["bond"] = {"to": h.p.id, "how": "bought", "from": None, "fromw": "a shop", "t": h.mgr.now(), "sore": 0.0, "used": 0.3, "life": 0.0}
        return n

    def op(self, n, op):
        """A button in its window.  What it said."""
        h = self.h
        n.speech = None
        h.msg({"t": "npc_interact", "id": n.id})
        h.msg({"t": "android_op", "id": n.id, "op": op})
        said = n.speech or ""
        h.msg({"t": "android_close"})
        return said

    def rig(self, k, cls="nandroid", mdl=3, hold=True):
        """A head in one of them, in the player's hand."""
        from sentient.items import items as I
        p = self.h.p
        for i in range(9):
            p.inv.slots[i] = None
        n = self.head(cls, mdl)
        p.inv.add(I.make("rig_" + k, 1))
        said = self.op(n, "rig:" + k)
        if n.ad.get("rig") != k:
            check(False, "it goes into the %s" % k)
        if hold:
            p.hotbar = next((i for i in range(9) if p.inv.slots[i] is None), 0)
            self.h.m.pick_up(None, n, willing=True)
            self.h.tick(0.7)
        n._said_in = said
        return n

    def acts(self, n):
        return [a[0] for a in self.h.m.rigs.acts(n)]

    def look_at(self, pos):
        p = self.h.p
        p.yaw = math.atan2(-(pos[0] - p.pos[0]), -(pos[2] - p.pos[2]))

    def beast(self, sp, dx, dz):
        c = self.cell(dx, dz)
        b = self.h.s.creatures.add(sp, [c[0] + .5, float(c[1]), c[2] + .5])
        return b

    def drop(self, *ns):
        for n in ns:
            n.body.unconscious = True
            n.ad["off"] = True
        for i in range(9):
            self.h.p.inv.slots[i] = None


def spec(s, hostile=True):
    from sentient.world import fauna as FA
    want = "rad_hound" if hostile else "deer"
    assert want in FA.SPECIES
    return want


def belt(h, seed):
    from sentient.items import items as I
    from sentient.androids import rigs as R, station as ST
    f = Belt(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world
    for o in mgr.active.values():
        o.d["rigged"] = 1                                    # (nobody else has one: that is the folk part)

    # ---- in, and out
    n = f.head()
    check(f.acts(n) == [], "with nothing in the bag it cannot be made into anything")
    p.inv.add(I.make("rig_shield", 1))
    p.inv.add(I.make("rig_lantern", 1))
    a = {x[0]: x[4] for x in m.rigs.acts(n)}
    check(set(a) == {"rig:shield", "rig:lantern"} and a["rig:shield"] < a["rig:lantern"], "it says beforehand which it would mind more: %s" % a)
    w0 = m.item_of(n)["value"]
    said = f.op(n, "rig:lantern")
    check(n.ad.get("rig") == "lantern" and not p.inv.count("rig_lantern") and said, "into the lantern: \"%s\"" % said)
    it = m.item_of(n)
    check(it.get("rig") == "lantern" and "lantern" in it["name"] and it["value"] > w0, "what is in the bag then: %s, worth %s" % (it["name"], it["value"]))
    st = m.menu.state(n)
    check(st["rig"]["k"] == "lantern" and st["rig"]["feel"][2] and "lantern" in st["activity"], "its window knows: %s" % st["rig"])
    check("lantern" in mgr.name_of(n.id) or "lantern" in " ".join(x["text"] for x in n.mind.memories[-6:]), "and it remembers being made one: \"%s\"" % n.mind.memories[-1]["text"])
    from sentient.androids import persona as AP
    check("storm lantern" in AP.prompt(n, mgr, "Robin", p.id), "a language model speaking for it is told what it is")
    t = m.fit(n, "torso", {"c": "nandroid", "m": 1, "s": "torso", "q": 4, "g": "777777700000", "u": "AA-1", "y": 1990, "on": {}})
    check("out of the" in t, "no body goes under it while it is in there: \"%s\"" % t)
    n.vel = [3.0, 0.0, 0.0]
    x0 = n.pos[0]
    h.tick(1.0)
    check(n.tilt == [0.0, 0.0] and n.pos[0] - x0 < 1.6, "it does not roll: %.2f m" % (n.pos[0] - x0))
    said = f.op(n, "unrig")
    check(n.ad.get("rig") is None and p.inv.count("rig_lantern") == 1 and said, "and out of it: \"%s\"" % said)
    vain = ST.felt(f.head("nandroid", 3), "r:shield")[0], ST.felt(f.head("labor", 2), "r:shield")[0]
    check(vain[0] < vain[1] - 0.1, "a maid minds being a shield more than a labour robot does: %.2f, %.2f" % vain)

    # ---- the lantern
    f.hour(23.0)
    n = f.rig("lantern")
    check(n.ad.get("carried") == p.id and not n.ad.get("dark"), "in the hand it burns")
    see = lambda: any(x["id"] == n.id for x in mgr.snapshots(list(p.pos)))
    o = f.person(0, 1, 2)
    o.yaw = math.atan2(-(p.pos[0] - o.pos[0]), -(p.pos[2] - o.pos[2]))
    eye = lambda: (mgr._perceive(o, mgr.now()), any(q.get("id") == n.id for q in o.percepts))[1]
    f.still(o)
    out = see() and any(eye() for _ in range(6))
    k = p.hotbar
    p.hotbar = (k + 3) % 9
    h.tick(1.0)
    check(out and m.rigs.at_work("lantern") is None and n.ad.get("dark") and not see() and not any(eye() for _ in range(3)), "in any other pocket it is in the bag: it does nothing, nobody is shown it, and nobody sees it")
    p.hotbar = k
    h.tick(1.0)
    check(m.rigs.at_work("lantern") is n and not n.ad.get("dark") and see(), "and out again it is a lantern")
    b = f.beast(spec(s), 9, 0)
    got = f.until(lambda: "hound" in (n.speech or "").lower(), 6, 0.25)
    check(got is not None, "it sees what is out there: \"%s\"" % n.speech)
    s.creatures.kill(b, None)
    said = f.op(n, "rigdo:hood")
    check(n.ad.get("hood") and m.item_of(n)["rs"].get("hood") and said, "shuttered: \"%s\"" % said)
    f.drop(n)
    f.hour(11.0)

    # ---- the staff
    n = f.rig("staff", "fembot", 5)
    o = f.person(0, 0, -5)
    f.still(o)
    o.mind.adjust(p.id, like=0.5, familiarity=0.5)
    f.look_at(o.pos)
    got = f.until(lambda: o.d["first"] in (n.speech or ""), 6, 0.25)
    check(got is not None and ("fond" in n.speech or "good deal" in n.speech), "the staff says who that is and what they think of you: \"%s\"" % n.speech)
    said = [f.op(n, "rigdo:where:" + k) for k in ("clinic", "store", "town")]
    check(all(said) and any(ch.isdigit() for ch in "".join(said)), "and the way: %s" % said)
    f.drop(n)

    # ---- the frame on the back
    n = f.rig("frame", "basic", 4)
    p.yaw = 0.0                                                 # (looking north: -z)
    b = f.beast(spec(s), 0, 8)
    got = f.until(lambda: "ehind" in (n.speech or "") or "BEHIND" in (n.speech or "") or "Rear" in (n.speech or ""), 6, 0.25)
    check(got is not None, "it sees what comes up behind: \"%s\"" % n.speech)
    s.creatures.kill(b, None)
    body0 = n.part("head")["hp"], n.part("head")["q"]
    k = m.rigs.cover({"id": None, "pos": [p.pos[0], p.pos[1], p.pos[2] + 2.0]}, "chest")
    k2 = m.rigs.cover({"id": None, "pos": [p.pos[0], p.pos[1], p.pos[2] - 2.0]}, "chest")
    check(0.2 < k < 0.4 and k2 == 0.0 and (n.part("head")["hp"], n.part("head")["q"]) != body0, "some of a blow from behind lands on it: %.2f of it, and none from in front" % k)
    o = f.person(1, 0, 6)
    for i in range(40):                                         # (twenty seconds of walking down a street, them six paces behind)
        p.vel, o.vel, o.pos = [0.0, 0.0, -1.6], [0.0, 0.0, -1.6], [p.pos[0], p.pos[1], p.pos[2] + 6.0]
        m.rigs._do("frame", n, p.pos, 0.5, mgr.now() + i * 0.5, True)
        if o.d["first"] in (n.speech or ""):
            break
    check(o.d["first"] in (n.speech or ""), "and who has been there since the last street: \"%s\"" % n.speech)
    p.vel = [0.0, 0.0, 0.0]
    f.drop(n)
    f.stand(o, 12, 12)

    # ---- the horn
    n = f.rig("horn", "fembot", 11)
    far = f.person(2, 0, 16)
    f.still(far)
    mgr.noises.clear()
    h.msg({"t": "chat", "text": "Is anybody there?"})
    lv = max([q[1] for q in mgr.noises if isinstance(q, (list, tuple)) and len(q) > 1 and isinstance(q[1], (int, float))] or [q.get("level", 0) if isinstance(q, dict) else 0 for q in mgr.noises] or [0])
    check(m.rigs.loud() > 3.0 and mgr.noises, "what is said into it carries (%s)" % (mgr.noises[-1],))
    a, b = f.person(3, 4, -4), f.person(4, 5, -4)
    for q in (a, b):
        q.combat = True
        q.mind.feel("anger", 0.9, None, "him", None, mgr.now())
    random.seed(3)
    said = f.op(n, "rigdo:order")
    check(said and (not a.combat or not b.combat) and a.mind.emotions["anger"] < 0.6, "somebody shouting stop stops some of it: \"%s\"" % said)
    a.combat = b.combat = False
    f.drop(n)

    # ---- the fork
    ore = next(bid for bid in __import__("sentient.androids.errand", fromlist=["x"]).ORES if f.B.BLOCKS[bid]["name"].startswith("iron"))
    c = f.cell(6, 0, -6)
    w.set(c[0], c[1], c[2], ore, 0, None)
    n = f.rig("fork", "labor", 2)
    n.ad["seek"] = "coal"
    f.op(n, "rigdo:seek")
    check(n.ad["seek"] == "iron", "it is tuned to one thing after another")
    got = f.until(lambda: (n.__dict__.get("_fork") or {}).get("best"), 14, 0.5)
    best = (n.__dict__.get("_fork") or {}).get("best")
    f.until(lambda: "ron" in (n.speech or "") or "Here" in (n.speech or ""), 14, 0.5)
    check(got is not None and best[0] <= math.dist(c, p.pos) + 1.5, "it hears iron through the ground at %.1f paces: \"%s\"" % (best[0] if best else -1, n.speech))
    check(any(x.get("a") == "ping" for x in h.sent[-900:]), "and hums, faster the nearer")
    f.drop(n)

    # ---- the kite
    n = f.rig("kite", "nandroid", 7)
    real = s.weather.sample
    s.weather.sample = lambda x, z, *a_, **k_: dict(real(x, z, *a_, **k_), wind=[0.2, 0.1])
    said = f.op(n, "rigdo:up")
    check(not n.ad.get("up") and "ind" in said, "without wind it stays down: \"%s\"" % said)
    s.weather.sample = lambda x, z, *a_, **k_: dict(real(x, z, *a_, **k_), wind=[4.0, 1.0])
    said = f.op(n, "rigdo:up")
    check(n.ad.get("up") and m.item_of(n)["rs"].get("up"), "with it, up it goes: \"%s\"" % said)
    n.speech = None
    f.until(lambda: any(ch.isdigit() for ch in (n.speech or "")) or "grass" in (n.speech or ""), 8, 0.25)
    check(any(ch.isdigit() for ch in (n.speech or "")) or "grass" in (n.speech or ""), "and says what it saw: \"%s\"" % n.speech)
    h.tick(14.0)
    check(not n.ad.get("up"), "and comes down again")
    s.weather.sample = real
    f.drop(n)

    # ---- the reckoner
    n = f.rig("ledger", "basic", 9)
    key = next(k for k, e in s.townreg.by_key.items() if e.get("store") and s.economy.store(k) and s.economy.store(k)["inv"]) if hasattr(s, "economy") else None
    check(key is not None, "there is a shop to try it in")
    with_ = s.economy.store_view(key)["items"][0]["price"]
    r0 = s.economy.store_view(key)["sell_rate"]
    m.rigs.belt = {}
    without = s.economy.store_view(key)["items"][0]["price"]
    r1 = s.economy.store_view(key)["sell_rate"]
    check(with_ < without and r0 > r1, "with it things cost %.2f instead of %.2f, and fetch %.2f of their price instead of %.2f" % (with_, without, r0, r1))
    h.tick(0.6)
    p.inv.add(I.make("gold_ingot", 3))
    said = f.op(n, "rigdo:count")
    check("¤" in said, "it counts what one has: \"%s\"" % said)
    p.wallet = 5000.0
    n.speech = None
    ok, text = s.economy.player_buy(key, 0, 1)
    check(ok, "and it has a word to say at the till: \"%s\" (%s)" % (n.speech, text))
    f.drop(n)


def dark(h, seed):
    from sentient.items import items as I
    f = Belt(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world
    for o in mgr.active.values():
        o.d["rigged"] = 1

    # ---- the censer
    n = f.rig("censer", "nandroid", 12)
    a = f.person(0, 2, -2)
    f.still(a)
    a.mind.feel("anger", 0.9, None, "the queue", None, mgr.now())
    h.tick(1.0)
    b = f.beast(spec(s, hostile=False), 5, 0)
    a0, d0 = a.mind.emotions["anger"], math.dist(b.pos, p.pos)
    said = f.op(n, "rigdo:smoke")
    f.until(lambda: False, 9, 0.5)
    check(said and a.mind.emotions["anger"] < a0 * 0.45, "the smoke takes it out of them: %.2f, then %.2f" % (a0, a.mind.emotions["anger"]))
    check(math.dist(b.pos, p.pos) > d0, "and beasts keep off it: %.1f m, then %.1f" % (d0, math.dist(b.pos, p.pos)))
    s.creatures.kill(b, None)
    f.drop(n)

    # ---- on the shoulder
    n = f.rig("whisper", "fembot", 2)
    o = f.person(1, 0, -3)
    f.still(o)
    o.mind.thoughts.clear()
    o.mind.think(mgr.now(), "I never paid for that coat and nobody has noticed.")
    f.look_at(o.pos)
    n.speech, heard = None, []
    for _ in range(60):
        f.op(n, "rigdo:hear")
        heard.append(n.speech or "")
        if "coat" in heard[-1]:
            break
        o.mind.thoughts.clear()
        o.mind.think(mgr.now(), "I never paid for that coat and nobody has noticed.")
        h.tick(0.1)
    check("coat" in heard[-1], "it knows what they are really thinking: \"%s\"" % heard[-1])
    e0 = p.body.energy
    p.sleeping = {"until": s.clock.t + 50.0, "pos": [int(v) for v in p.pos]}
    h.tick(1.0)
    check(p.body.energy < e0 - 0.1, "and it talks all night")
    p.sleeping = False
    h.tick(1.0)
    check(n.speech, "which it is sorry for, or not: \"%s\"" % n.speech)
    f.drop(n)

    # ---- held up in front
    n = f.rig("shield", "nandroid", 4)
    p.yaw = 0.0
    q0 = n.part("head")["hp"], n.part("head")["q"]
    like0 = n.mind.rel_of(p.id)["like"]
    k = m.rigs.cover({"id": a.id, "pos": [p.pos[0], p.pos[1], p.pos[2] - 1.5]}, "chest")
    check(k > 0.55 and (n.part("head")["hp"], n.part("head")["q"]) != q0, "a blow from in front lands on somebody else's face: %.2f of it" % k)
    check(n.mind.rel_of(p.id)["like"] < like0 or any("held me up" in x["text"] for x in n.mind.memories[-5:]), "who does not forget it: \"%s\"" % n.mind.memories[-1]["text"])
    from sentient.ai import combat as CB
    hurt = []
    for up in (True, False):
        m.rigs.belt = {"shield": n} if up else {}
        tot = 0.0
        for i in range(40):
            p.body.blood = p.body.blood_max
            t = mgr.combatant(p.id)
            t["outfit"] = {}
            r = CB.resolve(dict(mgr.combatant(a.id), pos=[p.pos[0], p.pos[1], p.pos[2] - 1.2], held={"k": "club", "n": 1}), t, rng=random.Random(i), distance=1.2)
            tot += float((r or {}).get("dmg") or 0.0) * (1.0 - float((r or {}).get("armor") or 0.0)) if r else 0.0
        hurt.append(tot)
        for x in p.body.parts.values():
            x["hp"], x["pain"], x["bleed"] = x.get("max", x["hp"]), 0.0, 0.0
        p.body.blood = p.body.blood_max
    print("     forty blows with a club: %.0f with it held up, %.0f without" % tuple(hurt))
    n.part("head").update(hp=1.0, q=4)
    n.body.unconscious = False
    h.tick(0.6)
    kind = f.person(2, 0, -2)
    kind.tags.update({"kind": 1.0, "empathetic": 1.0, "aggressive": 0.0})
    hard = f.person(3, 1, -2)
    hard.tags.update({"kind": 0.0, "empathetic": 0.0, "aggressive": 1.0})
    c = [sum(m.rigs.spares(x, mgr.now()) for _ in range(200)) for x in (kind, hard)]
    check(c[0] > 60 and c[1] < 12, "some cannot strike at a face (%d times in 200), and some can (%d)" % tuple(c))
    f.drop(n)

    # ---- the drip
    n = f.rig("drip", "nandroid", 0)
    body = p.body
    body.blood = body.blood_max * 0.6
    part = body.parts["chest"]
    part["bleed"] = 0.8
    b0, c0 = body.blood, n.body.coolant
    f.until(lambda: False, 14, 0.5)
    check(body.blood > b0 and part["bleed"] < 0.3 and n.body.coolant < c0 - 0.03, "it closes and gives: blood %.2f then %.2f, bleeding %.2f, and it has %.2f left of %.2f" % (b0, body.blood, part["bleed"], n.body.coolant, c0))
    part["bleed"], body.blood = 0.0, body.blood_max
    f.drop(n)

    # ---- the trap
    n = f.rig("trap", "fembot", 8, hold=False)
    n.pos = [q + .5 if i != 1 else float(q) for i, q in enumerate(f.cell(8, 8))]
    p.pos = [n.pos[0] - 2.5, n.pos[1], n.pos[2]]
    check("rigdo:set" in f.acts(n), "on the ground it can be set")
    f.op(n, "rigdo:set")
    check(n.ad.get("set"), "set")
    h.tick(2.5)
    kid = next((x for x in sorted(mgr.active.values(), key=lambda x: x.id) if x.alive and x.age < 14 and not x.d.get("android")), None)
    if kid is None:
        kid = f.person(5, 3, 3)
        kid.age = 8
    hp0 = {k: v["hp"] for k, v in kid.body.parts.items()}
    f.still(kid)
    kid.pos = list(n.pos)
    h.tick(1.0)
    check(n.ad.get("set") is None and all(v["hp"] >= hp0[k] - 0.001 for k, v in kid.body.parts.items()) and kid.d.get("kd", 0) < mgr.now(), "it does not close on a child: \"%s\"" % n.speech)
    check(any("did not close" in x["text"] for x in n.mind.memories), "and remembers that it did not")
    kid.pos = [n.pos[0] + 14, n.pos[1], n.pos[2]]
    f.op(n, "rigdo:set")
    h.tick(2.5)
    b = f.beast(spec(s), 8, 8)
    b.pos = list(n.pos)
    wounds = b.wounds
    h.tick(1.0)
    check(n.ad.get("set") is None and n.ad.get("caught") and (b.wounds > wounds or not b.alive), "it closes on a beast: %s, \"%s\"" % (n.ad.get("caught"), n.speech))
    if b.alive:
        at = list(b.pos)
        h.tick(2.0)
        check(math.dist(b.pos, at) < 0.6, "and holds it")
        s.creatures.kill(b, None)
    v = f.person(6, 8, 8)
    f.op(n, "rigdo:set")
    h.tick(2.2)
    f.still(v)
    v.pos = list(n.pos)
    h.tick(1.0)
    check(v.d.get("kd", 0) > 0 and any("face" in x["text"] for x in v.mind.memories[-6:]), "and on a grown one, who will not forget: \"%s\"" % next((x["text"] for x in reversed(v.mind.memories) if "face" in x["text"]), None))
    check(v.mind.rel_of(p.id)["like"] < -0.2, "nor who put it there")
    said = f.op(n, "rigdo:caught")
    check(v.d["first"] in said, "it can say who: \"%s\"" % said)
    f.op(n, "rigdo:set")
    p.pos = [n.pos[0] - 1.5, n.pos[1], n.pos[2]]
    m.boot(n.id, mgr.now())
    check(n.ad.get("set") is None and n.ad.get("sprung"), "and a boot springs it on nothing: \"%s\"" % n.speech)
    f.drop(n)

    # ---- on the hand
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] + .5]
    n = f.rig("puppet", "nandroid", 9)
    kid.age = 8
    f.stand(kid, 0, -3)
    f.still(kid)
    kid.mind.needs["fun"] = 0.2
    kid.mind.emotions["joy"] = 0.0
    said = f.op(n, "rigdo:show")
    check(said and kid.mind.emotions["joy"] > 0.3 and kid.mind.needs["fun"] > 0.4, "children laugh: \"%s\"" % said)
    v = f.person(7, 0, -3)
    kid.pos = [kid.pos[0] + 12, kid.pos[1], kid.pos[2]]
    f.still(v)
    v.mind.adjust(p.id, like=0.9, trust=0.9)
    v.mind.remember(mgr.now(), "secret", "I buried the good silver under the floor of the wash-house", None, None, -0.8, 0.9)
    f.look_at(v.pos)
    got = None
    for i in range(12):
        n.__dict__.get("_rig_t", {}).clear()
        f.op(n, "rigdo:ask")
        got = f.until(lambda: "silver" in (n.speech or ""), 3.2, 0.2)
        if got is not None:
            break
    check(got is not None, "they tell a doll what they would not tell you: \"%s\"" % n.speech)
    check(any("doll" in x["text"] for x in v.mind.memories[-40:]) and any("silver" in x["text"] for x in n.mind.memories[-40:]), "and both of them remember it")
    f.drop(n)


def folk(h, seed):
    from sentient.items import items as I
    from sentient.androids import rig_folk as RF, is_android
    from sentient.androids.people import regard
    f = Belt(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world
    r = m.rigs
    grown = [o for o in f.folk if o.age >= 18]
    # ---- who would have one
    fancy = {k: 0 for k in RF.RIGS}
    for i in range(400):
        o = grown[i % len(grown)]
        k = r.fancy(o, random.Random(i), RF.HAS[random.Random(i * 7).choice(list(RF.HAS))])
        if k:
            fancy[k] += 1
    check(sum(1 for v in fancy.values() if v) >= 12, "between their trades they would have all kinds: %s" % fancy)
    soft = max(grown, key=regard)
    soft.tags.update({"kind": 1.0, "empathetic": 1.0, "rude": 0.0, "aggressive": 0.0})
    check(all(r.fancy(soft, random.Random(i), {"whisper": 5, "shield": 3}) is None for i in range(40)), "somebody who sees somebody there has none of the crueller ones (%.2f)" % regard(soft))
    # ---- one each
    now = mgr.now()
    made = {}
    for i, k in enumerate(RF.RIGS):
        o = f.person(i, (i % 7) * 3 - 9, (i // 7) * 4 - 9)
        o.d["rigged"] = 1
        for j in range(len(o.inv.slots)):
            if o.inv.slots[j] and j > 2:
                o.inv.slots[j] = None
        n = r.equip(o, k, f.t, random.Random(i), now)
        made[k] = (o, n)
    f.still(*[o for o, _ in made.values()])
    h.tick(1.2)
    check(all(n is not None and n.ad.get("carried") == o.id and n.ad["rig"] == k for k, (o, n) in made.items()), "thirteen people with somebody in something")
    check(len(r.wearers) >= 12, "and they are known to have it: %d" % len(r.wearers))
    snap = {x["id"]: x for x in mgr.snapshots(list(p.pos))}
    o, n = made["lantern"]
    if snap:
        check((snap.get(o.id) or {}).get("rg", [None])[0] == n.id and snap[o.id]["rg"][2] == "lantern", "the browser is told what to hang on them: %s" % ((snap.get(o.id) or {}).get("rg"),))
    # (one that is worn is worn: not in the bag one moment and out of it the next)
    was = set()
    for _ in range(12):
        h.tick(0.15)
        was.add(bool(n.ad.get("dark")))
    check(was == {False}, "somebody in a lantern on somebody's arm is out in the open all the time: %s" % was)
    check("ever since" in n.d["backstory"] and o.name in n.d["backstory"], "it has a story: \"...%s\"" % n.d["backstory"][-110:])
    # ---- they talk
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] + .5]
    said = set()
    lines = {x for v in RF.TALK.values() for g in v for x in g}
    for _ in range(170):
        f.still(*[o for o, _ in made.values()])
        for o_, _ in made.values():
            mgr.engaged.pop(o_.id, None)
        h.tick(0.5)
        for k, (o_, n_) in made.items():
            if o_.speech in lines:
                said.add((k, o_.speech, n_.d["first"]))
        if len(said) >= 4:
            break
    check(len(said) >= 3, "the two of them talk: %s" % [q[1] for q in list(said)[:4]])
    # ---- a guard with a face on the shield; a shopkeeper with somebody who counts
    o, n = made["shield"]
    o.yaw = 0.0
    h.tick(0.6)
    o.yaw = 0.0
    c = mgr.combatant(o.id)["cover"]
    k = c({"id": p.id, "pos": [o.pos[0], o.pos[1], o.pos[2] - 1.5]}, "chest") if c else 0.0
    check(k > 0.4 and "held me up" in " ".join(x["text"] for x in n.mind.memories[-4:]), "their shield takes your blow in the face: %.2f" % k)
    o, n = made["ledger"]
    key = next(k for k, e in s.townreg.by_key.items() if e.get("store") and s.economy.store(k) and s.economy.store(k)["inv"])
    h.tick(0.6)
    p0 = s.economy.store_view(key)["items"][0]["price"]
    was = mgr.vendors.get(key)
    mgr.vendors[key] = o.id
    p1 = s.economy.store_view(key)["items"][0]["price"]
    n.mind.adjust(p.id, like=0.9)
    p2 = s.economy.store_view(key)["items"][0]["price"]
    mgr.vendors[key] = was
    check(p2 < p0 < p1, "a shopkeeper with a reckoner is dearer (%.2f, not %.2f) - unless the one in it likes you (%.2f)" % (p1, p0, p2))
    # ---- off them
    o, n = made["puppet"]
    p.pos = [o.pos[0], o.pos[1], o.pos[2] + 1.6]
    h.msg({"t": "npc_interact", "id": o.id})
    mm = h.last("npc_menu")
    check(mm and "their_rig" in mm["menu"] and "puppet" in mm["labels"]["their_rig"], "their window has a way to it: %s" % (mm and mm.get("labels")))
    h.msg({"t": "npc_action", "id": o.id, "a": "their_rig"})
    st = h.last("android_menu") or h.last("android_open")
    check(st and st["id"] == n.id and any(a[0] == "rigdo:snatch" for a in st["acts"]) and st["with"] == mgr.name_of(o.id), "and there it is: %s" % ([a[1] for a in st["acts"]] if st else None))
    for i in range(9):
        p.inv.slots[i] = None
    for _ in range(12):
        p.pos = [o.pos[0], o.pos[1], o.pos[2] + 1.6]
        h.msg({"t": "android_op", "id": n.id, "op": "rigdo:snatch"})
        if n.ad.get("carried") == p.id:
            break
        h.msg({"t": "npc_action", "id": o.id, "a": "their_rig"})
    check(n.ad.get("carried") == p.id and n.ad.get("own") == p.id and n.ad.get("rig") == "puppet", "snatched: \"%s\"" % n.speech)
    check(o.mind.rel_of(p.id)["like"] < -0.2 and not any(x and x.get("aid") == n.id for x in o.inv.slots), "and they know who did it")
    # ---- after a save
    o, n = made["censer"]
    n.ad["lit"] = mgr.now() + 100
    mgr.save()
    m.save()
    from sentient.persist import writer
    writer.flush()
    d, e = mgr.load_record(n.id), mgr.load_record(o.id)
    check(d["android"]["rig"] == "censer" and d["android"]["carried"] == o.id and e.get("rigged"), "what they carry is written down with them")
    # ---- and when there is something in the hedge
    o, n = made["lantern"]
    f.stand(o, 0, 0)
    f.still(o)
    n.speech = None
    b = f.beast(spec(s), 0, 0)
    b.pos = [o.pos[0] + 7, o.pos[1], o.pos[2]]
    f.until(lambda: "hound" in (n.speech or "").lower(), 8, 0.25)
    check("hound" in (n.speech or "").lower(), "it looks out for them: \"%s\" (%s, %s, %.0f m off, their keeper %s)" % (n.speech, b.temper, b.hostile, math.dist(b.pos, o.pos), "up" if o.alive and not o.sleeping else "down"))
    s.creatures.kill(b, None)
    # ---- and in the town, with nobody arranging it: in the middle of it, among whoever is about
    mine = [x.id for x, _ in made.values()]
    e = next((e for e in s.townreg.buildings.get(f.t["id"], ()) if e.get("arch") in ("town_hall", "market_hall", "tavern") or e.get("store") == "general_store"), None)
    x, z = (e["outside"][0], e["outside"][2]) if e and e.get("outside") else (int(f.t["x"]), int(f.t["z"]))
    h.goto([x + .5, float((s.world.surface_y(x, z) or 60) + 1), z + .5], 4)
    f.hour(12.0)
    folk_ = lambda: [o for o in mgr.active.values() if not is_android(o) and o.alive and o.age >= 18 and not o.d.get("species") and o.id not in mine]
    f.until(lambda: len(folk_()) >= 45, 30, 1.0)
    lot, lv = {}, float(f.t.get("androids") or 0.0) if f.t["id"] in m.towns else 0.0        # (where there are no androids, nobody has one)
    for o in folk_() if lv > 0.0 else ():
        k = r.lot(o, lv)[0]
        if k:
            lot[o.name] = (o.profession, k)
    print("     of %d about the middle of town: %s" % (len(folk_()), lot))
    for _ in range(300):
        r.folk(mgr.now())
    h.tick(0.6)
    seen = [q for q in mgr.active.values() if is_android(q) and q.ad.get("rig") and q.ad.get("carried") not in mine + [p.id, None]]
    print("     and they have: %s" % ["%s: %s in a %s" % (mgr.name_of(q.ad["carried"]), q.d["first"], q.ad["rig"]) for q in seen])
    check(len(folk_()) >= 10 and len(lot) <= len(folk_()) * 0.3 and len(seen) == len({q.ad["carried"] for q in seen}) and (len(seen) > 0 or len(lot) < 2), "some of them have one and most do not: %d (%d) of %d" % (len(seen), len(lot), len(folk_())))


PARTS = {"belt": belt, "dark": dark, "folk": folk}


def one(part, seed):
    D.listen()
    data = tempfile.mkdtemp(prefix="rigs-")
    t0 = time.time()
    app, s = T.make_world(data)
    random.seed(seed)
    h = T.Harness(data, s)
    try:
        PARTS[part](h, seed)
    except Exception:
        traceback.print_exc()
        FAILS.append("it threw")
    if D.SWALLOWED:
        check(False, "nothing their brains caught: %s" % D.SWALLOWED)
    print("%s: %s (%.0f s)" % (part, "ALL PASSED" if not FAILS else "%d FAILED: %s" % (len(FAILS), "; ".join(FAILS)), time.time() - t0))
    sys.stdout.flush()
    T.leave(1 if FAILS else 0)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    args = sys.argv[1:]
    seed = int(args[1]) if len(args) > 1 else 1
    if args and args[0] in PARTS:
        one(args[0], seed)
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), k, str(seed)]) for k in PARTS]
    codes = [q.wait() for q in ps]
    print("---- %s" % ("ALL OK" if not any(codes) else "FAILED"))
    sys.exit(1 if any(codes) else 0)
