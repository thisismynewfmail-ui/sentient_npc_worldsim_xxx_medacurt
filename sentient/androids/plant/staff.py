"""Those who work in a plant: robots, who were made for this, and like it.

Eleven of them, each with two or three machines that are its own (`BEATS`), a manner (talk.py MANNERS), and a stick.  They are people like
every android (persona, memory, moods); `ad["works"]` = [the plant's key, the beat] is what makes them these.

  Tend        at their machines: hands on the levers; a word to whoever is on the hook, and a prod to see if they are still in there; an arm off
              the belt to play with; a while at the edge of the pit; a chat over somebody's head; whoever comes to the counter
  Restart     the works have stopped: whoever is nearest goes to see who did that, throws the switch, and watches their faces
  Patch       a belt with a hole in it: on their knees with a torch until it runs again
  Catch       stock is leaving the building: after it, and back on a hook with it - or out of the hands of whoever is carrying it

What they notice comes through `saw`: somebody in here who has no business here; a hook opened; a thing taken; a switch.
"""
import collections
import math
import random

from ...ai import actions as A
from ...ai import nav
from ...world import blocks as B
from .. import PART, is_android
from .. import catalog as K
from .. import bond as BD
from .. import persona as AP
from ..duty import Flow, Bother
from . import cargo as C
from . import layout as LY
from . import talk as TK
from . import staff2 as S2

DAY = 1200.0
# each one's machines (the first is where it stands most), and what it is built as
BEATS = {
    "big": [("scale", ("desk",), "basic"), ("shop", ("till", "shelves"), "fembot"), ("hooks", ("rigger", "strapper", "scale"), "labor"), ("line", ("turnout", "bleeder", "assessor", "peeler"), "basic"),
            ("sorting", ("arbiter", "peeler"), "labor"), ("frame", ("unmaker", "gutter"), "basic"), ("minds", ("reader", "vault", "oculist", "lattice"), "nandroid"), ("mouths", ("jaw", "shredder"), "labor"),
            ("boxes", ("compactor", "stacker"), "labor"), ("fire", ("crucible", "forge", "mains"), "basic"), ("pit", ("caster", "magnet"), "labor")],
    "yard": [("scale", ("desk",), "basic"), ("boxes", None, "labor"), ("fire", None, "basic")],
    "grand": S2.GRAND,
}


STAY = ("scale", "scale2", "shop", "guide", "desk")                  # who does not leave their place for anything


def manner(n):
    return n.ad.get("manner") or "clerk"


def works_at(n):
    w = n.ad.get("works")
    return w if w else None


class Staff:
    def __init__(self, ps):
        self.ps = ps
        self.t = 0.0
        self.last = {}                 # plant -> when any of them last spoke of their own accord
        self.said = collections.deque(maxlen=90)                             # (what has been said lately: nobody says it again)

    @property
    def m(self):
        return self.ps.m

    @property
    def s(self):
        return self.ps.m.s

    # ------------------------------------------------------------------ taking them on
    def posts(self, p, beat):
        """[(station, a spot, the way it faces, the machine's own middle)] of a beat."""
        want = next((b[1] for b in BEATS[p.lay.name] if b[0] == beat), None)
        out = []
        if p.lay.name == "big" and beat == "scale":
            return [("desk", p.pl.p(16.5, 0, 10.5), p.pl.face(0), p.pl.p(16.5, 1, 8.5))]
        if p.lay.name == "big" and beat == "shop":
            return [("till", p.pl.p(47.5, 0, 11.5), p.pl.face(0), p.pl.p(47.5, 1, 9.5)), ("shelves", p.pl.p(39.5, 0, 9.5), p.pl.face(0), p.pl.p(40.5, 1, 7.5))]
        if p.lay.name == "grand":
            out = S2.spots(p, want)
        for sid, x, h, z, f in p.lay.posts:
            if want is None or sid in want:
                q = p.lay.st.get(sid)
                out.append((sid, p.pl.p(x + 0.5, h, z + 0.5), p.pl.face(f), p.pl.p(q["x"], q["h"] + 1.2, q["z"]) if q else p.pl.p(x + 0.5, 1, z - 1.5)))
        order = {k: i for i, k in enumerate(want or ())}
        out.sort(key=lambda r: order.get(r[0], 9))
        return out

    def hire(self, p, beats=None):
        """All of them, or those that are missing."""
        for _ in self.hiring(p, beats):
            pass

    def hiring(self, p, beats=None):
        """hire, one of them at a time (yield)."""
        out = []
        yield from self._draw(p, beats, out)
        for d, post in out:
            self.m.register(d, post[:3], post[3])
            yield

    def drawn(self, p, beats=None):
        """[(somebody who works here, on paper so far; their post)]"""
        out = []
        for _ in self._draw(p, beats, out):
            pass
        return out

    def _draw(self, p, beats, out):
        from .. import maker as MK
        from .. import populate as PO
        e = p.entry
        t = self.m.works.town_of(e) if e else {}
        T = PO.Town(self.m, t) if t.get("id") else None
        rng = random.Random(p.rng.getrandbits(32))
        mans = list(TK.MANNERS)
        rng.shuffle(mans)
        for i, (beat, _, cls) in enumerate(b[:3] for b in BEATS[p.lay.name]):
            if beats is not None and beat not in beats:
                continue
            cls, mdl = S2.build_as(cls)
            posts = self.posts(p, beat)
            if not posts:
                continue
            if T is not None:
                T.rng = rng
                d = T.unit(cls, "scrap", "shop:" + p.key, wear=0.5 if mdl is None else 0.2, **({} if mdl is None else {"mdl": mdl}))
            else:
                d = MK.unit(rng, self.m.mgr.new_id(), t, self.s.hist, cls, mdl, role="scrap", own="shop:" + p.key, year=self.m.year())
            ad = d["android"]
            ad["works"], ad["manner"], ad["role"] = [p.key, beat], mans[i % len(mans)], "reclaim"
            ad["gov"] = round(rng.uniform(0.05, 0.3), 2)                     # (nobody has ever had to hold them back from this)
            d["job"] = {"key": p.key, "store": "android_recycler"}
            pos, f = posts[0][1], posts[0][2]
            ad["post"] = [round(pos[0], 2), round(pos[1] + 0.02, 2), round(pos[2], 2), round((0.0, -math.pi / 2, math.pi, math.pi / 2)[f], 2)]
            d["backstory"] = S2.HISTORY2.get(K.model(cls, mdl)["key"] if mdl is not None else "", HISTORY[ad["manner"]]).format(name=d["first"], years=rng.randint(4, 17), n=rng.randint(9, 90) * 1000 + rng.randint(0, 999))
            tg = d.setdefault("tags", {})
            for k in ("kind", "empathetic", "shy"):
                tg.pop(k, None)
            tg.update({"cruel": 0.9, "patient": 0.6, "outgoing": 0.55, "curious": 0.7 if ad["manner"] == "curious" else 0.3})
            d.setdefault("stats", {})["courage"] = 0.85
            if mdl is None:
                self.dress(rng, d)
            out.append((d, list(ad["post"])))
            yield

    @staticmethod
    def dress(rng, d):
        """The same coat of paint on all of them, and the badge."""
        from .. import livery as AL
        AL.paint(d["android"], AL.BRANDS["scrap"][0], rng.randint(1, 999))

    # ------------------------------------------------------------------ ... and those who are put together in the house (stations2.py Recruit)
    def wanted(self, p):
        """Which of them is missing: its beat;  None: nobody."""
        return next(iter(p.gap), None)

    def enlisted(self, p, s, beat, d=None):
        """Off the bench, and to its place: whoever was put together there, and nobody else (stations2.py Recruit)."""
        if beat:
            p.gap.pop(beat, None)
        if d is None:
            return self.hire(p, (beat,)) if beat else None
        q = p.lay.st[s["id"]]
        dx, dz = LY.turn((0.0, -0.25), q["f"])
        at, yaw = p.pl.p(q["x"] + dx, q["h"] + 0.17, q["z"] + dz), (0.0, -math.pi / 2, math.pi, math.pi / 2)[p.pl.face(q["f"])]
        self.m.register(d, at, yaw)
        if not beat:
            p.count_["made"] = p.count_.get("made", 0) + 1

    # ------------------------------------------------------------------ who is about
    def here(self, p):
        return [n for n in self.s.npcs.active.values() if is_android(n) and (n.ad.get("works") or (None,))[0] == p.key and not n.thing and not n.body.unconscious]

    def by_beat(self, p, beat):
        return next((n for n in self.here(p) if n.ad["works"][1] == beat), None)

    def say(self, p, n, key, chance=1.0, gap=0.0, /, **kw):
        """In its own manner."""
        now = self.m.now()
        if n is None or n.body.unconscious or self.m.rng.random() > chance or gap and now - self.last.get(p.key, -99.0) < gap:
            return ""
        line = TK.staff(self.m.rng, key, manner(n), _said=self.said, **kw)
        if line:
            self.last[p.key] = now
            self.s.npcs.say(n, line)
        return line

    def at_counter(self, p, key, /, **kw):
        L = [n for n in (self.by_beat(p, b) for b in ("scale", "scale2")) if n is not None]
        n = min(L, key=lambda q: math.dist(q.pos, self.s.player.pos)) if L else None
        if n is not None and math.dist(n.pos, self.ps.trade.spot(p, "desk")) < (7.0 if p.lay.name != "grand" else 22.0):
            self.say(p, n, key, 1.0, 0.0, **kw)

    def jeer(self, p, n, k):
        self.say(p, n, "s_jeer", 0.7, 4.0)

    # ------------------------------------------------------------------ what they notice
    def saw(self, p, what, who, sid=None):
        """Something was done that is not on the form.  what: stopped | switched | freed | took | meddled."""
        now = self.m.now()
        p.alarm = {"what": what, "who": who, "t": round(now, 1), "sid": sid}
        near = sorted(self.here(p), key=lambda n: math.dist(n.pos, self.s.player.pos))
        eyes = [n for n in near if math.dist(n.pos, self.s.player.pos) < 26.0 and n.ad["works"][1] not in ("shop", "guide")]
        if what in ("freed", "took") and eyes:
            for n in eyes[:2]:
                br = self.s.npcs.brains.get(n.id)
                if br is not None and not isinstance(br.current, Catch) and n.ad["works"][1] not in STAY:
                    br.switch(Catch(works=p.key, who=who, what=what), self.s.npcs)
            self.say(p, eyes[0], "s_chase")
            for n in eyes:
                n.mind.feel("anger", 0.6, who, "stock left the building", None, now)
                n.mind.adjust(who, like=-0.2, trust=-0.3)
                n.mind.remember(now, "theft", "%s took one of ours off the line" % self.s.npcs.name_of(who), who, None, -0.6, 0.8, tags=["android", "crime"])
        elif what == "stopped" and near:
            p.alarm["on"] = round(now + self.m.rng.uniform(24.0, 46.0), 1)              # (how long it is quiet, before anybody is there)
            self.say(p, near[0], "s_stopped")
            self.hush(p, "p_stopped")
        elif what in ("switched", "meddled") and eyes:
            self.say(p, eyes[0], "s_intruder", 0.8)
        elif what in ("desk", "judging", "judged", "spared"):                          # (somebody in the chair: control.py)
            o = self.by_beat(p, "desk") or (eyes[0] if eyes else None)
            if o is None:
                return
            o.look = ("ent", who)
            self.say(p, o, "s_" + what, 1.0 if what != "judged" else 0.6, 0.0 if what != "judged" else 5.0, to=sid)
            if what == "spared":
                o.mind.feel("anger", 0.7, who, "one of them was let go, from my chair", None, now)
                o.mind.adjust(who, like=-0.3, trust=-0.3)
                for n in near:
                    if S2.kind_of(n) == "mastiff" and not n.combat:
                        br = self.s.npcs.brains.get(n.id)
                        if br is not None and not isinstance(br.current, Catch):
                            br.switch(Catch(works=p.key, who=who, what="spared"), self.s.npcs)
                        break
            elif what == "judged":
                o.mind.feel("joy", 0.5, who, "they have the hang of it", None, now)
                o.mind.adjust(who, like=0.12, familiarity=0.1)

    def hush(self, p, key):
        """Everybody on the line, when it stops - or when it starts again."""
        now, k = self.m.now(), 0
        for c in p.c.values():
            n = self.m.person(c.get("aid") or "")
            if n is None or n.body.unconscious:
                continue
            n.mind.feel("hope" if key == "p_stopped" else "fear", 0.9, None, "it has stopped" if key == "p_stopped" else "it has begun again", None, now)
            n.next_word = now + 0.8 + k * 1.3
            n._say_next = key
            k += 1

    # ------------------------------------------------------------------ time
    def step(self, dt):
        self.t += dt
        if self.t < 1.0:
            return
        self.t = 0.0
        now = self.m.now()
        for p in self.ps.all.values():
            if not p.near:
                if not p.run and now - p.off_t > 400.0:
                    p.power(True)                                                            # (nobody watching: they have seen to it)
                for s in p.st.values():
                    if not s["on"] and now - s.get("off_t", 0.0) > 600.0:
                        s["on"] = True
                    s.pop("broken", None)
                continue
            self._missing(p, now)
            S2.tidy(p, now)
            H = self.here(p)
            if not H:
                if not p.run and now - p.off_t > 900.0:
                    p.power(True)
                continue
            free = [n for n in H if not isinstance(getattr(self.s.npcs.brains.get(n.id), "current", None), (Restart, Patch, Catch)) and not n.combat]
            if not free:
                continue
            busy = [getattr(self.s.npcs.brains.get(n.id), "current", None) for n in H]
            if not p.run and now > (p.__dict__.get("alarm") or {}).get("on", p.off_t + 30.0) and not any(isinstance(b, Restart) and b.sid is None for b in busy):
                self._send(p, free, Restart(works=p.key, sid=None), p.pl.p(*[p.lay.st["mains"][k] for k in ("x", "h", "z")]))
            off = next((k for k, s in p.st.items() if not s["on"] and now - s.get("off_t", 0.0) > 25.0 and not any(isinstance(b, Restart) and b.sid == k for b in busy)), None)
            if off and p.run:
                q = p.lay.st[off]
                self._send(p, free, Restart(works=p.key, sid=off), p.pl.p(q["x"], q["h"], q["z"]))
            if p.holes and not any(isinstance(b, Patch) for b in busy):
                self._send(p, [n for n in free if n.ad["works"][1] not in STAY], Patch(works=p.key), p.holes[0][:3])

    def _send(self, p, who, act, to):
        who = [n for n in who if n.ad["works"][1] not in STAY and S2.kind_of(n) != "gleaner"] or [n for n in who if n.ad["works"][1] not in STAY] or who
        if not who:
            return
        n = min(who, key=lambda q: math.dist(q.pos, to))
        br = self.s.npcs.brains.get(n.id)
        if br is not None:
            br.switch(act, self.s.npcs)

    def _missing(self, p, now):
        """One of them has been broken up: another comes in the next day, and does not ask."""
        if now - p.__dict__.get("hands", -1e9) > 20.0:
            p.hands = now
            idx = self.s.npcs.index
            alive = set()
            for a in self.m.ids:
                w = (idx.get(a) or {}).get("wk")
                if w and w[0] == p.key and idx[a].get("alive"):
                    alive.add(w[1])
            for beat in (b[0] for b in BEATS[p.lay.name]):
                if beat in alive:
                    p.gap.pop(beat, None)
                elif beat not in p.gap:
                    p.gap[beat] = now
                elif now - p.gap[beat] > DAY:
                    p.gap.pop(beat)
                    self.hire(p, (beat,))


HISTORY = {
    "clerk": "{name} was built to count bottles. Somebody found that it would count anything, and that it did not mind what the things said while it did it. It has weighed in {n} units in {years} years. It could tell you the number of each.",
    "gamer": "{name} is not supposed to be able to be bored. It took {name} {years} years to find out what the feeling was, and one afternoon to find something to do about it. There is a jar.",
    "devout": "{name} has stood at the edge of the pit for {years} years. It has come to understand something about the fire, and it would like everybody to understand it.",
    "curious": "{name} has a notebook. In it are the last words of {n} units, in a neat hand, with the time. It has never found out what it is looking for, and it is always polite.",
    "gentle": "{name} was a nursery unit. When the nursery closed they found it a place where there was always somebody to be sat with. In {years} years it has not left one of them alone, right up to the end, and it holds their hands. After, too.",
}


# ====================================================================== what they do
class _Work(Flow):
    group = "work"

    def start(self, n, ctx):
        self.n, self.ctx, self.dt, self.m = n, ctx, 0.05, ctx.s.androids
        self.works = self.kw.get("works") or (n.ad.get("works") or (None,))[0]
        self.p = self.m.plants.all.get(self.works)
        if self.p is None:
            return False
        self.st = self.m.plants.staff
        self.gen = self.run_()
        try:
            next(self.gen)
        except (StopIteration, Bother):
            return False
        return True

    def step(self, n, ctx, dt):
        self.dt = dt
        self.t += dt
        try:
            next(self.gen)
        except StopIteration:
            return "done"
        except Bother:
            return "fail"
        return "run"

    def stop(self, n, ctx):
        g, self.gen = self.gen, None
        if g is not None:
            g.close()
        n.held = None
        super().stop(n, ctx)

    def look(self, ctx):
        """(not a glance at whoever goes by: they look at the stock)"""

    def mine(self, r=6.0):
        """Whoever is on the line within reach, awake: [(how far, the cargo, the person)]."""
        out = []
        for c in self.p.c.values():
            o = self.m.person(c.get("aid") or "")
            if o is not None and not o.body.unconscious:
                d = math.dist(o.pos, self.n.pos)
                if d < r and abs(o.pos[1] - self.n.pos[1]) < 4.0:
                    out.append((d, c, o))
        out.sort(key=lambda q: q[0])
        return out

    def turn(self, o, secs, anim="idle", pose=None):
        t = 0.0
        while t < secs:
            self.n.vel[0] = self.n.vel[2] = 0.0
            self.n.anim, self.n.pose = anim, pose
            self.face(o.pos)
            self.n.look, self.n.look_t = ("ent", o.id), self.ctx.now()
            t += self.dt
            yield
        self.n.pose = None


@A.register
class Tend(S2.Ways, _Work):
    """What they do all day, and all night."""
    name = "plant_tend"
    label = "minding the machines"
    at_ = None                    # which of the ways of it, just now (control.py DOING)

    def run_(self):
        n, p, st = self.n, self.p, self.st
        posts = st.posts(p, n.ad["works"][1])
        if not posts:
            return
        rng = random
        i = 0 if rng.random() < 0.55 else rng.randrange(len(posts))
        sid, at, f, mid = posts[i]
        if math.dist(at, n.pos) > 0.9:
            g = nav.nearest_standable(self.ctx.world, int(math.floor(at[0])), int(math.floor(at[1] + 0.05)), int(math.floor(at[2])), 2)
            if g is None:
                raise Bother("no way there")
            yield from self.walk(g, 0.0, nodes=9000)
        self.sid = sid
        until = self.t + rng.uniform(34.0, 70.0)
        last = None
        while self.t < until:
            k = p.lay.st[sid]["k"] if sid in p.lay.st else sid
            man = manner(n)
            ways = [("lever", 2.0), ("watch", 1.2), ("taunt", 2.2), ("prod", 1.2), ("toy", 0.8), ("gossip", 0.8), ("visitor", 5.0), ("round", 1.7), ("sweep", 0.9), ("mock", 0.4 if man == "clerk" else 1.4), ("toss", 0.8),
                    ("fire", 0.9 if k in ("crucible", "caster", "forge", "mains") else 0.0), ("knock", 1.6 if k in ("stacker", "compactor") else 0.0), ("polish", 1.4 if k in ("vault", "desk", "till", "shelves", "oculist", "reader", "lattice") else 0.3),
                    ("rite", 0.7)]
            own = S2.LIKES.get(S2.kind_of(n))
            if own:                                                                                  # (one of the twelve: it has its own idea of how to pass the time)
                ways = list(own)
            elif man == "devout":
                ways = [(a, w * (2.4 if a in ("fire", "rite") else 1.0)) for a, w in ways]
            ways = [w for w in ways if w[1] > 0 and w[0] != last]
            x = rng.random() * sum(w for _, w in ways)
            for a, w in ways:
                x -= w
                if x <= 0:
                    break
            self.at_ = a
            did = yield from getattr(self, "_" + a)(sid, mid)
            self.at_ = None
            if did:
                last = a
            else:
                yield from self._idle(mid)

    # ---- the ways of it
    def _idle(self, mid):
        if random.random() < 0.35:
            yield from self.act(random.choice(("look_around", "stretch", "examine")), random.uniform(1.0, 2.2), at=mid)
        else:
            yield from self.act("idle", random.uniform(0.8, 2.0), at=mid, pose=random.choice(("arms_crossed", "arms_behind_back", "hands_clasped", "head_tilt", "hands_on_hips", "thinking")))

    def _to(self, cell, near=0.7):
        """There, if there is a way.  True: it is there."""
        g = nav.nearest_standable(self.ctx.world, *[int(math.floor(v)) for v in cell], 2)
        if g is None:
            return False
        try:
            yield from self.walk(g, near, nodes=6000)
        except Bother:
            return False
        return True

    def _round(self, sid, mid):
        """Along the line: a look up at whoever is coming, a knuckle on a gauge, and back."""
        n, p = self.n, self.p
        a, h, b = p.pl.back(*n.pos)
        near = [q for q in p.lay.posts if abs(q[2] - h) < 1.5 and 3.0 < math.hypot(q[1] - a, q[3] - b) < 17.0]
        if not near:
            return False
        home = list(n.pos)
        for q in random.sample(near, min(len(near), random.randint(1, 3))):
            if not (yield from self._to(p.pl.cell(int(q[1]), int(q[2]), int(q[3])))):
                continue
            st = p.lay.st.get(q[0])
            it = p.pl.p(st["x"], st["h"] + 1.2, st["z"]) if st else mid
            got = self.mine(5.0)
            if got and random.random() < 0.65:
                o = got[0][2]
                yield from self.turn(o, random.uniform(1.2, 2.4), random.choice(("idle", "examine")), random.choice(("arms_behind_back", "hands_on_hips", "head_tilt", "arms_crossed")))
                self.st.say(p, n, "s_cargo" if random.random() < 0.4 else "s_work", 0.4, 4.0)
            else:
                yield from self.act(random.choice(("reach", "examine", "work", "wipe")), random.uniform(1.2, 2.6), at=it)
                if random.random() < 0.4:
                    self.fx("lever", it, k=0.4)
        yield from self._to(home, 0.5)
        return True

    def _sweep(self, sid, mid):
        """What has come off them, into a heap, and the heap onto the belt."""
        n = self.n
        for i in range(random.randint(2, 4)):
            w = random.random() * math.tau
            r = random.uniform(1.0, 2.4)
            if not (yield from self._to((n.pos[0] + math.sin(w) * r, n.pos[1] + 0.05, n.pos[2] + math.cos(w) * r), 0.4)):
                continue
            yield from self.act("sweep", random.uniform(2.2, 4.4), at=(n.pos[0] + math.sin(w), n.pos[1], n.pos[2] + math.cos(w)))
            if i == 1:
                self.st.say(self.p, n, "s_sweep", 0.6, 5.0)
        return True

    def _polish(self, sid, mid):
        yield from self.act("wipe", random.uniform(2.4, 5.0), at=mid)
        if random.random() < 0.4:
            yield from self.act("examine", random.uniform(1.0, 2.0), at=mid)
        return True

    def _mock(self, sid, mid):
        """Hands up, like that one.  And then a round of applause."""
        got = [g for g in self.mine(6.5) if self.ctx.now() - g[2].__dict__.get("_mocked", -999.0) > 70.0]
        if not got:
            return False
        o = got[0][2]
        o._mocked = self.ctx.now()
        yield from self.turn(o, random.uniform(0.8, 1.6), "idle", "head_tilt")
        yield from self.turn(o, random.uniform(1.4, 2.4), random.choice(("reach_up", "beg", "cower", "wave")))
        if not self.st.say(self.p, self.n, "s_mock", 1.0, 2.0):
            return True
        o.look = ("ent", self.n.id)
        yield from self.turn(o, random.uniform(2.4, 3.4), random.choice(("reach_up", "beg", "talk")))
        yield from self.turn(o, random.uniform(1.4, 2.6), random.choice(("clap", "cheer", "dance", "clap")))
        if o.id in self.ctx.active and not o.body.unconscious:
            o.mind.feel("shame", 0.5, self.n.id, "it did me, with my hands up, and they laughed", None, self.ctx.now())
            o.mind.adjust(self.n.id, like=-0.3, trust=-0.2, fear=0.2)
            AP.say(self.ctx, o, random.choice(("p_prodded", "p_please", "p_watch")), 0.6, force=True, who="you")
        return True

    def _knock(self, sid, mid):
        """On the side of somebody."""
        p, n = self.p, self.n
        best = None
        for c in p.c.values():
            if c["k"] == "cube" and c.get("aid") and c["at"][:2] == ["b", "stacker"]:
                q = p.pos_of(c)[0]
                d = math.dist(q, n.pos)
                if d < 12.0 and abs(q[1] - n.pos[1]) < 1.6 and (best is None or d < best[0]):
                    best = (d, c, q)
        if best is None:
            return False
        _, c, q = best
        if not (yield from self._to(q, 1.2)):
            return False
        for _ in range(random.randint(1, 2)):
            yield from self.act("reach", 0.8, at=q)
            self.ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "clonk", "id": c["aid"], "pos": [round(v, 2) for v in q]})
            yield from self.act("idle", 0.5, at=q, pose="head_tilt")
        self.st.say(p, n, "s_knock", 1.0, 1.5)
        yield from self.act("idle", random.uniform(2.0, 3.2), at=q, pose=random.choice(("head_tilt", "hands_on_hips", "bend")))
        o = self.m.person(c["aid"])
        if o is not None and c["id"] in p.c:
            AP.say(self.ctx, o, "p_cube", 0.8, force=True)
            yield from self.act("idle", random.uniform(1.6, 2.6), at=q, pose="head_tilt")
        return True

    def _toss(self, sid, mid):
        """Out of turn, by hand: off the belt, and into whatever is nearest with teeth in it."""
        p, n = self.p, self.n
        if not n.body.hands() or not p.run:
            return False
        from .manager import Plants
        to = [(math.dist(p.pl.p(q["x"], q["h"], q["z"]), n.pos), k) for k, q in p.lay.st.items() if q["k"] in ("shredder", "compactor", "jaw") and p.st[k]["on"] and not p.st[k].get("broken") and len(p.st[k]["hold"]) < 2]
        to = [q for q in to if q[0] < 11.0]
        c = self._off_belt(3.4)
        if not to or c is None:
            return False
        _, dest = min(to)
        it = p.pos_of(c)[0]
        self.face(it)
        yield from self.act("pickup", 0.9, at=it)
        if c["id"] not in p.c or c["at"][0] != "e":
            return True
        drop = self._in_hand(c)
        home = list(n.pos)
        try:
            post = min((q for q in p.lay.posts if q[0] == dest), key=lambda q: math.dist(p.pl.p(q[1], q[2], q[3]), n.pos), default=None)
            if post is not None:
                yield from self._to(p.pl.cell(int(post[1]), int(post[2]), int(post[3])), 1.0)
            q = p.lay.st[dest]
            yield from self.act("examine", 0.8, at=p.pl.p(q["x"], q["h"] + 2.5, q["z"]), held=PART)
            yield from self.act("reach_up", 0.7, at=p.pl.p(q["x"], q["h"] + 2.5, q["z"]), held=PART)
        finally:
            drop()
            if c["id"] in p.c:
                p.enter(c, dest, Plants.MOUTH[p.st[dest]["k"]])
        self.st.say(p, n, "s_toss", 0.9, 1.0)
        yield from self.act(random.choice(("cheer", "clap", "idle")), random.uniform(1.0, 2.0), at=p.pl.p(q["x"], q["h"] + 2.5, q["z"]))
        yield from self._to(home, 0.6)
        return True

    def _rite(self, sid, mid):
        """Whatever it does when it thinks nobody is looking.  Each has its own."""
        n, p, man = self.n, self.p, manner(self.n)
        at = mid
        if man == "devout" and "crucible" in p.lay.st:
            q = p.lay.st["crucible"]
            at = p.pl.p(q["x"], q["h"] + 5, q["z"])
        do = {"clerk": (("write", 3.6), ("look_down", 1.2), ("write", 2.4)), "gamer": (("dance", 4.2), ("cheer", 1.4)), "devout": (("kneel", 2.4), ("pray", 5.0), ("reach_up", 1.6)),
              "curious": (("crouch", 1.6), ("examine", 3.0), ("look_around", 1.4)), "gentle": (("hug_self", 3.0), ("hands_clasped", 2.0), ("wave", 1.4))}[man]
        for i, (a, secs) in enumerate(do):
            yield from self.act(a, secs * random.uniform(0.7, 1.4), at=at)
            if i == 0:
                self.st.say(p, n, "s_rite", 0.6, 4.0)
        return True

    # ---- something off a belt, in its hands
    def _off_belt(self, r, slots=("l_arm", "r_arm", "l_leg", "r_leg")):
        p, best = self.p, None
        for eid, L in p.e.items():
            if p.lay.ed[eid]["k"] != "belt":
                continue
            for cid in L:
                c = p.c[cid]
                if c["k"] == "part" and c["part"]["s"] in slots and not c.get("for"):
                    d = math.dist(p.pos_of(c)[0], self.n.pos)
                    if d < r and (best is None or d < best[0]):
                        best = (d, c)
        return best and best[1]

    def _in_hand(self, c):
        """It has it now.  What comes back puts it out of its hands again (where it goes, whoever asked says)."""
        p, n = self.p, self.n
        it = {"k": PART, "n": 1, "ap": c["part"], "look": C.looks_of(c)[0]}
        p._lift(c)
        c["at"] = ["h", n.id]
        p.tell("at", c["id"], c["at"])
        i = next((i for i, x in enumerate(n.inv.slots) if x is None), None)
        if i is not None:
            n.inv.slots[i] = it
        n.held = PART

        def drop():
            if i is not None and n.inv.slots[i] is it:
                n.inv.slots[i] = None
            n.held = None
        return drop

    def _lever(self, sid, mid):
        s = self.p.st.get(sid)
        if s is None:
            yield from self.act("examine", random.uniform(2.0, 4.0), at=mid)
            return True
        yield from self.act("work", random.uniform(2.4, 5.0), at=mid)
        if s["runs"] and random.random() < 0.3:
            self.st.say(self.p, self.n, "s_work", 0.8, 6.0)
        if random.random() < 0.3:
            self.fx("lever", mid, k=0.5)
        return True

    def _watch(self, sid, mid):
        """They like to see it done."""
        s = self.p.st.get(sid)
        if not s or not s["runs"]:
            return False
        c = self.p.c.get(s["runs"][0]["c"] or "")
        o = self.m.person((c or {}).get("aid") or "")
        if o is None:
            return False
        yield from self.turn(o, random.uniform(3.0, 7.0), "idle", random.choice(("head_tilt", "hands_clasped", "lean", None)))
        self.n.mind.feel("joy", 0.25, o.id, "I like this part", None, self.ctx.now())
        return True

    def _taunt(self, sid, mid):
        got = self.mine(6.5)
        if not got:
            return False
        _, c, o = got[0] if random.random() < 0.7 else random.choice(got[:4])
        now = self.ctx.now()
        if now - o.__dict__.get("_teased", -99.0) < 25.0:
            return False
        o._teased = now
        yield from self.turn(o, 0.8)
        if not self.st.say(self.p, self.n, "s_cargo", 1.0, 2.5):
            return False
        o.look = ("ent", self.n.id)
        o.mind.feel("fear", 0.4, self.n.id, "they talk to us while they do it", None, now)
        o.mind.adjust(self.n.id, like=-0.3, trust=-0.3, fear=0.3)
        yield from self.turn(o, random.uniform(3.4, 5.0), "talk" if random.random() < 0.5 else "idle", random.choice(("head_tilt", "point", "hands_clasped", None)))
        if o.body.unconscious or o.id not in self.ctx.active:
            return True
        if AP.say(self.ctx, o, "p_please" if random.random() < 0.5 else "p_prodded", 0.85, force=True, who="you"):
            yield from self.turn(o, random.uniform(2.6, 3.8))
            self.st.say(self.p, self.n, "s_begged", 0.75)
            self.n.mind.feel("joy", 0.3, o.id, "it answered", None, now)
        return True

    def _prod(self, sid, mid):
        """With the stick."""
        got = [g for g in self.mine(4.6) if abs(g[2].pos[1] - self.n.pos[1]) < 3.4]
        if not got or not self.n.body.hands():
            return False
        _, c, o = got[0]
        now = self.ctx.now()
        if now - o.__dict__.get("_prodded", -99.0) < 40.0:
            return False
        o._prodded = now
        self.n.held = "stun_prod" if _known("stun_prod") else "iron_bar" if _known("iron_bar") else None
        yield from self.turn(o, 0.9)
        self.st.say(self.p, self.n, "s_prod", 0.8)
        yield from self.turn(o, 0.7, "jab" if self.n.held else "reach")
        if o.id in self.ctx.active and not o.body.unconscious:
            self.ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "spark", "id": o.id, "pos": [round(v, 2) for v in o.pos], "k": 0.4, "cls": o.ad["cls"], "zap": True})
            self.p.tell("jolt", c["id"], 1.0)                                                  # (it swings: the browser)
            o.body.glitch = min(0.6, o.body.glitch + 0.16)
            o.mind.feel("fear", 0.4, self.n.id, "they do it to see me jump", None, now)
            AP.say(self.ctx, o, "p_prodded", 0.8, force=True)
        yield from self.turn(o, random.uniform(1.6, 3.0), "idle", "head_tilt")
        self.n.held = None
        return True

    def _toy(self, sid, mid):
        """An arm off the belt: held up, turned over, waved with, and put back."""
        p, n = self.p, self.n
        if not n.body.hands():
            return False
        c = self._off_belt(3.2)
        if c is None:
            return False
        eid, it = c["at"][1], p.pos_of(c)[0]
        self.face(it)
        yield from self.act("pickup", 1.0, at=it)
        if c["id"] not in p.c or c["at"][0] != "e":
            return True
        drop = self._in_hand(c)
        try:
            got = self.mine(5.0)
            yield from self.act("examine", random.uniform(1.8, 3.2), held=PART)
            if got and random.random() < 0.7:
                o = got[0][2]
                yield from self.turn(o, 2.2, "wave")
                AP.say(self.ctx, o, "p_watch", 0.6, force=True)
        finally:
            drop()
            if c["id"] in p.c:
                p.put_on(c, eid, p.lay.near(eid, p.pl.back(*n.pos)))
                p.tell("at", c["id"], c["at"])
        yield from self.act("idle", 0.6, at=mid)
        return True

    def _gossip(self, sid, mid):
        o = next((x for x in self.st.here(self.p) if x is not self.n and math.dist(x.pos, self.n.pos) < 11.0 and not x.speech), None)
        if o is None or not self.st.say(self.p, self.n, "s_gossip", 1.0, 9.0):
            return False
        yield from self.turn(o, random.uniform(3.0, 4.4), "talk")
        if o.id in self.ctx.active:
            self.st.say(self.p, o, "s_gossip" if random.random() < 0.6 else "s_work")
            o.look = ("ent", self.n.id)
            self.n.mind.needs["social"] = min(1.0, self.n.mind.needs["social"] + 0.2)
        yield from self.turn(o, random.uniform(2.0, 3.4), "idle", "head_tilt")
        return True

    def _fire(self, sid, mid):
        yield from self.act("idle", random.uniform(4.0, 9.0), at=mid, pose=random.choice(("arms_behind_back", "hands_clasped", None)))
        self.st.say(self.p, self.n, "s_work", 0.4, 8.0)
        return True

    def _visitor(self, sid, mid):
        """Somebody soft, near enough to talk to."""
        n, ctx, p, now = self.n, self.ctx, self.p, self.ctx.now()
        pl = ctx.s.player
        if not pl.body.alive or math.dist(pl.pos, n.pos) > 9.0 or abs(pl.pos[1] - n.pos[1]) > 3.0 or now - n.__dict__.get("_greeted", -999.0) < 70.0:
            return False
        n._greeted = now
        x, h, z = p.pl.back(*pl.pos)
        inside = z > 13.0
        with_ = [o for o in ctx.active.values() if is_android(o) and o.ad.get("own") == pl.id and not o.ad.get("pl") and math.dist(o.pos, pl.pos) < 6.0]
        n.look, n.look_t = ("ent", pl.id), now
        key = "s_yours" if with_ and random.random() < 0.7 else "s_guide" if n.ad["works"][1] == "guide" else "s_intruder" if inside else "s_greet"
        if not self.st.say(p, n, key, 1.0, 3.0):
            return False
        if with_ and key == "s_yours":
            o = with_[0]
            o.mind.feel("fear", 0.4, n.id, "it looked at me as if I had a price on", None, now)
        t = 0.0
        while t < 3.2:
            n.vel[0] = n.vel[2] = 0.0
            n.anim, n.pose = "idle", random.choice(("head_tilt",)) if t > 1.0 else None
            self.face(pl.pos)
            t += self.dt
            yield
        n.pose = None
        return True


def _known(k):
    from ...items import items as I
    return I.get(k) is not None


@A.register
class Restart(_Work):
    """It is quiet.  It ought not to be quiet."""
    name = "plant_restart"
    label = "seeing who stopped it"
    interruptible = False                                     # (there is nothing else on their minds until it is done)

    def __init__(self, **kw):
        super().__init__(**kw)
        self.sid = kw.get("sid")

    def run_(self):
        p, n = self.p, self.n
        if self.sid is None:
            q = p.lay.st["mains"]
            best = [(q["x"], q["h"], q["z"], 1.6)] + [(x + 0.5, h, z + 0.5, 0.0) for x, h, z, f in p.lay.stops]
            pts = [p.pl.p(*b[:3]) for b in best]
            at = min(pts, key=lambda c: math.dist(c, n.pos))
        else:
            q = p.lay.st[self.sid]
            po = next((r for r in p.lay.posts if r[0] == self.sid), None)
            at = p.pl.p(po[1] + 0.5, po[2], po[3] + 0.5) if po else p.pl.p(q["x"], q["h"], q["z"])
        self.st.say(p, n, "s_stopped", 0.6, 3.0)
        g = nav.nearest_standable(self.ctx.world, int(math.floor(at[0])), int(math.floor(at[1] + 0.05)), int(math.floor(at[2])), 3)
        if g is None:
            raise Bother("no way there")
        yield from self.walk(g, 0.8, run=True, nodes=9000)
        yield from self.act("look_around", random.uniform(1.4, 2.6))
        pl = self.ctx.s.player
        if math.dist(pl.pos, n.pos) < 8.0:
            n.look = ("ent", pl.id)
            self.st.say(p, n, "s_intruder", 0.8)
        yield from self.act("work", 2.4, at=at)
        if self.sid is None:
            if not p.run:
                self.fx("estop", at, on=1)
                p.power(True, n.id)
                p.__dict__.pop("alarm", None)
                self.st.say(p, n, "s_restart")
                self.st.hush(p, "p_started")
        elif not p.st[self.sid]["on"]:
            p.switch(self.sid, True, n.id)
            self.st.say(p, n, "s_restart", 0.6)
        got = self.mine(12.0)
        if got:
            yield from self.turn(got[0][2], random.uniform(2.6, 4.4), "idle", "head_tilt")


@A.register
class Patch(_Work):
    """What somebody has broken out of it, put back."""
    name = "plant_patch"
    label = "mending the belt"
    interruptible = False

    def run_(self):
        p, n = self.p, self.n
        while p.holes:
            x, y, z, bid, meta = p.holes[0][:5]
            g = None
            for r in (1, 2, 3):
                g = nav.nearest_standable(self.ctx.world, x, y, z, r)
                if g:
                    break
            try:
                if g is None:
                    raise Bother("no standing next to it")
                yield from self.walk(g, 1.2, run=True, nodes=9000)
            except Bother:                                                   # (over a machine, between two belts: from the nearest place there is a way to, with a long torch)
                at = min((p.pl.cell(int(q[1]), int(q[2]), int(q[3])) for q in p.lay.posts), key=lambda q: math.dist(q, (x, y, z)))
                yield from self.walk(at, 1.6, run=True, nodes=14000)
            self.st.say(p, n, "s_mend", 0.7, 3.0)
            t = 0.0
            while t < 7.0:
                n.vel[0] = n.vel[2] = 0.0
                n.anim, n.pose = "work" if t % 3.0 < 2.2 else "examine", None
                self.face((x, y, z))
                if random.random() < self.dt * 1.4:
                    self.fx("weld", (x + 0.5, y + 0.8, z + 0.5), secs=0.8)
                t += self.dt
                yield
            w = self.ctx.world
            here = w.get(x, y, z)
            if here == 0 or here and B.REPLACEABLE[here]:
                w.set(x, y, z, bid, meta, ("androids", n.id))
            p.holes.pop(0)
            self.m.plants.uncut(p)


@A.register
class Catch(_Work):
    """After whatever has gone, and whoever has it."""
    name = "plant_catch"
    label = "after a thief"
    interruptible = False
    group = "combat"

    def run_(self):
        n, ctx, p = self.n, self.ctx, self.p
        who = self.kw.get("who")
        pl = ctx.s.player
        if who != pl.id:
            return
        x0, h0, z0 = p.pl.p(p.lay.w / 2.0, 0, p.lay.d / 2.0)
        while self.t < 45.0:
            if not pl.body.alive or pl.gamemode == "creative" and random.random() < 0.02:
                return
            if math.hypot(pl.pos[0] - x0, pl.pos[2] - z0) > p.lay.w * 0.5 + 22.0:
                self.st.say(p, n, "s_lost")
                yield from self.act("idle", 2.0, at=pl.pos, pose="arms_crossed")
                return
            near = yield from self.up_to(pl.id, 1.7, 9.0, run=True)
            if not near or math.dist(pl.pos, n.pos) > 2.6:
                continue
            got = self.take_back(p, pl)
            if got:
                self.st.say(p, n, "s_got")
                yield from self.act("idle", 1.6, at=pl.pos)
                return
            # nothing to take: a shove, and the way out
            self.st.say(p, n, "s_chase", 0.7, 2.0)
            yield from self.act("shove", 0.7, at=pl.pos)
            if math.dist(pl.pos, n.pos) < 2.2:
                yaw = math.atan2(pl.pos[0] - n.pos[0], pl.pos[2] - n.pos[2])
                ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "shoved", "id": n.id, "pos": [round(v, 2) for v in pl.pos], "v": [round(math.sin(yaw) * 5.0, 2), 2.6, round(math.cos(yaw) * 5.0, 2)]})
                pl.body.hit("chest", 4.0, "blunt", None)
            return

    def take_back(self, p, pl):
        """Out of their hands, or off its own feet and onto the nearest hook."""
        ctx, m, n = self.ctx, self.m, self.n
        shop = "shop:" + p.key
        for lst in (pl.inv.slots,):
            for i, it in enumerate(lst):
                o = m.person(it.get("aid")) if it and it.get("aid") else None
                if o is None or not o.ad.get("stolen") or o.ad["stolen"][0] != shop:
                    continue
                lst[i] = None
                ctx.s.push_inventory()
                self.back_on(p, o)
                m.notify(None, "%s has %s out of your hands and back on the belt." % (n.d["first"], o.d["first"]), "world")
                return True
        for o in list(ctx.active.values()):
            if is_android(o) and (o.ad.get("stolen") or (None,))[0] == shop and not o.thing and math.dist(o.pos, n.pos) < 3.2 and not o.ad.get("pl"):
                ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "spark", "id": o.id, "pos": [round(v, 2) for v in o.pos], "k": 0.6, "cls": o.ad["cls"], "zap": True})
                self.back_on(p, o)
                m.notify(None, "A hook comes down for %s." % o.d["first"], "world")
                return True
        return False

    def back_on(self, p, o):
        ctx, m = self.ctx, self.m
        pl = ctx.s.player
        BD.given_up(o, "shop:" + p.key, ctx.now())
        o.ad.pop("stolen", None)
        o.ad["carried"] = None
        if o.id in pl.party:
            pl.party.remove(o.id)
        c = p.hand_in(aid=o.id, by=None)
        p._lift(c)
        big = p.big(c)
        best = None
        for eid, ed in p.lay.ed.items():
            if ed["k"] != ("rail" if big else "belt") or eid in ("w", "in") or ed["b"] in ("store", None) and not ed.get("join"):
                continue
            if eid not in (("r1", "r2", "r3", "r4", "r5", "asc", "ascW", "ascE", "hx", "la", "lb", "lc", "ld", "le") if big else ("b1", "b2", "h", "H", "m1b", "head1")):
                continue
            s = p.lay.near(eid, p.pl.back(*self.n.pos))
            d = math.dist(p.pl.p(*p.lay.at(eid, s)[0]), self.n.pos)
            if best is None or d < best[0]:
                best = (d, eid, s)
        c["hung" if big else "strap"] = 1
        if best is None:
            best = (0, next(q for q in (("r1", "asc") if big else ("b1", "H")) if q in p.e), 0.0)
        p.put_on(c, best[1], best[2])
        if not o.body.unconscious:
            o.mind.feel("fear", 1.0, self.n.id, "I was nearly out", None, ctx.now())
            o.mind.remember(ctx.now(), "caught", "they caught us at the door, and hung me up again", self.n.id, None, -1.0, 1.0, tags=["android", "violation"])
        m._sync(o)


def candidates(br, ctx, n, add, now):
    """For the brain of one of them (acts.candidates): there is nothing else it would rather do."""
    w = n.ad.get("works")
    p = ctx.s.androids.plants.all.get(w[0]) if w else None
    if p is None:
        return False
    add(1.35, Tend, "There is always one more", works=p.key)
    return True


assert LY and C
__all__ = ["Staff", "Tend", "Restart", "Patch", "Catch", "candidates", "BEATS", "HISTORY"]
