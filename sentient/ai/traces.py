"""Blood on the ground, and what people make of it (sim/stains.py keeps where it lies).

  seen          they stop, and look: is that blood?  What they say of it goes by who they are, how much of it there is and how
                fresh it is.  Some want nothing to do with it, and are off quicker than they came
  known         it is theirs, and they remember; or it is somebody's they know of; or they are the one who spilt it
  read          a guard, a doctor, a hunter, the curious: down on a knee by it, two fingers to it.  Wet - or hours old?
  followed      from drop to drop with their eyes on the ground, to where it stops or to whoever it has run out of; and it goes
                on from there as it does whenever somebody finds somebody hurt (ai/aftermath.py).  Whoever can't tell which way
                it was going may walk back along it to where it began, and have to turn round
  told          a child runs and fetches a grown-up; somebody who would rather not follow it tells the watch, who go and look
  joined        whoever comes by while somebody is on their knees over it asks what they have found, and stands there a while
  asked after   a guard who comes upon it while somebody stands there with a weapon out wants to know whose it is
  scrubbed up   in their own house, in their shop, on their own doorstep: on their knees over it, once nobody lies there any more

ai/brain.py asks candidates() with the rest of the arsenal's.  The Hollow's own kinds, and whoever they hold, have no part in it."""
import math
import random

from ..core.rng import clamp
from . import actions as A
from . import aftermath as AF
from . import gunpoint as GP
from . import gunpoint_lines as GL
from . import handling as HD
from . import nav
from . import perception as P

DROPS, POOL, SPRAY, WALL, FOOT, SMEAR = range(6)         # (as in sim/stains.py)
FAR = 7.5                                                # nobody makes it out from farther off (m)
AGAIN = 420.0                                            # the same blood is news to them again after so long (s)
WET, DRY = 75.0, 300.0                                   # it comes off on a finger; it is brown and hard
FOLLOWS, SCRUBS = 16, 14                                 # (how old one has to be)
READERS = ("guard", "soldier", "hunter") + tuple(AF.MEDIC)
KNOWN = ("helped", "witness", "found", "death", "told", "harm")     # (memories that tell them whose it must be)


# ================================================================== what they see of it
class Sight:
    """Blood that somebody has seen: whose it is (which they need not know), the nearest of it to them, how much there is of it and how
    long it has been there."""
    __slots__ = ("by", "o", "ml", "age", "t", "how")

    def __init__(self, by, o, ml, age, t, how):
        self.by, self.o, self.ml, self.age, self.t, self.how = by, o, ml, age, t, how


def _in_view(mgr, n, o):
    """Is it in front of them, in the light, with nothing in between?"""
    dx, dz = o.x - n.pos[0], o.z - n.pos[2]
    d = math.hypot(dx, dz)
    if d > 1.3:
        a = math.atan2(-dx, -dz) - mgr._view_yaw(n)
        if abs(math.atan2(math.sin(a), math.cos(a))) > 1.05:
            return False
    w = mgr.s.world
    if d > 2.0 and P.light_at(w, (o.x, o.y, o.z), mgr.s.clock.daylight(), mgr.light_cache) < 0.14:
        return False
    out = (0.12 if int(o.a) % 2 == 0 else -0.12) if o.k == WALL else 0.0               # (a wall's face, a little in front of it)
    at = (o.x + (out if o.k == WALL and o.a < 2 else 0.0), o.y + (0.0 if o.k == WALL else 0.14), o.z + (out if o.k == WALL and o.a >= 2 else 0.0))
    return P.raycast_visibility(w, (n.pos[0], n.pos[1] + (1.25 if n.crouch else 1.62) * (1.0 if n.age >= 14 else 0.75), n.pos[2]), at) > 0.3


def _knows(n, who, now):
    """Do they know whose it is?  (They were there, or have been told.)"""
    return any(m.get("kind") in KNOWN and now - m.get("t", 0.0) < 2400.0 for m in n.mind.mem.recent(who, None, 6))


def sees(mgr, n, st, now):
    """The most telling of the blood they can see from here, if they have not seen it before: a Sight, or None."""
    L = st.near(n.pos, FAR)
    if not L:
        return None
    seen, by = n.__dict__.setdefault("tr_seen", {}), {}
    for o in L:
        if o.k == FOOT or o.w > 0.75:
            continue
        e = by.get(o.by)
        if e is None:
            by[o.by] = [o, o.ml * (1.0 - o.w), o.t]
        else:
            e[1] += o.ml * (1.0 - o.w)
            e[2] = max(e[2], o.t)
    here = {pc["id"] for pc in n.percepts or () if pc.get("kind") in ("person", "corpse", "creature")}
    sharp = 0.65 + 0.6 * n.stats.get("perception", 0.5) + (0.35 if n.profession in READERS else 0.0) + 0.25 * GP.lean(n, "curious")
    best = None
    for who, (o, ml, t) in by.items():
        was, age = seen.get(who), now - t
        if was is not None and now - was[0] < AGAIN and ml < was[1] * 5.0 + 25.0:
            continue
        if who == n.id:
            how = "mine"
            if age < 120.0 or ml < 25.0:
                continue                                     # (they know well enough)
        elif who in here or (who == mgr.s.player.id and math.dist(mgr.s.player.pos, n.pos) < 9.0 and GP._aware(n, who) > 0.5):
            seen[who] = (now, ml)                            # (it is that one they look at)
            continue
        elif now - (getattr(n, "fought", None) or {}).get(who, -1e9) < 3000.0:
            how = "did"
            if age < 60.0:
                continue
        else:
            how = "theirs" if _knows(n, who, now) else None
        d = math.dist((o.x, o.y, o.z), n.pos)
        if ml < 1.2 or d > clamp((1.3 + 0.75 * math.sqrt(ml)) * sharp, 1.5, FAR) or not _in_view(mgr, n, o):
            continue
        if random.random() > (0.45 + 0.35 * min(1.0, ml / 60.0) + (0.2 if age < WET else 0.0)):
            continue                                         # (one doesn't always look where one is going)
        v = ml ** 0.6 / (1.0 + 0.4 * d)
        if best is None or v > best[0]:
            best = (v, Sight(who, o, ml, age, now, how))
    return best[1] if best else None


def candidates(mgr, n, add, sch, fear):
    """Called every time they think: next to nothing where nobody has bled."""
    st = getattr(mgr.s, "stains", None)
    if st is None or not st.items or n.age < 4 or n.sleeping or n.d.get("species") or n.d.get("collar") or isinstance(n.combat, str):
        return
    now = mgr.now()
    g = getattr(n, "gp", None)
    if g is not None and g.resp:
        return
    then = getattr(n, "tr_then", None)
    if then is not None:
        # (what the last look at it led to, or what somebody has told them)
        if now > then[4]:
            n.tr_then = None
        elif then[1] is TellBlood and then[3].get("other") is None:
            # (somebody has to be told: whoever they come across)
            o = HD._grown(mgr, n) if n.age < 14 else _watch(mgr, n)
            if o is not None:
                n.tr_then = (then[0], then[1], then[2], dict(then[3], other=o.id), max(then[4], now + 6.0))
            elif n.age >= SCRUBS and not sch["night"]:
                _chore(mgr, n, st, add, now)                 # (and nobody has come: it won't get any cleaner by itself)
            return
        else:
            add(then[0], then[1], then[2], **then[3])
            return
    if now >= getattr(n, "tr_next", 0.0):
        n.tr_next = now + random.uniform(1.1, 2.0)
        n.tr_at = sees(mgr, n, st, now)
    w = getattr(n, "tr_at", None)
    if w is not None and now - w.t < 3.0 and w.o.id in st.items:
        # a guard, a doctor: it is their business.  For everybody else it depends on what there is of it
        # (enough of it stops anybody in their tracks, whatever they were on their way to)
        k = (1.25 if n.profession in READERS else 0.85) + 0.65 * min(1.0, w.ml / 90.0) + (0.12 if w.age < WET else 0.0) + 0.12 * GP.lean(n, "curious")
        add(k, Trace, "Is that blood?" if w.how is None else "That blood", stain=w.o.id, by=w.by, ml=w.ml, how=w.how)
    elif n.age >= SCRUBS and not sch["night"]:
        _chore(mgr, n, st, add, now)


# ================================================================== a look at it
def _then(n, now, k, act, thought, secs, **kw):
    n.tr_then = (k, act, thought, kw, now + secs)


def _cell(o):
    return (int(math.floor(o.x)), int(math.floor(o.y + 0.05)), int(math.floor(o.z)))


def _tells(n, by):
    """Other styles that go with it: whose it is, what it is, what they know of such things."""
    out = []
    if n.profession in AF.MEDIC:
        out.append("medic")
    if n.profession == "hunter":
        out.append("hunter")
    if isinstance(by, str) and by[:1] == "c":
        out.append("beast")
    return out


@A.register
class Trace(A.Action):
    """There is blood on the ground: a look at it, closer perhaps, and after it perhaps."""
    name = "trace"
    label = "looking at blood on the ground"
    group = "curiosity"

    def start(self, npc, ctx):
        self.st, now = getattr(ctx.s, "stains", None), ctx.now()
        self.o = self.st.items.get(self.kw.get("stain")) if self.st is not None else None
        npc.tr_then = npc.tr_at = None
        if self.o is None:
            return False
        o = self.o
        self.by, self.ml, self.how, self.sent = self.kw.get("by"), self.kw.get("ml") or o.ml, self.kw.get("how"), self.kw.get("sent")
        self.age, self.also, self.began = now - o.t, _tells(npc, self.by), now
        self.much = clamp(self.ml / 150.0)
        self.at, self.side = tuple(npc.pos), 1 if random.random() < 0.8 else -1
        self.said = self.read = self.turned = self.asked = False
        self.legs, self.back, self.rest, self.lone = 0, False, 0.0, False
        npc.__dict__.setdefault("tr_seen", {})[self.by] = (now, self.ml)
        if len(npc.tr_seen) > 20:
            del npc.tr_seen[min(npc.tr_seen, key=lambda k: npc.tr_seen[k][0])]
        self.will = self._will(npc, ctx, now)
        self.with_ = self._at_it(npc, ctx) if self.how is None and not self.sent and npc.age >= 14 else None
        if self.with_ is not None and self.will in ("follow", "read", "pass", "tell") and npc.profession not in READERS:
            self.will = "join" if self.will != "pass" or random.random() < 0.4 else "pass"
        self.secs, self.word = random.uniform(1.5, 2.4) + 0.5 * self.much + (2.6 if self.will == "join" else 0.0), random.uniform(0.35, 0.8)
        self.pose = self._pose(npc)
        d = math.dist((o.x, o.y, o.z), npc.pos)
        self.phase = "see"
        if self.sent and d > 2.4:
            self.phase = "to"
            return self.go(npc, ctx, _cell(o), near=1.6, run=d > 8.0, max_nodes=2500)
        return True

    # -- what they will do about it
    def _will(self, npc, ctx, now):
        T = lambda *k: GP.lean(npc, *k)
        if npc.age < 14:
            return "child"
        if self.how in ("mine", "did", "theirs"):
            return "known"
        fear = npc.mind.emotions.get("fear", 0.0)
        beast = "beast" in self.also
        reader = npc.profession in READERS and (not beast or npc.profession == "hunter")
        nerve = npc.stats.get("courage", 0.5) + 0.35 * T("adventurous", "curious", "kind", "explorer") + 0.25 * npc.stats.get("empathy", 0.5) - 0.6 * T("anxious", "cautious", "shy") - fear
        if reader or self.sent:
            return "follow" if self.age < 900.0 else "read"
        if nerve < 0.42 and random.random() < 0.75:
            return "shun"
        if beast:
            return "read" if random.random() < 0.3 * T("curious", "outdoorsy") else "pass"
        p = clamp((nerve - 0.45) * 0.9 + 0.25 * self.much + (0.15 if self.age < DRY else -0.25))
        if npc.age >= FOLLOWS and random.random() < p and self.ml > 4.0:
            return "follow"
        if self.ml > 20.0 and self.age < 600.0 and random.random() < 0.3 + 0.4 * T("lawful", "cautious", "anxious", "disciplined", "community"):
            return "tell"
        return "read" if random.random() < 0.25 + 0.4 * T("curious", "bookish", "intellectual") else "pass"

    def _at_it(self, npc, ctx):
        """Somebody who is looking at the same blood already."""
        for q in ctx.active.values():
            c = ctx.brains[q.id].current if q is not npc and q.id in ctx.brains and abs(q.pos[0] - self.o.x) < 3.0 and abs(q.pos[2] - self.o.z) < 3.0 else None
            if isinstance(c, Trace) and c.by == self.by and c.phase in ("see", "near", "read", "end"):
                return q.id
        return None

    def _pose(self, npc):
        soft = max(npc.stats.get("empathy", 0.5), GP.lean(npc, "anxious", "kind", "gentle", "empathetic"))
        if self.how == "mine":
            return "shake" if npc.stats.get("courage", 0.5) < 0.5 else "stare"
        if self.much > 0.35 and random.random() < 0.35 + 0.5 * soft and npc.profession not in READERS:
            return "gasp"
        return random.choice(("peek", "peek", "stare")) if npc.age >= 14 else random.choice(("gasp", "stare", "peek"))

    # -- a step of it
    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        o = self.o
        if isinstance(npc.combat, str) or npc.mind.emotions.get("fear", 0.0) > 0.8 or now - self.began > 150.0:
            return "done"
        if o.id not in self.st.items and self.phase in ("see", "to", "near"):
            return "done"                                    # (somebody has been quicker with a brush, or the rain)
        return getattr(self, "_" + self.phase)(npc, ctx, dt, now)

    def _stand(self, npc, dt, o=None):
        o = o or self.o
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        GP._turn(npc, math.atan2(-(o.x - npc.pos[0]), -(o.z - npc.pos[2])), min(1.0, dt * 6.0))
        npc.look = ("pos", (o.x, o.y + 0.05, o.z))

    def _halt(self, npc, ctx):
        if self.mover:
            self.mover.release_doors(ctx.world, npc)
        self.mover = self.search = None

    def _to(self, npc, ctx, dt, now):
        """(sent there by somebody)"""
        r = self.move(npc, ctx, dt)
        npc.look = ("pos", (self.o.x, self.o.y, self.o.z))
        if r == "stuck" or self.t > 30.0:
            return "fail"
        if r == "arrived" or math.dist((self.o.x, self.o.y, self.o.z), npc.pos) < 1.8:
            self._halt(npc, ctx)
            self.phase, self.t = "see", 0.0
        return "run"

    def _see(self, npc, ctx, dt, now):
        self._stand(npc, dt)
        if not self.said and self.t > 0.25 and self.pose:
            GP.overlay(npc, self.pose, self.secs - 0.1, 0.25 + 0.5 * self.much, now, self.side)
            self.pose = None
        if not self.said and self.t > self.word:
            self.said = True
            self._first(npc, ctx, now)
        if self.t < self.secs:
            return "run"
        w = self.will
        if w == "child":
            if self.ml > 3.0:
                o = HD._grown(ctx, npc)
                _then(npc, now, 1.6, TellBlood, "I have to tell somebody", 8.0 if o else 30.0, other=o.id if o else None, stain=self.o.id, by=self.by)
            return "done"
        if w == "tell":
            g = _watch(ctx, npc)
            _then(npc, now, 1.45, TellBlood, "The watch should see this", 8.0 if g else 40.0, other=g.id if g else None, stain=self.o.id, by=self.by)
            return "done"
        if w in ("read", "follow"):
            if self._whose(npc, ctx, now):
                self.secs, self.phase, self.t = 2.6, "ask", 0.0
                return "run"
            self.phase, self.t = "near", 0.0
            return "run" if self.go(npc, ctx, _cell(self.o), near=0.95, max_nodes=700) else "done"
        if w == "shun":
            npc.expression = ("worried", 0.6)
        return "done"

    def _first(self, npc, ctx, now):
        """The first word, and what it does to them."""
        m, how, place = npc.mind, self.how, _place(ctx, npc)
        a, c = self.age, self.o.c
        soft = 0.4 + 0.6 * max(npc.stats.get("empathy", 0.5), GP.lean(npc, "anxious", "gentle")) - (0.35 if npc.profession in READERS else 0.0)
        at = [round(self.o.x), round(self.o.y), round(self.o.z)]
        if how == "mine":
            HD.say(ctx, npc, "t_mine", None, now, force=True)
            m.feel("fear", 0.12 + 0.2 * soft, None, "that is my own blood there", None, now)
            m.feel("anxiety", 0.2 * soft, None, "that is my own blood there", None, now)
            return
        if how == "did":
            sorry = GP.lean(npc, "kind", "gentle", "empathetic", "pious") + 0.5 * npc.stats.get("empathy", 0.5) > 0.5
            HD.say(ctx, npc, "t_did", None, now, also=("sorry",) if sorry else ("hard",), them=self.by)
            m.feel("guilt", 0.35 if sorry else 0.05, self.by, "I did that", None, now)
            return
        if how == "theirs":
            r = m.rel.get(self.by) or {}
            dead = not ctx.entity_alive(self.by)
            HD.say(ctx, npc, "t_theirs", None, now, force=bool(r.get("kin")), also=(["dead"] if dead else []) + (["near"] if r.get("kin") or r.get("like", 0.0) > 0.35 else []), them=self.by)
            if r.get("kin") or r.get("like", 0.0) > 0.35:
                m.feel("grief" if dead else "sadness", 0.35, self.by, "that is where it happened to %s" % ctx.name_of(self.by), None, now)
            return
        q = ctx.active.get(self.with_) if self.with_ is not None else None
        if q is not None and HD.say(ctx, npc, "t_what", None, now, force=True, by=q.id):
            AF._later(ctx, random.uniform(1.0, 1.5), q, _shows, to=npc.id, wet=a < WET, lot=self.much > 0.35)
            npc.mind.remember(now, "trace", "%s was looking at blood on the ground %s" % (ctx.name_of(q.id), place), q.id, at, -0.2 - 0.2 * self.much, 0.3 + 0.2 * self.much, tags=["blood"])
            return
        key = "t_odd" if c == 2 else "t_foul" if c == 1 else "t_dry" if a > DRY else "t_lot" if self.much > 0.35 else "t_spots"
        HD.say(ctx, npc, key, None, now, force=npc.profession in READERS or self.much > 0.35, also=self.also + (["shun"] if self.will == "shun" else []))
        if self.much > 0.2 or self.will == "shun":
            m.feel("fear", clamp((0.08 + 0.3 * self.much) * soft + (0.1 if self.will == "shun" else 0.0), 0.0, 0.45), None, "there was blood on the ground", None, now)
            m.feel("disgust", 0.15 * soft, None, "blood", None, now)
        if npc.age >= 6 and self.ml > 4.0:
            much = "a great deal of blood" if self.much > 0.6 else "a lot of blood" if self.much > 0.3 else "blood"
            m.remember(now, "trace", "there was %s on the ground %s%s" % (much, place, ", still wet" if a < WET else ", long dry" if a > DRY else ""), None, at,
                       -0.2 - 0.3 * self.much, 0.3 + 0.3 * self.much, tags=["blood"])

    def _whose(self, npc, ctx, now):
        """A guard, fresh blood, and somebody standing there with a weapon out: whose is this?"""
        if self.asked or npc.profession not in GP.UNIFORM or npc.age < 18 or self.age > 90.0 or self.ml < 12.0 or "beast" in self.also:
            return False
        for i, h in list((getattr(ctx, "gp_h", None) or {}).items()):
            if i in (npc.id, self.by) or not h.out:
                continue
            q = ctx.active.get(i)
            if q is not None and (q.profession in GP.UNIFORM or q.age < 16) or math.hypot(h.pos[0] - self.o.x, h.pos[2] - self.o.z) > 6.0 or GP._aware(npc, i) < 0.5:
                continue
            self.asked, self.them = True, i
            return True
        return False

    def _ask(self, npc, ctx, dt, now):
        p = ctx.entity_pos(self.them)
        if p is None:
            return "done"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        GP._turn(npc, math.atan2(-(p[0] - npc.pos[0]), -(p[2] - npc.pos[2])), min(1.0, dt * 7.0))
        npc.look = ("ent", self.them)
        if self.asked is True and self.t > 0.4:
            self.asked = now
            HD.say(ctx, npc, "t_whose", None, now, force=True, by=self.them)
            GP.overlay(npc, "ready", 2.2, 0.2, now)
            npc.mind.adjust(self.them, trust=-0.08)
            q = ctx.active.get(self.them)
            npc.mind.remember(now, "trace", "%s stood there with a weapon out, and fresh blood on the ground" % ctx.name_of(self.them), self.them, [round(x) for x in p], -0.35, 0.5, tags=["blood", "law"])
            if q is not None:
                AF._later(ctx, random.uniform(1.2, 1.8), q, _answers, to=npc.id, by=self.by)
        if self.t < self.secs:
            return "run"
        self.phase, self.t = "near", 0.0
        return "run" if self.go(npc, ctx, _cell(self.o), near=0.95, max_nodes=700) else "done"

    def _near(self, npc, ctx, dt, now):
        """Up to it."""
        if self.mover is not None or self.search is not None:
            r = self.move(npc, ctx, dt)
            npc.look = ("pos", (self.o.x, self.o.y, self.o.z))
            if r == "moving" and self.t < 8.0 and math.dist((self.o.x, self.o.y, self.o.z), npc.pos) > 0.8:
                return "run"
            self._halt(npc, ctx)
        self.phase, self.t = "read", 0.0
        return "run"

    def _read(self, npc, ctx, dt, now):
        """Down on a knee: two fingers to it.  How long ago, and which way?"""
        o = self.o
        self._stand(npc, dt)
        if self.t - dt <= 0.0:
            low = o.k != WALL and npc.body.legs() > 0.5
            self.kneels = low
            GP.overlay(npc, "trace" if low else "peek", 3.3, 0.2, now, self.side)
            self.said = False
        if not self.said and self.t > 1.5:
            self.said = True
            a = now - o.t
            some = clamp((self.ml - 40.0) / 60.0) > 0.0
            HD.say(ctx, npc, "t_wet" if a < WET else "t_old" if a > DRY else "t_tacky", None, now, force=npc.profession in READERS,
                   also=self.also + (["bad"] if some and a < WET else ["little"] if not some else []))
        if self.t < 3.3:
            return "run"
        self.read = True
        if self.will != "follow":
            return "done"
        # which way did they go?  Those who know such things can tell by the drops; the others guess
        L = self._trail()
        if len(L) < 3 or not any(math.hypot(q.x - o.x, q.z - o.z) > 2.5 for q in L):
            self.phase, self.t, self.lone = "end", 0.0, True
            return "run"
        i = self._where(L)
        skill = npc.stats.get("perception", 0.5) * 0.6 + (0.6 if npc.profession in READERS else 0.0) + 0.3 * GP.lean(npc, "outdoorsy", "explorer")
        self.back = i > 2 and random.random() > 0.55 + 0.45 * skill
        if i >= len(L) - 1 and not self.sent:
            self.phase, self.t = "end", 0.0                  # (it goes no farther)
            return "run"
        HD.say(ctx, npc, "t_trail", None, now, force=True, also=self.also)
        q = L[min(len(L) - 1, i + 2)] if not self.back else L[max(0, i - 2)]
        GP.overlay(npc, "point" if random.random() < 0.4 else "lookout", 1.1, 0.1, now, self.side)
        npc.look = ("pos", (q.x, q.y, q.z))
        self.phase, self.t, self.hold = "follow", 0.0, now + 0.8
        return "run"

    def _trail(self):
        return [o for o in self.st.of(self.by) if o.w < 0.85]

    def _where(self, L):
        o = self.o
        return min(range(len(L)), key=lambda i: (L[i].x - o.x) ** 2 + (L[i].z - o.z) ** 2 + 0.3 * (L[i].id != o.id))

    def _on(self, npc, L, i):
        """The next of it along the way, as far as one makes it out from where they are."""
        step, eyes = -1 if self.back else 1, 8.0 if npc.profession in READERS else 4.6
        o, last, got, j = L[i], L[i], None, i + step
        while 0 <= j < len(L):
            q = L[j]
            far = min(math.hypot(q.x - last.x, q.z - last.z), math.hypot(q.x - last.x + math.sin(last.a) * last.r, q.z - last.z + math.cos(last.a) * last.r) if last.k in (DROPS, SMEAR) else 99.0)
            if far > eyes or abs(q.y - last.y) > 3.0:
                break
            last = q
            m = math.hypot(q.x - o.x, q.z - o.z)
            if m > 1.5 or j in (0, len(L) - 1):
                got = q
                if m > 2.6:
                    break
            j += step
        return got

    def _follow(self, npc, ctx, dt, now):
        """On along it, from one to the next."""
        if now < self.hold:
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim = "idle"
            return "run"
        if self.mover is not None or self.search is not None:
            r = self.move(npc, ctx, dt)
            npc.anim = "walk" if self.mover is not None and not self.run else npc.anim
            # (the eyes on the ground ahead, and up now and then to see where it is leading)
            npc.look = ("pos", (self.o.x, self.o.y, self.o.z)) if (now * 0.45 + self.began) % 1.0 < 0.72 else None
            v = ctx.entity_pos(self.by)
            if v is not None and not self.back and math.dist(v, npc.pos) < 9.0 and any(pc.get("id") == self.by for pc in npc.percepts or ()):
                return self._found(npc, ctx, now)
            if r == "moving" and self.t < 9.0 and math.hypot(self.o.x - npc.pos[0], self.o.z - npc.pos[2]) > 0.75:
                return "run"
            self._halt(npc, ctx)
            if r == "stuck":
                self.phase, self.t = "end", 0.0
                return "run"
        L = self._trail()
        q = self._on(npc, L, self._where(L)) if L else None
        way = 110.0 if npc.profession in READERS else 34.0
        if q is None or math.hypot(self.o.x - self.at[0], self.o.z - self.at[2]) > way:
            self.phase, self.t = "end", 0.0
            return "run"
        self.legs += 1
        if self.legs > 2 and self.legs % 4 == 0 and random.random() < 0.6 and self.rest != self.legs:
            # another look, on the way
            self.rest, self.hold = self.legs, now + 1.3
            self.legs -= 1
            GP.overlay(npc, "peek", 1.2, 0.1, now, self.side)
            HD.say(ctx, npc, "t_on", None, now, also=self.also)
            return "run"
        self.o, self.t = q, 0.0
        wet = now - q.t < WET
        if not self.go(npc, ctx, _cell(q), near=0.6, run=wet and self.much > 0.2 and npc.profession in ("guard",) + tuple(AF.MEDIC), max_nodes=900):
            self.phase, self.t = "end", 0.0
        return "run"

    def _end(self, npc, ctx, dt, now):
        """It stops here."""
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if self.t - dt <= 0.0:
            if not self.back and any(pc.get("id") == self.by for pc in npc.percepts or ()):
                return self._found(npc, ctx, now)
            L = self._trail()
            first = bool(L) and self.back and self._where(L) < 2
            GP.overlay(npc, "lookout", 2.3, 0.15, now, self.side)
            self.said, self.first = False, first
            npc.look = None
        if not self.said and self.t > 0.8:
            self.said = True
            calls = self.much > 0.2 and now - self.o.t < DRY and self.how is None and random.random() < 0.55
            HD.say(ctx, npc, "t_start" if self.first else "t_call" if calls else "t_nope" if self.lone else "t_end", None, now, force=True, also=self.also)
        if self.t < 2.4:
            return "run"
        if self.first and not self.turned:
            self.turned, self.back, self.phase, self.t, self.hold = True, False, "follow", 0.0, now     # (so it was the other way)
            return "run"
        if npc.profession in GP.UNIFORM and self.legs > 2:
            npc.mind.remember(now, "trace", "I followed a trail of blood %s, and it stopped there" % _place(ctx, npc), None, [round(x) for x in npc.pos], -0.2, 0.5, tags=["blood", "law"])
        return "done"

    def _found(self, npc, ctx, now):
        """There they are."""
        v, c = AF.someone(ctx, self.by), ML_beast(ctx, self.by)
        npc.look = ("ent", self.by)
        if v is not None and self.legs > 0:
            dead = not v.body.alive
            HD.say(ctx, npc, "t_found", None, now, force=not dead, also=self.also, by=self.by)
            if not dead:
                npc.mind.remember(now, "trace", "I followed the blood to %s" % ctx.name_of(self.by), self.by, [round(x) for x in npc.pos], -0.1, 0.5, tags=["blood"])
        elif c is not None and c.alive and npc.profession == "hunter" and npc.age >= 18 and c.owner is None and WM_armed(npc):
            HD.say(ctx, npc, "t_quarry", None, now, force=True, also=["beast"])
            npc.gp_want = ("fight", self.by)                 # (hit, and left to bleed: that is not how it is done)
        return "done"

    def stop(self, npc, ctx):
        wp = getattr(npc, "wp", None)
        if wp is not None and wp[0] in ("trace", "peek", "lookout"):
            npc.wp = None
        super().stop(npc, ctx)


def ML_beast(ctx, i):
    from . import melee as ML
    return ML._beast(ctx, i)


def WM_armed(n):
    from . import weaponmind as WM
    return bool(WM.weapon_slots(n))


def _shows(mgr, n, now, to=None, wet=False, lot=False, **_):
    """(what have you got there?)"""
    if HD.say(mgr, n, "t_look", None, now, force=True, by=to, also=(["wet"] if wet else []) + (["lot"] if lot else [])):
        n.look = ("ent", to)


def _answers(mgr, n, now, to=None, by=None, **_):
    """(whose is this?)  - by somebody with a weapon out, who knows, or does not"""
    did = now - (getattr(n, "fought", None) or {}).get(by, -1e9) < 600.0
    HD.say(mgr, n, "t_notme", None, now, force=True, by=to, also=["did"] if did else [])


def _place(ctx, n):
    e = ctx.s.townreg.building_at(n.pos[0], n.pos[2])
    if e is not None:
        return "in the %s" % str(e.get("store") or e.get("kind") or "house").replace("_", " ")
    t = ctx.s.townreg.town_at(n.pos[0], n.pos[2])
    return "in the street in %s" % t["name"] if t else "out in the open"


def _watch(ctx, n):
    """A guard who could be told: near by, and free to listen."""
    L = [o for o in ctx.active.values() if o.profession in GP.UNIFORM and o.age >= 18 and o is not n and o.alive and math.dist(o.pos, n.pos) < 30.0 and HD._free(ctx, o)]
    return min(L, key=lambda o: math.dist(o.pos, n.pos)) if L else None


@A.register
class TellBlood(HD.WithSomebody):
    """There's blood over there! - to a grown-up, or to the watch, who will go and see."""
    name = "tellblood"
    label = "telling somebody about the blood"
    secs = 4.4
    out = False
    calls = "t_wait"

    def start(self, npc, ctx):
        npc.tr_then = None
        self.haste = npc.age < 14
        self.o = ctx.s.stains.items.get(self.kw.get("stain")) if getattr(ctx.s, "stains", None) is not None else None
        return self.o is not None and super().start(npc, ctx)

    def beats(self, npc, ctx, o):
        s, by = self.o, self.kw.get("by")

        def tell(n, mgr, o, now):
            HD.say(mgr, n, "t_tell", None, now, force=True, by=o.id, also=["lot"] if s.ml > 60.0 else [])
            GP.overlay(n, "point", 2.4, 0.4, now)
            n.look = ("pos", (s.x, s.y, s.z))

        def told(n, mgr, o, now):
            HD.say(mgr, o, "t_told", None, now, force=True, by=n.id, also=["child"] if n.age < 14 else [])
            if o.age >= 18:
                _then(o, now, 1.5, Trace, "I'll have a look at that", 14.0, stain=s.id, by=by, ml=s.ml, sent=True)
                o.tr_seen = {k: v for k, v in (getattr(o, "tr_seen", None) or {}).items() if k != by}
            if n.age < 14:
                n.mind.feel("trust", 0.2, o.id, "%s will see to it" % o.d["first"], None, now)
            n.mind.adjust(o.id, trust=0.04)
        return [(0.35, tell), (1.9, told)]


# ================================================================== and off with it
def _mess(mgr, st, key, now):
    """The blood in a house, and on its doorstep - if nobody is lying there, or still bleeding: [stains]."""
    e = mgr.s.townreg.by_key.get(key)
    if e is None:
        return []
    L = [o for o in st.items.values() if e["x0"] - 1.6 <= o.x <= e["x1"] + 1.6 and e["z0"] - 1.6 <= o.z <= e["z1"] + 1.6 and now - o.t > 40.0]
    for who in {o.by for o in L if o.k != FOOT}:
        v = AF.someone(mgr, who)
        if v is not None and e["x0"] - 3 <= v.pos[0] <= e["x1"] + 3 and e["z0"] - 3 <= v.pos[2] <= e["z1"] + 3 and (not v.body.alive or v.body.unconscious or v.body.bleeding() > 0.05):
            return []
    return L


def _chore(mgr, n, st, add, now):
    """Blood on their own floor."""
    m = getattr(n, "tr_mess", None)
    if m is None or now > m[2]:
        m = None
        for key in ((n.d.get("home") or {}).get("key"), (n.d.get("job") or {}).get("key")):
            e = mgr.s.townreg.by_key.get(key) if key else None
            if e is None or not (e["x0"] - 14 <= n.pos[0] <= e["x1"] + 14 and e["z0"] - 14 <= n.pos[2] <= e["z1"] + 14):
                continue
            who = (getattr(st, "brush", None) or {}).get(key)
            if who is not None and who[0] != n.id and now - who[1] < 5.0:
                continue                                     # (somebody is at it)
            L = _mess(mgr, st, key, now)
            if L:
                m = (key, sum(1.0 if o.k in (POOL, WALL, SMEAR) else 0.35 for o in L), now + random.uniform(6.0, 11.0))
                break
        n.tr_mess = m or (None, 0.0, now + random.uniform(6.0, 11.0))
        m = n.tr_mess
    if m[0] is not None:
        T = lambda *k: GP.lean(n, *k)
        add(0.62 + 0.3 * T("neat", "proud", "hardworking", "modest", "disciplined") - 0.3 * T("lazy") + 0.12 * min(3.0, m[1]), Scrub, "I can't leave that there", key=m[0])


@A.register
class Scrub(A.Action):
    """On their knees with it, until it is gone."""
    name = "scrub"
    label = "scrubbing blood off the floor"
    group = "chores"

    def start(self, npc, ctx):
        self.st, self.key, self.did, self.o = getattr(ctx.s, "stains", None), self.kw.get("key"), 0, None
        self.word, self.beat, self.bad, self.side = random.uniform(1.0, 2.5), 0.0, set(), 1 if random.random() < 0.85 else -1
        npc.tr_mess = None
        return self.st is not None and npc.age >= SCRUBS and self._next(npc, ctx)

    def _next(self, npc, ctx):
        now = ctx.now()
        L = [o for o in _mess(ctx, self.st, self.key, now) if o.id not in self.bad]
        for o in sorted(L, key=lambda o: math.dist((o.x, o.y, o.z), npc.pos))[:4]:
            c = _cell(o)
            if o.k == WALL:
                f = int(o.a)
                c = (int(math.floor(o.x + (0.5 if f == 0 else -0.5 if f == 1 else 0.0))), int(math.floor(npc.pos[1] + 0.05)), int(math.floor(o.z + (0.5 if f == 2 else -0.5 if f == 3 else 0.0))))
            self.o, self.phase, self.t = o, "go", 0.0
            if self.go(npc, ctx, c, near=0.75, max_nodes=900):
                return True
            self.bad.add(o.id)
        self.o = None
        return False

    def step(self, npc, ctx, dt):
        now, o = ctx.now(), self.o
        self.t += dt
        if isinstance(npc.combat, str) or npc.mind.emotions.get("fear", 0.0) > 0.6:
            return "done"
        self.st.brush = getattr(self.st, "brush", None) or {}
        self.st.brush[self.key] = (npc.id, now)
        if o is None or o.id not in self.st.items:
            return "run" if self._next(npc, ctx) else self._over(npc, ctx, now)
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            npc.look = ("pos", (o.x, o.y, o.z))
            if r == "stuck" or self.t > 20.0:
                self.bad.add(o.id)
                self.o = None
                return "run"
            if r == "arrived" or math.hypot(o.x - npc.pos[0], o.z - npc.pos[2]) < 0.72:
                if self.mover:
                    self.mover.release_doors(ctx.world, npc)
                self.mover = self.search = None
                self.phase, self.t = "rub", 0.0
            return "run"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        GP._turn(npc, math.atan2(-(o.x - npc.pos[0]), -(o.z - npc.pos[2])), min(1.0, dt * 6.0))
        npc.look = ("pos", (o.x, o.y, o.z))
        wall = o.k == WALL
        GP.show(npc, "wipe" if wall else "scrub", 0.1, now, self.side)
        if self.t < 0.7:
            return "run"
        self.word -= dt
        if self.word < 0.0:
            self.word = random.uniform(14.0, 30.0)
            HD.say(ctx, npc, "t_scrub", None, now)
        self.beat -= dt
        if self.beat <= 0.0:
            self.beat = 0.98
            ctx.s.app.broadcast({"t": "fx", "kind": "scrub", "id": npc.id, "p": [round(o.x, 2), round(o.y, 2), round(o.z, 2)], "s": o.k, "c": o.c, "k": round(1.0 - o.w, 2)})
        # (what has dried takes longer; and there is more to it the wider it ran)
        size = {POOL: 1.6 + 22.0 * o.r, WALL: 2.5 + 9.0 * o.r, SMEAR: 4.0, SPRAY: 3.0, DROPS: 2.0, FOOT: 0.8}[o.k]
        if self.st.wash(o.id, dt / (size * (1.0 if now - o.t < DRY else 1.5))):
            self.did += 1
            self.o = None
        npc.body.energy = max(0.0, npc.body.energy - dt * 0.0004)
        return "run"

    def _over(self, npc, ctx, now):
        if self.did:
            npc.wp = None
            HD.say(ctx, npc, "t_clean", None, now, force=random.random() < 0.6)
            GP.overlay(npc, "sag" if npc.age > 55 else "relief", 1.5, 0.0, now)
            npc.mind.feel("contentment", 0.12, None, "that is off, at last", None, now)
            npc.mind.remember(now, "chore", "I scrubbed blood off the floor %s" % _place(ctx, npc), None, [round(x) for x in npc.pos], -0.15, 0.3, tags=["blood"])
        return "done"

    def stop(self, npc, ctx):
        wp = getattr(npc, "wp", None)
        if wp is not None and wp[0] in ("scrub", "wipe"):
            npc.wp = None
        if self.st is not None and (getattr(self.st, "brush", None) or {}).get(self.key, (None,))[0] == npc.id:
            del self.st.brush[self.key]
        super().stop(npc, ctx)


# ================================================================== what they say
GL.LINES.update({
    "t_spots": {"any": ["Is that blood?", "That's blood, that is.", "Somebody's cut themselves.", "Careful - there's blood here.", None],
                "kid": ["Is that... blood?", "Ew. There's blood.", "Somebody got hurt here!"], "teen": ["Ugh, is that blood?", "That's blood. That's actual blood."],
                "old": ["Blood, if these eyes don't deceive me.", "Somebody ought to see to that cut."], "uniform": ["Blood.", "Blood here. Not much of it.", "Hm. Somebody's bleeding."],
                "medic": ["Somebody's bleeding, and still on their feet.", "A cut. A small one, by the look of it."], "hunter": ["Blood sign.", "Drops. It was moving."],
                "rough": ["Somebody had a good night.", "Heh. Somebody's leaking."], "anxious": ["Oh no. Is that blood?", "I don't like that. I don't like that at all."],
                "curious": ["Now whose would that be?", "Blood! Where does it go?"], "pious": ["Blood. Heaven keep them, whoever it was."],
                "beast": ["Some animal's hurt.", "Something's bleeding. Not somebody, I'd say."], "shun": ["I didn't see that.", "None of my business.", "Just keep walking."]},
    "t_lot": {"any": ["That's a lot of blood.", "What happened here?", "Nobody loses that much and just walks off.", "Good grief. Look at all that."],
              "kid": ["There's blood! There's so much blood!", "Mama? MAMA!", "I don't want to look."], "teen": ["Oh, that's... that's a lot.", "I think I'm going to be sick."],
              "old": ["I've not seen that much since the bad years.", "Lord. Some poor soul."], "uniform": ["This was no nosebleed.", "Something happened here. Something bad.", "Nobody touch anything."],
              "medic": ["That's a quarter of what's in a person. Where are they?", "Whoever lost this hasn't got long. Where did they go?"], "hunter": ["That's a killing wound.", "It won't have gone far, not with that gone out of it."],
              "rough": ["Somebody got what was coming to them.", "Well. That's a mess."], "calm": ["That will have been somebody's last hour, or close to it."], "anxious": ["Oh God. Oh God, that's blood.", "No. No, no, no."],
              "curious": ["All that out of one person?"], "pious": ["Mercy on them, whoever they were."], "greedy": ["Whoever that was won't be needing their purse."],
              "beast": ["Something's been slaughtered here.", "Somebody's stuck a pig."], "shun": ["I was never here.", "I have to go. I have to go now.", "I don't want to know."]},
    "t_dry": {"any": ["Dried blood.", "Somebody bled here. A while ago.", "That's old, that stain.", None], "kid": ["Is that old blood?"], "uniform": ["Dry. This is hours old.", "Old blood."],
              "medic": ["Hours old. It's brown all through."], "hunter": ["Old sign. Not worth the walk."], "old": ["That'll never come out of the stone."], "beast": ["Some beast bled here once."],
              "anxious": ["That's... that's a bloodstain, isn't it?"], "shun": ["Best not to ask."]},
    "t_foul": {"any": ["That's not blood. Not any more.", "Smell that? That came out of something dead.", "Black. Blood isn't black."], "kid": ["It's all black and it stinks!"], "pious": ["One of the restless ones bled here. If you can call it bleeding."],
               "uniform": ["One of the dead. Somebody got a piece of it."], "hunter": ["Dead thing. Walking, though."]},
    "t_odd": {"any": ["What in the world bleeds green?", "That's not blood. Is it?"], "kid": ["It's green! Is it slime?"], "hunter": ["Bug. A big one."], "uniform": ["One of those crawling things. Somebody got it."],
              "curious": ["Green! I wonder what of."]},
    "t_wet": {"any": ["Still wet.", "It's still warm.", "This is fresh."], "uniform": ["Fresh. Minutes, no more.", "Still warm. They can't be far."], "medic": ["Not even begun to clot.", "Fresh. Still running, when it fell."],
              "bad": ["All this, and only just now.", "This is still running. Somebody's in a bad way."], "little": ["Fresh. A cut, no more.", "Wet. But it isn't much."],
              "hunter": ["Warm yet. It's close.", "Fresh. It knows we're coming."], "anxious": ["It's warm. Why is it still warm?"], "kid": ["It's sticky."]},
    "t_tacky": {"any": ["It's gone sticky.", "Not so long ago, then.", "It's drying."], "uniform": ["Tacky. A few minutes. Quarter of an hour, at the outside."], "medic": ["Clotting. That's something, at least."],
                "hunter": ["Going tacky. We're a way behind it."]},
    "t_old": {"any": ["Hard as paint. That's old.", "Dry. Long dry."], "uniform": ["Dry. Whoever did this is long gone."], "medic": ["Too late for whoever that was, one way or the other."], "hunter": ["Cold trail."]},
    "t_trail": {"any": ["It goes on. That way.", "Look, there's more. It leads off there.", "They went that way."], "uniform": ["There's a trail. That way.", "They walked away from it. This way."],
                "medic": ["They're on their feet. That way - quickly."], "hunter": ["That way. Dragging a leg, I'd say.", "There. And there. It's heading for cover."], "curious": ["It goes on! Where to?"], "anxious": ["It goes on. Oh, I don't like this."],
                "beast": ["It ran that way."]},
    "t_on": {"any": ["More of it here.", "On it goes.", None], "uniform": ["Here again.", "They stopped here. Then on.", "Bigger drops. They're getting worse."], "medic": ["They're losing more. Come on, where are you?", "They leaned here for a moment."],
             "hunter": ["It stood here a while.", "Slowing down."], "anxious": ["Please let it be a goat."]},
    "t_start": {"any": ["This is where it began.", "It starts here. So it was the other way."], "uniform": ["This is where it happened. Then they went back the way I came."], "hunter": ["This is where it was hit. Wrong way, then."]},
    "t_nope": {"any": ["And it goes nowhere. Not a drop farther.", "No trail. Nothing.", "So where are they?"], "uniform": ["No trail. Nobody walked away from this by themselves.", "It leads nowhere. Carried off, or bound up on the spot."],
               "medic": ["No trail. Somebody has seen to them, then. Or carried them."], "hunter": ["No sign leading off. Picked up and carried."], "beast": ["Nothing leads off. Somebody's had their supper."]},
    "t_wait": {"any": ["Wait! Please - there's something you have to see!", "Hold on! Over here!"], "kid": ["Wait! WAIT! You have to come!", "Mister! Missus! Somebody!"], "teen": ["Hey! Hey, wait!"], "anxious": ["Please! Please wait!"], "kin": ["{who}! {who}, wait!"]},
    "t_end": {"any": ["It stops here.", "That's the last of it.", "Nothing more. Where did they go?"], "uniform": ["The trail ends here.", "Nothing. Somebody bound it up, or carried them off."], "medic": ["It stops. Either somebody's seen to it, or...", "Bandaged, I hope. I do hope."],
              "hunter": ["Lost it.", "It's stopped bleeding. Good for it."], "curious": ["It just stops! How can it just stop?"], "beast": ["Gone to ground."]},
    "t_call": {"any": ["Hello? Is anybody hurt?", "Is there somebody there? Are you hurt?"], "uniform": ["Town watch! Is anybody hurt?"], "medic": ["I'm a doctor! Where are you?", "Call out, if you can hear me!"], "kid": ["Hello?"],
               "anxious": ["Hello? Please say something."], "beast": [None]},
    "t_found": {"any": ["There you are. It's you that's bleeding.", "So it's yours, all that blood."], "uniform": ["There you are. I followed your blood halfway here."], "medic": ["There. Sit down before you fall down.", "Found you. Now hold still."],
                "friend": ["{who}! That was yours, all that?"], "kin": ["{who}! Oh, {who}, that was you?"]},
    "t_quarry": {"any": ["There it is. Let's end it.", "Found you. This'll be quick.", "Somebody left you like this. I won't."]},
    "t_what": {"any": ["What is it? What have you got there?", "What are you looking at?", "Lost something?"], "teen": ["What is it?"], "old": ["What's that you've found?"], "anxious": ["What is that? Is that...?"], "rough": ["What's all this, then?"],
               "curious": ["Let me see. What is it?"], "kin": ["{who}? What is it?"], "friend": ["{who}? What have you got?"], "uniform": ["What's this?"]},
    "t_look": {"any": ["Blood.", "Somebody's been bleeding here.", "See for yourself."], "wet": ["Blood. It's still wet.", "Blood - and fresh."], "lot": ["Blood. A lot of it.", "Look at it. Somebody bled half to death here."], "medic": ["Blood. Stand back, please, you're standing in it."],
               "uniform": ["Blood. Keep back, would you?"], "anxious": ["It's blood! It's all blood!"]},
    "t_whose": {"any": ["You there. Whose blood is that?", "Fresh blood, and you with that in your hand. Well?", "Whose is this? And don't tell me you didn't notice."]},
    "t_notme": {"any": ["Not mine. I found it like that.", "How should I know?", "I only just got here."], "did": ["They came at me first.", "It was a fair fight.", "...What blood?"], "anxious": ["I didn't - it wasn't me! It was there already!"],
                "rough": ["What's it to you?"], "old": ["Do I look as if I could?"]},
    "t_mine": {"any": ["That's mine. All of that was me.", "I was lying right there.", "It's still there. I can still see it.", "This is where it happened."], "kid": ["That's where I got hurt."], "rough": ["Left a good bit of myself there."],
               "calm": ["Strange, seeing it lie there. It was in me."], "anxious": ["I can't look at it. That's me. That's mine."], "proud": ["I walked away from that. Remember it."], "pious": ["There, but for grace."]},
    "t_did": {"any": [None, "They shouldn't have started it."], "sorry": ["I did that.", "All that blood. What did I do?", "I didn't mean for it to go that far."], "hard": ["Ha. They won't forget that in a hurry.", "Should've stayed out of my way.", None]},
    "t_theirs": {"any": ["That's where they got {them}.", "Poor {them}. Nobody's cleaned it up yet."], "near": ["That's {them}'s. That's {them}'s blood.", "I can't walk past that. Not where {them} lay."], "dead": ["That's where {them} died.", "That's all that's left of {them} here."],
                 "kid": ["That's where {them} got hurt."], "uniform": ["{them}'s. That still wants an answer."], "rough": ["{them}'s. Bled like a pig."]},
    "t_tell": {"any": ["There's blood back there, and nobody by it. You'd better have a look.", "Somebody's been hurt. There's blood on the ground, over there."], "lot": ["There's blood over there - a lot of it. Somebody has to go and see."],
               "kid": ["There's blood! Over there! Come quick!", "Somebody's bleeding! I saw it! It's on the ground!"], "teen": ["You need to see this. There's blood all over the ground back there."], "anxious": ["Please - there's blood, over there, I didn't dare go near it."]},
    "t_told": {"any": ["Where? Show me. No - stay here.", "Blood? I'll go and look."], "uniform": ["Where? - Stay back, I'll see to it.", "Right. Nobody goes near it until I've had a look."], "child": ["You stay right here with the others. I'll go and look.", "Good that you told me. Now stay here."],
               "medic": ["Where? How much? - Never mind, I'm going."], "anxious": ["Blood? Are you sure? Oh dear. All right. All right, I'll look."]},
    "t_scrub": {"any": ["Come on, out you come.", "That won't come off by itself.", "Of all the places to bleed.", None, None], "old": ["My knees. My poor knees.", "Cold water. It has to be cold water."], "proud": ["Not on my floor.", "What will people think?"],
                "trade": ["Nobody buys a thing off a bloody floor.", "Customers don't care for this sort of thing."], "anxious": ["It won't come out. It won't come out."], "rough": ["Bloody floor."], "calm": ["A little at a time."], "teen": ["Why do I have to do this?"],
                "pious": ["Wash it clean. Wash it all clean."]},
    "t_clean": {"any": ["There. Gone.", "That's better.", "You'd never know."], "old": ["There. Now help me up, somebody."], "proud": ["Spotless. As it should be."], "anxious": ["Gone. It's gone. It never happened."], "rough": ["Good enough."]},
})
