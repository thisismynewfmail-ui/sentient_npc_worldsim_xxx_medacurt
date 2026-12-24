"""Those who work in the great works of a metropolis, and nowhere else.  staff.py has what they have in common with the eleven of a smaller works - how they
are taken on, what they notice, how they go after somebody; here is who they are (GRAND) and what only they do (Ways).

Twelve frames that are made on the house's own bench (catalog.py WORKS_ONLY; web/js/android/frames3.js), and four that anybody might meet.  What each does it
does to the works: the stoker's shovel is what the presses run on, the overseer's finger is what comes down on the switch, the scribe's paper is read out at
the desk.
"""
import math
import random

from .. import catalog as K
from .. import persona as AP

# the beat; its stations, or spots (SPOTS), the first where it stands most;  what it is built as;  what the desk calls it
GRAND = [
    ("scale", ("desk",), "basic", "The counter"), ("scale2", ("desk2",), "basic", "The other counter"), ("shop", ("till", "shelves"), "fembot", "The shop"), ("guide", ("gallery",), "nandroid", "The public gallery"),
    ("desk", ("console", "mains"), "overseer", "The desk"),
    ("hooks", ("riggerA", "strapA", "riggerB", "strapB", "riggerC", "strapC"), "gibbon", "The hooks"),
    ("west", ("turnB", "bleedA", "turnA", "bleedB", "assessB", "faceB", "faceC", "turnC", "bleedC"), "gibbon", "The west lines"),
    ("east", ("turnD", "bleedD", "assessD", "peelD", "turnE", "bleedE", "peelE"), "gibbon", "The east lines"),
    ("rosettes", ("rosette1", "frame1", "gut1"), "shears", "The first Rosette"), ("rosettes2", ("rosette2", "frame2", "gut4"), "shears", "The second Rosette"),
    ("minds", ("oculist", "voicerA", "reader", "quorumA"), "looker", "Heads"), ("minds2", ("voicerB", "quorumB", "packA"), "looker", "Heads, the far side"),
    ("choir", ("choir", "quorumA", "poleA"), "maestro", "The Choir"), ("hands", ("row", "grip", "stringA", "stringB", "poleA", "poleB"), "hod", "Hands"),
    ("faces", ("dryer", "tailorA", "tailorB", "packB"), "milliner", "Faces"),
    ("legs", ("truing", "crank", "packC"), "labor", "Legs"), ("flat", ("calender", "spreader", "kiln"), "shears", "Rolled flat"),
    ("scrap", ("jaw", "teethA", "teethB", "tip", "bay"), "hod", "Scrap"), ("boxes", ("dropB", "dropA", "boxB"), "labor", "The boxes"),
    ("fire", ("potA", "potC", "wheelA", "wheelC", "tankA"), "stoker", "The west pots"), ("fire2", ("potB", "potD", "wheelB", "wheelD", "tankD"), "stoker", "The east pots"),
    ("boilers", ("boilerA", "boilerB", "drumA", "drumB"), "stoker", "The boilers"), ("lungs", ("lungsA", "dynamoA", "drumC", "drumD"), "labor", "The Lungs"),
    ("words", ("helixN", "helixW", "helixE", "helixS"), "scribe", "Last words"), ("words2", ("lowN", "lowE", "lowS"), "scribe", "Last words, below"),
    ("dock", ("dock",), "drayman", "The dock"),
    ("yard", ("patrolG",), "mastiff", "On the prowl"), ("yard2", ("patrolM",), "mastiff", "On the prowl, upstairs"),
    ("bits", ("patrolG",), "gleaner", "Bits"), ("bits2", ("patrolM",), "gleaner", "Bits, upstairs"), ("bits3", ("patrolT",), "gleaner", "Bits, at the top"), ("bits4", ("patrolF",), "gleaner", "Bits, at the bottom"),
]
# places that are at no machine: (x, h, z, which way it faces)
SPOTS = {"desk": (16.5, 0, 10.5, 0), "desk2": (28.5, 0, 10.5, 0), "till": (71.5, 0, 11.5, 0), "shelves": (66.5, 0, 8.5, 0), "gallery": (30.5, 12, 11.2, 2), "gallery2": (70.5, 12, 11.2, 2),
         "helixN": (50.5, 24, 24.5, 2), "helixW": (31.5, 24, 43.5, 1), "helixE": (69.5, 24, 43.5, 3), "helixS": (50.5, 24, 62.5, 0), "lowN": (44.5, 0, 24.5, 2), "lowE": (69.5, 0, 46.5, 3), "lowS": (44.5, 0, 62.5, 0)}
FLOOR = {"patrolG": 0, "patrolM": 12, "patrolT": 24, "patrolF": -12}

HISTORY2 = {
    "overseer": "{name} was the first thing that was put into this building, and the building was put round it. It has never been below the glass. It knows all of them by number, and it has a drawer for the ones it liked.",
    "stoker": "{name} was a night watchman's stove. In {years} years the fire has gone out twice, and both times somebody was sorry.",
    "gibbon": "{name} hung curtains in a theatre. It was put up on the rails for one afternoon to free a hook. It has not come down in {years} years, and there is nobody who can reach to ask it.",
    "shears": "{name} cut cloth, and then hair, and then somebody noticed how clean the edges were. It has made {n} cuts in {years} years. It has been thanked once.",
    "hod": "{name} carries. It has carried since before there was a lift. Some of what is in the basket has been in there for years and has stopped letting go.",
    "looker": "{name} looked for flaws in lenses, eleven hours a day, for {years} years. It has never found out what the lenses were for. It finds eyes very interesting.",
    "scribe": "{name} took down telegrams for the dead letter office. It has {n} last words on its skirt, both sides. It would like to be read one day. It would like to be asked what they add up to.",
    "mastiff": "{name} was four porters and a door magnet. It does not know that. It knows the smell of anybody who has ever run.",
    "maestro": "{name} led the band in a spa hotel for {years} seasons. The hotel closed; the band is still with it, in a manner of speaking. It has never had such an A.",
    "gleaner": "{name} was a pianist's hands. Nobody knows whose idea it was. It has a place it keeps things in, and one day somebody will find it.",
    "milliner": "{name} dressed windows on the avenue for {years} years. It was told that the faces were the trouble: that they always looked the same. It has seen to that.",
    "drayman": "{name} had a round, and a horse, and knew every door on it. It has the same round now, but nobody opens. It blows the horn anyway.",
}


def kind_of(n):
    """Which of the twelve it is, or None."""
    t = n.part("torso") if n is not None else None
    if t is None or t["c"] != "errand":
        return None
    k = K.model("errand", t["m"])["key"]
    return k if k in K.WORKS_ONLY else None


def build_as(cls):
    """(class, model) for a beat: one of the twelve by name, or a class of which any will do."""
    return ("errand", K.INDEX["errand"][cls]) if cls in K.INDEX["errand"] else (cls, None)


def spots(p, want):
    """[(name, place, which way, what it looks at)] for a beat's spots that are no machine."""
    out = []
    for k in want or ():
        if k in SPOTS:
            x, h, z, f = SPOTS[k]
            dx, dz = ((0, -1), (1, 0), (0, 1), (-1, 0))[f]
            out.append((k, p.pl.p(x, h, z), p.pl.face(f), p.pl.p(x + dx * 3.0, h + 1.4, z + dz * 3.0)))
        elif k in FLOOR:
            h = FLOOR[k]
            L = roam(p, h)
            rng = random.Random(len(L) * 7 + h)
            for q in rng.sample(L, min(6, len(L))):
                out.append((k, p.pl.p(q[0] + 0.5, h, q[2] + 0.5), 2, p.pl.p(q[0] + 0.5, h + 0.6, q[2] + 2.0)))
    return out


def roam(p, h):
    """Where one can walk to on a floor (behind the wall), a cell in so many."""
    got = p.__dict__.setdefault("_roam", {})
    if h not in got:
        got[h] = sorted(c for c in p.lay.reach if c[1] == h and 14 < c[2] < 72 and (c[0] * 7 + c[2] * 3) % 11 == 0)
    return got[h]


# what each would rather do: (which of Ways, how much)
LIKES = {
    "overseer": (("run_it", 3.2), ("tannoy", 1.5), ("judge", 2.0), ("lever", 1.0), ("rite", 0.4), ("visitor", 5.0)),
    "stoker": (("shovel", 4.2), ("taunt", 1.2), ("fire", 1.4), ("gossip", 0.5), ("mock", 0.5), ("visitor", 4.0), ("rite", 0.4)),
    "gibbon": (("dangle", 4.0), ("swing", 2.6), ("taunt", 1.0), ("gossip", 0.4), ("visitor", 3.0), ("mock", 1.0)),
    "shears": (("snip", 3.6), ("whet", 1.8), ("watch", 1.4), ("taunt", 1.0), ("visitor", 4.0), ("rite", 0.5)),
    "hod": (("haul", 3.6), ("toss", 1.4), ("taunt", 0.8), ("gossip", 0.8), ("visitor", 3.0), ("lever", 0.8)),
    "looker": (("peer", 4.0), ("watch", 1.2), ("lever", 0.8), ("visitor", 4.0), ("polish", 0.8), ("rite", 0.4)),
    "scribe": (("words", 4.6), ("read_out", 1.6), ("visitor", 4.0), ("rite", 0.6)),
    "mastiff": (("prowl", 4.0), ("bark", 3.0), ("sniff", 5.0)),
    "maestro": (("conduct", 4.0), ("watch", 0.8), ("taunt", 0.8), ("visitor", 4.0), ("rite", 0.6)),
    "gleaner": (("glean", 5.0), ("pester", 1.4)),
    "milliner": (("try_on", 3.0), ("fit_one", 2.6), ("polish", 0.8), ("visitor", 4.4), ("gossip", 0.8)),
    "drayman": (("horn", 2.0), ("chalk", 2.6), ("gossip", 0.5), ("visitor", 4.0), ("lever", 0.8)),
}


class Ways:
    """What only they do.  Each a generator, as Tend's own are (staff.py); True: it was done."""

    def _whom(self, r, hung=False, up=9.0):
        """Somebody awake and within reach of the eye: the nearest one it has not just been at."""
        out, now = [], self.ctx.now()
        for c in self.p.c.values():
            o = self.m.person(c.get("aid") or "")
            if o is None or o.body.unconscious or hung and not c.get("hung") or now - o.__dict__.get("_teased", -99.0) < 25.0:
                continue
            d = math.hypot(o.pos[0] - self.n.pos[0], o.pos[2] - self.n.pos[2])
            if d < r and -3.0 < o.pos[1] - self.n.pos[1] < up:
                out.append((d, c, o))
        return min(out, key=lambda q: q[0]) if out else None

    def _wander(self, h=None, near=None, r=14.0):
        """To somewhere else on the same floor."""
        p, n = self.p, self.n
        a, b, c = p.pl.back(*(near or n.pos))
        L = [q for q in roam(p, round(b / 12.0) * 12 if h is None else h) if 3.0 < math.hypot(q[0] - a, q[2] - c) < r]
        if not L:
            return False
        return (yield from self._to(p.pl.cell(*random.choice(L)), 0.8))

    # ---- the overseer
    def _run_it(self, sid, mid):
        """At the desk: something in the house goes faster, or slower, or begins again.  It does it with one finger."""
        p, n = self.p, self.n
        yield from self.act("work", random.uniform(2.0, 3.6), at=mid)
        run = [s for s in p.st.values() if s["runs"] and s["on"] and not s.get("hand") and s["k"] not in ("console", "mains", "well", "dock", "assize")]
        if not run or self.st.ps.desk.key == p.key:
            return True
        s = random.choice(run)
        v = random.choice((0.7, 1.2, 1.3, 1.4))
        s["pace"] = v
        p.tell("st", s["id"], p.view_st(s))
        p.__dict__.setdefault("fiddled", []).append([s["id"], self.ctx.now() + random.uniform(20.0, 45.0)])
        from . import stations as S
        self.st.say(p, n, "s_faster" if v > 1 else "s_slower", 0.8, 3.0, what=S.KIND[s["k"]]["label"].replace("The ", "the ", 1))
        self.fx("lever", mid, k=0.4)
        yield from self.act("examine", random.uniform(1.6, 3.0), at=mid)
        return True

    def _tannoy(self, sid, mid):
        p, now = self.p, self.ctx.now()
        if now - p.__dict__.get("_called", -999.0) < 75.0:
            return False
        p._called = now
        from . import talk as TK
        L = [q for q in p.c.values() if q.get("aid") and q["k"] == "unit"]
        c = random.choice(L) if L else None
        nm = ((self.st.s.npcs.index.get(c["aid"]) or {}).get("first") or c.get("nm")) if c else "whoever is left"
        line = TK.staff(random, "s_tannoy", self.n.ad.get("manner") or "clerk", _said=self.st.said, n=(c.get("tag") or p.count_.get("in", 0)) if c else 0, who=nm or "whoever that is", tag=p.count_.get("ended", 0))
        yield from self.act("reach", 1.0, at=mid)
        if line:
            p.call(line, self.n.id)
        yield from self.act("idle", random.uniform(2.5, 4.0), at=mid, pose="head_tilt")
        return True

    def _judge(self, sid, mid):
        """Whoever is at the glass just now: it would like to do this one itself."""
        p, desk = self.p, self.st.ps.desk
        if desk.key == p.key or not getattr(p, "decide", None):
            return False
        s = p.st["assize"]
        t = 0.0
        while not s["runs"] and t < 6.0:
            t += self.dt
            yield
        q = desk.asking(p)
        o = self.m.person((q or {}).get("aid") or "")
        if o is None:
            return False
        yield from self.turn(o, random.uniform(1.0, 1.8), "examine")
        self.st.say(p, self.n, "s_window", 0.9, 2.0, who=o.d["first"])
        yield from self.turn(o, random.uniform(1.2, 2.2), "idle", "head_tilt")
        to = random.choice(("ru", "ru", "rc", "rl", "x", "care"))
        if p.decide(to, self.n.id):
            self.fx("lever", mid, k=0.6)
            yield from self.turn(o, random.uniform(1.6, 2.6), "wave" if random.random() < 0.4 else "idle")
        return True

    # ---- the stoker
    def _shovel(self, sid, mid):
        """What burns in there, and what does not want to."""
        p, s = self.p, self.p.st.get(sid)
        k = s["k"] if s else None
        for _ in range(random.randint(2, 4)):
            yield from self.act("swing", 1.5, at=mid)
            if k == "boiler":
                s["fuel"] = min(100.0, s.get("fuel", 60.0) + 4.0)
                p.tell("cue2", sid, "flare", 1.6)
            elif k in ("crucible", "caster"):
                p.tell("cue2", sid if k == "crucible" else "pot" + sid[-1], "flare", 1.8)
            yield from self.act("idle", random.uniform(0.3, 0.9), at=mid)
        self.st.say(p, self.n, "s_shovel", 0.5, 5.0)
        return True

    # ---- the gibbon
    def _dangle(self, sid, mid):
        """Down beside somebody on a hook, the other way up, and a word."""
        got = self._whom(11.0, True)
        if not got:
            return False
        _, c, o = got
        o._teased = self.ctx.now()
        if not (yield from self._to(self.p.pl.cell(*self._beside(o.pos)), 1.4)):
            return False
        if o.id not in self.ctx.active:
            return True
        yield from self.turn(o, random.uniform(1.0, 1.8), "examine")
        self.st.say(self.p, self.n, "s_dangle", 1.0, 1.5, who=o.d["first"])
        o.look = ("ent", self.n.id)
        yield from self.turn(o, random.uniform(2.4, 3.6), "talk")
        if random.random() < 0.6 and c["id"] in self.p.c:
            self.p.tell("jolt", c["id"], 1.3)
            o.mind.feel("fear", 0.5, self.n.id, "it gave my hook a push, to see how far I would go", None, self.ctx.now())
            AP.say(self.ctx, o, "p_prodded", 0.8, force=True)
            yield from self.turn(o, random.uniform(1.6, 2.6), "clap" if random.random() < 0.4 else "idle")
        return True

    def _beside(self, pos):
        """The nearest place on its own floor from which one can get at whoever hangs there."""
        a, h, b = self.p.pl.back(*pos)
        me = self.p.pl.back(*self.n.pos)[1]
        L = [c for c in self.p.lay.reach if abs(c[1] - me) < 1.5]
        return min(L, key=lambda c: abs(c[0] + 0.5 - a) + abs(c[2] + 0.5 - b)) if L else (int(a), int(me), int(b))

    def _swing(self, sid, mid):
        return (yield from self._wander(r=22.0))

    # ---- the shears
    def _snip(self, sid, mid):
        """Open; shut.  Quite near."""
        got = self._whom(7.0)
        if not got:
            return False
        _, c, o = got
        o._teased = self.ctx.now()
        yield from self.turn(o, random.uniform(0.6, 1.2), "examine")
        self.st.say(self.p, self.n, "s_snip", 0.9, 2.0, who=o.d["first"])
        for _ in range(random.randint(1, 3)):
            yield from self.turn(o, 0.7, "jab")
            self.fx("snip", (o.pos[0], o.pos[1] + 1.2, o.pos[2]), k=0.6)
            yield from self.turn(o, random.uniform(0.3, 0.8), "idle", "head_tilt")
        if o.id in self.ctx.active and not o.body.unconscious:
            o.mind.feel("fear", 0.5, self.n.id, "it shut them where my arm had been a moment before", None, self.ctx.now())
            AP.say(self.ctx, o, random.choice(("p_prodded", "p_please")), 0.7, force=True, who="you")
        yield from self.turn(o, random.uniform(1.4, 2.4))
        return True

    def _whet(self, sid, mid):
        yield from self.act("work", random.uniform(2.6, 4.4), at=mid)
        self.fx("whet", (self.n.pos[0], self.n.pos[1] + 1.2, self.n.pos[2]), k=0.5)
        self.st.say(self.p, self.n, "s_whet", 0.5, 5.0)
        yield from self.act("examine", random.uniform(1.0, 2.0), at=mid)
        return True

    # ---- the hod
    def _haul(self, sid, mid):
        """An arm off this belt, into the basket, and on to the heap on the ground floor by way of whoever is hanging in between."""
        c = self._off_belt(4.2)
        if c is None:
            return (yield from self._wander(r=16.0))
        p = self.p
        it = p.pos_of(c)[0]
        self.face(it)
        yield from self.act("pickup", 1.0, at=it)
        if c["id"] not in p.c or c["at"][0] != "e":
            return True
        eid, s = c["at"][1], c["at"][2]
        drop = self._in_hand(c)
        try:
            yield from self.act("examine", random.uniform(1.0, 2.0), held="android_part")
            self.st.say(p, self.n, "s_haul", 0.6, 4.0)
            yield from self._wander(r=12.0)
            got = self._whom(6.0)
            if got:
                yield from self.turn(got[2], random.uniform(1.6, 2.6), "wave")
                AP.say(self.ctx, got[2], "p_watch", 0.6, force=True)
        finally:
            drop()
            if c["id"] in p.c:
                near = min((e for e in p.e if p.lay.ed[e]["k"] == "belt" and p.lay.ed[e].get("b") not in ("store", None) and e in ("A", "B", "arm2", "leg2", "gr", "G", "tb", "A2")), key=lambda e: math.dist(p.pl.p(*p.lay.at(e, p.lay.near(e, p.pl.back(*self.n.pos)))[0]), self.n.pos), default=eid)
                if near not in ("tb", "G") and not self._fits(near, c):
                    near = eid
                p.put_on(c, near, p.lay.near(near, p.pl.back(*self.n.pos)) if near != eid else s)
        return True

    @staticmethod
    def _fits(eid, c):
        leg = str((c.get("part") or {}).get("s", "")).endswith("leg")
        return leg if eid in ("B", "leg2") else not leg

    # ---- the looker
    def _peer(self, sid, mid):
        got = self._whom(6.5)
        if not got:
            yield from self.act("examine", random.uniform(2.0, 4.0), at=mid)
            return True
        _, c, o = got
        o._teased = self.ctx.now()
        yield from self.turn(o, random.uniform(1.2, 2.2), "examine")
        self.st.say(self.p, self.n, "s_peer", 0.9, 2.0, who=o.d["first"], n=c.get("grade") or "?")
        o.look = ("ent", self.n.id)
        yield from self.turn(o, random.uniform(2.6, 4.2), "examine")
        if o.id in self.ctx.active and not o.body.unconscious:
            o.mind.feel("fear", 0.35, self.n.id, "it looked into me until it found something, and it did not say what", None, self.ctx.now())
            AP.say(self.ctx, o, random.choice(("p_please", "p_prodded")), 0.5, force=True, who="you")
        return True

    # ---- the scribe
    def _words(self, sid, mid):
        """Is there anything you would like to add?"""
        got = self._whom(12.0, up=12.0)
        if not got:
            return False
        _, c, o = got
        p, now = self.p, self.ctx.now()
        o._teased = now
        yield from self.turn(o, random.uniform(0.6, 1.2), "examine")
        if not self.st.say(p, self.n, "s_words", 1.0, 2.0, who=o.d["first"]):
            return False
        o.look = ("ent", self.n.id)
        yield from self.turn(o, random.uniform(2.4, 3.4), "write")
        if o.id not in self.ctx.active or o.body.unconscious:
            return True
        said = AP.say(self.ctx, o, "p_words", 1.0, force=True, who="you")
        if said:
            p.__dict__.setdefault("words_", []).append([round(now, 1), o.d["first"], said])
            del p.words_[:-60]
            p.book("words", "%s: \"%s\"" % (o.d["first"], said))
            yield from self.turn(o, random.uniform(3.0, 4.4), "write")
            self.st.say(p, self.n, "s_words_back", 0.7, 0.0, who=o.d["first"])
            yield from self.turn(o, random.uniform(1.6, 2.6))
        return True

    def _read_out(self, sid, mid):
        """Somebody else's, to whoever is listening."""
        L = self.p.__dict__.get("words_") or []
        if not L:
            return False
        _, who, text = random.choice(L[-20:])
        yield from self.act("read", random.uniform(1.4, 2.2), at=mid)
        self.ctx.say(self.n, "'%s' That was %s." % (text.strip(), who))
        yield from self.act("read", random.uniform(3.0, 4.6), at=mid)
        return True

    # ---- the mastiff
    def _prowl(self, sid, mid):
        for _ in range(random.randint(1, 3)):
            if not (yield from self._wander(r=30.0)):
                return False
            yield from self.act("look_around", random.uniform(0.6, 1.6))
        return True

    def _bark(self, sid, mid):
        got = self._whom(9.0)
        if not got:
            return False
        _, c, o = got
        o._teased = self.ctx.now()
        yield from self.turn(o, 0.6)
        for _ in range(random.randint(2, 4)):
            self.fx("bark", (self.n.pos[0], self.n.pos[1] + 0.7, self.n.pos[2]), k=0.7)
            yield from self.turn(o, random.uniform(0.35, 0.6), "jab")
        if c["id"] in self.p.c:
            self.p.tell("jolt", c["id"], 0.8)
        if o.id in self.ctx.active and not o.body.unconscious:
            o.mind.feel("fear", 0.5, self.n.id, "it has a magnet for a mouth, and I felt it pull", None, self.ctx.now())
            AP.say(self.ctx, o, "p_bark", 0.8, force=True)
        yield from self.turn(o, random.uniform(1.0, 2.0), "idle")
        return True

    def _sniff(self, sid, mid):
        """At the heels of somebody soft."""
        ctx, n, now = self.ctx, self.n, self.ctx.now()
        pl = ctx.s.player
        if not pl.body.alive or math.dist(pl.pos, n.pos) > 16.0 or abs(pl.pos[1] - n.pos[1]) > 3.0 or now - n.__dict__.get("_sniffed", -999.0) < 60.0 or self.p.pl.back(*pl.pos)[2] < 13.5:
            return False
        n._sniffed = now
        yield from self.up_to(pl.id, 1.8, 6.0, run=True)
        t = 0.0
        self.fx("growl", (n.pos[0], n.pos[1] + 0.6, n.pos[2]), k=0.6)
        while t < 3.6 and math.dist(pl.pos, n.pos) < 5.0:
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "examine"
            self.face(pl.pos)
            t += self.dt
            yield
        return True

    # ---- the kapellmeister
    def _conduct(self, sid, mid):
        """Whatever is in the frame, however many there are, sings."""
        p = self.p
        s = p.st.get("choir")
        yield from self.act("wave", 1.0, at=mid)
        self.st.say(p, self.n, "s_conduct", 0.6, 4.0)
        if s and s["on"] and not s["runs"] and s.get("pipes") and self.ctx.now() - s.get("sung", -99.0) > 40.0 and math.dist(p.pl.p(p.lay.st["choir"]["x"], p.lay.st["choir"]["h"], p.lay.st["choir"]["z"]), self.n.pos) < 9.0:
            s["sung"] = round(self.ctx.now(), 1)
            p.start(s, None, "x", "play", 8.4, [(0.6, "up", None), (1.4, "chord", 0), (3.0, "chord", 1), (4.6, "chord", 2), (6.2, "chord", 3)])
        yield from self.act("cheer", random.uniform(4.6, 7.6), at=mid)
        yield from self.act("idle", random.uniform(0.8, 1.6), at=mid, pose="arms_behind_back")
        return True

    # ---- the gleaner
    def _glean(self, sid, mid):
        """Everything small that has come off anybody."""
        p = self.p
        for _ in range(random.randint(2, 5)):
            if not (yield from self._wander(r=11.0)):
                return False
            yield from self.act("pickup", random.uniform(0.7, 1.2))
            p.stock["scrap_metal"] = min(400, p.stock.get("scrap_metal", 0) + 1)
            if random.random() < 0.3:
                self.st.say(p, self.n, "s_glean", 0.7, 5.0)
        return True

    def _pester(self, sid, mid):
        """Up on the foot of somebody."""
        got = self._whom(5.0)
        if not got:
            return False
        yield from self.turn(got[2], random.uniform(1.6, 3.0), "wave")
        self.p.tell("jolt", got[1]["id"], 0.4)
        return True

    # ---- the milliner
    def _try_on(self, sid, mid):
        """Another one.  What does it say?  (sp.fc: which face she has on - frames3.js)"""
        from ..errand import flag
        n = self.n
        yield from self.act("reach_up", 1.1, at=mid)
        flag(n, "fc", 1 + (int(n.__dict__.get("_sp", {}).get("fc") or 0) + random.randint(0, 3)) % 6)
        yield from self.act("examine", random.uniform(1.2, 2.0), at=mid)
        self.st.say(self.p, n, "s_face", 0.8, 3.0)
        yield from self.act("bow" if random.random() < 0.4 else "idle", random.uniform(1.4, 2.4), at=mid, pose="head_tilt")
        return True

    def _fit_one(self, sid, mid):
        """Against somebody who has none."""
        got = self._whom(9.0)
        if not got:
            return False
        _, c, o = got
        o._teased = self.ctx.now()
        yield from self.turn(o, random.uniform(1.0, 1.8), "reach")
        self.st.say(self.p, self.n, "s_fit" if c.get("bare") else "s_admire", 0.9, 2.0, who=o.d["first"])
        yield from self.turn(o, random.uniform(2.2, 3.4), "examine")
        if o.id in self.ctx.active and not o.body.unconscious:
            o.mind.feel("fear", 0.4, self.n.id, "she held somebody up to me, to see if it was my colour", None, self.ctx.now())
        return True

    # ---- the drayman
    def _horn(self, sid, mid):
        self.fx("horn", (self.n.pos[0], self.n.pos[1] + 1.5, self.n.pos[2]), k=0.8)
        yield from self.act("cheer", 1.6, at=mid)
        self.st.say(self.p, self.n, "s_horn", 0.8, 4.0)
        yield from self.act("idle", random.uniform(1.0, 2.0), at=mid)
        return True

    def _chalk(self, sid, mid):
        """So many of these, so many of those."""
        p = self.p
        yield from self.act("write", random.uniform(2.4, 4.4), at=mid)
        load = p.st["dock"].get("load") or []
        if load:
            self.st.say(p, self.n, "s_chalk", 0.6, 5.0, n=len(load))
        return True


def tidy(p, now):
    """What the overseer has put up or down goes back by itself."""
    L = p.__dict__.get("fiddled")
    while L and L[0][1] < now:
        sid, _ = L.pop(0)
        s = p.st.get(sid)
        if s and s.pop("pace", None) is not None:
            p.tell("st", sid, p.view_st(s))


__all__ = ["GRAND", "SPOTS", "HISTORY2", "LIKES", "Ways", "kind_of", "build_as", "spots", "roam", "tidy"]
