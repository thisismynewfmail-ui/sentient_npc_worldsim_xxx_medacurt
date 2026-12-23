"""Machines that are not in a place: a head in something one carries on a belt, holds up, straps on, or leaves lying in the grass.

A rig is a thing (an item, `rig_<key>`) with a collar on it.  Fitted to a head that has nothing else under it, it is part of that head
till it is taken out again: android["rig"].  It works while it is in the hand or anywhere in the belt - not in the bag, where it is
dark - and most of them where they have been set down as well.

  lantern   a real light, and an eye out for what is drawn to it (the nervous ones see a good deal that is not there)
  staff     whose that is coming toward you, what they do and what they think of you; and the way to wherever you ask
  frame     strapped on facing backwards: what is behind you, who has turned every corner you turned; and some of what is aimed at your back
  horn      everything you say carries; your own come when they are called; a street that is fighting stops
  fork      it sings nearer to what it is tuned to: ore, water, a hollow place
  kite      up on a string, for as long as there is wind: what lies round about, and what is coming
  ledger    what all of it is worth, and a better price for it
  censer    smoke that takes the edge off everybody who breathes it, and that beasts will not walk into
  whisper   sewn to the shoulder of the coat: what the one in front of you is thinking, whether you want to know or not
  shield    a face on the front of it.  Some of them cannot strike at a face.  The others do
  drip      your blood through somebody else: it closes what is open and gives what it has, till it has none
  trap      jaws, with somebody's tongue for the trigger.  It will not close on a child, whatever that costs the spring
  puppet    a hand up the collar.  They laugh; and they tell a doll what they would not tell you

What each of them makes of that is its own (station.py "r:<rig>"), and what comes of it is remembered by everybody it happened to.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..world import blocks as B
from . import HEAD, is_android
from . import bond as BD
from . import catalog as K
from . import errand as ER
from . import persona as AP
from . import station as ST
from .rig_folk import Folk, behind
from .rig_table import RIGS

DAY = 1200.0


SEEK = (("water", "water"), ("coal", "coal"), ("iron", "iron"), ("copper", "copper"), ("gold", "gold"), ("gem", "gems"), ("hollow", "a hollow place"))
TILL = 0.07                                    # what a reckoner is worth at a till


def item_key(it):
    k = str((it or {}).get("k") or "")
    return k[4:] if k.startswith("rig_") and k[4:] in RIGS else None


def art(k):
    lab = RIGS[k]["label"].lower()
    return ("an " if lab[0] in "aeiou" else "a ") + lab


def name_of(o):
    return o.d["first"]


def feel_of(o, who):
    """What somebody makes of somebody, in half a sentence."""
    r = o.mind.rel.get(who)
    if not r or r.get("familiarity", 0) < 0.03 and abs(r.get("like", 0)) < 0.05:
        return "doesn't know you from a post"
    k, f = r.get("like", 0.0), r.get("fear", 0.0)
    return "is frightened of you" if f > 0.4 else "would do a good deal for you" if k > 0.6 else "is fond of you" if k > 0.3 else "thinks well enough of you" if k > 0.1 else \
        "can't abide you" if k < -0.5 else "has no love for you" if k < -0.15 else "hasn't made up their mind about you"


class Rigs(Folk):
    def __init__(self, m):
        self.m = m
        self.t = 0.0
        self.held = {}                          # creature id -> (until, where): what a trap has hold of
        self.traps = []                         # the ones lying about
        self.tail = {}                          # who has been behind the player, and for how long
        self.belt = {}                          # which rigs are at work on the player just now: key -> the head in it
        self.wearers = {}                       # ... and on other people: who -> [head, look, rig, how it stands] (rig_folk.py; the browser draws them)

    @property
    def s(self):
        return self.m.s

    @property
    def mgr(self):
        return self.m.s.npcs

    # ------------------------------------------------------------------ on and off
    def fit(self, conn, n, k):
        """Into it: out of the bag, on to the collar."""
        p, mgr, ad = self.s.player, self.mgr, n.ad
        if k not in RIGS or n.form() != "head" or ad.get("at") or ad.get("rig") or not p.inv.count("rig_" + k):
            return
        now = mgr.now()
        if ad.get("own") != p.id and not self.m.menu._begged(n, "rig", now, "take_no", "make a tool of me"):
            return
        p.inv.remove("rig_" + k, 1)
        ad["rig"] = k
        ad["rig_t"] = round(now, 1)
        n.tilt = [0.0, 0.0]
        self._feels(n, k, p.id, now)
        self._shown(conn, n)
        self.fx(n, "mount")
        self.say(n, "r_" + k)

    def unfit(self, conn, n):
        p, ad = self.s.player, n.ad
        if ad.get("rig") and ad.get("own") not in (None, p.id) and not ad.get("carried"):
            ad["stolen"] = [ad["own"], round(self.mgr.now(), 1)]                   # (it belongs to somebody, and so does what it is in)
            self.mgr.witness_theft(p.id, ad["own"] if str(ad["own"]) in self.mgr.index else None, {"k": "rig_" + ad["rig"], "n": 1, "name": self.label(n)}, list(n.pos))
        k = ad.pop("rig", None)
        if k is None:
            return
        for q in ("hood", "lit", "set", "up", "seek", "sprung"):
            ad.pop(q, None)
        it = I.make("rig_" + k, 1)
        if it is not None and p.inv.add(it) is not None:
            self.s.entities.drop(it, (p.pos[0], p.pos[1] + 0.9, p.pos[2]), owner=None)
        v = ST.felt(n, "r:" + k)[0]
        now = self.mgr.now()
        if v < -0.2:
            n.mind.feel("relief" if "relief" in n.mind.emotions else "contentment", 0.5, p.id, "I'm out of it", None, now)
            n.mind.adjust(p.id, like=0.08, trust=0.06)
            BD.treated(n, p.id, 0.06, now, "taken out of it")
        AP.hist(n, now, "taken out of %s" % art(k))
        self._shown(conn, n)
        self.fx(n, "pickup")
        self.say(n, "y_unrig")

    @staticmethod
    def label(n):
        return RIGS[n.ad["rig"]]["label"]

    def fall_out(self, n):
        """Out of it, and it left lying there: somebody else has other plans for the head."""
        k = n.ad.pop("rig", None)
        if k is None:
            return
        for q in ("hood", "lit", "set", "up", "seek", "sprung"):
            n.ad.pop(q, None)
        it = I.make("rig_" + k, 1)
        if it is not None:
            self.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.3, n.pos[2]), owner=None)
        self.m.look_changed(n)

    # ------------------------------------------------------------------ under somebody's feet
    def trodden(self, n, now):
        """The player walks into one that has been set down.  A trap does not care who set it - except that somebody is in it who does."""
        p = self.s.player
        if n.ad["rig"] != "trap" or not n.ad.get("set") or n.body.unconscious or p.gamemode == "creative" or n.ad.get("own") == p.id:
            return
        self._snap(n, "you", now)
        p.body.hit(random.choice(["l_calf", "r_calf"]) if "l_calf" in p.body.parts else "l_leg" if "l_leg" in p.body.parts else next(iter(p.body.parts)), 11.0, "bite", n.id, self.mgr.rng, now=now)
        self.s.notify("warn", "Something in the grass has you by the leg. It has a face. It is saying sorry.")

    def kicked(self, n, now):
        """A boot to it.  True: that was a trap, and it went off on nothing."""
        if n.ad["rig"] != "trap" or not n.ad.get("set"):
            return False
        n.ad["set"], n.ad["sprung"] = None, 1
        self.fx(n, "snap2")
        self.mgr.hear_noise(n.pos, 0.9, "fight", n.id)
        n.mind.feel("relief" if "relief" in n.mind.emotions else "contentment", 0.4, self.s.player.id, "it was only a boot", None, now)
        self.say(n, "y_boot")
        return True

    def _feels(self, n, k, by, now):
        """What it makes of being that."""
        v, bits = ST.felt(n, "r:" + k)
        why = ST.because(bits, v)
        m, d = n.mind, RIGS[k]
        if v < -0.1:
            m.feel("shame", min(0.9, -v * AP.VANITY.get(n.ad["cls"], .3) * 1.1), by, "I'm %s now" % d["words"], None, now)
            m.feel("sadness", -v * 0.6, by, why, None, now)
        elif v > 0.1:
            m.feel("pride", v * 0.7, by, "I'm %s, and %s" % (d["words"], why), None, now)
        m.adjust(by, like=clamp(v * 0.25, -0.25, 0.15), trust=clamp(v * 0.2, -0.2, 0.1))
        m.remember(now, "mounted", "%s made %s of me: %s" % (self.mgr.name_of(by), d["words"], why), by, [round(q) for q in n.pos], clamp(v, -0.95, 0.8), 0.85, tags=["android", "machine"])
        AP.hist(n, now, "made into %s" % art(k))

    def _shown(self, conn, n):
        self.m.look_changed(n)
        self.m._item_show(n)
        self.m._sync(n)
        self.s.push_inventory(conn)

    # ------------------------------------------------------------------ small helpers
    def busy(self, n):
        """In the middle of saying something (and not only still holding the last word of it)."""
        return bool(n.speech) and self.mgr.now() - n.speech_t < 2.6

    def say(self, n, key, /, chance=1.0, **kw):
        return AP.say(self.mgr, n, key, chance, force=True, **ER.caps(kw))

    def fx(self, n, a, pos=None, **kw):
        self.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": n.id, "pos": [round(v, 2) for v in (pos or n.pos)]}, **kw))

    def every(self, n, key, secs, now):
        """True, and then not again for so long."""
        d = n.__dict__.setdefault("_rig_t", {})
        if now - d.get(key, -1e9) < secs:
            return False
        d[key] = now
        if len(d) > 80:
            for q in sorted(d, key=d.get)[:30]:
                del d[q]
        return True

    def near(self, pos, r, but=()):
        return [(d, o) for d, o in ER.people(self.mgr, pos, r) if o.id not in but]

    def beasts(self, pos, r):
        out = [(math.dist(c.pos, pos), c.id, c.pos, self.sort_of(c)) for c in self.s.creatures.near(pos, r) if c.hostile and not self.mgr.is_vermin(c.id)]
        return sorted(out, key=lambda q: q[0])

    @staticmethod
    def sort_of(c):
        w = (c.label() if callable(getattr(c, "label", None)) else str(c.species)).lower().replace("_", " ")
        return ("an " if w[:1] in "aeiou" else "a ") + w

    def foes(self, pos, r):
        """What means harm to the player near there: [(distance, id, where, words)], the nearest first."""
        p, out = self.s.player, self.beasts(pos, r)
        for o in self.mgr.active.values():
            if o.alive and not o.body.unconscious and (o.combat == p.id or o.d.get("species") == "hollow") and math.dist(o.pos, pos) < r:
                out.append((math.dist(o.pos, pos), o.id, o.pos, "one of the Hollow" if o.d.get("species") == "hollow" else name_of(o) + ", with something in their hand"))
        out.sort(key=lambda q: q[0])
        return out

    def before(self, r=7.0, cone=0.9):
        """Whoever the player is looking at."""
        p, best = self.s.player, None
        for d, o in ER.people(self.mgr, p.pos, r):
            k = -behind(p, o.pos)
            if k > cone and (best is None or d < best[0]):
                best = (d, o)
        return best[1] if best else None

    def at_work(self, k):
        """The head that is that, on the player's belt - or None."""
        n = self.belt.get(k)
        return n if n is not None and n.ad.get("rig") == k and n.ad.get("carried") == self.s.player.id and not n.body.unconscious else None

    # ------------------------------------------------------------------ the days
    def step(self, dt, now):
        self.t += dt
        for cid, (until, at) in list(self.held.items()):
            c = self.s.creatures.get(cid)
            if c is None or not c.alive or now > until:
                self.held.pop(cid, None)
                continue
            c.pos, c.vel, c.pull = list(at), [0.0, 0.0, 0.0], None
        for n in self.traps:                                 # (a hound is through one in the time it takes to blink)
            if n.ad.get("set") and n.id in self.mgr.active and not n.body.unconscious:
                self._do("trap", n, n.pos, dt, now, False)
        if self.t < 0.5:
            return
        tick, self.t = self.t, 0.0
        p, belt = self.s.player, {}
        for it in p.inv.slots[:9]:
            if it and it.get("k") == HEAD and it.get("aid"):
                n = self.mgr.active.get(it["aid"])
                k = n.ad.get("rig") if n is not None else None
                if k and not n.body.unconscious and k not in belt:
                    belt[k] = n
        self.belt = belt
        if p.body.alive:
            for k, n in belt.items():
                self._do(k, n, p.pos, tick, now, True)
        self.traps = []
        for n in list(self.mgr.active.values()):
            k = n.ad.get("rig") if is_android(n) else None
            if k and RIGS[k]["sits"] and not n.ad.get("carried") and not n.ad.get("at") and not n.body.unconscious:
                if k == "trap":
                    self.traps.append(n)
                else:
                    self._do(k, n, n.pos, tick, now, False)
        self.about(tick, now)
        self.n = getattr(self, "n", 0) + 1
        if self.n % 3 == 0:
            self.folk(now)

    def _do(self, k, n, pos, dt, now, worn):
        fn = getattr(self, "_w_" + k, None)
        if fn is None:
            return
        try:
            fn(n, pos, dt, now, worn)
        except Exception:
            errors.report("a rig at work: %s" % k, who=n.id)

    # ------------------------------------------------------------------ one by one: what each does without being asked
    def _w_lantern(self, n, pos, dt, now, worn):
        L = [q for q in self.foes(pos, 20.0) if self.every(n, q[1], 40.0, now)]
        if L:
            d, _, at, what = L[0]
            self.say(n, "y_warn", what=what, dir=ER.way(pos, at), dist=int(d))
            if worn and n.ad.get("own") == self.s.player.id:
                self.s.notify("warn", "%s: %s, %s, %d paces." % (n.d["first"], what, ER.way(pos, at), d))
        elif worn and self.s.clock.daylight() < 0.35 and (n.phen["temper"].get("neuroticism", .5) - 0.45) * 0.03 > random.random() and self.every(n, "false", 70.0, now):
            self.say(n, "y_false")
            n.mind.feel("fear", 0.3, None, "something moved", None, now)

    def _w_staff(self, n, pos, dt, now, worn):
        o = self.before(9.0, 0.93)
        if o is None or self.busy(n) or not self.every(n, "who" + o.id, DAY * 0.5, now) or not self.every(n, "who", 9.0, now):
            return
        job = "a child" if o.age < 14 else str(o.d.get("prof_label") or o.profession or "nobody in particular").replace("_", " ")
        self.say(n, "y_who", who=name_of(o), job=job if job.startswith(("a ", "nobody")) else "the " + job, feel=feel_of(o, self.s.player.id))

    def _w_frame(self, n, pos, dt, now, worn):
        p = self.s.player
        for d, i, at, what in self.foes(pos, 16.0):
            if behind(p, at) > 0.3 and self.every(n, i, 25.0, now):
                self.say(n, "y_behind", what=what, dist=int(d))
                self.s.notify("warn", "Behind you: %s, %d paces." % (what, d))
                self.fx(n, "bark2")
                return
        seen = set()
        going = math.hypot(p.vel[0], p.vel[2]) > 0.8
        for d, o in self.near(pos, 15.0, p.party):
            if d > 3.0 and behind(p, o.pos) > 0.45 and not (is_android(o) and o.ad.get("own") == p.id):
                seen.add(o.id)
                if going and math.hypot(o.vel[0], o.vel[2]) > 0.4:
                    self.tail[o.id] = self.tail.get(o.id, 0.0) + dt
                if self.tail.get(o.id, 0.0) > 11.0 and self.every(n, "f" + o.id, 90.0, now):
                    self.say(n, "y_followed", who=name_of(o), dist=int(d))
        self.tail = {i: t for i, t in self.tail.items() if i in seen}

    def _w_fork(self, n, pos, dt, now, worn):
        """It listens through the ground a slice at a time; what it hears it hums, higher the nearer."""
        c0, r = ER.cell(pos), 13
        want = n.ad.get("seek") or "iron"
        q = n.__dict__.get("_fork")
        if q is None or q["want"] != want or math.dist(q["c"], c0) > 5.0 or q["y"] < c0[1] - r - 4:
            old = q if q is not None and q["want"] == want else None
            if old is not None and old["y"] < old["c"][1] - r - 4:
                self._hums(n, want, old["best"], now)
            q = n.__dict__["_fork"] = {"want": want, "c": c0, "y": c0[1] + 6, "best": None}
        w = self.s.world
        for _ in range(2):
            y = q["y"]
            q["y"] -= 1
            if y < 1:
                q["y"] = -99
                break
            for x in range(q["c"][0] - r, q["c"][0] + r + 1):
                for z in range(q["c"][2] - r, q["c"][2] + r + 1):
                    v = w.get(x, y, z)
                    if v is None or not self._is(w, v, x, y, z, want, c0[1]):
                        continue
                    d = math.dist((x, y, z), c0)
                    if q["best"] is None or d < q["best"][0]:
                        q["best"] = (d, (x, y, z))
        if q["best"] is not None and self.every(n, "ping", clamp(q["best"][0] * 0.28, 0.6, 3.6), now):
            self.fx(n, "ping", f=round(1.0 - clamp(q["best"][0] / 16.0), 2))

    @staticmethod
    def _is(w, v, x, y, z, want, y0):
        if want == "hollow":
            return v == 0 and y < y0 - 3 and w.get(x, y + 1, z) == 0 and w.get(x, y - 1, z) not in (0, None) and w.get(x + 1, y, z) == 0 and w.get(x, y, z + 1) == 0
        if want == "water":
            return v in ER.WATER
        return v in ER.ORES and B.BLOCKS[v]["name"].startswith(want)

    def _hums(self, n, want, best, now):
        """A round of listening is over: what there is to say about it, if that has changed."""
        what = dict(SEEK)[want]
        if best is None:
            if self.every(n, "cold", 50.0, now):
                self.say(n, "y_cold")
            return
        d, at = best
        was = n.__dict__.get("_hum_d")
        n.__dict__["_hum_d"] = d
        hand = self.s.player.held()
        if d > 4.0 and n.ad.get("carried") == self.s.player.id and not (hand and hand.get("aid") == n.id):
            return                                            # (on the belt it only hums)
        if d < 2.6:
            if self.every(n, "here", 14.0, now):
                self.say(n, "y_here")
        elif was is None or abs(was - d) > 2.0 or self.every(n, "warm", 26.0, now):
            up = at[1] - n.pos[1]
            self.say(n, "y_warm", what=what, dir="%s%s" % (ER.way(n.pos, at) if math.hypot(at[0] - n.pos[0], at[2] - n.pos[2]) > 2.0 else "straight", " and down" if up < -2.5 else " and up" if up > 2.5 else ""), dist=int(d))

    def _w_kite(self, n, pos, dt, now, worn):
        up = n.ad.get("up")
        if up and now > up:
            n.ad["up"] = None
            self.m._item_show(n)

    def _w_censer(self, n, pos, dt, now, worn):
        if (n.ad.get("lit") or 0) < now:
            if n.ad.pop("lit", None):
                self.m._item_show(n)
            return
        if self.every(n, "puff", 1.4, now):
            self.fx(n, "puff", [pos[0], pos[1] + (1.0 if worn else 0.2), pos[2]])
        for _, o in ER.people(self.mgr, pos, 8.0, droids=True):
            e = o.mind.emotions
            for q in ("anger", "fear", "anxiety", "grief"):
                if e.get(q, 0.0) > 0.05:
                    e[q] *= 0.93
            if self.every(n, "calm" + o.id, 60.0, now):
                o.mind.feel("contentment", 0.25, None, "the smoke", None, now)
                if o.combat and random.random() < 0.6:
                    br = self.mgr.brains.get(o.id)
                    o.combat = False
                    if br is not None and br.current is not None and br.current.group == "combat":
                        br.finish(self.mgr, interrupted=True)
        for c in self.s.creatures.near(pos, 9.0):
            if c.owner is None and c.id not in self.held and (c.pull is None or c.pull[3] > 0):
                c.pull = (pos[0], pos[2], self.s.creatures.rt + 4.0, -1)

    def _w_whisper(self, n, pos, dt, now, worn):
        p = self.s.player
        if p.sleeping:
            if self.every(n, "night", DAY * 0.6, now):
                p.body.energy = max(0.05, p.body.energy - 0.14)
                n.__dict__["_talked"] = 1
            return
        if n.__dict__.pop("_talked", None):
            self.say(n, "y_night")
            return self.s.notify("info", "You slept badly. Something was talking.")
        o = self.before(6.5, 0.9)
        if o is None or self.busy(n) or not self.every(n, "hush", 11.0, now) or not self.every(n, "h" + o.id, 40.0, now):
            return
        self.hush(n, o, now)

    def hush(self, n, o, now):
        """What is really going round in there (mind.py keeps it anyway)."""
        L = [str(t[1]) for t in list(o.mind.thoughts)[-5:] if len(t) > 1 and t[1] and 6 < len(str(t[1])) < 120]
        if L and random.random() < 0.7:
            self.say(n, "y_hush", who=name_of(o), thought=L[-1].rstrip("."))
        else:
            self.say(n, "y_heart", who=name_of(o), feel=feel_of(o, self.s.player.id))
        if o.d.get("aware", {}).get(self.s.player.id, 0) > 0.5 and o.tags.get("empathetic", 0) + o.phen["temper"].get("neuroticism", .5) > 0.8 and self.every(n, "eerie" + o.id, DAY, now):
            o.mind.feel("disgust", 0.2, self.s.player.id, "there is something on their shoulder and its lips are moving", None, now)
            o.mind.remember(now, "sight", "%s has a head sewn to their coat. It looked at me, and it said something, and they nodded" % self.s.player.name, self.s.player.id, [round(v) for v in o.pos], -0.3, 0.5, tags=["android"])

    def _w_drip(self, n, pos, dt, now, worn):
        """Whoever is hurt and near enough to be joined to: the wearer first."""
        b = n.body
        if b.coolant < 0.12:
            if n.__dict__.pop("_flowing", None):
                self.say(n, "y_dry2")
                n.mind.remember(now, "work", "I gave all I had", self.s.player.id, [round(v) for v in pos], 0.2, 0.5, tags=["android", "help"])
            return
        p, who = self.s.player, None
        hurt = lambda q: sum(x["bleed"] for x in q.parts.values()) * 1.2 + (1.0 - q.blood / q.blood_max) * 1.4
        if p.body.alive and (worn or math.dist(p.pos, pos) < 3.0) and hurt(p.body) > 0.06:
            who, body = p.id, p.body
        else:
            for d, o in ER.people(self.mgr, pos, 2.6, awake=False):
                if hurt(o.body) > 0.12:
                    who, body = o.id, o.body
                    break
        if who is None:
            n.__dict__.pop("_flowing", None)
            return
        if not n.__dict__.get("_flowing"):
            n.__dict__["_flowing"] = who
            self.say(n, "y_flow")
            if who != p.id:
                o = self.mgr.active[who]
                o.mind.feel("gratitude", 0.5, n.id, "it put a line in my arm and gave me its own", None, now)
                o.mind.remember(now, "help", "a head on a hook gave me what was in it", n.id, [round(v) for v in o.pos], 0.4, 0.7, tags=["android", "help"])
        if self.every(n, "drop", 1.6, now):
            self.fx(n, "drip")
        k = dt * (0.5 + 0.5 * b.health())
        for x in body.parts.values():
            if x["bleed"] > 0:
                x["bleed"] = max(0.0, x["bleed"] * (1.0 - 0.32 * k) - 0.004 * k)
            x["pain"] *= 1.0 - 0.05 * k
        body.blood = min(body.blood_max * 0.96, body.blood + body.blood_max * 0.011 * k)
        b.coolant = max(0.0, b.coolant - 0.0075 * k)

    def _w_trap(self, n, pos, dt, now, worn):
        if worn or not n.ad.get("set") or now - n.ad["set"] < 2.0:
            return
        p = self.s.player
        for c in self.s.creatures.near(pos, 1.15):
            if c.owner is None and not c.air:
                self._snap(n, self.sort_of(c), now)
                c.body.hit(random.choice(["l_leg", "r_leg"]) if "l_leg" in c.body.parts else "chest", 9.0, "bite", n.id, self.mgr.rng)
                c.wounds += 9.0
                from ..world import fauna as FA
                if c.wounds >= FA.kill_wounds(c.species, c.size) or not c.body.alive:
                    self.s.creatures.kill(c, n.id)
                else:
                    self.held[c.id] = (now + 14.0, list(c.pos))
                return
        for d, o in ER.people(self.mgr, pos, 0.95, droids=True):
            if o.id in p.party or is_android(o) and o.ad.get("own") == n.ad.get("own"):
                continue
            if o.age < 18 and not is_android(o):
                n.ad["set"] = None                               # (it would not.  The spring is what gave)
                n.ad["sprung"] = 1
                n.mind.feel("fear", 0.6, None, "it was a child", None, now)
                n.mind.remember(now, "work", "a child stood on me and I did not close", o.id, [round(v) for v in pos], 0.6, 0.95, tags=["android"])
                self.fx(n, "snap2")
                self.m._item_show(n)
                return self.say(n, "y_child")
            self._snap(n, name_of(o), now)
            if is_android(o):
                o.body.hit(random.choice(["l_leg", "r_leg"]), 10.0, "bite", n.id, self.mgr.rng, now=now)
            else:
                leg = random.choice(["l_calf", "r_calf", "l_leg", "r_leg", "l_thigh"])
                leg = leg if leg in o.body.parts else "l_thigh" if "l_thigh" in o.body.parts else next(iter(o.body.parts))
                o.body.hit(leg, 12.0, "bite", n.id, self.mgr.rng, now=now)
                o.d["kd"] = round(now + 7.0, 1)
            o.mind.feel("fear", 0.7, n.id, "the ground has teeth", None, now)
            o.mind.feel("pain" if "pain" in o.mind.emotions else "sadness", 0.5, n.id, "my leg", None, now)
            o.mind.remember(now, "hurt", "something in the grass had me by the leg, and it had a face, and it was crying", n.id, [round(v) for v in pos], -0.85, 0.95, tags=["android", "trap"])
            if n.ad.get("own") == p.id and math.dist(p.pos, o.pos) < 30.0:
                o.mind.adjust(p.id, like=-0.35, trust=-0.4, fear=0.25)
                o.mind.remember(now, "wrong", "%s put a trap down with somebody's head in it" % p.name, p.id, [round(v) for v in pos], -0.7, 0.8, tags=["android", "crime"])
            return

    def _snap(self, n, what, now):
        ad = n.ad
        ad["set"], ad["sprung"] = None, 1
        L = ad.setdefault("caught", [])
        L.append(what)
        del L[:-12]
        self.fx(n, "snap2")
        self.mgr.hear_noise(n.pos, 0.9, "fight", n.id)
        self.say(n, "y_snap", what=what)
        v = ST.felt(n, "r:trap")[0]
        n.mind.feel("shame" if v < 0 else "pride", abs(v) * 0.6, None, "I had %s in my mouth" % what, None, now)
        n.mind.feel("fear", 0.3, None, "it looked at me", None, now)
        n.mind.remember(now, "work", "I closed on %s, and I felt it" % what, None, [round(q) for q in n.pos], clamp(v, -0.9, 0.3), 0.8, tags=["android", "work"])
        self.m._item_show(n)
        p = self.s.player
        if ad.get("own") == p.id:
            self.s.notify("warn", "%s has something: %s." % (n.d["first"], what))

    # ------------------------------------------------------------------ what others ask
    def cover(self, attacker, part, dt=None):
        """How much of a blow at the player a face on a shield, or somebody on their back, takes (0..1: ai/combat.py), and has done to it."""
        p, now = self.s.player, self.mgr.now()
        pos = (attacker or {}).get("pos")
        if pos is None:
            return 0.0
        back = behind(p, pos)
        k = "shield" if back < -0.15 else "frame" if back > 0.35 else None
        n = self.at_work(k) if k else None
        if n is None:
            return 0.0
        hand = p.held()
        up = k == "frame" or bool(hand and hand.get("aid") == n.id)          # (a shield on the belt is not a shield)
        got = (0.62 if up else 0.18) if k == "shield" else 0.3
        n.body.hit("head", 3.0 if k == "shield" and up else 1.2, "blunt", (attacker or {}).get("id"), self.mgr.rng, now=now)
        n.body.sensations = []
        self.m.look_changed(n)
        n.mind.feel("fear", 0.35, (attacker or {}).get("id"), "that was meant for them, and I had it", None, now)
        BD.treated(n, p.id, -0.04, now, "held up to be hit")
        if self.every(n, "blow", 5.0, now):
            self.say(n, "y_blow")
            n.mind.remember(now, "hurt", "%s held me up and somebody hit me" % p.name, p.id, [round(v) for v in p.pos], -0.6, 0.6, tags=["android", "hurt"])
        self.fx(n, "clonk")
        return got

    def theirs(self, o):
        """A guard with somebody's face on the front of the shield: what it takes of a blow at them (or None: they have none)."""
        w = self.wearers.get(o.id)
        n = self.mgr.active.get(w[0]) if w and w[2] == "shield" else None
        if n is None or n.body.unconscious:
            return None

        def cover(attacker, part, dt=None):
            pos, now = (attacker or {}).get("pos"), self.mgr.now()
            if pos is None or behind(o, pos) > -0.15:
                return 0.0
            by = (attacker or {}).get("id")
            n.body.hit("head", 3.0, "blunt", by, self.mgr.rng, now=now)
            n.body.sensations = []
            self.m.look_changed(n)
            n.mind.feel("fear", 0.4, by, "that was meant for %s, and I had it" % o.d["first"], None, now)
            n.mind.adjust(o.id, like=-0.06, trust=-0.05)
            if self.every(n, "blow", 5.0, now):
                self.say(n, "y_blow")
                n.mind.remember(now, "hurt", "%s held me up and %s hit me" % (o.d["first"], self.mgr.name_of(by)), by, [round(v) for v in o.pos], -0.6, 0.6, tags=["android", "hurt"])
            self.fx(n, "clonk")
            return 0.55
        return cover

    def spares(self, an, now):
        """Somebody about to strike at the player sees what is on the front of the shield.  True: they cannot do it, this once."""
        n = self.at_work("shield")
        p = self.s.player
        if n is None or an is None or an.d.get("species") or not (p.held() and p.held().get("aid") == n.id) or behind(p, an.pos) > -0.15:
            return False
        k = 0.5 * an.tags.get("kind", 0) + 0.45 * an.tags.get("empathetic", 0) - 0.4 * an.tags.get("aggressive", 0) + 0.35 * (an.phen["temper"].get("empathy", .5) - 0.35)
        if is_android(an):
            k += 0.35
        if random.random() > k * 0.7:
            return False
        if self.every(n, "pity" + an.id, 6.0, now):
            an.mind.feel("shame", 0.5, n.id, "there's somebody's face on it", None, now)
            an.mind.remember(now, "fight", "I had my arm up and there was a face looking at me, and I could not", n.id, [round(v) for v in an.pos], -0.3, 0.7, tags=["android"])
            self.say(n, "y_pity")
        return True

    def loud(self):
        """How far the player's voice carries."""
        return 3.4 if self.at_work("horn") else 1.0

    def till(self, way, key=None, aloud=False):
        """What somebody who can count does to a price: way 1 the player buys, -1 sells.  Theirs, and the shopkeeper's (rig_folk.py) -
        whose reckoner counts wrong on purpose, for somebody it likes."""
        worth = lambda n: TILL * (0.6 + 0.8 * n.phen["temper"].get("intellect", .5)) * (0.5 + 0.5 * n.body.health())
        n, k = self.at_work("ledger"), 0.0
        if n is not None:
            k += worth(n)
            if aloud and self.every(n, "haggle", 25.0, self.mgr.now()):
                self.say(n, "y_haggle", 0.8)
        w = self.wearers.get(self.mgr.vendors.get(key)) if key else None
        o = self.mgr.active.get(w[0]) if w and w[2] == "ledger" else None
        if o is not None and not o.body.unconscious:
            k -= 0.7 * worth(o) * (1.0 - 2.4 * max(0.0, o.mind.rel_of(self.s.player.id)["like"]))
        return 1.0 - k if way > 0 else 1.0 + k

    # ------------------------------------------------------------------ from its window
    def acts(self, n):
        """The buttons: what it can be put into, or what it does and how to get it out."""
        p, ad, k = self.s.player, n.ad, n.ad.get("rig")
        if n.form() != "head" or ad.get("at"):
            return []
        if k is None:
            seen, out = set(), []
            for it in p.inv.slots:
                q = item_key(it)
                if q and q not in seen:
                    seen.add(q)
                    v = ST.felt(n, "r:" + q)[0]
                    out.append(["rig:" + q, "Fit it into the %s" % RIGS[q]["label"], "tend", None, round(v, 2)])
            return out
        o = self.wearer(n)
        if o is not None:
            return [["rigdo:snatch", "Snatch it from %s" % o.d["first"], "take"]]
        out = [["unrig", "Take it out of the %s" % RIGS[k]["label"], "plain"]]
        if n.body.unconscious:
            return out
        mine = ad.get("carried") == p.id or ad.get("own") == p.id
        for fn, words in RIGS[k]["fn"]:
            if fn == "hood" and ad.get("hood"):
                words = "Open the shutter"
            if not mine or fn == "set" and (ad.get("carried") or ad.get("set")) or fn == "smoke" and (ad.get("lit") or 0) > self.mgr.now() or fn == "up" and ad.get("up"):
                continue
            out.append(["rigdo:" + fn, words, "use"])
        return out

    def note(self, n):
        ad, k = n.ad, n.ad.get("rig")
        if self.wearer(n) is not None:
            return "%s's." % self.wearer(n).name
        if k == "fork":
            q = n.__dict__.get("_fork") or {}
            return "Listening for %s%s." % (dict(SEEK)[ad.get("seek") or "iron"], ": %d paces" % q["best"][0] if q.get("best") else "")
        return {"lantern": "Shuttered." if ad.get("hood") else "Burning.", "censer": "Smoking." if (ad.get("lit") or 0) > self.mgr.now() else "Out.",
                "trap": "Set. Mind your ankles." if ad.get("set") else "Sprung." if ad.get("sprung") else "Not set. It has to be on the ground.", "drip": "%d%% left in the bottle." % round(n.body.coolant * 100),
                "kite": "Up." if ad.get("up") else "On its string.", "shield": "Hold it in your hand to be behind it.", "ledger": "Your purse: ¤%d." % self.s.player.wallet}.get(k)

    def view(self, n):
        """For its window: what it is in, what that does, how it stands."""
        k = n.ad.get("rig")
        if k is None:
            return None
        d = RIGS[k]
        return {"k": k, "label": d["label"], "a": art(k), "note": self.note(n), "feel": list(ST.view(n, "r:" + k, max(0.0, (self.mgr.now() - float(n.ad.get("rig_t") or 0)) / DAY))), "days": int((self.mgr.now() - float(n.ad.get("rig_t") or 0)) / DAY)}

    def do(self, conn, n, fn, now):
        k, p = n.ad.get("rig"), self.s.player
        if fn == "snatch":
            return self.snatch(conn, n)
        if k is None or n.body.unconscious or "rigdo:" + fn not in [a[0] for a in self.acts(n)]:
            return
        fn, _, arg = fn.partition(":")
        getattr(self, "f_" + fn)(conn, n, arg, now)

    def f_hood(self, conn, n, arg, now):
        n.ad["hood"] = 0 if n.ad.get("hood") else 1
        self.say(n, "y_hood" if n.ad["hood"] else "y_unhood")
        self._shown(conn, n)

    def f_where(self, conn, n, arg, now):
        got = ER._where(n, self.mgr, arg)
        if got is None:
            return self.say(n, "y_nowhere")
        self.fx(n, "tapstick")
        self.say(n, "y_where", where=got[0], dir=ER.way(n.pos, got[1]), dist=int(math.hypot(got[1][0] - n.pos[0], got[1][2] - n.pos[2])))

    def f_behind(self, conn, n, arg, now):
        p = self.s.player
        L = [("%s, %d paces" % (q[3], q[0])) for q in self.foes(p.pos, 22.0) if behind(p, q[2]) > 0.2] + ["%s, %d paces" % (name_of(o), d) for d, o in self.near(p.pos, 14.0, p.party) if behind(p, o.pos) > 0.2]
        if not L:
            return self.say(n, "y_clear")
        self.say(n, "y_back", list=ER.many(L[:4]))

    def f_call(self, conn, n, arg, now):
        from ..ai import actions as A
        p, mgr, k = self.s.player, self.mgr, 0
        self.fx(n, "cry")
        self.say(n, "y_call")
        at = ER.cell(p.pos)
        for o in list(mgr.active.values()):
            if o.alive and not o.body.unconscious and not (is_android(o) and o.thing) and (o.id in p.party or is_android(o) and o.ad.get("own") == p.id) and math.dist(o.pos, p.pos) < 120.0:
                br = mgr.brains.get(o.id)
                if br is not None and math.dist(o.pos, p.pos) > 5.0:
                    br.switch(A.GoTo(pos=list(at), label="coming when called"), mgr)
                    k += 1
        for c in self.s.creatures.near(p.pos, 80.0):
            if c.owner == p.id:
                c.pull = (p.pos[0], p.pos[2], self.s.creatures.rt + 20.0, 1)
                k += 1
        mgr.hear_noise(p.pos, 3.0, "voice", p.id)
        self.m.notify(conn, "%d of yours heard that." % k if k else "Nobody who is yours is near enough to hear.")

    def f_order(self, conn, n, arg, now):
        k = self.quieten(n, self.s.player.pos, now)
        self.m.notify(conn, "%d of them stop." % k if k else "Everybody looks round.")

    def quieten(self, n, pos, now):
        """STOP THAT, over everybody's head.  How many did."""
        mgr, k = self.mgr, 0
        self.fx(n, "cry", list(pos))
        self.say(n, "y_order")
        say = 0.45 + 0.4 * ST.taste(n)["say"] + (0.2 if n.ad["cls"] == "nandroid" else 0.0)            # (it is hard to go on, with somebody crying at you to stop)
        for d, o in ER.people(mgr, pos, 26.0, droids=True):
            e = o.mind.emotions
            if e.get("anger", 0) > 0.05:
                e["anger"] *= 0.55
            if not o.combat:
                continue
            if random.random() < say + 0.25 * o.tags.get("lawful", 0) - 0.35 * o.tags.get("aggressive", 0) + 0.2 * (1.0 - o.stats.get("courage", .5)):
                o.combat = False
                br = mgr.brains.get(o.id)
                if br is not None and br.current is not None and br.current.group == "combat":
                    br.finish(mgr, interrupted=True)
                o.mind.feel("shame", 0.3, n.id, "somebody shouted stop, and I stopped", None, now)
                k += 1
        mgr.hear_noise(list(pos), 2.0, "voice", n.id)
        return k

    def f_seek(self, conn, n, arg, now):
        ks = [q for q, _ in SEEK]
        n.ad["seek"] = ks[(ks.index(n.ad.get("seek") or "iron") + 1) % len(ks)]
        n.__dict__.pop("_fork", None)
        n.__dict__.pop("_hum_d", None)
        self.say(n, "y_seek", what=dict(SEEK)[n.ad["seek"]])

    def f_up(self, conn, n, arg, now):
        p, s = self.s.player, self.s
        st = s.weather.sample(p.pos[0], p.pos[2])
        if s.weather.env_at(p.pos, bare=True).get("sheltered"):
            return self.m.notify(conn, "It wants sky over it.")
        if math.hypot(*st["wind"]) < 0.9:
            return self.say(n, "y_nowind")
        n.ad["up"] = round(now + 16.0, 1)
        self.fx(n, "kite")
        self.say(n, "y_up")
        self.m._item_show(n)
        tp = n.phen["temper"]
        good = tp.get("risk", .5) + tp.get("openness", .5) - tp.get("neuroticism", .5) - 0.35
        n.mind.feel("joy" if good > 0 else "fear", clamp(0.4 + abs(good), 0.3, 0.95), p.id, "I was as high as the birds" if good > 0 else "there was nothing under me but string", None, now)
        n.mind.remember(now, "flight", "%s let me up on a string and I saw all of it" % p.name if good > 0 else "%s let me up on a string. I could see how far it was" % p.name, p.id, [round(v) for v in p.pos], clamp(good, -0.8, 0.9), 0.8, tags=["android"])
        self.m.devices.later(5.0, lambda: self._seen(conn, n))

    def _seen(self, conn, n):
        if n.ad.get("rig") != "kite" or n.body.unconscious:
            return
        p, s, L = self.s.player, self.s, []
        for t in s.towns:
            d = math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2])
            if 60.0 < d < 800.0:
                L.append((d, "%s %s, %d paces" % (t["name"], ER.way(p.pos, (t["x"], 0, t["z"])), d)))
        for d, _, at, what in self.foes(p.pos, 70.0)[:2]:
            L.append((d * 0.2, "%s %s, %d paces" % (what, ER.way(p.pos, at), d)))
        for q in getattr(s.wm, "pois", None) or ():
            d = math.hypot(q["x"] - p.pos[0], q["z"] - p.pos[2])
            if 30.0 < d < 400.0:
                L.append((d, "a %s %s, %d paces" % (str(q.get("kind") or "something").replace("_", " "), ER.way(p.pos, (q["x"], 0, q["z"])), d)))
        L.sort()
        self.say(n, "y_seen", list=ER.many([w for _, w in L[:4]]) or "grass, and grass, and the edge of it")

    def f_count(self, conn, n, arg, now):
        p, L = self.s.player, []
        for it in p.inv.slots:
            if it and it.get("k") != HEAD:
                L.append((I.value_of(it) * it.get("n", 1), I.name_of(it).lower()))
        if not L:
            return self.say(n, "y_count", n=0, best="air")
        self.fx(n, "tapstick")
        self.say(n, "y_count", n=int(round(sum(v for v, _ in L))), best=max(L)[1])
        self.m.notify(conn, "It comes to ¤%d. %s." % (round(sum(v for v, _ in L)), ER.many(["%s ¤%d" % (w, round(v)) for v, w in sorted(L, reverse=True)[:3]])))

    def f_smoke(self, conn, n, arg, now):
        n.ad["lit"] = round(now + 150.0, 1)
        self.say(n, "y_smoke")
        self._shown(conn, n)

    def f_hear(self, conn, n, arg, now):
        o = self.before(9.0, 0.8) or next((o for _, o in self.near(self.s.player.pos, 7.0)), None)
        if o is None:
            return self.say(n, "y_clear")
        self.hush(n, o, now)

    def f_set(self, conn, n, arg, now):
        if n.ad.get("carried"):
            return
        n.ad["set"], n.ad["sprung"] = round(now, 1), 0
        self.fx(n, "ratchet")
        self.say(n, "y_set")
        self.m.look_changed(n)

    def f_caught(self, conn, n, arg, now):
        L = n.ad.get("caught") or []
        return self.say(n, "y_caught", list=ER.many(L[-5:])) if L else self.say(n, "y_caught_none")

    def f_show(self, conn, n, arg, now):
        if self.every(n, "show", 20.0, now):
            return self.entertain(n, self.s.player.pos, self.s.player.id, now)
        self.fx(n, "laugh")
        self.say(n, "y_show")

    def entertain(self, n, pos, by, now):
        """A few minutes of it, for whoever is standing about.  Most of them laugh.  Some of them look at its eyes."""
        self.fx(n, "laugh", list(pos))
        self.say(n, "y_show")
        good = 0.3 + 0.7 * n.phen["temper"].get("humor", .4)
        for d, o in ER.people(self.mgr, pos, 9.0):
            if o.id == by:
                continue
            kid = o.age < 14
            o.look, o.look_t = ("ent", by), now
            if kid or random.random() < good + 0.2 - 0.3 * o.phen["temper"].get("neuroticism", .5):
                o.mind.feel("joy", (0.6 if kid else 0.35) * (0.6 + good), by, "the puppet said something", None, now)
                o.mind.needs["fun"] = min(1.0, o.mind.needs.get("fun", 0.5) + (0.3 if kid else 0.15))
                o.mind.adjust(by, like=0.05 if kid else 0.03, familiarity=0.04)
            else:
                o.mind.feel("disgust", 0.25, by, "its eyes don't go with what it says", None, now)
                o.mind.remember(now, "sight", "%s made a head say jokes. The head was not in on it" % self.mgr.name_of(by), by, [round(v) for v in o.pos], -0.2, 0.4, tags=["android"])
        v = ST.felt(n, "r:puppet")[0]
        n.mind.feel("joy" if v > 0 else "shame", 0.2 + abs(v) * 0.4, by, "they laughed", None, now)

    def f_ask(self, conn, n, arg, now):
        """People will say anything to a toy."""
        p = self.s.player
        o = self.before(7.0, 0.8) or next((o for _, o in self.near(p.pos, 5.0)), None)
        if o is None:
            return self.say(n, "y_clear")
        self.say(n, "y_ask")
        L = [m for m in o.mind.memories if m.get("text") and abs(m.get("v", 0)) > 0.35 and m.get("kind") not in ("intimacy", "romance")]
        r = o.mind.rel_of(p.id)
        k = 0.4 + 0.3 * r["like"] + 0.25 * r["trust"] + (0.35 if o.age < 14 else 0.0) + 0.2 * o.tags.get("gossip", 0) - 0.3 * o.tags.get("shy", 0) - 0.3 * r["fear"]
        if not L or not self.every(n, "told" + o.id, DAY * 0.5, now) or random.random() > k:
            return self.m.devices.later(2.2, lambda: self.say(n, "y_untold"))
        m = max(L[-60:], key=lambda m: abs(m.get("v", 0)) * (0.7 + 0.6 * random.random()))
        text = str(m["text"]).strip().rstrip(".")
        self.m.devices.later(2.4, lambda: self.say(n, "y_told", text=text))
        o.mind.remember(now, "told", "I told a doll on somebody's hand something I have not told anybody", n.id, [round(v) for v in o.pos], 0.1, 0.5, tags=["android"])
        o.mind.adjust(n.id, trust=0.1, familiarity=0.08)
        n.mind.remember(now, "told", "%s told me: \"%s\"" % (name_of(o), text[:140]), o.id, [round(v) for v in o.pos], float(m.get("v", 0)) * 0.4, 0.6, tags=["android", "gossip"])


__all__ = ["Rigs", "RIGS", "art", "item_key"]
