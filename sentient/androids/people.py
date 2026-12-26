"""What everybody else makes of them: the kick, the kindness, the scavenger's sack.

How a person treats an android comes out of who they are (`regard`: kind, empathetic and curious people see somebody; the rude,
the aggressive, the greedy and those who hold with the old ways see a thing in the way) and what they have had to do with that one.
So the same head on the same pavement is stood upright by a baker, kicked by two boys, and carried off in a sack by a man who
knows what a persona lattice fetches - and it remembers all four.

  Notice     stop for an android and say something - to it, or about it, over its head
  Upright    a head on the ground picked up and set down the right way up, somewhere it can see
  KickHead   a head on the ground, and nobody looking
  Scavenge   a head (or a limb) into the sack, and off to the recycler's
  Release    the dark ones (dark_table.py): most people look at the floor and walk faster.  One in a town comes back at night with a
             spanner - kind, and brave enough, and when there is no guard about - and takes somebody home under a coat
  Use        a machine with somebody in it, used for what it is for: they drink from it, confess to it, lose a coin to it, hit it up
             its pole - because they are thirsty, or grieving, or bored (devices.wants); and there are two of them there while they do
"""
import math
import random

from ..ai import actions as A
from ..core.rng import hash64
from ..world import blocks as B
from . import HEAD, PART, is_android
from . import bond as BD
from . import machines as MC
from . import ops as OP
from . import persona as AP
from . import pronoun as PN
from .devices import PUBLIC

SAY = {
    "warm": {
        "whole": ["Morning! Busy as ever?", "Thank you, dear. You don't have to call me ma'am.", "You sit down for once. Can you sit down?", "How's that arm of yours?",
                  "They ought to pay you, you know."],
        "head": ["Oh, love. Who left you down here?", "Hello, you. Hold on. Let's get you out of the gutter.", "Can you hear me? You can, can't you.", "I'm so sorry."],
        "machine": ["Evening. All quiet?", "You're a good light, you know that?", "Doesn't it get cold up there?", "I always say hello to that one."],
        "worn": ["What have they done to your arm?", "Somebody ought to see to that leg.", "You're falling to bits, sweetheart."],
    },
    "curious": {
        "whole": ["Do you dream? They say you don't.", "Are you all the same one?", "What's it like, being you?", "Do you get tired of standing?"],
        "head": ["Is [it] - is [it] looking at me?", "Say something! Go on.", "How does [it] talk without lungs?"],
        "machine": ["Is there somebody in that?", "[It] followed me with [its] eyes.", "Ask [im] something. Ask [im] who won the war."],
        "worn": ["That arm's not from the same one, is it?", "You can see right into it."],
    },
    "cold": {
        "whole": ["Move, toaster.", "Don't stand there. Somebody's paying for that floor.", "Tell [im] to fetch something.", "[It's] not a person, stop saying please.",
                  "They take the work and they don't even spend the money."],
        "head": ["Somebody's dropped a head.", "Mind where you put your foot.", "Bin's over there.", "Don't touch [im], [it'll] want something."],
        "machine": ["Creepy thing.", "I wish they'd turn [its] face round.", "[It's] a lamp. You don't talk to a lamp."],
        "worn": ["That one's for the press.", "Look at the state of [im].", "Two more winters. If that."],
    },
}


def regard(n):
    """-1..1: does this one see somebody there, or something?"""
    t = n.tags
    v = 0.06 + t.get("kind", 0) * 0.42 + t.get("empathetic", 0) * 0.34 + t.get("curious", 0) * 0.16 + t.get("generous", 0) * 0.12 \
        - t.get("rude", 0) * 0.4 - t.get("aggressive", 0) * 0.42 - t.get("greedy", 0) * 0.2 - n.values.get("tradition", 0.5) * 0.24
    v += ((hash64(n.id, "androids") % 1000) / 1000.0 - 0.5) * 0.34
    return max(-1.0, min(1.0, v))


def tone(n, r):
    if r > 0.3:
        return "warm"
    return "curious" if n.tags.get("curious", 0) > 0.35 and r > -0.15 or n.age < 13 and r > -0.2 else "cold" if r < 0.12 else random.choice(("curious", "cold", "warm"))


@A.register
class Notice(A.Action):
    """Stop, look, and a word."""
    name = "android_notice"
    label = "looking at an android"
    group = "curiosity"

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        if o is None:
            return False
        self.said = False
        p = o.pos
        if math.dist(p, n.pos) < 2.6:
            self.phase = "do"
            return True
        return self.go(n, ctx, (int(math.floor(p[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(p[2]))), near=2.0, max_nodes=1500)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive:
            return "done"
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            n.look = ("ent", o.id)
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "do"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.look = ("ent", o.id)
        n.yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
        r = regard(n)
        low = o.thing and not o.ad.get("at") and o.pos[1] < n.pos[1] + 0.5
        n.anim = ("kneel" if r > 0.3 or n.age < 13 else "look_down") if low else "idle"
        n.pose = None if low else ("head_tilt" if r > 0 else "arms_crossed")
        if not self.said and self.t > 0.9:
            self.said = True
            tn = tone(n, r)
            what = "machine" if o.ad.get("at") else "head" if o.thing else "worn" if o.body.health() < 0.62 and random.random() < 0.6 else "whole"
            now = ctx.now()
            from . import recall as RC
            self.new = RC.remark(ctx, n, o, tn, now)          # (it is not as it was when they last looked: that is what they say)
            ctx.say(n, PN.say(self.new[0] if self.new else random.choice(SAY[tn][what]), o))
            v = {"warm": 0.22, "curious": 0.05, "cold": -0.2}[tn]
            n.mind.adjust(o.id, like=v * 0.4, familiarity=0.05)
            n.mind.remember(now, "android", {"warm": "I stopped to talk to %s, who is an android", "curious": "I had a good look at %s, an android",
                                             "cold": "an android called %s was standing about"}[tn] % o.d["first"] +
                            ((" - they've made it part of %s" % MC.art(o.ad["at"]["m"])) if o.ad.get("at") else ""), o.id, None, v, 0.3, tags=["android"])
            if not o.body.unconscious:
                o.look = ("ent", n.id)
                if tn == "warm":
                    o.mind.feel("joy", 0.4, n.id, "%s was kind to me" % n.d["first"], None, now)
                    o.mind.adjust(n.id, like=0.14, trust=0.1, familiarity=0.08)
                    o.mind.remember(now, "kindness", "%s stopped and spoke to me as if I were somebody" % n.d["first"], n.id, None, 0.6, 0.5, tags=["android"])
                elif tn == "cold":
                    o.mind.feel("sadness", 0.35, n.id, "%s talked about me as if I weren't there" % n.d["first"], None, now)
                    o.mind.adjust(n.id, like=-0.1, trust=-0.05, familiarity=0.05)
                    if K_feel(o) > 0.8:
                        o.mind.feel("embarrassment", 0.3, n.id, "people were looking", None, now)
        if self.said and self.t > 3.4 and not getattr(self, "answered", False):
            self.answered = True
            new = getattr(self, "new", None)
            if new and not o.body.unconscious and not o.ad.get("dark"):
                AP.say(ctx, o, new[1], **dict(new[2], who=n.d["first"]))
            elif not o.body.unconscious and not o.ad.get("dark"):
                AP.say(ctx, o, "praised" if tone_was(n) == "warm" else "insulted" if tone_was(n) == "cold" else "what_are_you", 0.85, who=n.d["first"], **_who_it_is(o, ctx))
        return "done" if self.t > 6.5 else "run"


def K_feel(o):
    from . import catalog as K
    return K.CLASS[o.ad["cls"]]["feel"]


def tone_was(n):
    r = regard(n)
    return "warm" if r > 0.3 else "cold" if r < 0.12 else "curious"


def _who_it_is(o, ctx):
    from . import catalog as K
    m = K.model(o.ad["cls"], o.ad["mdl"])
    return {"model": m["name"], "maker": m["maker"], "made": o.ad.get("made"), "serial": o.ad.get("serial"), "cls": K.CLASS[o.ad["cls"]]["label"],
            "age": max(0, ctx.s.clock.year - int(o.ad.get("made") or 2000))}


@A.register
class Upright(A.Action):
    """Off the ground, dusted down, and set somewhere it can see the street."""
    name = "android_upright"
    label = "seeing to somebody on the ground"
    group = "social"

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        if o is None:
            return False
        self.said = False
        return self.go(n, ctx, (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2]))), near=1.2, max_nodes=2000)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive or o.ad.get("at") or o.ad.get("carried"):
            return "done"
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived" or math.dist(o.pos, n.pos) < 1.4:
                self.mover = self.search = None
                self.phase = "do"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.look = ("ent", o.id)
        n.anim = "kneel"
        now = ctx.now()
        if not self.said and self.t > 0.8:
            self.said = True
            ctx.say(n, PN.say(random.choice(SAY["warm"]["head"]), o))
        if self.t > 3.0:
            m = ctx.s.androids
            fx, fz = -math.sin(n.yaw), -math.cos(n.yaw)
            m.put(o, [n.pos[0] + fx * 0.7, n.pos[1] + 0.2, n.pos[2] + fz * 0.7], by=n.id, how="stood", yaw=n.yaw + math.pi, upright=True)
            o.body.hygiene = min(1.0, o.body.hygiene + 0.3)
            if not o.body.unconscious:
                o.mind.feel("gratitude", 0.8, n.id, "%s stood me up the right way" % n.d["first"], None, now)
                o.mind.adjust(n.id, like=0.3, trust=0.25, familiarity=0.1)
                o.mind.remember(now, "kindness", "%s picked me up off the ground and stood me the right way up" % n.d["first"], n.id, None, 0.9, 0.8, tags=["android", "help"])
                AP.say(ctx, o, "pickup_ok", force=True)
            n.mind.remember(now, "android", "I stood %s up again - only a head, and somebody had left it lying" % o.d["first"], o.id, None, 0.4, 0.5, tags=["android", "help"])
            n.mind.adjust(o.id, like=0.12, familiarity=0.08)
            return "done"
        return "run"


@A.register
class KickHead(A.Action):
    """A run-up."""
    name = "android_kick"
    label = "kicking something along the ground"
    group = "leisure"

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        self.goes = random.randint(1, 3)
        return o is not None and self.go(n, ctx, (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2]))), near=1.0, run=True, max_nodes=2000)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive or o.ad.get("at") or o.ad.get("carried"):
            return "done"
        r = self.move(n, ctx, dt)
        n.anim = "run" if self.mover is not None else "idle"
        n.look = ("ent", o.id)
        if math.dist(o.pos, n.pos) < 1.25 or r == "arrived":
            m = ctx.s.androids
            yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
            n.yaw = yaw
            m.kick(n.id, o, 0.5 + 0.4 * n.stats.get("strength", .4), yaw)
            ctx.s.app.broadcast({"t": "fx", "kind": "melee", "by": n.id, "tid": o.id, "hit": True, "w": None, "a": None, "dt": "blunt", "part": "head", "nm": "kick"})
            now = ctx.now()
            n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.2)
            n.mind.remember(now, "android", "we kicked an old head about", o.id, None, 0.2, 0.3, tags=["android"])
            if random.random() < 0.6:
                ctx.say(n, PN.say(random.choice(["Goal!", "Ha! Look at [im] go!", "[It] squeaked!", "Here - to me!", "Shut up, tin."]), o))
            ctx.witness(list(o.pos), "cruelty", n.id, o.id)
            self.goes -= 1
            if self.goes <= 0:
                return "done"
            self.t = 0.0
            self.phase = "wait"
            self.mover = self.search = None
        if self.phase == "wait":
            self.t += dt
            if self.t > 1.6:
                self.phase = "go"
                if math.dist(o.pos, n.pos) > 12 or not self.go(n, ctx, (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2]))), near=1.0, run=True, max_nodes=2000):
                    return "done"
            return "run"
        return "fail" if r == "stuck" else "run"


@A.register
class Scavenge(A.Action):
    """Into the sack.  The recycler's pays by weight, and more for the ones that still talk."""
    name = "android_scavenge"
    label = "picking over what's left"
    group = "work"

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        if o is None or None not in n.inv.slots:
            return False
        self.to = self.kw.get("to")
        return self.go(n, ctx, (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2]))), near=1.1, max_nodes=2500)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        m = ctx.s.androids
        if o is None or not o.alive:
            return "done"
        now = ctx.now()
        if self.phase == "go":
            if o.ad.get("carried") or o.ad.get("at"):
                return "done"
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived" or math.dist(o.pos, n.pos) < 1.4:
                self.mover = self.search = None
                self.phase = "take"
            return "run"
        self.t += dt
        if self.phase == "take":
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "pickup"
            if self.t > 1.5:
                n.inv.add(m.item_of(o))
                own = o.ad.get("own")
                o.ad["carried"], o.ad["c_t"] = n.id, round(now, 1)
                m.settle(o)
                m._sync(o)
                n.held = HEAD
                if own == ctx.s.player.id or own is None:
                    BD.given_up(o, n.id, ctx.now())
                    o.ad["own"] = n.id
                if not o.body.unconscious:
                    o.mind.feel("fear", 0.7, n.id, "somebody has put me in a sack", None, now)
                    o.mind.adjust(n.id, like=-0.3, trust=-0.4, fear=0.3)
                    o.mind.remember(now, "taken", "%s picked me up to sell" % n.d["first"], n.id, None, -0.8, 0.9, tags=["android", "violation"])
                    AP.say(ctx, o, "pickup_no", force=True)
                if own is not None and own != n.id:
                    ctx.witness(list(n.pos), "theft", n.id, own if str(own) in ctx.index else None)
                self.phase, self.t = "bring", 0.0
                if not self.to or not self.go(n, ctx, tuple(int(v) for v in self.to), near=2.0, max_nodes=8000):
                    return "done"
            return "run"
        if self.phase == "bring":
            n.held = HEAD
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck" or self.t > 240.0:
                return "done"
            if r == "arrived":
                e = ctx.s.townreg.by_key.get(self.kw.get("key"))
                for i, it in enumerate(n.inv.slots):
                    if it and it.get("aid") == o.id:
                        n.inv.slots[i] = None
                n.wallet = n.wallet + 60.0
                BD.given_up(o, "shop:%s" % self.kw.get("key"), ctx.now())
                o.ad["own"] = "shop:%s" % self.kw.get("key")
                o.ad["carried"] = None
                AP.hist(o, now, "sold to a recycler by %s" % n.d["first"])
                if e is not None:
                    m.works.shelve(e, o)
                else:
                    m.put(o, [n.pos[0], n.pos[1] + 0.5, n.pos[2]], how="dropped")
                ctx.say(n, PN.say(random.choice(["One head. [It] talks, so I want the talking price.", "Weigh that.", "Found [im]. Nobody was using [im]."]), o))
                return "done"
            return "run"
        return "done"

    def stop(self, n, ctx):
        o = ctx.active.get(self.tid)
        if o is not None and o.ad.get("carried") == n.id:
            # (something came up: it is put down where they are)
            for i, it in enumerate(n.inv.slots):
                if it and it.get("aid") == o.id:
                    n.inv.slots[i] = None
            ctx.s.androids.put(o, [n.pos[0] + 0.4, n.pos[1] + 0.4, n.pos[2]], by=n.id, how="dropped")
        super().stop(n, ctx)


# to a machine: what one says to whoever is in it ...
TO_IT = {
    "warm": {"any": ["Good morning. How are you keeping in there?", "Hello, {who}. Me again.", "Is this a bad time?", "Would you mind?", "Thank you, {who}. You're very good."],
             "head_fountain": ["Sorry about this. I'll be quick.", "I'll shut my eyes, if you like."], "head_striker": ["I'm not going to hit it. I only came to say hello.", "Does it hurt? ...I'll hit it gently."],
             "head_merry": ["You needn't. I only came to stand here a minute."], "head_dreadful": ["I'm not putting anything in. I'm not. ...Are you all right?"], "head_saint": ["I know what you are. Would you listen anyway?"], "head_understudy": ["I know it isn't you. I know. Hello, love."],
             "head_still": ["I'm sorry. It has to go through you, they said."], "head_threnody": ["I'll play it softly. I'll play it as softly as it goes."], "head_trough": ["Is it - are you allowed to say?"],
             "head_tank": ["Hello, you. Which one's the Admiral?"], "head_confessor": ["Are you there? ...Of course you are."], "head_beer": ["Usual, please, {who}. And whatever oil you're having."],
             "head_toaster": ["Morning, {who}. One, if it's no trouble."], "head_boiler": ["Oh, bless you. Is it awful in there?"], "head_hatstand": ["That one suits you."], "head_planter": ["Oh, you've come out beautifully."]},
    "curious": {"any": ["Does [it] - do you - mind?", "Is it always the same one in here?", "Which bit do I talk to?", "Go on, then. Show me."],
                "head_teller": ["How does [it] know? How do you know?"], "head_chess": ["They say nobody's beaten it. They say somebody did, once."], "head_tank": ["Can [it] breathe? Does [it] have to?"], "head_organ": ["Is it the pipes or is it you?"]},
    "cold": {"any": ["Come on, come on.", "Is this thing on?", "Just do it. Don't talk.", "[It] takes your money and [it] looks at you."],
             "head_fountain": ["I'm not putting my mouth near that. ...Oh, all right."], "head_striker": ["Watch this. WATCH this.", "Keep your chin up! Ha!"], "head_beer": ["Less chat, more beer."], "head_toaster": ["Oi. Toaster. Ha!"],
             "head_merry": ["Go on, laugh. LAUGH.", "It's broken. Hit it."], "head_dreadful": ["Budge up, let me see her face.", "[It] does the door bit now. Watch."], "head_saint": ["Go on, then. Cry."], "head_understudy": ["You're not him. ...Do the voice, though."],
             "head_trophy": ["Ha! [It] got me again."], "head_still": ["Take it out. I don't care what else comes with it."], "head_trough": ["Don't tell me. Just fill it."],
             "head_mirror": ["I didn't ask for an opinion."], "head_boiler": ["At least [it's] good for something."], "head_tank": ["Ugly fish, that one."], "head_confessor": ["It's only a machine. That's why I can tell it."]},
}
# ... and what one is doing while it does what it does
WAY = {"head_fountain": ("drink", None, 3.4), "head_vendor": ("reach", None, 3.0), "head_beer": ("drink", None, 6.0), "head_range": ("eat", None, 5.0), "head_toaster": ("eat", None, 4.0), "head_mirror": ("dress", None, 5.0), "head_mender": ("idle", None, 5.0),
       "head_examiner": ("idle", None, 5.0), "head_confessor": ("kneel", None, 8.0), "head_tutor": ("read", None, 7.0), "head_organ": ("pray", None, 7.0), "head_clock": ("look_around", None, 2.4), "head_teller": ("look_down", None, 5.0),
       "head_arcade": ("work", None, 5.0), "head_striker": ("hammer", "iron_hammer", 3.4), "head_chess": ("look_down", None, 9.0), "head_jukebox": ("dance", None, 7.0), "head_tank": ("look_down", None, 5.0), "head_press": ("reach", None, 3.0),
       "head_merry": ("work", None, 5.0), "head_dreadful": ("look_down", None, 8.0), "head_still": ("idle", None, 7.0), "head_saint": ("kneel", None, 8.0), "head_understudy": ("kneel", None, 14.0), "head_trough": ("eat", None, 6.0), "head_threnody": ("work", None, 7.0),
       "head_trophy": ("idle", None, 3.0), "head_planter": ("look_down", None, 3.4), "head_boiler": ("warm_hands", None, 12.0)}


@A.register
class Use(A.Action):
    """Up to a machine that is somebody, and what it is for."""
    name = "android_use"
    label = "at a machine"
    group = "leisure"

    def start(self, n, ctx):
        self.tid, self.cell = self.kw.get("target"), tuple(self.kw["cell"])
        o = ctx.active.get(self.tid)
        if o is None or not o.ad.get("at"):
            return False
        self.k = o.ad["at"]["m"]
        self.label = "at the " + MC.KINDS[self.k]["label"]
        self.said = self.served = False
        now = ctx.now()
        n.use_off, n.use_t = None, now + random.uniform(60.0, 150.0)
        n.d.setdefault("used", {})[o.id] = round(now, 1)
        dx, dz = B.DIRS[int(o.ad["at"]["f"]) & 3]
        x, y, z = self.cell
        from ..ai import nav
        g = nav.nearest_standable(ctx.world, x + dx, y, z + dz, 1)
        if g is None:
            return False
        return self.go(n, ctx, g, near=0.7, max_nodes=2600)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        at = o.ad.get("at") if o is not None else None
        if o is None or not at or tuple(at["p"]) != self.cell or o.body.unconscious:
            return "done"                                     # (they have been taken out of it, or have gone out)
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "do"
                # somebody is at it already: wait one's turn, or don't
                if any(q is not n and q.d.get("activity") == self.label and math.dist(q.pos, o.pos) < 1.9 for q in ctx.active.values()):
                    return "fail"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.look = ("ent", o.id)
        n.yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
        anim, held, secs = WAY.get(self.k, ("idle", None, 4.0))
        if not self.said and self.t > 0.4:
            self.said = True
            if random.random() < 0.62:
                p = TO_IT[tone(n, regard(n))]
                ctx.say(n, PN.say(random.choice(p.get(self.k) or p["any"]).replace("{who}", o.d["first"]), o))
            o.look = ("ent", n.id)
        if self.t > 1.5:
            n.anim = anim
            if held and not n.held:
                n.held = held
        else:
            n.anim = "idle"
        if not self.served and self.t > 2.2:
            dv = ctx.s.androids.devices
            if dv.ops.busy(o):
                return "run" if self.t < 14.0 else "done"     # (somebody else is not quite finished)
            self.served = True
            self.secs = 2.2 + max(secs, dv.ops.run(o, OP.SERVES.get(self.k, "seen"), lambda: dv.serve(n, o, ctx.now()), by=n.id) + 0.4) + max(0.0, self.t - 2.3)
        return "done" if self.served and self.t > self.secs else "run"

    def stop(self, n, ctx):
        n.held = None
        super().stop(n, ctx)


@A.register
class Release(A.Action):
    """At night, with a spanner: somebody out of a machine that nobody ought to be in, and home."""
    name = "android_release"
    label = "undoing some bolts"
    group = "social"

    def start(self, n, ctx):
        self.tid, self.cell = self.kw.get("target"), tuple(self.kw["cell"])
        o = ctx.active.get(self.tid)
        if o is None or not o.ad.get("at"):
            return False
        self.done = False
        from ..ai import nav
        dx, dz = B.DIRS[int(o.ad["at"]["f"]) & 3]
        x, y, z = self.cell
        g = nav.nearest_standable(ctx.world, x + dx, y, z + dz, 1)
        return self.go(n, ctx, g, near=0.8, max_nodes=4000) if g else False

    def hush(self, n, ctx):
        ctx.say(n, random.choice(["Shh. Shh, it's all right. Hold still.", "I've got you. Don't say anything. Don't say anything.", "I walk past you every day. I'm not going to any more.", "Nearly. Which way does this turn?"]))

    def whither(self, n, ctx):
        h = n.d.get("home") or {}
        return h.get("stand") or h.get("bed")

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive:
            return "done"
        m, now = ctx.s.androids, ctx.now()
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "do"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        if self.phase == "do":
            if not o.ad.get("at") or tuple(o.ad["at"]["p"]) != self.cell or ctx.guards_near(n):
                return "done"                                 # (somebody is coming: another night)
            n.yaw = math.atan2(-(o.pos[0] - n.pos[0]), -(o.pos[2] - n.pos[2]))
            n.look, n.anim, n.held = ("ent", o.id), "work", "iron_hammer"
            if self.t > 1.0 and not self.done:
                self.done = True
                self.hush(n, ctx)
                AP.say(ctx, o, "x_freed", force=True)
            if self.t < 6.0:
                return "run"
            kd = re_the(MC.KINDS[o.ad["at"]["m"]]["label"].lower())
            self.was = MC.art(o.ad["at"]["m"])
            m.unmount(o)
            o.ad["carried"] = n.id
            n.inv.add(m.item_of(o))
            o.mind.feel("gratitude", 1.0, n.id, "%s took me out of it" % n.d["first"], None, now)
            o.mind.adjust(n.id, like=0.7, trust=0.7, familiarity=0.2)
            o.mind.remember(now, "freed", "%s came in the night, with a spanner, and took me out of the %s, and put a coat over me" % (n.d["first"], kd), n.id, None, 1.0, 1.0, tags=["android", "kindness", "help"])
            n.mind.remember(now, "android", "I took %s out of the %s. I am not sorry" % (o.d["first"], kd), o.id, None, 0.6, 0.9, tags=["android", "secret", "private"])
            n.mind.feel("pride", 0.5, o.id, "I didn't walk past", None, now)
            n.mind.adjust(o.id, like=0.4, familiarity=0.2)
            if o.ad.get("own") == ctx.s.player.id:
                m.notify(None, "Somebody has been at the %s in the night. It is empty." % kd, "danger")
            else:
                m.set_owner(o, None)
            self.phase, self.t = "home", 0.0
            to = self.whither(n, ctx)
            if not to or not self.go(n, ctx, [int(to[0]), int(to[1]), int(to[2])], near=1.6, max_nodes=9000):
                return "done"
            self.home = True
            return "run"
        r = self.move(n, ctx, dt)
        n.anim = "walk" if self.mover is not None else "idle"
        return "done" if r in ("arrived", "stuck") else "run"

    def stop(self, n, ctx):
        n.held = None
        o = ctx.active.get(self.tid)
        if o is not None and o.ad.get("carried") == n.id:
            for i, it in enumerate(n.inv.slots):
                if it and it.get("aid") == o.id:
                    n.inv.slots[i] = None
            ctx.s.androids.put(o, [n.pos[0] + 0.5, n.pos[1] + 0.4, n.pos[2]], by=n.id, how="stood", upright=True)      # (on the kitchen table, as near as makes no difference)
            if not o.body.unconscious:
                AP.say(ctx, o, "pickup_ok", force=True)
        super().stop(n, ctx)


def unease(ctx, n, now):
    """What it does to somebody to walk by one of the dark ones; and what they mean to do about it.  -> (cell, who is in it) or None."""
    m = ctx.s.androids
    got = None
    mem = n.d.setdefault("uneasy", {})
    for pc in n.percepts:
        o = ctx.active.get(pc.get("id")) if pc.get("android") else None
        at = o.ad.get("at") if o is not None else None
        d = MC.DEVICES.get(at["m"]) if at else None
        if not d or not d.get("dark") or pc["dist"] > 9.0:
            continue
        r, soft = regard(n), n.tags.get("kind", 0) + n.tags.get("empathetic", 0)
        lab = MC.KINDS[at["m"]]["label"]
        if now - mem.get(o.id, -1e9) > 1500.0:
            mem[o.id] = round(now, 1)
            if len(mem) > 20:
                for k in sorted(mem, key=mem.get)[:8]:
                    mem.pop(k, None)
            aw = d["awe"] * (1.2 - 0.6 * n.stats.get("courage", .5)) * (0.4 if r < -0.15 else 1.0)
            n.mind.feel("anxiety" if r < 0.25 else "sadness", 0.5 * aw, o.id, "that %s" % lab.lower(), None, now)
            if aw > 0.22:
                n.mind.remember(now, "android", random.choice(("I don't like walking past %s", "I looked at the floor, going past %s", "%s looked at me, and I went home the long way", "there is somebody in %s, and everybody knows it"))
                                % (lab if lab[:4] == "The " else "the " + lab.lower()) , o.id, [round(v) for v in o.pos], -0.4, 0.4 + 0.3 * aw, tags=["android", "uncanny"])
        if r > 0.42 and soft > 0.5 and n.stats.get("courage", .5) > 0.42 and n.age >= 18 and left_alive(o):
            got = got or (tuple(at["p"]), o)
    return got


def re_the(lab):
    return lab[4:] if lab.startswith("the ") else lab


def left_alive(o):
    return not o.body.unconscious and float(o.ad.get("left", 1.0)) > 0.05


PRIVATE = ("house", "manor", "apartment", "palace")


def m_kind(ctx, c):
    f = ctx.s.androids.fix.get(tuple(c))
    return MC.KINDS.get(f["k"]) if f and f.get("aid") else None


def machine_near(ctx, n, now, far=22.0, least=0.12):
    """(how much, the machine's cell, who is in it): what is near enough, that they may walk up to, and has what they want."""
    m = ctx.s.androids
    best = None
    seen = n.d.setdefault("used", {})
    if len(seen) > 20:
        for k in sorted(seen, key=seen.get)[:10]:
            seen.pop(k, None)
    for c, f in m.fix.near(n.pos[0], n.pos[2], far):
        k = f.get("k")
        if k not in PUBLIC or not f.get("aid"):
            continue
        d = math.dist((c[0] + 0.5, c[1], c[2] + 0.5), n.pos)
        if d > far or abs(c[1] - n.pos[1]) > 6 or now - seen.get(f["aid"], -1e9) < 260.0:
            continue
        o = ctx.active.get(f["aid"])
        if o is None or o.body.unconscious or not o.ad.get("at"):
            continue
        w = m.devices.wants(n, k, now, o)
        if w < least:
            continue
        e = ctx.s.townreg.building_at(c[0], c[2])
        if e is not None and e.get("kind") in PRIVATE and (n.d.get("home") or {}).get("key") != e["key"]:
            continue                                          # (in somebody else's house)
        rel = n.mind.rel.get(o.id)
        w += 0.12 * (rel or {}).get("like", 0.0) + min(0.12, 0.02 * f.get("regulars", {}).get(n.id, 0)) - d * 0.006
        if best is None or w > best[0]:
            best = (w, c, o)
    return best


def candidates(br, ctx, n, out, add, sch):
    """What an android in sight moves somebody to do, if anything - now and then, not every time one goes by."""
    now = ctx.now()
    if n.sleeping or n.d.get("captive", {}).get("b", 0) > 0.3 or n.d.get("party"):
        return
    fear = n.mind.emotions.get("fear", 0.0)
    if fear > 0.5:
        return
    from . import recall as RC
    if getattr(n, "_claim", None) or now >= getattr(n, "recall_t", 0.0):
        n.recall_t = now + random.uniform(1.5, 3.0)
        if RC.candidates(ctx, n, add, now) or RC.remarks(ctx, n, now):
            return
    off = getattr(n, "use_off", None)                         # (what they have a mind to: for half a minute, whatever comes up first)
    if off and (now > off[3] or off[2] not in ctx.active):
        off = n.use_off = None
    if getattr(n, "use_t", None) is None:
        n.use_t = now + random.uniform(3.0, 60.0)
    elif off is None and now >= n.use_t and n.age >= 5 and not n.d.get("species"):
        n.use_t = now + random.uniform(14.0, 34.0)
        busy = bool(sch.get("working"))
        got = machine_near(ctx, n, now, 7.0 if busy else 24.0, 0.45 if busy else 0.12)
        if got:
            off = n.use_off = (got[0], got[1], got[2].id, now + 30.0)
    if off:
        k = (m_kind(ctx, off[1]) or {}).get("label")
        if k:
            add(0.44 + 0.85 * off[0], Use, "There's the %s" % k.lower(), target=off[2], cell=off[1])
    # the dark ones: most walk faster.  One comes back
    if now >= getattr(n, "eerie_t", 0.0):
        n.eerie_t = now + random.uniform(5.0, 11.0)
        got = unease(ctx, n, now)
        if got:
            n.d["conscience"] = {"cell": list(got[0]), "who": got[1].id, "t": round(now, 1)}
    c = n.d.get("conscience")
    if c and not sch.get("working"):
        h = ctx.hour()
        o = ctx.active.get(c["who"])
        if now - c["t"] > 3600.0:
            n.d.pop("conscience", None)
        elif (h > 21.5 or h < 4.0) and o is not None and (o.ad.get("at") or {}).get("p") == c["cell"] and math.dist(o.pos, n.pos) < 60.0 and not ctx.guards_near(n) \
                and not (o.ad.get("own") == ctx.s.player.id and math.dist(ctx.s.player.pos, o.pos) < 14.0) and now > getattr(n, "dare_t", 0.0):
            n.dare_t = now + 240.0
            if random.random() < 0.5:
                add(1.25, Release, "I can't walk past that again", target=o.id, cell=tuple(c["cell"]))
                return
    if now < getattr(n, "andr_t", 0.0):
        return
    seen = [pc for pc in n.percepts if pc.get("android") and pc["dist"] < 10.0 and not pc.get("held_by")]
    if not seen:
        return
    r = regard(n)
    mem = n.d.setdefault("andr_seen", {})
    if len(mem) > 24:
        for k in sorted(mem, key=mem.get)[:12]:
            mem.pop(k, None)
    for pc in sorted(seen, key=lambda q: q["dist"]):
        o = ctx.active.get(pc["id"])
        if o is None or now - mem.get(pc["id"], -1e9) < 400.0:
            continue
        loose = o.thing and not o.ad.get("at")
        mem[pc["id"]] = round(now, 1)
        n.andr_t = now + random.uniform(15.0, 45.0)
        own = o.ad.get("own")
        if loose and own == ctx.s.player.id and math.dist(ctx.s.player.pos, o.pos) < 9.0:
            if random.random() < 0.4:
                add(0.55, Notice, "There's a head talking to somebody", target=o.id)      # (whoever owns it is standing right there)
            return
        if loose:
            poor = n.wallet < 60 or n.tags.get("destitute", 0) > 0.3 or n.tags.get("greedy", 0) > 0.45
            if n.age >= 16 and poor and r < 0.2 and random.random() < 0.5 and o.carryable():
                yard = _recycler(ctx, n)
                if yard:
                    add(1.05, Scavenge, "That'll fetch something", target=o.id, to=yard[1], key=yard[0])
                    return
            if r > 0.22 and n.age >= 8:
                add(0.75 + r * 0.6, Upright, "I can't just walk past that", target=o.id)
                return
            if r < -0.08 and (n.age < 22 or n.tags.get("aggressive", 0) + n.tags.get("rude", 0) > 0.5) and n.age >= 7 and o.form() == "head" and not ctx.guards_near(n):
                add(0.72 - r * 0.4, KickHead, "Ha - a head", target=o.id)
                return
            add(0.55, Notice, "Is that a head?", target=o.id)
            return
        k = 0.42 + abs(r) * 0.3 + (0.2 if o.ad.get("at") else 0.0) + n.tags.get("curious", 0) * 0.15 - (0.2 if sch.get("working") else 0.0)
        if random.random() < 0.55:
            add(k, Notice, "Look at that one", target=o.id)
        return


def _recycler(ctx, n):
    for e in ctx.s.townreg.buildings.get(n.town, ()):
        if e.get("store") == "android_recycler" and e.get("status") == "built":
            a = next((x for x in e.get("anchors", ()) if x["k"] == "station" and x.get("s")), None)
            if a:
                return e["key"], a["s"]
    return None


__all__ = ["regard", "Notice", "Upright", "KickHead", "Scavenge", "Use", "Release", "unease", "machine_near", "candidates", "PART", "is_android"]
