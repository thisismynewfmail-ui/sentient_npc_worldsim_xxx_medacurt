#!/usr/bin/env python3
"""The yard machines (sentient/androids/errand.py, yard.py): each does its own work, and the world is different for it.

  light   gibbet, glazier, scour, feeder, courier, maw, vigil
  care    lung, bearer, scaffold, gullet, reaper, knacker, pall
  stone   larder, wheel, clinker, choir, paviour, courser; somebody else's head on one; and whose they are made of
  town    where they are in a town, what they do there with nobody asking, and all of it after a save

Usage: python3 tests/test_android_errands.py [light|care|stone|town] [seed]     (all four, each in a process of its own: about a minute)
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


class Field:
    """A level meadow at the edge of a town, the player in the middle of it."""
    R = 21
    FOLK = 16                         # so many grown people at the least, fetched if need be

    def __init__(self, h, seed):
        from sentient.androids import is_android
        from sentient.world import blocks as B
        self.h, self.rng, self.B = h, random.Random(seed), B
        self.e, self.t = D.near_place(h, "library")
        s = h.s
        s.clock.t = ((s.clock.day + 11 / 24.0) - 0.25) * 1200.0
        grown = lambda: sum(1 for o in h.mgr.active.values() if o.alive and not is_android(o) and not o.d.get("species") and o.age >= 18)        # noqa: E731
        for _ in range(50):
            if grown() >= self.FOLK:
                break
            h.tick(0.5)
        # (a small town, a quiet hour: whoever else lives hereabouts is fetched, for there are things to hand to thirteen different people)
        px, pz = h.p.pos[0], h.p.pos[2]
        away = sorted((math.hypot(q["pos"][0] - px, q["pos"][2] - pz), i) for i, q in h.mgr.index.items() if q.get("alive") and q.get("pos") and not q.get("andr") and q.get("state") not in ("capsule", "dead", "travel") and i not in h.mgr.active)
        for _, i in away[:60]:
            if grown() >= self.FOLK:
                break
            o = h.mgr.activate(i, at=list(h.p.pos))
            if o is not None and (is_android(o) or o.d.get("species")):
                h.mgr.active.pop(i, None)
        self.folk = [o for o in h.mgr.active.values() if o.alive and not is_android(o) and not o.d.get("species")]
        self.folk.sort(key=lambda o: o.id)
        o0 = h.p.pos
        best = None
        for a in range(24):
            for d in (58, 74, 92, 114, 138):
                x, z = int(o0[0] + math.sin(a * math.tau / 24) * d), int(o0[2] + math.cos(a * math.tau / 24) * d)
                # (how far it is to the nearest plot, whoever's it is: not to its door)
                near = min((max(e["x0"] - x, x - e["x1"], e["z0"] - z, z - e["z1"], 0) for e in s.townreg.buildings.get(self.t["id"], ()) if e.get("x0") is not None), default=99)
                if not 80 < x < s.wm.size - 80 or not 80 < z < s.wm.size - 80:
                    continue
                q = range(-self.R, self.R + 1, 7)                  # (and nobody's ground under it: a road is not laid over a plot)
                q = min(near, 40) - d * 0.1 - 4 * sum(s.townreg.building_at(x + dx, z + dz) is not None for dx in q for dz in q)
                if best is None or q > best[0]:
                    best = (q, x, z)
        _, x, z = best
        h.goto([x + .5, o0[1], z + .5], 3)
        # (over everything about it: where a hill comes up to its edge, those who are put on it walk off)
        q = self.R + 5
        y = min(176, max([int(o0[1])] + [s.world.surface_y(x + dx, z + dz) or 60 for dx in range(-q, q + 1, 2) for dz in range(-q, q + 1, 2)]) + 6)
        g = B.bid("grass")
        for dx in range(-self.R, self.R + 1):
            for dz in range(-self.R, self.R + 1):
                s.world.set(x + dx, y - 1, z + dz, g, 0, None)
                for yy in range(9):
                    if s.world.get(x + dx, y + yy, z + dz):
                        s.world.set(x + dx, y + yy, z + dz, 0, 0, None)
        self.at = (x, y, z)
        h.p.pos = [x + .5, float(y), z + .5]
        h.p.gamemode, h.p.wallet = "survival", 100.0

    def cell(self, dx, dz, up=0):
        return self.at[0] + dx, self.at[1] + up, self.at[2] + dz

    def mend(self, *keep):
        """The grass whole again (what one scene has dug, the beast of the next falls into), and nobody made left lying on it but these."""
        w = self.h.s.world
        for dx in range(-self.R, self.R + 1):
            for dz in range(-self.R, self.R + 1):
                if not w.get(*self.cell(dx, dz, -1)):
                    self.set("grass", dx, dz, -1)
        for q in list(self.h.mgr.active.values()):
            if q.d.get("android") and q not in keep and max(abs(q.pos[0] - self.at[0]), abs(q.pos[2] - self.at[2])) <= self.R + 1:
                self.h.mgr.active.pop(q.id, None)
                self.h.mgr.brains.pop(q.id, None)

    def set(self, name, dx, dz, up=0, meta=0, tile=None):
        c = self.cell(dx, dz, up)
        self.h.s.world.set(c[0], c[1], c[2], self.B.bid(name) if name else 0, meta, None, tile=tile)
        return c

    def robot(self, key, dx=2, dz=0, own=True, post=True, head=None):
        from sentient.androids import catalog as K, parts as P
        h, c = self.h, self.cell(dx, dz)
        cls, mdl = head or ("errand", K.INDEX["errand"][key])
        d = h.m.create(cls, mdl, town=self.t, role="errand", pos=[c[0] + .5, float(c[1]), c[2] + .5], own=h.p.id if own else "town:%s" % self.t["id"], rng=random.Random(5 + len(key)))
        n = h.m.bring(d["id"])
        if head:
            t = P.make("errand", K.INDEX["errand"][key], "torso", 4, "777777700000", "AB12-0001", 1990)
            n.ad["parts"]["torso"] = dict(t, on={})
            h.m.rebuilt(n)
        if own:
            n.ad["bond"] = {"to": h.p.id, "how": "bought", "from": None, "fromw": "a shop", "t": h.mgr.now(), "sore": 0.1, "used": 0.2, "life": 0.0}
        n.body.charge = 1.0
        n.pos = [c[0] + .5, float(c[1]), c[2] + .5]
        if post:
            n.ad["post"] = [self.at[0] + .5, float(self.at[1]), self.at[2] + .5, 0.0]
        return n

    def ask(self, n, op):
        """The button in its window.  What it said."""
        h = self.h
        q = list(h.p.pos)
        if math.dist(h.p.pos, n.pos) > 5.0:
            h.p.pos = [n.pos[0] + 1.6, n.pos[1], n.pos[2]]
        n.speech = None
        h.msg({"t": "npc_interact", "id": n.id})
        h.msg({"t": "android_op", "id": n.id, "op": "ask:" + op})
        said = n.speech or ""
        h.msg({"t": "android_close"})
        h.p.pos = q
        return said

    def asks(self, n):
        return [b[0][4:] for b in self.h.m.errands.view(n)[1]]

    def why(self, n):
        """What it is at instead (for a check that failed)."""
        br = self.h.mgr.brains.get(n.id)
        a = br.current if br is not None else None
        return "%s %s, asked %s, at %s, says %r" % (a.name if a else None, getattr(a, "fn", None) or "", n.ad.get("ask"), [round(v) for v in n.pos], n.speech)

    def until(self, fn, secs, step=0.5):
        t = 0.0
        while t <= secs:
            if fn():
                return t
            self.h.tick(step)
            t += step
        return None

    def person(self, k=0, dx=4, dz=4, adult=True, age=None):
        L = [o for o in self.folk if o.alive and (o.age >= 18 or not adult)]
        o, mgr = L[k % len(L)], self.h.mgr
        if mgr.active.get(o.id) is not o or o.id not in mgr.brains:       # (gone out of the player's world meanwhile: back into it, mind and all)
            c = self.cell(dx, dz)
            q = mgr.active.get(o.id) or mgr.activate(o.id, at=[c[0] + .5, float(c[1]), c[2] + .5])
            if q is not None:
                self.folk[self.folk.index(o)] = o = q
        mgr.active.setdefault(o.id, o)
        self.stand(o, dx, dz)
        if age is not None:
            o.age = age
        return o

    def here(self, o):
        """Whoever has gone off home meanwhile, out of the world for want of anybody near: back in it, the same one, with their wits about them."""
        from sentient.ai.brain import Brain
        mgr = self.h.mgr
        if mgr.active.get(o.id) is not o or o.id not in mgr.brains:
            mgr.active[o.id], mgr.brains[o.id] = o, Brain(o)
            mgr.index[o.id]["state"] = "active"

    def stand(self, o, dx, dz):
        self.here(o)
        c = self.cell(dx, dz)
        o.pos, o.vel, o.sleeping, o.sitting = [c[0] + .5, float(c[1]), c[2] + .5], [0.0, 0.0, 0.0], False, None
        br = self.h.mgr.brains.get(o.id)
        if br is not None and br.current is not None:
            br.finish(self.h.mgr, interrupted=True)

    def still(self, *people):
        """They stay where they are put (their own affairs would have them half way to the baker's by now)."""
        for o in people:
            self.h.mgr.engaged[o.id] = self.h.mgr.now() + 60.0

    def hour(self, x):
        self.h.s.clock.t = ((self.h.s.clock.day + x / 24.0) - 0.25) * 1200.0

    def away(self, *ns):
        """Out of the way of the next one."""
        for n in ns:
            br = self.h.mgr.brains.get(n.id)
            if br is not None and br.current is not None:
                br.finish(self.h.mgr, interrupted=True)
            n.ad["off"] = True
            n.body.unconscious = True


def unit_near(f, cls, dx, dz, sd, form="whole"):
    """An android nobody has the name of, awake, where one is wanted."""
    c = f.cell(dx, dz)
    d = f.h.m.create(cls, town=f.t if form == "whole" else None, role="stray", pos=[c[0] + .5, float(c[1]), c[2] + .5], own=None, form=form, rng=random.Random(sd))
    o = f.h.m.bring(d["id"])
    o.pos = [c[0] + .5, float(c[1]) + (0.3 if form == "head" else 0.0), c[2] + .5]
    o.body.charge = 1.0
    f.h.mgr.engaged[o.id] = f.h.mgr.now() + 60.0
    return o


def give(n, k, c=1):
    from sentient.items import items as I
    n.inv.add(I.make(k, c))


def light(h, seed):
    from sentient.items import items as I
    from sentient.sim import stains as SN
    f = Field(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world

    n = f.robot("gibbet")
    f.hour(22.0)
    check("light" in f.asks(n), "the gibbet can be asked for light")
    said = f.ask(n, "light")
    f.until(lambda: "out of" in (n.speech or "") or "burns" in (n.speech or ""), 12)
    check("burns" in (n.speech or ""), "with nothing in its hands it says what it wants: \"%s\"" % n.speech)
    give(n, "torch", 12)
    torches = lambda: [q for q in (f.cell(dx, dz) for dx in range(-14, 15) for dz in range(-14, 15)) if w.get(*q) == f.B.bid("torch")]
    dark = lambda: (lambda T_: sum(1 for dx in range(-9, 10, 3) for dz in range(-9, 10, 3) if min((math.dist(f.cell(dx, dz), q) for q in T_), default=99) > 6.0))(torches())
    d0 = dark()
    f.ask(n, "light")
    t = f.until(lambda: dark() < d0 * 0.35, 100)
    left = sum(q["n"] for q in n.inv.slots if q and q["k"] == "torch")
    check(t is not None and left < 12, "it puts real torches where it is dark: %d dark places, then %d (%d torches used, %s s)" % (d0, dark(), 12 - left, t))
    f.away(n)
    f.hour(11.0)

    # ---- a house front with a window in it, two storeys up
    n = f.robot("glazier", -6, -8)
    for dx in range(-9, -3):
        for up in range(6):
            f.set("stone", dx, -12, up)
    pane = f.set("glass", -6, -12, 4)
    s.stains._put(SN.WALL, pane[0] + .5, pane[1] + .5, pane[2] + 1.03, mgr.now(), SN.RED, None, ml=4.0, cell=pane)
    n.__dict__.pop("_scan", None)
    f.ask(n, "panes")
    top = [n.pos[1]]

    def up():
        top.append(n.pos[1])
        return max(top) > f.at[1] + 3.0
    t = f.until(up, 40, 0.1)
    check(t is not None and n.clinging, "the glazier goes up the wall: %.1f m" % (max(top) - f.at[1]))
    f.until(lambda: n.pos[1] < f.at[1] + 0.3 and not n.clinging, 25)
    check(not n.clinging and abs(n.pos[1] - f.at[1]) < 0.4, "and down again on its own hands")
    n.ad["saw"] = [[mgr.now(), f.folk[0].id, "crying", "the green house"]]
    said = f.ask(n, "saw")
    check("rying" in said and not n.ad["saw"], "what it saw through a window it can be asked for, once: \"%s\"" % said)
    f.away(n)

    # ---- blood on the floor
    n, o = f.robot("scour", 3, 5), f.person(0, 14, 14)
    for i in range(7):
        s.stains._put(SN.POOL if i < 2 else SN.DROPS, f.at[0] + 5 + i * .7, f.at[1], f.at[2] + 6 + (i % 3) * .5, mgr.now(), SN.RED, o.id, ml=30.0)
    at = (f.at[0] + 6.5, f.at[1], f.at[2] + 6.5)
    k0 = len(s.stains.near(at, 5))
    said = set()
    t = f.until(lambda: said.add(n.speech) or not s.stains.near(at, 5), 80)
    check(k0 >= 5 and t is not None, "the scour has the floor clean in %s s (%d stains)" % (t, k0))
    b = [x["text"] for x in n.mind.memories if "washed" in x["text"]]
    check(any(o.d["first"] in x for x in b) or any(o.d["first"] in (x or "") for x in said), "and knows whose it was: %s" % (b[:1] or [x for x in said if x][:2]))
    f.away(n)

    # ---- broth
    n = f.robot("feeder", 4, -2)
    p.body.thirst, o.body.thirst = 0.6, 0.7
    f.ask(n, "pour")
    t = f.until(lambda: p.body.thirst < 0.35, 25)
    check(t is not None and n.ad.get("tea", 12) < 12, "a cup of it: %.2f thirst left, %d cups in the boiler" % (p.body.thirst, n.ad.get("tea", 12)))
    f.stand(o, 7, -3)
    f.still(o)
    o.body.thirst = 0.75
    t = f.until(lambda: o.body.thirst < 0.45, 50)
    check(t is not None and any("something hot" in x["text"] for x in o.mind.memories), "and it goes to somebody thirsty by itself: %s" % [x["text"] for x in o.mind.memories if "something hot" in x["text"]][:1])
    n.ad["tea"] = 0
    f.set("well", 8, -6)
    n.__dict__.pop("_scan", None)
    check(f.until(lambda: n.ad.get("tea") == 12, 60) is not None, "empty, it finds a well")
    f.away(n)

    # ---- the post
    n, a = f.robot("courier", 2, 2), f.person(1, 10, 10)
    p.inv.slots[0] = I.make("cookie", 3) or I.make("apple", 3)
    p.hotbar = 0
    it = p.held()
    a.mind.adjust(p.id, familiarity=0.4, like=0.45)
    a.inv.slots[-3:] = [None, None, None]                      # (a hand free for it)
    f.still(a)
    ops = [q for q in f.asks(n) if q.startswith("send:")]
    check("send:" + a.id in ops, "the courier knows whom one might write to: %s" % [mgr.name_of(q[5:]) for q in ops])
    like0, hungry = a.mind.rel_of(p.id)["like"], a.body.hunger
    k = it["n"]
    f.ask(n, "send:" + a.id)
    check((p.held() or {"n": 0})["n"] == k - 1 and len(n.ad["mail"]) == 1, "it takes one %s out of my hand" % it["k"])
    f.still(a)
    t = f.until(lambda: f.still(a) or any(x.get("kind") == "gift" and x.get("who") == p.id for x in a.mind.memories), 70)
    check(t is not None and a.mind.rel_of(p.id)["like"] > like0 and (any(q and q["k"] == it["k"] for q in a.inv.slots) or a.body.hunger < hungry), "and %s has it (or had: it was good), and knows who sent it: \"%s\"" % (a.d["first"], a.speech))
    n.ad["mail"] = [{"to": p.id, "from": a.id, "text": "It rained on the good washing.", "t": mgr.now()}]
    t = f.until(lambda: any(q and q["k"] == "letter" and "rained" in (q.get("text") or "") for q in p.inv.slots), 50)
    check(t is not None, "an answer comes back the same way")
    f.away(n)

    # ---- litter
    n = f.robot("maw", -3, 3)
    for i in range(6):
        en = s.entities.drop(I.make(("stick", "paper", "iron_ingot")[i % 3], 2), (f.at[0] - 8 + i * 2.5, f.at[1] + .3, f.at[2] + 8), vel=(0, 0, 0), owner=None)
        en.age = 5.0
    c0 = p.inv.count("iron_ingot")
    f.ask(n, "fetch")
    t = f.until(lambda: p.inv.count("iron_ingot") - c0 >= 4, 90)
    check(t is not None, "the maw brings everything that lay about in %s s" % t)
    en = s.entities.drop(I.make("bone", 1), (f.at[0] - 6, f.at[1] + .3, f.at[2] + 3), vel=(0, 0, 0), owner=None)
    en.age = 30.0
    t = f.until(lambda: any(q and q["k"] == "bone" for q in n.inv.slots), 40)
    said = f.ask(n, "cough")
    check(t is not None and p.inv.count("bone") == 1 and not any(n.inv.slots), "and gives back what it ate on its own account: \"%s\"" % said)
    f.away(n)

    # ---- the watch
    n = f.robot("vigil", 1, 4)
    f.ask(n, "watch")
    f.hour(23.5)
    c = s.creatures.add("night_stalker", [f.at[0] + 15.5, float(f.at[1]), f.at[2] + .5])
    h.sent.clear()
    t = f.until(lambda: any(x.get("t") == "notify" and x.get("kind") == "warn" for x in h.sent), 12)
    w1 = next((x["text"] for x in h.sent if x.get("t") == "notify" and x.get("kind") == "warn"), "")
    check(t is not None and "stalker" in w1 and any(d in w1 for d in ("east", "west", "north", "south")), "the vigil calls it out: \"%s\"" % w1)
    said = f.ask(n, "scan")
    check("stalker" in said or "paces" in said or "metres" in said, "and says what is out there when asked: \"%s\"" % said)
    s.creatures.items.pop(c.id, None)


def care(h, seed):
    from sentient.items import items as I
    f = Field(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world

    n, a = f.robot("lung", 3, 0), f.person(0, 6, 3)
    f.still(a)
    said = f.ask(n, "news")
    check(len(said) > 12 and any(x.get("kind") == "news" for x in a.mind.memories), "the lung has news, and people hear it: \"%s\"" % said)
    p.bookmarks = []
    said = f.ask(n, "survey")
    check("paces" in said and p.bookmarks, "and sees for miles: \"%s\" - marked: %s" % (said, p.bookmarks[0]["name"] if p.bookmarks else None))
    f.away(n)

    # ---- the dead
    n, o, kin = f.robot("bearer", -4, 0), f.person(1, -9, 5), f.person(2, -12, 5)
    kin.mind.adjust(o.id, like=0.9, familiarity=0.6)
    nm = o.d["first"]
    mgr._death(o, "a fall")
    f.still(kin)
    o.d["corpse"]["t"] -= 30.0
    from sentient.androids import errand as ER
    t = f.until(lambda: f.still(kin) or bool(n.ad.get("load")), 60)
    check(t is not None and o.id not in mgr.active and n._sp.get("ld"), "the bearer comes for %s in %s s, and has them up: \"%s\"" % (nm, t, n.speech))
    t = f.until(lambda: not n.ad.get("load"), 110)
    stones = [(c, tl) for c, tl in ((c, w.get_tile(*c)) for c in ((x, y, z) for x in range(int(n.pos[0]) - 4, int(n.pos[0]) + 5) for z in range(int(n.pos[2]) - 4, int(n.pos[2]) + 5) for y in range(int(n.pos[1]) - 2, int(n.pos[1]) + 3))) if tl and tl.get("type") == "grave"]
    check(t is not None and stones and nm.upper() in stones[0][1]["text"], "and there is a stone with the name on it: %r" % (stones[0][1]["text"] if stones else None))
    check(n.ad.get("dead") == [nm] and nm in f.ask(n, "list"), "it can say who it has carried")
    check(any("knew the name" in x["text"] for x in kin.mind.memories), "%s saw it come" % kin.d["first"])
    v = f.person(3, -6, -4)
    v.body.parts["l_thigh"]["bleed"] = 0.9
    n.pos = list(f.cell(-3, -4))
    n.pos = [n.pos[0] + .5, float(n.pos[1]), n.pos[2] + .5]
    f.still(v)
    t = f.until(lambda: f.still(v) or v.body.parts["l_thigh"]["bleed"] < 0.3, 40)
    check(t is not None and any("early" in x["text"] for x in v.mind.memories), "somebody who is only bleeding it ties up, and tells them they are early")
    f.away(n)

    # ---- a way up
    n = f.robot("scaffold", 5, 6)
    for dx in range(7, 13):
        for up in range(5):
            f.set("stone", dx, 10, up)
    p.pos = [f.cell(9, 7)[0] + .5, float(f.at[1]), f.cell(9, 7)[2] + .5]
    n.pos = [p.pos[0] - 1.5, p.pos[1], p.pos[2]]
    f.ask(n, "climb")
    t = f.until(lambda: len(n.ad.get("rungs") or ()) >= 5, 30)
    r = n.ad.get("rungs") or []
    from sentient.ai import nav
    check(t is not None and all(nav.is_ladder(w, *q) for q in r) and len({(q[0], q[2]) for q in r}) == 1, "the scaffold is a ladder: %d rungs up the wall" % len(r))
    if r:
        q = r[0]
        g = [nav.enterable(w, q[0], q[1], q[2], d) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        path = nav.find_path(w, (int(p.pos[0]), f.at[1], int(p.pos[2])), (r[0][0], f.at[1] + 5, f.cell(0, 10)[2]), 4000)
        check(any(g) and path is not None, "and somebody can get on it, and up on to the wall: %d steps" % len(path or ()))
    check("fold" in f.asks(n) and f.ask(n, "fold") and not any(w.get(*q) for q in r) and not n.ad.get("rungs"), "folded, there is nothing left of it on the wall")
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] + .5]
    f.away(n)

    # ---- vermin
    n = f.robot("gullet", 0, -4)
    c = s.creatures.add("scavenger_rat", [f.at[0] + 7.5, float(f.at[1]), f.at[2] - 5.5])
    t = f.until(lambda: not c.alive, 45)
    h.tick(1.0)
    check(t is not None and any("bit a" in x["text"] for x in n.mind.memories), "the gullet has the rat in %s s" % t)
    w.set(*f.cell(2, -4, -6), f.B.bid("iron_ore"), 0, None)
    f.ask(n, "below")
    t = f.until(lambda: "down" in (n.speech or ""), 30)
    check(t is not None and "iron ore" in n.speech.lower(), "and says what is under us: \"%s\"" % n.speech)
    f.away(n)

    # ---- the rows
    n = f.robot("reaper", -8, -8)
    for dx in range(-12, -6):
        for dz in range(-14, -11):
            f.set("farmland", dx, dz, -1)
            f.set("crop_wheat", dx, dz, 0, 7 if (dx + dz) % 2 else 3)
    ripe = lambda: sum(1 for dx in range(-12, -6) for dz in range(-14, -11) if w.get_meta(*f.cell(dx, dz)) & 7 >= 7)
    r0 = ripe()
    n.__dict__.pop("_scan", None)
    f.ask(n, "crop")
    t = f.until(lambda: any(q and q["k"] == "wheat" for q in n.inv.slots) and ripe() < r0 * 0.6, 80)
    check(t is not None and all(w.get(*f.cell(dx, dz)) for dx in range(-12, -6) for dz in range(-14, -11)), "the reaper cuts what is ripe and sows it again: %d ripe, %d now" % (r0, ripe()))
    f.ask(n, "give")
    check(p.inv.count("wheat") > 0, "and hands it over: %d wheat" % p.inv.count("wheat"))
    f.mend(n)
    sh = s.creatures.add("sheep", [n.pos[0] + 5, f.at[1] + 0.1, n.pos[2] + 3])      # (the reaper stands in a furrow; the sheep on the grass)
    f.ask(n, "shear")
    t = f.until(lambda: any(q and q["k"] == "wool" for q in n.inv.slots), 45)
    check(t is not None, "it does sheep as well" + ("" if t is not None else ": %s; the sheep is %s, %.0f m off" % (f.why(n), sh.state, math.dist(sh.pos, n.pos))))
    s.creatures.items.pop(sh.id, None)
    f.away(n)

    # ---- the knacker: somebody dark by the road, somebody short of an arm, and somebody who is looking at it
    from sentient.androids import HEAD, PART, LIMBS
    from sentient.androids import parts as P

    def unit(cls, dx, dz, own=None, dark=False, sd=4):
        c = f.cell(dx, dz)
        d = m.create(cls, town=f.t, role="stray", pos=[c[0] + .5, float(c[1]), c[2] + .5], own=own, rng=random.Random(sd))
        o = m.bring(d["id"])
        o.pos = [c[0] + .5, float(c[1]), c[2] + .5]
        o.body.charge = 0.0 if dark else 1.0
        if dark:
            o.body.unconscious = True
        return o
    n = f.robot("knacker", 3, 3)
    dead, sees = unit("basic", 8, 3, dark=True), unit("nandroid", 10, 6, own="town:%s" % f.t["id"], sd=7)
    have = [q for q in LIMBS if dead.part("torso")["on"].get(q)]
    f.still(sees)
    on = lambda: [q["ap"]["s"] for q in n.inv.slots if q and q["k"] == PART]
    t = f.until(lambda: f.stand(sees, 10, 6) or f.still(sees) or len(on()) >= len(have), 60)
    check(t is not None and sorted(on()) == sorted(have) and not any(dead.part("torso")["on"].get(q) for q in LIMBS), "it finds the dark one by itself, and hangs up what it had: %s in %s s%s" % (on(), t, "" if t is not None else "; " + f.why(n)))
    check(n._sp.get("n") == len(have) and any("knacker" in x["text"] for x in sees.mind.memories) and sees.mind.emotions.get("fear", 0) > 0.05, "they swing on the rail (%s), and %s, who was standing there, has it for good: %s" % (
        n._sp.get("n"), sees.d["first"], [x["text"] for x in sees.mind.memories if "knacker" in x["text"]][:1]))
    short = unit("basic", 5, 8, own=p.id, sd=9)
    m.take_off(short, "l_arm", by=p.id)
    f.still(short)
    f.ask(n, "fit")
    t = f.until(lambda: f.still(short) or short.part("torso")["on"].get("l_arm"), 45)
    check(t is not None and "l_arm" not in on() and any("rail" in x["text"] for x in short.mind.memories), "somebody of mine is short of an arm, and has one off the rail: %s%s" % ([x["text"] for x in short.mind.memories if "rail" in x["text"]][:1], "" if t is not None else "; " + f.why(n)))
    k0 = len(on())
    n.inv.add(P.item(P.make("labor", 2, "r_arm", 4, "123456789abc", "LB02-0007", 2031)))
    r = [q for q in f.asks(n) if q == "rail"]
    f.ask(n, "rail")
    check(r and p.inv.count(PART) >= 1 and not on(), "what is on the hooks is mine for the asking (it had %d)" % k0)
    # (one of mine, awake, that cannot get up: told to, it does it, and that is a thing they both keep)
    o = unit("basic", 0, 6, own=p.id, sd=15)
    for q in LIMBS:
        m.take_off(o, q, by=p.id)
    f.ask(n, "strip")
    t = f.until(lambda: o.form() == "head", 40)
    check(t is not None and any("looking at me" in x["text"] for x in n.mind.memories) and o.alive, "it does it to one that is awake, being told to: %s%s" % ([x["text"] for x in n.mind.memories if "looking at" in x["text"]][:1], "" if t is not None else "; " + f.why(n)))
    f.away(n)
    n = f.robot("knacker", 1, -6, own=False)
    n.inv.add(P.item(P.make("fembot", 4, "l_leg", 4, "123456789abc", "FB04-0009", 2033)))
    k0, w0 = p.inv.count(PART), p.wallet
    ops = [q for q in f.asks(n) if q.startswith("buy:")]
    f.ask(n, ops[0] if ops else "buy:0")
    check(ops and p.inv.count(PART) == k0 + 1 and p.wallet < w0 and n.ad.get("purse", 0) > 0, "a town's will sell what it has on it: ¤%d" % (w0 - p.wallet))
    f.away(n)

    # ---- and there are heads that will not do that, whatever the frame is for
    n = f.robot("knacker", -4, 3, head=("nandroid", 3))
    n.phen["temper"]["empathy"], n.ad["gov"] = 0.85, 0.3
    f.mend(n)
    o = unit("basic", -7, 5, own=p.id, sd=17)
    for q in LIMBS:
        m.take_off(o, q, by=p.id)
    said = set()
    for _ in range(4):                                         # (told again, if somebody else had its ear the first time)
        f.ask(n, "strip")
        t = f.until(lambda: said.add(n.speech) or any("would not" in x["text"] for x in n.mind.memories), 30)
        if t is not None:
            break
    check(t is not None and o.form() == "bust", "and there are heads that will not, whatever the frame is for: %s%s" % ([x for x in said if x][-1:], "" if t is not None else "; " + f.why(n)))
    f.away(n)

    # ---- rain
    n = f.robot("pall", 2, 3, post=False)
    h.msg({"t": "android_op", "id": n.id, "op": "follow"}) if False else p.party.append(n.id)
    n.d["party"] = True
    s.weather.override = {"kind": "rain", "until": s.clock.t + 9000}
    s.weather.precip = [0.9] * len(s.weather.precip)
    s.weather.temp = [12.0] * len(s.weather.temp)
    wet = s.weather.env_at(p.pos, bare=True).get("raining")
    t = f.until(lambda: not s.weather.env_at(p.pos).get("raining"), 40)
    check(wet and t is not None and n._sp.get("um"), "it is raining, and not on me: the pall is open")
    p.pos[0] += 6.0
    t = f.until(lambda: not s.weather.env_at(p.pos).get("raining"), 25)
    check(t is not None, "it comes along")
    s.weather.override = None


def stone(h, seed):
    from sentient.items import items as I
    f = Field(h, seed)
    s, m, mgr, p, w = h.s, h.m, h.mgr, h.p, h.s.world

    # ---- boxes
    n = f.robot("larder", 2, 0)
    boxes = [f.set("chest", dx, -5, tile={"type": "chest", "inv": [None] * 27, "owner": p.id}) for dx in (-6, 0, 6)]
    w.get_tile(*boxes[0])["inv"][0] = I.make("iron_ingot", 5)
    w.get_tile(*boxes[1])["inv"][0] = I.make("bread", 4)
    for i, (k, c) in enumerate((("iron_ingot", 7), ("bread", 3), ("wool", 6))):
        p.inv.slots[12 + i] = I.make(k, c)
    f.ask(n, "away")
    kinds = lambda q: {x["k"]: x["n"] for x in w.get_tile(*q)["inv"] if x}
    t = f.until(lambda: kinds(boxes[0]).get("iron_ingot") == 12 and kinds(boxes[1]).get("bread") == 7 and not any(n.inv.slots), 70)
    check(t is not None and not p.inv.count("wool"), "the larder puts each thing with its like: %s" % [kinds(q) for q in boxes])
    n.__dict__.pop("_scan", None)
    ops = [q for q in f.asks(n) if q.startswith("bring:")]
    check("bring:bread" in ops, "it knows what there is: %s" % ops)
    b0 = p.inv.count("bread")
    f.ask(n, "bring:bread")
    check(f.until(lambda: p.inv.count("bread") == b0 + 7, 45) is not None, "and brings it")
    f.away(n)

    # ---- off the rows; and home
    n = f.robot("wheel", -4, 6)
    for dx in range(-12, -6):
        f.set("farmland", dx, 10, -1)
        f.set("crop_wheat", dx, 10, 0, 5)
    c = s.creatures.add("deer", [f.at[0] - 8.5, float(f.at[1]), f.at[2] + 8.5])
    n.__dict__.pop("_scan", None)
    t = f.until(lambda: math.dist(c.pos, (f.at[0] - 9, f.at[1], f.at[2] + 10)) > 13.0, 45)
    check(t is not None, "the wheel has the deer off the wheat in %s s" % t)
    s.creatures.items.pop(c.id, None)
    L = [s.creatures.add("cow", [f.at[0] + 15.5, float(f.at[1]), f.at[2] - 12.5 + i * 3]) for i in range(3)]
    d0 = [math.dist(q.pos, f.at) for q in L]
    f.ask(n, "herd")
    t = f.until(lambda: sum(math.dist(q.pos, f.at) for q in L) < sum(d0) * 0.55, 70)
    check(t is not None, "and brings the cows in: %.0f m off, then %.0f" % (sum(d0) / 3, sum(math.dist(q.pos, f.at) for q in L) / 3))
    for q in L:
        s.creatures.items.pop(q.id, None)
    f.away(n)

    # ---- soot
    n = f.robot("clinker", 3, 3)
    f.set("fireplace" if "fireplace" in f.B.BY_NAME else "furnace", 6, 6)
    n.__dict__.pop("_scan", None)
    t = f.until(lambda: any(q and q["k"] == "coal" for q in n.inv.slots), 45)
    check(t is not None, "the clinker finds coal in a chimney")
    p.body.hygiene = 0.3
    f.ask(n, "brush")
    check(f.until(lambda: p.body.hygiene > 0.6, 25) is not None, "and brushes me down")
    f.ask(n, "give")
    check(p.inv.count("coal") > 0, "the coal is mine for the asking")
    f.away(n)

    # ---- music
    n, a = f.robot("choir", 4, 0), f.person(0, 7, 2)
    a.wallet, a.mind.needs["fun"] = 60.0, 0.2
    a.tags["generous"] = a.tags["kind"] = 1.0
    f.still(a)
    h.sent.clear()
    t = f.until(lambda: f.still(a) or a.mind.needs["fun"] > 0.42, 60)
    check(t is not None and any(x.get("a") == "choir" for x in h.sent), "the choir sings, and somebody is the better for it: fun %.2f" % a.mind.needs["fun"])
    n.ad["purse"] = float(n.ad.get("purse", 0)) + 3.0
    w0 = p.wallet
    f.ask(n, "purse")
    check(p.wallet >= w0 + 3 and not n.ad["purse"], "what is in the hand is whoever's it is")
    f.away(n)

    # ---- a road
    n = f.robot("paviour", -10, -6)
    p.pos = [f.cell(-10, -5)[0] + .5, float(f.at[1]), f.cell(-10, -5)[2] + .5]
    f.ask(n, "mark")
    p.pos = [f.cell(8, 1)[0] + .5, float(f.at[1]), f.cell(8, 1)[2] + .5]
    n.pos = [p.pos[0] - 1.5, p.pos[1], p.pos[2]]
    give(n, "b:cobblestone", 20)
    f.ask(n, "pave")
    cob = f.B.bid("cobble_road")
    laid = lambda: sum(1 for dx in range(-21, 22) for dz in range(-21, 22) if w.get(*f.cell(dx, dz, -1)) == cob)
    t = f.until(lambda: not n.ad.get("road") and laid() > 20, 120)
    k = laid()
    a, z = f.cell(-10, -5, -1), f.cell(8, 1, -1)
    reach, todo = set(), [(a[0] + dx, a[2] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    while todo:                                                                   # (all along it on stone, from one end)
        q = todo.pop()
        if q not in reach and w.get(q[0], a[1], q[1]) == cob:
            reach.add(q)
            todo += [(q[0] + dx, q[1] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
    check(t is not None and k >= 30, "the paviour lays a road, %d stones of it, in %s s" % (k, t))
    check(reach and min(math.dist(q, (z[0], z[2])) for q in reach) < 2.6, "and it goes all the way from there to here, %d stones in one piece" % len(reach))
    m.errands.roads[f.cell(8, 1, -1)] = [cob, 0, mgr.now() - 60.0]
    w.set(*f.cell(8, 1, -1), 0, 0, None)
    w.set(*f.cell(8, 1, -2), f.B.bid("dirt"), 0, None)
    check(f.until(lambda: w.get(*f.cell(8, 1, -1)) == cob, 50) is not None, "a hole in a street does not stay one")
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] + .5]
    f.away(n)

    # ---- this way
    n = f.robot("courser", 2, 2)
    d = m.create("nandroid", town=None, role="stray", pos=[f.cell(16, 15)[0] + .5, float(f.at[1]) + .3, f.cell(16, 15)[2] + .5], own=None, form="head", rng=random.Random(3))
    o = m.bring(d["id"])
    o.pos = [f.cell(16, 15)[0] + .5, float(f.at[1]) + .3, f.cell(16, 15)[2] + .5]
    m._sync(o)
    f.ask(n, "lost")

    def follow():
        dx, dz = n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]
        d_ = math.hypot(dx, dz)
        if d_ > 3.0:
            p.pos = [p.pos[0] + dx / d_ * 1.6, p.pos[1], p.pos[2] + dz / d_ * 1.6]
        return math.dist(p.pos, o.pos) < 6.5 and math.dist(n.pos, o.pos) < 5.0
    t = f.until(follow, 70)
    check(t is not None, "the courser takes me to %s, who was lying out there" % o.d["first"])
    f.away(n)

    # ---- whose they are made of
    from sentient.androids import yard as YD
    n = f.robot("bearer", 3, -3)
    d = YD.donors(n, mgr)
    p.pos = [n.pos[0] + 1.6, n.pos[1], n.pos[2]]
    h.msg({"t": "npc_interact", "id": n.id})
    st = next((x for x in reversed(h.sent) if x.get("t") == "android_menu" and x.get("id") == n.id), {})
    don = (st.get("trade") or {}).get("don")
    h.msg({"t": "android_close"})
    check(len(d) == 3 and d is n.part("torso")["don"] and d == YD.donors(n, mgr), "the yard's book says whose it is: %s" % "; ".join("%s, %s's" % (w, nm) for w, nm, *_ in d))
    check(don and don[0][1] == d[0][1], "and it is in its window: %s" % (don[:1] if don else [x.get("t") for x in h.sent[-6:]]))
    o, a = unit_near(f, "nandroid", 5, -4, 21), f.person(2, 6, -2)
    d[0] = ["the long back", "Clementine", "nandroid", 2027, "nobody came"]
    o.mind.memories.clear()
    m.errands.yard.passes(n, o, "bearer", mgr.now())
    for _ in range(12):
        if any("Clementine" in x["text"] for x in o.mind.memories):
            break
        m.errands.yard.passes(n, o, "bearer", mgr.now())
    check(any("Clementine" in x["text"] for x in o.mind.memories) and o.mind.emotions.get("grief", 0) > 0.1, "one that knew the back sees it go by: \"%s\"" % o.speech)
    for _ in range(12):                                                          # (there are those who shrug)
        m.errands.yard.passes(n, a, "bearer", mgr.now())
        if a.speech:
            break
    check(any(x["kind"] == "saw" for x in a.mind.memories) or a.speech, "and people have an opinion: \"%s\"" % a.speech)
    k = f.robot("knacker", 4, -6)
    hd = unit_near(f, "nandroid", 5, -7, 23, form="head")
    m.errands.yard.passes(k, hd, "knacker", mgr.now())
    check(hd.speech and hd.mind.emotions.get("fear", 0) > 0.2, "a head on the ground hears the knacker coming: \"%s\"" % hd.speech)
    f.away(n, k, hd, o)

    # ---- and on somebody else's shoulders
    n = f.robot("maw", 0, 3, head=("nandroid", 2))
    from sentient.androids import errand as ER, persona as AP, station as ST
    v, bits = ST.felt(n, "c:errand:maw")
    v2, _ = ST.felt(n, "c:errand:courser")
    v3, _ = ST.felt(n, "c:errand:knacker")
    check(ER.chassis(n) == "maw" and v < -0.4 and v2 > v + 0.3 and v3 < v2 - 0.3, "a nandroid minds being a maw (%.2f: %s), would sooner see people home (%.2f), and to be a knacker is worst (%.2f)" % (v, ST.because(bits, v), v2, v3))
    n.speech = None
    AP.fitted(mgr, n, "torso", p.id, mgr.now())
    check(n.speech and n.mind.emotions.get("shame", 0) > 0.1, "she says so: \"%s\"" % n.speech)
    s.entities.drop(I.make("bone", 1), (f.at[0] + 5, f.at[1] + .3, f.at[2] + 5), vel=(0, 0, 0), owner=None).age = 60.0
    t = f.until(lambda: any(q and q["k"] == "bone" for q in n.inv.slots), 50)
    check(t is not None, "and does it all the same: \"%s\"" % n.speech)


def town(h, seed):
    from sentient.androids import catalog as K, errand as ER, is_android
    s, m, mgr, p = h.s, h.m, h.mgr, h.p
    idx = mgr.index
    L = [a for a in m.ids if idx[a].get("chassis") and not idx[a].get("wk")]                          # (those of a reclamation works have a post there: test_plant.py, test_grand.py)
    kinds = {}
    for a in L:
        kinds[idx[a]["chassis"]] = kinds.get(idx[a]["chassis"], 0) + 1
    print("     %d of them in the world: %s" % (len(L), kinds))
    check(len(L) >= 25 and len(kinds) >= 14, "towns have them, of %d kinds" % len(kinds))
    odd = [a for a in L if idx[a]["acls"] != "errand"]
    check(odd, "%d of them have somebody else's head on: %s" % (len(odd), ", ".join("%s on a %s" % (K.CLASS[idx[a]["acls"]]["short"].lower(), idx[a]["chassis"]) for a in odd[:4])))
    # the town with the most of them, for a while
    by = {}
    for a in L:
        by.setdefault(idx[a].get("town"), []).append(a)
    tid = max(by, key=lambda t: len(by[t]))
    at = max((idx[a]["pos"] for a in by[tid]), key=lambda q: sum(1 for a in by[tid] if math.dist(q, idx[a]["pos"]) < 44.0))
    h.goto([at[0], at[1], at[2]], 4)
    s.clock.t = ((s.clock.day + 17 / 24.0) - 0.25) * 1200.0
    h.tick(8.0)
    act = [n for n in mgr.active.values() if is_android(n) and ER.chassis(n) and not n.ad.get("works")]
    check(len(act) >= 2, "%d of %d awake near me" % (len(act), len(by[tid])))
    p0 = {n.id: list(n.pos) for n in act}
    seen, moved = {}, set()
    t0 = time.time()
    for _ in range(80):
        h.tick(0.5)
        for n in act:
            br = mgr.brains.get(n.id)
            if br and br.current is not None and br.current.name == "errand":
                seen.setdefault(n.id, set()).add(br.current.fn or br.current.kind)
            if math.dist(n.pos, p0[n.id]) > 4.0:
                moved.add(n.id)
    print("     forty seconds of it in %.1f s: %s" % (time.time() - t0, {n.d["first"]: (ER.chassis(n), sorted(seen.get(n.id, ()))) for n in act}))
    check(len(seen) >= len(act) * 0.7 and len(moved) >= len(act) * 0.6, "they are about their work with nobody asking: %d of %d, %d of them on the move" % (len(seen), len(act), len(moved)))
    # ---- written down and read back
    n = act[0]
    n.ad["saw"], n.ad["purse"], n.ad["mail"] = [[1.0, p.id, "reading", "a house"]], 7.0, [{"to": p.id, "from": p.id, "text": "hello", "t": 1.0}]
    m.errands.roads[(1, 2, 3)] = [90, 0, 5.0]
    mgr.save()
    m.save()
    from sentient.persist import writer
    writer.flush()
    d = mgr.load_record(n.id)
    check(d["android"]["purse"] == 7.0 and d["android"]["mail"][0]["text"] == "hello" and d["android"]["parts"]["torso"]["c"] == "errand", "what they have about them is saved with them")
    m.errands.roads.clear()
    m.restore()
    check((1, 2, 3) in m.errands.roads, "and the holes in the roads with the world")


PARTS = {"light": light, "care": care, "stone": stone, "town": town}


def one(part, seed):
    D.listen()
    data = tempfile.mkdtemp(prefix="errands-")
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
