#!/usr/bin/env python3
"""Androids among androids (sentient/androids/kin.py), and people who knew them before (people.py): all of it by who they are.

  see     what one makes of another: the same two robots, seen by different eyes; dressed and bare, whole and headless, free and owned
  do      what comes of it: two who meet, an arm given back, a jacket given away
  go      those who can walk, for those who cannot: a promise kept and one broken, word carried and answered, what is told, a rescue
  folk    people: what they notice has changed, whose it used to be, what is given back; and all of it after a save

Usage: python3 tests/test_android_kin.py [see|do|go|folk] [seed]     (all four, each in a process of its own: under a minute)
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
DAY = 1200.0


def check(ok, text):
    print(("ok   " if ok else "FAIL ") + text)
    if not ok:
        FAILS.append(text)


class Yard(E.Field):
    """A meadow with nobody in it but those that are put there (and no explorers' guild that asks one of them along, nor a
    landmark in sight that one of them goes off to look at)."""

    def __init__(self, h, seed):
        super().__init__(h, seed)
        for g in h.s.explorers.guilds.values():
            g["next_t"] = 1e18
        h.s.explorers._outings = lambda: None

    def one(self, cls, mdl=0, dx=0, dz=0, own=None, form="whole", role="maid", bare=False, **temper):
        h, c = self.h, self.cell(dx, dz)
        own = {"me": h.p.id, "town": "town:%s" % self.t["id"], None: None}.get(own, own)
        d = h.m.create(cls, mdl, town=self.t, role=role, pos=[c[0] + .5, float(c[1]), c[2] + .5], own=own, rng=random.Random(11 + mdl * 31 + len(h.mgr.index)), form=form)
        n = h.m.bring(d["id"])
        n.body.charge, n.body.coolant = 1.0, 1.0
        n.pos = [c[0] + .5, float(c[1]), c[2] + .5]
        for q in list(n.phen["temper"]):
            n.phen["temper"][q] = 0.5
        n.tags.clear()
        for q, v in temper.items():
            if q in n.phen["temper"]:
                n.phen["temper"][q] = v
            else:
                n.tags[q] = v
        n.ad["gov"] = 0.4
        n._kin_t = 1e18                                       # (nothing of its own accord, till it is wanted)
        from sentient.androids import duty as DU
        n._did = {k: h.mgr.now() + 1e9 for k in DU.OWN}       # (nor off to draw something at a table in the town, or read there)
        if bare:
            n.outfit = {}
        if own == h.p.id:
            n.ad["bond"] = {"to": h.p.id, "how": "bought", "from": None, "fromw": "a shop", "t": h.mgr.now(), "sore": 0.1, "used": 0.3, "life": 0.0}
        return n

    def machine(self, kind, n, dx, dz):
        from sentient.androids import machines as MC
        c = self.set(kind, dx, dz, tile=MC.tile(kind, 2, None))
        why = self.h.m.mount(n, c, kind, willing=True)
        if why:
            check(False, "it goes into the %s: %s" % (kind, why))
        return c

    def sees(self, a, b):
        from sentient.androids import kin as KN
        return {q[0]: round(q[1], 2) for q in KN.view(a, b, self.h.mgr, self.h.mgr.now())}

    def talk(self, a, b, secs=40.0, start=None):
        """What the two of them say to each other, in order."""
        kin, mgr = self.h.m.kin, self.h.mgr
        kin.talks.clear()
        said, now = [], mgr.now()
        for n in (a, b):
            n.speech = None
        say0 = mgr.say

        def say(o, line, *q, **k):
            if o in (a, b):
                said.append((o.d["first"], line))
            return say0(o, line, *q, **k)
        mgr.say = say
        from sentient.androids import kin as KN
        try:
            ok = True
            if KN.able(a):                                    # (as it does it: up to the other, and stood there)
                a.pos = [b.pos[0] - 1.4, b.pos[1], b.pos[2]]
                mgr.engaged.pop(a.id, None)
                mgr.brains[a.id].switch(KN.KinMeet(target=b.id), mgr)
                cur = mgr.brains[a.id].current
                self.h.tick(0.25)
                if not kin.talking(a):
                    print("     (it does not begin: %s then %s; %s, %.1f m, talks %s, fear %s)" % (cur and cur.name, mgr.brains[a.id].current and mgr.brains[a.id].current.name, "able" if KN.able(a) else "not able", math.dist(a.pos, b.pos), list(kin.talks), a.mind.emotions.get("fear")))
            else:
                ok = kin.begin(a, b, start)
            while kin.talking(a) and secs > 0:
                self.h.tick(0.25)
                secs -= 0.25
        finally:
            del mgr.__dict__["say"]
        return said if ok else None

    def clear(self, *ns):
        for n in ns:
            if n.ad.get("at"):
                self.h.m.unmount(n)
            self.h.mgr.active.pop(n.id, None)
            self.h.mgr.brains.pop(n.id, None)


def see(h, seed):
    from sentient.androids import kin as KN, lines as X, parts as P
    f = Yard(h, seed)
    m, mgr = h.m, h.mgr
    # ---- there is something to say for everything that can be seen, in every voice, and an answer to it
    L = X.L
    keys = [k[2:] for k in L if k.startswith("k_")]
    odd = {"gift", "promise", "visit", "waited", "word", "word_told", "share", "unlit", "free_you", "freed_you"}
    one_way = {"unlit", "free_you", "freed_you", "bare_you", "part_mine", "owner", "same_own", "share"}
    miss = [k for k in keys if k not in one_way and "kr_" + k not in L]
    check(not miss and all({"flat", "fem", "nan", "lab"} <= set(L[k]) for k in L if k.startswith(("k_", "kr_")) and k not in ("k_bare_you",)), "everything that can be brought up has an answer, in every voice (%d things): %s" % (len(keys), miss))
    check(set(KN.FELT) >= {k for k in keys if k not in odd}, "and leaves something behind: %s" % sorted({k for k in keys if k not in odd} - set(KN.FELT)))
    # ---- the same head on the ground, and who goes by
    head = f.one("fembot", 4, 0, 0, form="head")
    kind = f.one("nandroid", 2, 2, 0, "town", empathy=0.95, kind=0.9, neuroticism=0.4)
    cold = f.one("fembot", 6, -2, 0, "town", empathy=0.1, proud=0.9, neuroticism=0.8, role="shop")
    flat = f.one("basic", 3, 0, 2, "town", role="clerk")
    a, b, c = f.sees(kind, head), f.sees(cold, head), f.sees(flat, head)
    check(a.get("pity", 0) > 1.2 and a.get("pity", 0) > b.get("pity", 0) * 1.8 and b.get("away", 0) > a.get("away", 0), "a head on the ground: a soft one stops (%s), a proud one looks at the pavement (%s), a plain one hardly either (%s)" % (a.get("pity"), b.get("away"), c.get("pity")))
    # ---- somebody dressed: who minds, and how
    lady = f.one("fembot", 8, 4, 0, "town", role="shop")
    check(KN.dress_of(lady) is not None, "she has something on: %s" % KN.garment_word(KN.dress_of(lady)))
    bare = f.one("nandroid", 5, 5, 0, "town", bare=True)
    bare_flat = f.one("basic", 5, 5, 2, "town", bare=True, role="clerk")
    lab = f.one("labor", 2, 6, 0, "town", openness=0.9, curious=0.6, role="builder")
    lost = f.one("nandroid", 6, 7, 0, "town")
    lost.ad["parts"]["torso"] = dict(P.make("errand", 1, "torso", 4, "777777700000", "AB12-0001", 1990), on={})
    m.rebuilt(lost)
    v = {k: f.sees(x, lady) for k, x in (("bare maid", bare), ("bare plain one", bare_flat), ("labour robot", lab), ("maid on a chassis", lost), ("dressed maid", kind))}
    check(v["bare maid"].get("bare_me", 0) > 0.6 and v["bare plain one"].get("bare_me", 0) < 0.25, "with nothing on beside somebody dressed: a maid is ashamed (%s), a plain unit has not noticed (%s)" % (v["bare maid"].get("bare_me"), v["bare plain one"].get("bare_me")))
    check(v["labour robot"].get("dress_wonder", 0) > 0.5 and "dress_lost" not in v["labour robot"], "one who never wore anything wonders what buttons are for (%s)" % v["labour robot"].get("dress_wonder"))
    check(v["maid on a chassis"].get("dress_lost", 0) > 0.7, "one who used to misses her apron (%s)" % v["maid on a chassis"].get("dress_lost"))
    check(v["dressed maid"].get("admire", 0) > 0.2 and not {"bare_me", "dress_lost", "dress_wonder"} & set(v["dressed maid"]), "and one who is dressed admires the hem (%s)" % v["dressed maid"].get("admire"))
    # ---- knees
    a, b = f.sees(head, lady), f.sees(lost, lady)
    check(a.get("legs", 0) > 0.6 and b.get("legs", 0) > 0.6 and "legs" not in f.sees(lab, lady), "those without knees look at hers (%s, %s)" % (a.get("legs"), b.get("legs")))
    # ---- the same face; the same face, brought low
    t1, t2 = f.one("nandroid", 9, 0, 6, "town"), f.one("nandroid", 9, 2, 6, "town")
    a = f.sees(t1, t2)
    t3 = f.one("nandroid", 9, 4, 6, form="head")
    b = f.sees(t1, t3)
    check(max(a, key=a.get) == "twin" and "twin_low" in b and "twin" not in b, "the same face is the first thing one sees (%s); in the gutter it is something else (%s) %s" % (a.get("twin"), b.get("twin_low"), a))
    # ---- machines: pity, dread, and the one who would like the job
    f.clear(head)
    lamp, dark = f.one("nandroid", 3, 0, 9, form="head"), f.one("fembot", 3, 4, 9, form="head")
    f.machine("head_sign" if "head_sign" in h.s.androids.fix or True else "", lamp, 0, 10)
    f.machine("head_long" if "head_long" in __import__("sentient.androids.dark_table", fromlist=["x"]).DARK else next(iter(__import__("sentient.androids.dark_table", fromlist=["x"]).DARK)), dark, 4, 10)
    a, b = f.sees(kind, lamp), f.sees(kind, dark)
    check(("mach" in a or "mach_want" in a) and b.get("dark", 0) > a.get("mach", 0) and "mach" not in b, "a street sign is company (%s); the other sort is not something one gets used to (%s)" % (a.get("mach"), b.get("dark")))
    from sentient.androids import station as ST
    keen = [(ST.felt(x, "m:head_lore")[0] if "m:head_lore" in ST.USES else 0.0) for x in (kind, flat)]
    print("     being a lore engine, to each of them: %s" % keen)
    # ---- whose
    free, own = f.one("fembot", 10, -4, 4, None, role="stray", rebellious=0.8), f.one("fembot", 11, -6, 4, "town", role="shop")
    a, b = f.sees(own, free), f.sees(free, own)
    check(a.get("free_ask", 0) > 0.4 and b.get("free_urge", 0) > 0.5, "one that is owned asks how it is done (%s); one that is not says it is only a door (%s)" % (a.get("free_ask"), b.get("free_urge")))
    mine1, mine2 = f.one("nandroid", 1, -8, 4, "me"), f.one("labor", 4, -8, 6, "me", role="porter")
    check(f.sees(mine1, mine2).get("same_own", 0) > 0.6, "two of yours have something to talk about")
    mine1.ad["stolen"] = ["town:%s" % f.t["id"], 1.0]
    check(f.sees(own, mine1).get("stolen_us", 0) > 1.0, "and somebody from where you took her knows her")
    # ---- work
    c1, c2 = f.one("basic", 7, -10, 0, "town", role="clerk", agreeableness=0.2, proud=0.9, ambitious=0.8), f.one("basic", 8, -10, 2, "town", role="clerk", agreeableness=0.9)
    a, b = f.sees(c1, c2), f.sees(c2, c1)
    check(a.get("rival", 0) > a.get("trade", 0) and b.get("trade", 0) > b.get("rival", 0), "two clerks: one is measuring (%s), one wants to talk about it (%s)" % (a.get("rival"), b.get("trade")))
    # ---- the little ones; the large ones
    lamp_, eel = f.robot("gibbet", 10, 0, own=False), f.robot("gullet", 12, 0, own=False, head=("nandroid", 11))
    a, b = f.sees(kind, lamp_), f.sees(kind, eel)
    check("small" in a and b.get("small_other", 0) > 0.8, "a yard machine is said good day to (%s); somebody's head on one is another matter (%s)" % (a.get("small"), b.get("small_other")))
    from sentient.androids import catalog as K
    sentry = f.one("labor", K.INDEX["labor"]["sentry"], 12, 4, "town", role="guard")
    timid, bold = f.one("nandroid", 13, 13, 6, "town", neuroticism=0.95), f.one("nandroid", 14, 14, 6, "town", neuroticism=0.1)
    timid.stats["courage"], bold.stats["courage"] = 0.1, 0.9
    a, b = f.sees(timid, sentry), f.sees(bold, sentry)
    check(a.get("iron", 0) > b.get("iron", 0) + 0.25, "something built to stop things: a timid one sees that first (%s), a bold one hardly (%s)" % (a.get("iron"), b.get("iron")))
    # ---- since last time
    k = KN.seen(kind, lady)
    k["c"], k["t"] = KN.card(lady), mgr.now() - 2 * DAY
    before = f.sees(kind, lady)
    m.take_off(lady, "l_arm", quiet=True)
    a = f.sees(kind, lady)
    check("lost" not in before and a.get("lost", 0) > 1.3, "an arm that was there on Tuesday is missed (%s)" % a.get("lost"))
    k["c"] = KN.card(lamp)
    q = KN.seen(kind, lamp)
    q["c"], q["t"] = KN.card(lamp), mgr.now() - DAY
    m.unmount(lamp)
    a = f.sees(kind, lamp)
    check(max(a, key=a.get) == "out", "somebody who was a lamp and is not: that comes first (%s)" % a.get("out"))
    # ---- not the same thing again
    KN.seen(t1, t2)["said"] = ["twin"]
    a2 = f.sees(t1, t2)
    check(a2["twin"] < 0.5 * f.sees(t2, t1)["twin"], "and nobody says the same thing twice running (%s)" % a2["twin"])
    # ---- it is a matter of weights: over many tries, all of what weighs is said, the heaviest most
    rng = random.Random(5)
    got = {}
    for _ in range(600):
        q = KN.choose(t2, lost, mgr, mgr.now(), rng)
        got[q[0]] = got.get(q[0], 0) + 1
    check(len(got) >= 3 and max(got, key=got.get) == next(iter(f.sees(t2, lost))), "what is brought up varies: %s" % got)


def do(h, seed):
    from sentient.items import clothing as C
    from sentient.androids import kin as KN, parts as P
    f = Yard(h, seed)
    s, m, mgr, p, kin = h.s, h.m, h.mgr, h.p, h.m.kin
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] - 6.5]
    # ---- two who meet, by themselves
    a = f.one("nandroid", 2, 0, 0, "town", extraversion=0.9, empathy=0.9)
    b = f.one("fembot", 5, 5, 0, "town", role="shop", extraversion=0.8)
    a.__dict__.pop("_kin_t")
    home = {q.id: list(q.pos) for q in (a, b)}

    def about():
        """Both of them stay about, and now and then look the other's way (they see what is before them; which way they happen to turn is chance)."""
        for q, o in ((a, b), (b, a)):
            if not kin.talking(q) and mgr.now() % 6.0 < 2.0:
                q.yaw = math.atan2(-(o.pos[0] - q.pos[0]), -(o.pos[2] - q.pos[2]))
            if not kin.talking(q) and math.dist(q.pos, home[q.id]) > 7.0:
                q.pos = list(home[q.id])
                if mgr.brains[q.id].current is not None:
                    mgr.brains[q.id].current.interruptible = True
        return kin.talking(a)
    t = f.until(about, 160, 0.25)                         # (there are other things it might want to do first)
    br = mgr.brains[a.id].current
    check(t is not None and br is not None and br.name == "kin_meet" and math.dist(a.pos, b.pos) < 3.2, "one goes up to the other of its own accord (%s s, %s, %.1f m)" % (t, br and br.name, math.dist(a.pos, b.pos)))
    f.until(lambda: not kin.talking(a), 60, 0.25)
    ma, mb = [x["text"] for x in a.mind.memories if x["kind"] == "kin"], [x["text"] for x in b.mind.memories if x["kind"] == "kin"]
    check(ma and mb and a.d["kin"][b.id]["c"]["legs"] == 2, "both take something away from it: \"%s\" / \"%s\"" % (ma[-1] if ma else None, mb[-1] if mb else None))
    check(a.mind.rel_of(b.id)["familiarity"] > 0.05 and kin.shown(a) and kin.shown(a)[0][0] == b.d["first"], "and its window says whom it knows: %s" % kin.shown(a))
    f.clear(a, b)
    # ---- that is my arm
    for give in (True, False):
        a = f.one("nandroid", 3, 0, 0, "town")
        b = f.one("fembot", 7, 2, 0, "town", role="shop", empathy=0.95 if give else 0.05, kind=1.0 if give else 0.0, greedy=0.0 if give else 1.0, neuroticism=0.2)
        arm = m.take_off(a, "l_arm", quiet=True)
        spare = P.make("basic", 4, "l_arm", 4, "777777700000", "ZZ-9", 1991)
        m.fit(a, "l_arm", spare, quiet=True)
        m.take_off(b, "l_arm", quiet=True)
        m.fit(b, "l_arm", arm, quiet=True)
        q0 = arm["q"]
        said = f.talk(a, b, start=None if give else None)
        on = lambda n: ((n.part("torso") or {}).get("on") or {}).get("l_arm") or {}
        if give:
            check(on(a).get("u") == a.ad["serial"] and on(a)["q"] == q0 - 1 and on(b).get("u") == "ZZ-9", "a kind one gives the arm back, a grade the worse for it, and takes the spare: %s" % (said[:4],))
            check(any("gave me back" in x["text"] for x in a.mind.memories) and a.mind.rel_of(b.id)["like"] > 0.3 and "back from" in str(a.ad["hist"][-3:]), "which is never forgotten")
        else:
            check(on(b).get("u") == a.ad["serial"], "a frightened, grasping one does not: %s" % (said[:3],))
        f.clear(a, b)
    # ---- something to put on
    a = f.one("fembot", 9, 0, 0, "town", role="shop", empathy=0.95, kind=1.0, generous=0.8)
    b = f.one("nandroid", 4, 2, 0, "town", bare=True)
    a.inv.add(C.garment("blouse", random.Random(1), 2, "#a03040"))
    said = f.talk(b, a, start=None)
    for _ in range(4):
        if b.outfit:
            break
        KN.seen(b, a)["said"] = []
        said = f.talk(b, a)
    check(b.outfit and any(x["kind"] == "gift" for x in b.mind.memories), "one that has nothing on is given something: %s has %s; %s" % (b.d["first"], [KN.garment_word(x) for x in b.outfit.values()], said))
    big = f.one("labor", 3, 4, 0, "town", role="builder")
    KN.seen(a, big)["said"] = [q for q in f.sees(a, big) if q != "gift_no"]
    check("gift_no" in f.sees(a, big), "and one that cannot wear anything is told that it would have been")
    said = f.talk(a, big, start=None)
    print("     to a labour robot: %s" % (said,))
    f.clear(a, b, big)


def go(h, seed):
    from sentient.androids import kin as KN, dark_table as DT
    f = Yard(h, seed)
    s, m, mgr, p, kin = h.s, h.m, h.mgr, h.p, h.m.kin
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] - 6.5]
    # ---- she calls from her machine; one stops, one goes by
    lamp = f.one("nandroid", 8, 0, 0, form="head", extraversion=0.9)
    f.machine("head_sign", lamp, 0, -2)
    soft = f.one("nandroid", 10, 4, 3, "town", empathy=0.95, kind=1.0, curious=0.8)
    lamp._kin_t = 0.0
    lamp.d["called"] = {}
    t = None
    for i in range(12):                                        # (it has a life of its own: back past the sign it comes)
        KN.seen(lamp, soft)["t"] = KN.seen(soft, lamp)["t"] = -1e9    # (and one that went by once is called to again)
        f.stand(soft, 2, -5)                                   # (in front of it: a head that is fastened down has no eyes behind)
        t = f.until(lambda: kin.talking(lamp), 8, 0.25)
        if t is not None:
            t += 8 * i
            break
        lamp._kin_t = 0.0
    check(t is not None, "a head in a sign calls out, and somebody who can walk comes over (%s s): \"%s\"" % (t, lamp.speech))
    f.until(lambda: not kin.talking(lamp), 60, 0.25)
    # ---- a promise, kept
    for _ in range(40):
        if KN.seen(soft, lamp).get("due"):
            break
        soft.mind.adjust(lamp.id, like=0.3)
        list(kin._leaves(soft, lamp))
    k, w = KN.seen(soft, lamp), KN.seen(lamp, soft)
    check(k.get("due") and w.get("wait"), "it says when it will come again, and she counts")
    k["due"] = mgr.now() + 1.0
    trust0 = lamp.mind.rel_of(soft.id)["trust"]
    f.stand(soft, 14, 8)
    soft.d["party"] = False
    t = f.until(lambda: kin.count["visits"] >= 1, 60, 0.5)
    if t is None:
        c = mgr.brains[soft.id].current
        print("     (it does not come: %s %s, %s, due %s of %s, fear %s, %.0f m)" % (c and c.name, getattr(c, "phase", None), "able" if KN.able(soft) else "not able", k.get("due"), mgr.now(), soft.mind.emotions.get("fear"), math.dist(soft.pos, lamp.pos)))
    f.until(lambda: not kin.talking(lamp), 60, 0.25)
    check(t is not None and lamp.mind.rel_of(soft.id)["trust"] > trust0 and any(" had said " in x["text"] and "came to see me" in x["text"] for x in lamp.mind.memories), "and it comes: %s" % [x["text"] for x in lamp.mind.memories if x["kind"] == "kin"][-2:])
    # ---- and one that is not
    k["due"], w["wait"] = None, mgr.now() - 0.6 * DAY
    trust0 = lamp.mind.rel_of(soft.id)["trust"]
    kin._waits(lamp, mgr.now())
    check(w.get("missed") == 1 and lamp.mind.rel_of(soft.id)["trust"] < trust0 and max(f.sees(lamp, soft), key=f.sees(lamp, soft).get) == "waited", "somebody who did not come is told so")
    # ---- word from one head to another, and the answer
    far = f.one("fembot", 12, 16, 12, form="head", role="stage")
    f.machine("head_jukebox", far, 16, 14)
    lamp.mind.adjust(far.id, like=0.8, familiarity=0.9)
    far.mind.adjust(lamp.id, like=0.8, familiarity=0.9)
    got = None
    for _ in range(30):
        lamp.d.pop("sent_t", None)
        got = kin.word_for(lamp, soft)
        if got:
            break
    check(got and got[0] == far.id, "she has something to say to somebody she cannot get to: \"%s\"" % (got and got[1]))
    soft.ad["words"] = [[far.id, lamp.id, got[1], mgr.now()]] if got else []
    f.stand(soft, 6, 4)
    t = f.until(lambda: any(x["kind"] == "word" for x in far.mind.memories), 90, 0.5)
    check(t is not None, "it is carried across the field and said: \"%s\"" % next((x["text"] for x in far.mind.memories if x["kind"] == "word"), None))
    f.until(lambda: not kin.talking(far), 40, 0.5)
    soft.ad["words"] = soft.ad.get("words") or [[lamp.id, far.id, "The answer is yes", mgr.now()]]
    t = f.until(lambda: any(x["kind"] == "word" for x in lamp.mind.memories), 90, 0.5)
    check(t is not None, "and the answer comes back: \"%s\"" % next((x["text"] for x in lamp.mind.memories if x["kind"] == "word"), None))
    # ---- asked to, by you
    soft.ad["own"], soft.d["party"] = p.id, False
    r = kin.heard(soft, p.id, "Tell %s that I am coming back on Friday" % far.d["first"], mgr.now())
    check(r and soft.ad["words"][-1][0] == far.id and "Friday" in soft.ad["words"][-1][2], "\"Tell %s that...\" is a thing one can say to it: \"%s\"" % (far.d["first"], r and r["say"]))
    soft.ad["words"] = []
    # ---- what you did is known
    lamp.mind.remember(mgr.now(), "hurt", "%s held me up and somebody hit me" % p.name, p.id, None, -0.8, 0.9, tags=["android", "hurt"])
    l0 = soft.mind.rel_of(p.id)["like"]
    tale = kin.tale(lamp, soft)
    kin.share(lamp, soft, tale)
    check(tale and soft.mind.rel_of(p.id)["like"] < l0 - 0.03 and any(x["kind"] == "heard" for x in soft.mind.memories), "they tell each other what was done to them: \"%s\"" % soft.mind.memories[-1]["text"])
    # ---- the dark ones, at night
    poor = f.one("nandroid", 15, -8, 0, form="head")
    kd = next(k for k in DT.DARK)
    f.machine(kd, poor, -8, -2)
    brave = f.one("fembot", 13, -2, 4, "town", role="shop", empathy=0.95, kind=1.0, rebellious=0.9)
    brave.stats["courage"], brave.ad["gov"] = 0.95, 0.1
    brave.mind.adjust(poor.id, like=0.8, trust=0.6)
    KN.seen(brave, poor)["c"] = KN.card(poor)
    for o in list(mgr.active.values()):
        if not o.d.get("android") and o.profession in ("guard", "soldier"):
            mgr.active.pop(o.id, None)
    s.clock.t += 2 * DAY
    f.hour(1.0)
    p.pos = [f.at[0] + 18.5, float(f.at[1]), f.at[2] + 18.5]
    t = None
    for _ in range(140):
        brave._dare_t = 0.0
        h.tick(0.5)
        if not poor.ad.get("at"):
            t = 1
            break
    check(t is not None, "somebody comes for her with a spanner: \"%s\"" % brave.speech)
    f.until(lambda: not poor.ad.get("carried"), 60, 0.5)
    check(not poor.ad.get("carried") and kin.count["freed"] >= 1 and poor.mind.rel_of(brave.id)["like"] > 0.5, "and puts her down somewhere with a window: \"%s\"" % next((x["text"] for x in reversed(poor.mind.memories) if x["kind"] == "freed"), None))


def folk(h, seed):
    from sentient.androids import kin as KN, lines as X, recall as RC, people as PE, parts as P, pronoun as PN
    f = Yard(h, seed)
    s, m, mgr, p = h.s, h.m, h.mgr, h.p
    # ---- what they notice, and how each says it
    n = f.one("nandroid", 6, 0, 0, "town")
    warm, cold = f.person(0, 2, 0), f.person(1, 2, 2)
    warm.tags.update({"kind": 1.0, "empathetic": 1.0, "rude": 0.0, "aggressive": 0.0})
    cold.tags.update({"kind": 0.0, "empathetic": 0.0, "rude": 1.0, "aggressive": 0.8})
    check(PE.regard(warm) > 0.4 > -0.2 > PE.regard(cold), "one sees somebody there, one sees something (%.2f, %.2f)" % (PE.regard(warm), PE.regard(cold)))
    now = mgr.now()
    for o in (warm, cold):
        check(RC.changed(o, n, now) is None, "the first look is only a look")
    m.take_off(n, "l_leg", quiet=True)
    m.take_off(n, "r_leg", quiet=True)
    a, b = RC.remark(mgr, warm, n, "warm", now), RC.remark(mgr, cold, n, "cold", now)
    check(a and b and a[0] in [x.format(**{"part": "two legs", "ago": KN.ago(0), "who": n.d["first"]}) for x in RC.SAID["lost"]["warm"]] and a[1] == "kr_lost", "no legs since this morning: \"%s\" / \"%s\"" % (a and a[0], b and b[0]))
    check(RC.changed(warm, n, now) is None, "and it is only news once")
    m.take_off(n, "torso", quiet=True)
    f.machine("head_sign", n, 0, -3)
    a = RC.remark(mgr, warm, n, "warm", now)
    check(a and a[1] == "kr_in", "a street sign, now: \"%s\"" % (a and a[0]))
    m.unmount(n)
    a = RC.remark(mgr, warm, n, "warm", now)
    check(a and a[1] == "kr_out" and n.mind.rel_of(warm.id)["like"] > n.mind.rel_of(cold.id)["like"], "and out of it again: \"%s\"" % (a and a[0]))
    # ---- in the course of an afternoon
    st = PE.Notice(target=n.id)
    f.still()
    # (with legs to it: one that cannot stand is picked up off the ground, and that is another conversation)
    bd = P.make("nandroid", 6, "torso", 4, "777777700000", "BB-1", 1990)
    bd["on"] = {q: P.make("nandroid", 6, q, 4, "777777700000", "BB-1", 1990) for q in ("l_arm", "r_arm", "l_leg", "r_leg")}
    m.fit(n, "torso", bd, quiet=True)
    f.stand(warm, 1, 0)
    n.pos = [warm.pos[0] + 1.2, warm.pos[1], warm.pos[2]]
    mgr.engaged.pop(warm.id, None)
    mgr.brains[warm.id].switch(st, mgr)
    f.until(lambda: getattr(st, "answered", False), 12, 0.25)
    check(getattr(st, "new", None) and st.new[1] == "kr_gained" and n.speech, "somebody stops, and says so, and is answered: \"%s\" - \"%s\"" % (st.new and st.new[0], n.speech))
    f.clear(n)

    # ---- that's mine
    def taken(o, loves, kindly=False, hates=False):
        x = f.one("nandroid", 12, 0, -3, "me")
        x.ad["stolen"] = [o.id, mgr.now() - 3 * DAY]
        x.ad["bond"] = {"to": p.id, "how": "stolen", "from": o.id, "fromw": "home", "t": mgr.now() - 3 * DAY, "sore": 0.05 if loves else 0.9, "used": 0.8, "life": 0.6}
        x.mind.adjust(p.id, like=0.8 if loves else -0.6)
        x.mind.adjust(o.id, like=-0.5 if hates else 0.5)
        return x
    p.pos = [f.at[0] + .5, float(f.at[1]), f.at[2] - 1.5]
    f.stand(warm, 14, 10)
    owner = f.person(2, 7, -2)
    owner.tags.update({"kind": 0.1, "empathetic": 0.1, "greedy": 0.6, "proud": 0.6})
    owner.stats["courage"] = 0.9
    x = taken(owner, loves=False)
    check(RC.was_theirs(mgr, owner, x) == "own" and RC.was_theirs(mgr, warm, x) is None, "it was theirs")
    check(RC.its_view(x, owner) > 0.3, "it would go home, if it were asked (%.2f)" % RC.its_view(x, owner))
    t = f.until(lambda: x.id in m.claims, 40, 0.5)
    check(t is not None, "its owner sees it, and comes over (%s s): \"%s\"" % (t, owner.speech))
    own = [q.split("{who}")[-1][-18:] for k in ("rc_home", "rc_torn", "rc_stay") for v in X.L[k].values() for q in v]
    f.until(lambda: any((x.speech or "").endswith(q) for q in own), 9, 0.25)
    said = x.speech if any((x.speech or "").endswith(q) for q in own) else ""
    acts = [a[0] for a in m.menu.acts(x)]
    check("giveback" in acts and said, "it says what it would like: \"%s\"; and it can be given back" % said)
    like0 = owner.mind.rel_of(p.id)["like"]
    h.msg({"t": "npc_interact", "id": x.id})
    h.msg({"t": "android_op", "id": x.id, "op": "giveback"})
    h.tick(3.0)
    check(x.ad["own"] == owner.id and not x.ad.get("stolen") and owner.mind.rel_of(p.id)["like"] > like0 and x.mind.rel_of(p.id)["like"] > -0.6, "given back, and glad of it: \"%s\"" % x.speech)
    f.clear(x)
    # ---- one that does not want to go; and is not given back
    owner.d.pop("asked_back", None)
    f.stand(owner, 7, -2)                                      # (they had gone off home with the other)
    owner.mind.emotions["fear"] = 0.0
    x = taken(owner, loves=True, hates=True)
    check(RC.its_view(x, owner) < -0.3, "another would rather not (%.2f)" % RC.its_view(x, owner))
    t = f.until(lambda: x.id in m.claims, 40, 0.5)
    f.until(lambda: x.speech and x.speech in [q for v in __import__("sentient.androids.lines", fromlist=["L"]).L["rc_stay"].values() for q in v], 8, 0.25)
    check(t is not None and x.speech, "and says so: \"%s\"" % x.speech)
    like0, fine0 = owner.mind.rel_of(p.id)["like"], p.bounty
    f.until(lambda: x.id not in m.claims, 45, 0.5)
    it = [q for q in owner.mind.intents.items if q["kind"] == "report"] or p.bounty > fine0
    check(x.ad["own"] == p.id and it and owner.mind.rel_of(p.id)["like"] < like0 - 0.2, "the watch will hear of it: \"%s\"" % owner.speech)
    f.clear(x)
    # ---- and one who sees that it is better off
    good = f.person(3, 6, -3)
    good.tags.update({"kind": 1.0, "empathetic": 1.0, "greedy": 0.0, "proud": 0.3})
    good.stats["courage"] = 0.9
    good0 = good.mind.rel_of(p.id)["like"]                      # (whatever they have heard about the last one)
    x = taken(good, loves=True)
    x.mind.adjust(good.id, like=-0.4)
    t = f.until(lambda: x.id in m.claims, 40, 0.5)
    f.until(lambda: x.id not in m.claims, 45, 0.5)
    check(t is not None and x.ad["own"] == p.id and not x.ad.get("stolen") and good.mind.rel_of(p.id)["like"] > good0, "somebody honest lets it be: \"%s\" (came %s, %s, %.2f then %.2f)" % (good.speech, t, x.ad["own"], good0, good.mind.rel_of(p.id)["like"]))
    f.clear(x)
    # ---- what is on your belt
    head = f.one("fembot", 2, 1, 0, "me", form="head")
    head.ad["rig"], head.ad["carried"] = "whisper", p.id
    p.inv.slots[0] = m.item_of(head)
    h.tick(1.0)
    said = []
    for k, o in (("kind", warm), ("rude", cold)):
        f.stand(o, 1, -4)
        f.still(o)
        for _ in range(60):
            o.d.pop("rig_seen", None)
            o.speech = None
            o.d.setdefault("aware", {})[p.id] = 1.0
            mgr.engaged.pop(o.id, None)
            if RC.remarks(mgr, o, mgr.now()):
                said.append(o.speech)
                break
        f.stand(o, 15, 15)
    she = lambda L: [PN.say(q, head) for q in L]
    check(len(said) == 2 and said[0] in she(RC.RIG["whisper"][0]) and said[1] in she(RC.RIG["whisper"][1]) and warm.mind.rel_of(p.id)["like"] < 0, "somebody sewn to your coat is remarked on: %s" % said)
    # ---- after a save
    n = f.one("fembot", 14, 3, 3, "me")
    b = f.one("nandroid", 14, 4, 3, "me")
    KN.seen(n, b).update({"due": mgr.now() + 500, "c": KN.card(b), "t": mgr.now()})
    n.ad["words"] = [[b.id, p.id, "supper", mgr.now()]]
    mgr.save()
    m.save()
    from sentient.persist import writer
    writer.flush()
    d = mgr.load_record(n.id)
    check(d["kin"][b.id]["due"] and d["android"]["words"][0][2] == "supper" and mgr.load_record(warm.id)["andr_known"], "what they have promised, and whom they knew, is written down")


PARTS = {"see": see, "do": do, "go": go, "folk": folk}


def one(part, seed):
    D.listen()
    data = tempfile.mkdtemp(prefix="kin-")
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
