"""Everybody else who goes about with somebody's head in something (what the player carries is rigs.py's).

Nobody is given one by a list of names.  The first time somebody is about where the player is, their trade and their temper are looked
at, once in their life: a watchman may have a lantern, a priest a censer, a doctor something on a hook; somebody who trusts nobody, a
thing sewn to the shoulder that listens; and whoever sees somebody there when they look at an android has none of the crueller ones.
Whose head it was, how worn, and how long it has been that, is as the town is (populate.Town.unit).  Then it is theirs: it is in what
they carry, it goes where they go, it falls when they fall, and it can be taken from them - which people notice.

What it does for the player it does for them: the lantern sees something in the hedge, the horn stops a fight in the square, the smoke
quietens a queue, whatever is on the back of a porter's frame sees who has been behind him since the bridge (you), and a shopkeeper with
a reckoner is dearer - unless the one in the reckoner likes you.  And they talk, the two of them, as two do who are together all day.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from . import HEAD, is_android
from . import errand as ER
from . import maker as MK
from . import parts as P
from . import persona as AP
from . import pronoun as PN
from . import station as ST
from .rig_table import RIGS

DAY = 1200.0
# whose trade would have one: which, and how likely it is that one over another
HAS = {
    "guard": {"lantern": 5, "horn": 3, "shield": 1.8}, "soldier": {"shield": 4, "horn": 2, "lantern": 2}, "priest": {"censer": 6, "staff": 1.5}, "doctor": {"drip": 5},
    "teacher": {"puppet": 5, "kite": 1.5}, "musician": {"puppet": 4, "horn": 1}, "merchant": {"ledger": 5, "frame": 2, "whisper": .6}, "banker": {"ledger": 5, "whisper": 1.5},
    "stockbroker": {"ledger": 4, "whisper": 2}, "pawnbroker": {"ledger": 5, "whisper": 1}, "noble": {"whisper": 4, "staff": 1}, "executive": {"whisper": 4, "ledger": 2}, "clerk": {"ledger": 3},
    "cashier": {"ledger": 3}, "grocer": {"ledger": 3}, "miner": {"fork": 4, "lantern": 4}, "farmer": {"fork": 3}, "builder": {"fork": 1.5, "lantern": 1}, "laborer": {"frame": 4, "lantern": 1},
    "hunter": {"trap": 3, "frame": 2, "lantern": 1}, "shepherd": {"staff": 3, "horn": 2}, "explorer": {"frame": 4, "staff": 3, "kite": 2, "lantern": 2}, "fisher": {"lantern": 3, "kite": 1},
    "lumberjack": {"frame": 2, "horn": 1}, None: {"staff": 2, "lantern": 1, "kite": .4},
}
CRUEL = {"whisper": 1.0, "shield": 1.0, "trap": 1.0, "puppet": 0.35, "drip": 0.3}
# what they say to it: to somebody / to something
TALK = {
    "lantern": (["Not too bright for you, is it?", "We'll go round by the bakery. You like the bakery.", "Warm enough in there?"], ["Brighter.", "Eyes front. You're a lamp.", "Stop humming and burn."]),
    "staff": (["Who's that, then? You always know.", "I'll go easy on the cobbles for you.", "Left or right? You choose."], ["Who's that? Come on, it's all you're for.", "Quiet, stick."]),
    "frame": (["What's behind us? Anything nice?", "Straps not too tight?", "Wave to them from me."], ["Anybody back there? Then shut up.", "You weigh more than the turnips."]),
    "horn": (["We'll only shout if we have to.", "Save your voice, love."], ["Louder next time.", "I don't pay you to whisper. I don't pay you."]),
    "fork": (["Feel anything? No hurry.", "Is it sore? We'll stop, if it's sore."], ["Well? Is there or isn't there?", "Hum, damn you."]),
    "kite": (["Shall we have you up? Only if you like.", "What was it like, last time? Tell me again."], ["Up you go.", "Don't be sick this time."]),
    "ledger": (["What do we make it, you and me?", "You did that in your head? Well. Yes."], ["Add it again.", "It's a cent out. It's a cent out and it's your cent."]),
    "censer": (["It gets in your eyes, I know. Nearly done.", "They were quieter today. That was you."], ["Breathe out.", "Don't cough on the faithful."]),
    "whisper": (["You needn't tell me the sad ones.", "Is it lonely, knowing?"], ["What is that one thinking? Quick.", "Lower. They'll see your lips."]),
    "shield": (["I won't hold you up unless I must.", "Shut your eyes, if it comes to it."], ["Look sorry. It slows them down.", "Chin up. That's the part they aim at."]),
    "drip": (["You gave too much yesterday. Rest.", "That was a life, that was. You did that."], ["How much is left in you?", "Drip faster."]),
    "trap": (["Not here. There's children about.", "I'll oil you. I know. I know."], ["Wider.", "You let that last one go. Don't think I didn't see."]),
    "puppet": (["Were they laughing with us, do you think?", "You had a line there. You go on and say it."], ["Say the one about the priest.", "Smile. SMILE."]),
}


def behind(p, pos):
    """How far behind somebody's back that is: 1 straight behind .. -1 straight ahead."""
    dx, dz = pos[0] - p.pos[0], pos[2] - p.pos[2]
    d = math.hypot(dx, dz) or 1.0
    return (dx * math.sin(p.yaw) + dz * math.cos(p.yaw)) / d


class Folk:
    """(a part of rigs.Rigs: self.m the androids' manager, self.mgr the people, self.s the world)"""

    def wearer(self, n):
        """Whoever has it about them, if that is not the player."""
        w = n.ad.get("carried")
        return self.mgr.active.get(w) if w and w not in ("box", self.s.player.id) else None

    # ------------------------------------------------------------------ who has one
    def folk(self, now):
        """One more of whoever is about is looked at."""
        for o in list(self.mgr.active.values()):
            if o.d.get("rigged") or o.__dict__.get("_rig_full", -1e9) > now or is_android(o) or not o.alive or o.age < 18 or o.d.get("species") or o.d.get("captive") or o.d.get("ahold") or o.id in self.s.player.party:
                continue
            o.d["rigged"] = 1
            t = self.s.town_by_id.get(o.town) if o.town else None
            lvl = float((t or {}).get("androids") or 0.0)
            if t is None or lvl <= 0.0 or t["id"] not in self.m.towns:
                return
            k, rng = self.lot(o, lvl)
            if k and None not in o.inv.slots:
                o.d.pop("rigged")                       # (their hands are full: some other time)
                o._rig_full = now + 240.0
                return
            if k:
                try:
                    self.equip(o, k, t, rng, now)
                except Exception:
                    errors.report("somebody with a head in a %s" % k, who=o.id)
            return

    def lot(self, o, lvl):
        """Theirs, if they are one of those who have one at all: about one in five of the trades that would, one in twenty of the rest."""
        rng = random.Random(hash64(self.s.seed, "a head in a lantern", o.id))
        w = HAS.get(o.profession)
        return (self.fancy(o, rng, w or HAS[None]) if rng.random() < (0.2 if w else 0.05) * (0.4 + 0.6 * lvl) else None), rng

    @staticmethod
    def fancy(o, rng, w):
        """Which one somebody like that would have - or none, if the only ones left are what they could not bring themselves to."""
        from .people import regard
        r = regard(o)
        L = [(k, v * max(0.0, 1.0 - CRUEL.get(k, 0.0) * clamp((r + 0.05) * 2.4))) for k, v in w.items()]
        tot = sum(v for _, v in L)
        if tot < 0.3:
            return None
        x = rng.random() * tot
        for k, v in L:
            x -= v
            if x <= 0:
                return k
        return L[-1][0]

    def equip(self, o, k, t, rng, now):
        """It is theirs, and has been for a while."""
        from .people import regard
        from .populate import Town
        T = Town(self.m, t)
        T.rng = rng
        cls = rng.choice(("nandroid", "nandroid", "fembot", "fembot", "basic", "basic", "labor")) if k != "trap" else rng.choice(("basic", "fembot", "labor"))
        d = T.unit(cls, rng.choice(("shop", "maid", "clerk", "stage", "porter", "laborer")), o.id, form="head", wear=1.05)
        ad, days, r = d["android"], rng.uniform(1.0, 400.0), regard(o)
        label = RIGS[k]["label"].lower()
        ad["rig"], ad["rig_t"], ad["carried"] = k, round(now - days * DAY, 1), o.id
        ad["hist"].append([round(now - days * DAY, 1), "the body went for scrap; the head was made into %s for %s" % ("an " + label if label[0] in "aeiou" else "a " + label, o.name)])
        d["backstory"] = MK.story(rng, d, t, self.s.hist, "scrap") + " What was left has been %s's %s ever since." % (o.name, label)
        if k == "censer":
            ad["lit"] = 0
        self.m.register(d, list(o.pos), o.yaw)
        n = self.m.bring(d["id"], at=o.pos)
        if n is None:
            return None
        n.mind.adjust(o.id, like=clamp(r * 0.9 + ST.felt(n, "r:" + k)[0] * 0.2, -0.7, 0.7), trust=clamp(r * 0.7, -0.5, 0.6), familiarity=0.8, fear=clamp(-r * 0.5, 0.0, 0.5))
        o.mind.adjust(n.id, like=clamp(r * 0.8, -0.2, 0.7), trust=0.3, familiarity=0.8)
        n.mind.remember(now - days * DAY, "mounted", "%s made me into %s" % (o.d["first"], RIGS[k]["words"]), o.id, [round(v) for v in o.pos], clamp(ST.felt(n, "r:" + k)[0], -0.9, 0.7), 0.8, tags=["android", "machine"])
        left = o.inv.add(self.m.item_of(n))
        if left is not None:                         # (their hands are full: then it is not on them, and it is nobody's)
            self.m.put(n, o.pos, how="dropped")
            return n
        self.m.settle(n)
        return n

    # ------------------------------------------------------------------ what it does there
    def about(self, tick, now):
        """Every half second: those within sight of the player that have one."""
        p, w = self.s.player, {}
        for n in list(self.mgr.active.values()):
            k = n.ad.get("rig") if is_android(n) else None
            o = self.wearer(n) if k else None
            if o is None:
                continue
            ad = n.ad
            if ad.get("dark") and not n.body.unconscious:
                ad["dark"] = False                      # (it is worn, not packed)
            rs = {q: 1 for q, on in (("hood", ad.get("hood")), ("lit", (ad.get("lit") or 0) > now), ("up", ad.get("up"))) if on}
            w[o.id] = [n.id, P.look(n.part("head")), k, rs]
            if n.body.unconscious or not o.alive or o.sleeping or o.body.unconscious or math.dist(o.pos, p.pos) > 40.0:
                continue
            fn = getattr(self, "_o_" + k, None)
            try:
                if fn is not None:
                    fn(n, o, tick, now)
                self._chat(n, o, k, now)
            except Exception:
                errors.report("somebody's %s" % k, who=o.id)
        self.wearers = w

    def _chat(self, n, o, k, now):
        """Two who are together all day."""
        if self.busy(n) or o.speech or o.combat or math.dist(o.pos, self.s.player.pos) > 18.0 or self.mgr.engaged.get(o.id, 0.0) > now or not self.every(n, "chat", 50.0 + (hash64(n.id) % 60), now):
            return
        from .people import regard
        warm = regard(o) + 0.4 * o.mind.rel_of(n.id)["like"] > 0.16
        self.mgr.say(o, random.choice(TALK[k][0 if warm else 1]))
        n.mind.adjust(o.id, like=0.03 if warm else -0.03, trust=0.03 if warm else -0.03)
        o.mind.adjust(n.id, like=0.02 if warm else -0.01)
        if not warm:
            n.mind.feel("shame" if AP.VANITY.get(n.ad["cls"], .3) > 0.5 else "sadness", 0.25, o.id, "that is how I'm spoken to", None, now)
        self.m.devices.later(2.0, lambda: self.say(n, "q_warm" if warm else "q_cold", who=o.d["first"]))

    def _o_lantern(self, n, o, tick, now):
        L = [q for q in self.beasts(o.pos, 17.0) if self.every(n, q[1], 40.0, now)]
        if L:
            d, _, at, what = L[0]
            self.say(n, "y_warn", what=what, dir=ER.way(o.pos, at), dist=int(d))
            o.look, o.look_t = ("yaw", math.atan2(-(at[0] - o.pos[0]), -(at[2] - o.pos[2]))), now
            o.mind.feel("fear", 0.2, None, "the lantern saw something", None, now)

    def _o_horn(self, n, o, tick, now):
        if any(q.combat for _, q in self.near(o.pos, 22.0, (o.id,))) and self.every(n, "order", 45.0, now):
            self.quieten(n, o.pos, now)

    def _o_censer(self, n, o, tick, now):
        if (n.ad.get("lit") or 0) < now and any(max(q.mind.emotions.get(e, 0.0) for e in ("anger", "fear", "grief")) > 0.3 for _, q in self.near(o.pos, 9.0, (o.id,))) and self.every(n, "light", 120.0, now):
            n.ad["lit"] = round(now + 60.0, 1)
            self.say(n, "y_smoke")
        self._w_censer(n, o.pos, tick, now, True)

    def _o_puppet(self, n, o, tick, now):
        L = self.near(o.pos, 8.0, (o.id,))
        if not o.combat and (len(L) >= 3 or any(q.age < 14 for _, q in L)) and self.every(n, "show", 70.0, now):
            self.entertain(n, o.pos, o.id, now)

    def _o_drip(self, n, o, tick, now):
        self._w_drip(n, o.pos, tick, now, False)

    def _o_staff(self, n, o, tick, now):
        """It tells whoever leans on it who is coming.  (You.)"""
        p = self.s.player
        if math.dist(p.pos, o.pos) < 7.0 and not self.busy(n) and self.every(n, "who", DAY * 0.5, now):
            owed = float(p.bounty or 0.0)
            self.say(n, "y_you", who=p.name, feel="there is money on that one's head" if owed > 1.0 else self._known(o, p))
            if owed > 1.0:
                o.mind.adjust(p.id, trust=-0.2, fear=0.15)

    @staticmethod
    def _known(o, p):
        r = o.mind.rel.get(p.id) or {}
        k = r.get("like", 0.0)
        return "you like that one" if k > 0.25 else "you don't like that one" if k < -0.2 else "you've met" if r.get("familiarity", 0) > 0.1 else "nobody you know"

    def _o_frame(self, n, o, tick, now):
        """Whatever is strapped to somebody's back, looking behind them, sees who has been there since the bridge."""
        p, d = self.s.player, math.dist(self.s.player.pos, o.pos)
        at = behind(o, p.pos)
        t = n.__dict__.setdefault("_tail", 0.0)
        n.__dict__["_tail"] = t + tick if 2.0 < d < 14.0 and at > 0.4 and math.hypot(o.vel[0], o.vel[2]) > 0.4 and math.hypot(p.vel[0], p.vel[2]) > 0.4 else max(0.0, t - tick * 0.5)
        if t > 8.0 and self.every(n, "f", 120.0, now):
            self.say(n, "y_followed", who="that one", dist=int(d))
            o.look, o.look_t = ("ent", p.id), now
            o.mind.adjust(p.id, trust=-0.06)
            o.mind.feel("anxiety", 0.25, p.id, "somebody is behind me and has been for a while", None, now)
            o.mind.remember(now, "sight", "%s walked behind me the whole way. The one on my back saw" % p.name, p.id, [round(v) for v in o.pos], -0.2, 0.4)

    def _o_whisper(self, n, o, tick, now):
        """It has a good deal to say about whoever is in front of its owner."""
        p = self.s.player
        if self.busy(n) or not self.every(n, "hush", 14.0, now):
            return
        L = [(d, q) for d, q in self.near(o.pos, 5.0, (o.id,)) if self.every(n, "h" + q.id, 200.0, now)]
        if L:
            q = L[0][1]
            self.hush(n, q, now)
            th = [str(t[1]) for t in list(q.mind.thoughts)[-3:] if len(t) > 1 and t[1]]
            if th:
                o.mind.remember(now, "heard", "%s is thinking: \"%s\". It told me" % (q.d["first"], th[-1][:90]), q.id, [round(v) for v in o.pos], 0.0, 0.35, tags=["gossip"])
        elif math.dist(p.pos, o.pos) < 5.0 and self.every(n, "you", 200.0, now):
            self.say(n, "y_you", who=p.name, feel=self._known(o, p))

    def _o_fork(self, n, o, tick, now):
        if math.dist(o.pos, self.s.player.pos) < 16.0:
            self._w_fork(n, o.pos, tick, now, True)

    def _o_kite(self, n, o, tick, now):
        if n.ad.get("up"):
            if now > n.ad["up"]:
                n.ad["up"] = None
            return
        if self.s.clock.daylight() > 0.6 and not o.combat and self.every(n, "fly", 150.0, now) and math.hypot(*self.s.weather.sample(o.pos[0], o.pos[2])["wind"]) > 0.9 and not self.s.weather.env_at(o.pos, bare=True).get("sheltered"):
            n.ad["up"] = round(now + 26.0, 1)
            self.fx(n, "kite")
            self.say(n, "y_up")

    def _o_ledger(self, n, o, tick, now):
        if self.every(n, "sum", 100.0, now) and o.wallet > 0:
            self.say(n, "y_owed", n=int(o.wallet), who=o.d["first"])

    # ------------------------------------------------------------------ out of their hands
    def window(self, conn, o):
        """The player turns to what somebody is carrying: its own window, as if it were on the ground."""
        n = self.mgr.active.get((self.wearers.get(o.id) or [None])[0])
        if n is None or math.dist(o.pos, self.s.player.pos) > 6.0:
            return False
        self.m.menu.show(conn, n)
        if not n.body.unconscious and o.speech is None and random.random() < 0.6:
            from .people import regard
            what = RIGS[n.ad["rig"]]["label"].lower().split()[-1]
            self.mgr.say(o, PN.say(random.choice(["Go on, [it] likes to talk.", "Mind the hair.", "[It] doesn't get many visitors."] if regard(o) > 0.1 else ["That's a %s. Talk to me." % what, "Don't put ideas in [im].", "Hands off."]), n))
        return True

    def snatch(self, conn, n):
        """Out of somebody's hands, and it is known who did it."""
        p, o, now = self.s.player, self.wearer(n), self.mgr.now()
        if o is None or not p.body.alive or math.dist(p.pos, o.pos) > 3.6:
            return self.m.notify(conn, "They are too far away.")
        it = next((i for i, x in enumerate(o.inv.slots) if x and x.get("k") == HEAD and x.get("aid") == n.id), None)
        if it is None:
            return
        grip = 0.35 + 0.4 * o.stats.get("strength", .5) - (0.3 if behind(o, p.pos) > 0.3 else 0.0) - (0.35 if o.sleeping or o.body.unconscious else 0.0)
        self.mgr.witness_theft(p.id, o.id, {"k": HEAD, "n": 1, "name": n.d["first"]}, list(o.pos))
        o.mind.feel("anger", 0.7, p.id, "that's mine", None, now)
        o.mind.remember(now, "wrong", "%s tried to take my %s off me" % (p.name, RIGS[n.ad["rig"]]["label"].lower()), p.id, [round(v) for v in o.pos], -0.7, 0.8, tags=["crime"])
        o.mind.adjust(p.id, like=-0.4, trust=-0.5)
        if random.random() < grip:
            self.fx(n, "clonk")
            self.m.notify(conn, "%s holds on to it." % o.d["first"])
            return self.say(n, "y_tug")
        o.inv.slots[it] = None
        n.ad["carried"] = None
        n.pos = [p.pos[0], p.pos[1] + 0.6, p.pos[2]]
        self.wearers.pop(o.id, None)
        if self.m.pick_up(conn, n, willing=n.mind.rel_of(o.id)["like"] < -0.1):
            self.say(n, "y_snatched", who=o.d["first"])


__all__ = ["Folk", "HAS", "TALK", "behind"]
