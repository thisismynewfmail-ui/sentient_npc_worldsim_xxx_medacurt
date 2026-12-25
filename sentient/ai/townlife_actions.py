"""What people do about the hours of their town (sim/townlife.py, docs/life.md): a keeper locks up and goes home, somebody opens in the
morning, customers leave when they are told, the evening is spent where the evening is - and the things in a room are used by those
who live with them, as the player uses them (sim/kituse.py): the kettle put on, the piano played, a cup drunk and cleared away.

candidates(brain, ctx, n, add, sch, exposed) offers them to a person's mind among everything else it weighs (ai/brain.py).
"""
import math
import random

from ..items import items as I
from ..world import blocks as B, kit as K
from . import nav
from .actions import Action, AtAnchor, idle_pose, register

KID = B.KIT_ID
CLOSING = ("We're closing.", "That's us for today. Mind the step.", "Time, please.", "Drink up. I've a bed to go to.", "I'm locking up now, if you don't mind.", "Closing time. The lamps go out whether you're here or not.")
SLOW = ("I did say.", "Out, please. I mean it kindly.", "I'll not say it again.")
LOCKED = ("That's the day done.", "Locked. Twice, for luck.", "Key's turned. Home.", "Whatever's still in there can keep itself company.")
OPENING = ("Morning.", "We're open.", "Give me a moment, the lamps are slow today.", "First in gets the warm one.")

# what somebody does with a thing in a room: (what it is called, anim, seconds, needs it feeds, how much it is thought of)
USES = {
    "play_music": ("playing", "play_music", (20, 45), {"fun": 0.010}, 0.8), "browse": ("reading", "read", (20, 50), {"fun": 0.005}, 0.7), "read": ("reading", "read", (18, 45), {"fun": 0.005}, 0.6),
    "news": ("reading the paper", "read", (12, 26), {"fun": 0.004}, 0.6), "write": ("writing", "write", (18, 40), {"purpose": 0.006}, 0.5), "paint": ("painting", "work", (25, 55), {"fun": 0.007, "purpose": 0.005}, 0.6),
    "stargaze": ("watching the stars", "look_down", (15, 35), {"fun": 0.007, "spirituality": 0.004}, 0.9), "globe": ("turning the globe", "reach", (5, 9), {"fun": 0.006}, 0.3),
    "watch_fish": ("watching the fish", "idle", (8, 20), {"comfort": 0.008}, 0.4), "watch_bird": ("talking to the bird", "talk", (8, 16), {"social": 0.004, "fun": 0.004}, 0.4),
    "smell": ("seeing to the flowers", "reach", (5, 10), {"beauty": 0.01}, 0.35), "play_game": ("at a game", "sit", (25, 60), {"fun": 0.011}, 0.8), "throw_darts": ("throwing darts", "reach", (14, 28), {"fun": 0.011}, 0.7),
    "pray": ("praying", "pray", (12, 30), {"spirituality": 0.012}, 0.5), "toys": ("playing", "crouch", (15, 40), {"fun": 0.014}, 0.3), "mirror": ("at the mirror", "reach", (8, 18), {"beauty": 0.006}, 0.35),
    "mend": ("sewing", "sew", (20, 40), {"purpose": 0.006}, 0.4), "spin": ("spinning", "weave", (20, 40), {"purpose": 0.006}, 0.4), "train": ("practising", "hammer", (14, 30), {"purpose": 0.004, "fun": 0.004}, 0.4),
    "brew": ("putting the kettle on", "reach", (7, 11), {"comfort": 0.01}, 0.6), "brew_coffee": ("making coffee", "reach", (7, 11), {"comfort": 0.01}, 0.7), "tea": ("pouring tea", "reach", (5, 9), {"comfort": 0.01}, 0.5),
    "drink": ("having a drink", "drink", (8, 16), {"comfort": 0.012}, 0.7), "eat": ("eating", "eat", (10, 20), {"comfort": 0.008}, 0.7), "take_fruit": ("eating some fruit", "eat", (6, 12), {"comfort": 0.006}, 0.5),
    "clear": ("clearing the table", "reach", (4, 7), {"purpose": 0.008}, 0.6), "look": ("looking at it", "idle", (5, 12), {"beauty": 0.012}, 0.25), "time": ("winding the clock", "reach", (4, 7), {"purpose": 0.004}, 0.15),
    "cook": ("cooking", "knead", (15, 30), {"purpose": 0.006}, 0.5), "chop": ("cooking", "chop", (10, 20), {"purpose": 0.005}, 0.4), "warm": ("warming their hands", "reach", (8, 18), {"comfort": 0.012}, 0.4),
    # what the great works of a metropolis make of people (sim/made.py)
    "organ": ("playing the throats", "play_music", (16, 30), {"fun": 0.012}, 0.75), "quorum": ("asking the jar", "talk", (9, 15), {"purpose": 0.006}, 0.4), "rail": ("shaking hands with the fence", "reach", (4, 8), {"social": 0.01}, 0.15),
    "gait": ("watching the legs walk", "idle", (6, 14), {"fun": 0.005}, 0.2), "relief": ("looking at the one on the wall", "idle", (7, 14), {"beauty": 0.01}, 0.3),
}
MADE = ("organ", "quorum", "rail", "gait", "relief")
LIKES = {"play_music": "music", "browse": "reading", "read": "reading", "news": "reading", "paint": "art", "stargaze": "nature", "smell": "nature", "play_game": "gambling", "throw_darts": "drinking", "look": "art", "organ": "music", "relief": "art"}


def _door(e, inside=False):
    a = next((q for q in e.get("anchors") or () if q["k"] == "door" and q.get("main")), None) or next((q for q in e.get("anchors") or () if q["k"] == "door" and q.get("o")), None)
    if a is None:
        return None
    return tuple(int(v) for v in (a.get("i") if inside and a.get("i") else a.get("o") or a["p"]))


def _in(n, e):
    return e["x0"] <= n.pos[0] < e["x1"] + 1 and e["z0"] <= n.pos[2] < e["z1"] + 1


@register
class LockUp(Action):
    """The last one out: the customers told, the lamps put out, the door locked."""
    name = "lock_up"
    label = "closing up"
    group = "work"

    def start(self, npc, ctx):
        self.e, self.life = self.kw["building"], ctx.s.life
        self.lives = (npc.d.get("home") or {}).get("key") == self.e["key"]
        self.tells, self.next = 0, 0.0
        self.phase = "tell"
        self.life.busy[self.e["key"]] = (npc.id, ctx.now() + 150.0)
        return _door(self.e) is not None

    def step(self, npc, ctx, dt):
        self.t += dt
        life, e = self.life, self.e
        life.busy[e["key"]] = (npc.id, ctx.now() + 60.0)
        if life.is_open(e) or self.t > 240.0:
            return "done"
        if self.phase == "tell":
            left = life.strangers(e)
            if not left:
                npc.pose = None
                self.phase, self.lamps = "lamps", life.lights(e, False)
                self.until = self.t + min(9.0, 0.6 + self.lamps * 0.35)
                return "run"
            life.told[e["key"]] = ctx.now()
            who = min(left, key=lambda q: math.dist(q.pos, npc.pos))
            npc.look = ("ent", who.id)
            npc.anim = "talk"
            if self.t >= self.next:
                if self.tells < 4 and _in(npc, e):
                    ctx.say(npc, random.choice(CLOSING if self.tells < 2 else SLOW))
                self.tells += 1
                self.next = self.t + 13.0
            if self.tells > 6:
                return "done" if any(q is not ctx.s.player for q in left) else self._leave(npc, ctx)      # (one who will not go is shut in with the stock: the latch opens from inside)
            return "run"
        if self.phase == "lamps":
            npc.anim = "reach"
            if self.t < self.until:
                return "run"
            return self._leave(npc, ctx)
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            if r == "stuck":
                self.phase = "lock" if math.dist(npc.pos, self.goal) < 4.0 else "fail"
                if self.phase == "fail":
                    return "fail"
            if r == "arrived":
                self.phase = "lock"
            if self.phase == "lock":
                if self.mover:
                    self.mover.release_doors(ctx.world, npc)
                    self.mover = None
                self.until = self.t + 1.6
            return "run"
        npc.anim = "reach"
        d = life.outer(e)[0]
        npc.look = ("pos", (d[0] + 0.5, d[1] + 1.0, d[2] + 0.5))
        npc.yaw = math.atan2(-(d[0] + 0.5 - npc.pos[0]), -(d[2] + 0.5 - npc.pos[2]))
        if self.t < self.until:
            return "run"
        if any(q is not ctx.s.player for q in life.strangers(e)) or ctx.door_occupied(d[0], d[1], d[2], None if self.lives else npc):
            self.phase, self.next = "tell", 0.0
            return "run"
        life.set_locks(e, True, npc.id)
        life.told.pop(e["key"], None)
        ctx.hear_noise((d[0] + 0.5, d[1] + 1, d[2] + 0.5), 0.3, "lock", npc.id)
        npc.mind.think(ctx.now(), random.choice(LOCKED))
        npc.mind.needs["purpose"] = min(1.0, npc.mind.needs["purpose"] + 0.08)
        return "done"

    def _leave(self, npc, ctx):
        self.phase = "go"
        goal = _door(self.e, inside=self.lives)
        if not self.go(npc, ctx, goal, near=0.0, max_nodes=6000):
            return "fail"
        return "run"

    def stop(self, npc, ctx):
        self.life.busy.pop(self.e["key"], None)
        super().stop(npc, ctx)


@register
class OpenUp(Action):
    """The key turned, the lamps lit: the day begins."""
    name = "open_up"
    label = "opening up"
    group = "work"

    def start(self, npc, ctx):
        self.e, self.life = self.kw["building"], ctx.s.life
        inside = _in(npc, self.e)
        self.life.busy[self.e["key"]] = (npc.id, ctx.now() + 120.0)
        goal = _door(self.e, inside=inside)
        return goal is not None and self.go(npc, ctx, goal, near=0.0, max_nodes=9000)

    def step(self, npc, ctx, dt):
        self.t += dt
        e = self.e
        self.life.busy[e["key"]] = (npc.id, ctx.now() + 60.0)
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            if r == "stuck" and math.dist(npc.pos, self.goal) > 4.0:
                return "fail"
            if r in ("arrived", "stuck"):
                self.phase, self.until = "unlock", self.t + 1.6
            return "run"
        npc.anim = "reach"
        d = self.life.outer(e)[0]
        npc.look = ("pos", (d[0] + 0.5, d[1] + 1.0, d[2] + 0.5))
        if self.t < self.until:
            return "run"
        self.life.set_locks(e, False, npc.id)
        ctx.hear_noise((d[0] + 0.5, d[1] + 1, d[2] + 0.5), 0.3, "lock", npc.id)
        self.life.lights(e, True)
        if getattr(npc, "near_people", 0) > 0.5:
            ctx.say(npc, random.choice(OPENING))
        return "done"

    def stop(self, npc, ctx):
        self.life.busy.pop(self.e["key"], None)
        super().stop(npc, ctx)


@register
class LeaveShop(Action):
    """They have been told: out they go."""
    name = "leave_shop"
    label = "leaving"
    group = "social"

    def start(self, npc, ctx):
        o = _door(self.kw["building"])
        if o is None:
            return False
        c = nav.nearest_standable(ctx.world, o[0] + random.randint(-3, 3), o[1], o[2] + random.randint(-3, 3), 3) or o
        if _in(type("P", (), {"pos": (c[0] + 0.5, c[1], c[2] + 0.5)})(), self.kw["building"]):
            c = o
        return self.go(npc, ctx, c, near=0.8, max_nodes=6000)

    def step(self, npc, ctx, dt):
        r = self.move(npc, ctx, dt)
        return "done" if r == "arrived" else "fail" if r == "stuck" else "run"


@register
class NightOut(Action):
    """An evening in a house that is open late: a drink, a dance, a game, somebody to talk to - as long as it is good."""
    name = "night_out"
    label = "out for the evening"
    group = "leisure"

    def start(self, npc, ctx):
        self.e, self.life = self.kw["building"], ctx.s.life
        self.long = random.uniform(90.0, 260.0)
        self.spent = 0
        d = _door(self.e, inside=True)
        self.what = None
        return d is not None and self.go(npc, ctx, d, near=1.2, max_nodes=9000)

    def _pick(self, npc, ctx):
        """The next thing: a seat to drink at, the floor, a table with a game on it."""
        e = self.e
        kind = e.get("arch") if e.get("arch") in ("nightclub", "theatre", "cinema", "arcade") else e.get("store")
        taken = {o.sitting for o in ctx.active.values() if isinstance(o.sitting, tuple)}
        seats = [a for a in e["anchors"] if a["k"] == "seat" and a.get("s") and tuple(a["p"]) not in taken]
        games = [a for a in e["anchors"] if a.get("s") and (a["k"] == "game" or a["k"] == "prop" and a.get("u") in ("play_game", "throw_darts", "play_music"))]
        r = random.random()
        lively = npc.tags.get("outgoing", 0) * 0.5 + (0.25 if kind == "nightclub" else 0.0)
        if kind in ("nightclub", "tavern", "music_hall") and r < 0.18 + lively * 0.6:
            c = random.choice(seats)["s"] if seats else _door(e, True)
            return "dance", tuple(c)
        if games and (kind == "arcade" or r > 0.8):
            return "game", random.choice(games)
        if seats:
            return "sit", random.choice(seats)
        return "stand", _door(e, True)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.move(npc, ctx, dt)
            if r == "stuck":
                if self.what is None or not _in(npc, self.e):
                    return "fail"
                r = "arrived"
                self.what = ("stand", None)
            if r == "arrived":
                if self.mover:
                    self.mover.release_doors(ctx.world, npc)
                    self.mover = None
                if self.what is None:
                    return self._next(npc, ctx)
                self.phase, self.dur = "at", random.uniform(18.0, 48.0)
                self.t0 = self.t
                k, a = self.what
                if k == "sit":
                    p = a["p"]
                    npc.pos = [p[0] + 0.5, p[1] + ctx.seat_height(p), p[2] + 0.5]
                    npc.vel = [0.0, 0.0, 0.0]
                    npc.yaw = {0: 0.0, 1: -math.pi / 2, 2: math.pi, 3: math.pi / 2}.get(a.get("f", 0), 0.0)
                    npc.sitting = tuple(p)
                    if npc.wallet > 3 and self.e.get("store") in ("tavern", "eatery", "noodle_bar", "coffee_shop"):
                        npc.held = "ale" if self.e["store"] == "tavern" else "ramen" if self.e["store"] == "noodle_bar" else "wine"
                        npc.wallet -= 3
                        self.spent += 3
                        ctx.pay_building(self.e["key"], 3)
            return "run"
        k = self.what[0]
        npc.anim = {"sit": "sit", "dance": "dance", "game": "type", "stand": "idle"}[k]
        if k == "stand":
            npc.pose = idle_pose(npc)
        m = npc.mind.needs
        m["fun"] = min(1.0, m["fun"] + dt * (0.010 if k == "dance" else 0.007))
        m["social"] = min(1.0, m["social"] + dt * 0.004)
        if random.random() < dt * 0.05:
            npc.mind.feel("joy", 0.1, None, "a night at %s" % (self.e.get("name") or "the tavern"), None, ctx.now())
        if npc.held and random.random() < dt * 0.02:
            npc.body.consume((I.get("ale" if npc.held == "ale" else npc.held) or {}).get("food"))
        if random.random() < dt * 0.12:
            ctx.swarm.deposit(npc.town, npc.pos, "fun", 0.12 + 0.2 * m["fun"])      # (a good evening shows: others find their way to it)
        if self.life.told_to_go(npc) is not None or not self.life.is_open(self.e) or self.t > self.long:
            return "done"
        if self.t - self.t0 > self.dur:
            self._up(npc)
            return self._next(npc, ctx)
        return "run"

    def _next(self, npc, ctx):
        self.what = self._pick(npc, ctx)
        k, a = self.what
        goal = a if k in ("dance", "stand") else a["s"]
        if goal is None:
            return "done"
        self.phase = "go"
        return "run" if self.go(npc, ctx, tuple(goal), near=1.4 if k == "dance" else 0.0, max_nodes=2500) else "fail"

    def _up(self, npc):
        if npc.sitting and self.what and self.what[0] == "sit":
            st = self.what[1]["s"]
            npc.pos = [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5]
        npc.sitting = None
        npc.held = None

    def stop(self, npc, ctx):
        self._up(npc)
        super().stop(npc, ctx)


@register
class UseProp(AtAnchor):
    """Use a thing in the room."""
    name = "use_prop"
    label = "using something"
    group = "leisure"

    d = 14.0
    kit = None

    @property
    def verb(self):
        return (self.kw.get("anchor") or {}).get("u")              # (also of one taken up again after a load: npcs._resume)

    def anchor_target(self, npc, ctx):
        a = self.kw.get("anchor")
        if a is None:
            return None
        u = USES.get(self.verb)
        b = ctx.world.get(*(int(v) for v in a["p"]))
        kd = B.BLOCKS[b].get("kit") if b else None
        if u is None or kd is None or K.BY_KIND[kd]["use"] != self.verb:
            return None                                          # (it has been taken, drunk, moved)
        self.kit, self.label, self.use_anim, self.dur = kd, u[0], u[1], u[2]
        return a

    def on_arrive(self, npc, ctx):
        super().on_arrive(npc, ctx)
        w = ctx.world
        c = tuple(int(v) for v in self.a["p"])
        v = w.get_meta(*c) >> 2
        if self.kit is None:
            b = w.get(*c)
            self.kit = B.BLOCKS[b].get("kit") if b else None
        self.label = USES.get(self.verb, ("",))[0] or self.label
        if self.verb in ("drink", "eat"):
            npc.held = (K.DRINKS if self.verb == "drink" else K.FOODS)[min(v, (len(K.DRINKS) if self.verb == "drink" else len(K.FOODS)) - 1)][0]
        elif self.verb in ("read", "browse", "news"):
            npc.held = "book"
        elif self.verb == "play_music":
            ctx.hear_noise(npc.pos, 0.5, "music", npc.id)
        elif self.verb in MADE:
            ctx.s.made.by(npc, self.verb, c)
            self.next_ = 9.0

    def perform(self, npc, ctx, dt):
        u = USES[self.verb]
        m = npc.mind.needs
        for k, much in u[3].items():
            if k in m:
                m[k] = min(1.0, m[k] + much * dt)
        if self.verb == "play_music" and random.random() < dt * 0.3:
            ctx.hear_noise(npc.pos, 0.5, "music", npc.id)
        if self.verb == "play_music" and random.random() < dt * 0.06:
            for o in ctx.active.values():
                if o is not npc and o.alive and not o.sleeping and math.dist(o.pos, npc.pos) < 9.0:
                    o.mind.feel("joy", 0.05, npc.id, "%s at the piano" % npc.d.get("first", "somebody"), None, ctx.now())
                    o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.02)
        if self.verb == "organ" and self.t >= getattr(self, "next_", 9.0):
            self.next_ = self.t + 9.0
            ctx.s.made.by(npc, "organ", tuple(int(v) for v in self.a["p"]), False)
        if self.t < self.d:
            return "run"
        self._after(npc, ctx)
        return "done"

    def _after(self, npc, ctx):
        """What is left when they are done with it: an empty cup, a cleared table, a fresh cup set down beside the kettle."""
        w = ctx.world
        c = tuple(int(v) for v in self.a["p"])
        b = w.get(*c)
        meta = w.get_meta(*c)
        by = ("npc", npc.id)
        if self.verb in ("drink", "eat") and self.kit and b == KID[self.kit]:
            k = (K.DRINKS if self.verb == "drink" else K.FOODS)[meta >> 2][0]
            npc.body.consume((I.get(k) or {}).get("food"))
            under = w.get(c[0], c[1] - 1, c[2])
            kd = B.BLOCKS[under].get("kit") if under else None
            st = w.get_meta(c[0], c[1] - 1, c[2]) >> 2 if kd and K.BY_KIND[kd]["vt"] == "style" else 0
            w.set(c[0], c[1], c[2], KID["cup_empty" if self.verb == "drink" else "dish_empty"], K.meta(meta & 3, st), by)
            ctx.s.interact.growth["%d,%d,%d" % c] = {"kind": "kit", "t": ctx.now(), "after": 700.0, "k": self.kit, "m": meta}
        elif self.verb == "clear" and self.kit and b == KID[self.kit]:
            w.set(c[0], c[1], c[2], 0, 0, by)
        elif self.verb in ("brew", "brew_coffee", "tea"):
            npc.body.consume((I.get("tea" if self.verb != "brew_coffee" else "coffee") or {}).get("food"))
            self._serve(npc, ctx, c, "tea" if self.verb != "brew_coffee" else "coffee")
        elif self.verb in ("cook", "chop"):
            self._serve(npc, ctx, c, random.choice(("stew", "baked_potato", "porridge", "meat_pie", "mushroom_soup")), dish=True)
        elif self.verb == "mirror":
            npc.body.hygiene = min(1.0, npc.body.hygiene + 0.08)
            if npc.modesty_exposure() > 0.25:
                npc.mind.feel("shame", 0.2, None, "I saw myself in the glass like this", None, ctx.now())
        elif self.verb == "stargaze":
            npc.mind.think(ctx.now(), random.choice(("One of them moved.", "There is somebody else's light out there, low down.", "It makes you small. I like that about it.")))

    def _serve(self, npc, ctx, at, what, dish=False):
        """Set a cup or a plate down on the nearest table with room on it."""
        w = ctx.world
        idx = next((i for i, q in enumerate(K.FOODS if dish else K.DRINKS) if q[0] == what), 0)
        best = None
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                x, y, z = at[0] + dx, at[1] - 1, at[2] + dz
                for yy in (y, y + 1):
                    b = w.get(x, yy, z)
                    kd = B.BLOCKS[b].get("kit") if b else None
                    if kd and K.BY_KIND[kd]["furniture"] == "table" and K.BY_KIND[kd]["top"] and w.get(x, yy + 1, z) in (0, KID["cup_empty"], KID["dish_empty"]):
                        d = abs(dx) + abs(dz)
                        if best is None or d < best[0]:
                            best = (d, (x, yy + 1, z))
        if best is not None:
            c = best[1]
            w.set(c[0], c[1], c[2], KID["dish" if dish else "drink"], K.meta(random.randrange(4), idx), ("npc", npc.id))

    def stop(self, npc, ctx):
        npc.held = None
        super().stop(npc, ctx)


def candidates(brain, ctx, n, add, sch, exposed):
    """The hours of the town, and what is in the room, among everything else a person might do now."""
    life = getattr(ctx.s, "life", None)
    if life is None:
        return
    e = life.told_to_go(n)
    if e is not None:
        add(1.35, LeaveShop, "They're closing", building=e)
    wish = life.keeper_wish(n) if n.profession and not n.sleeping else None
    if wish is not None and sch["night"] and (wish[0] != "lock" or not life.just_shut(wish[1]) or math.dist(n.pos, _door(wish[1]) or n.pos) > 90.0):
        wish = None                                       # (in bed by now - but whoever keeps a late house locks it before that)
    if wish is not None:
        what, e = wish
        if what == "lock":
            add(1.3, LockUp, "Closing time", building=e)
        elif sch["working"]:
            add(1.15, OpenUp, "Time to open up", building=e)
    if exposed or n.d.get("android"):
        return
    m = n.mind
    fun = (1 - m.needs["fun"]) * 0.6 + m.emotions.get("boredom", 0) * 0.4 + (1 - m.needs["social"]) * 0.2
    if (sch["evening"] or sch.get("late")) and not sch["night"] and n.age >= 16 and n.body.energy > 0.2:
        for like, e in life.night_places(n)[:2]:
            add((0.16 + fun) * (0.35 + like * 0.42) * (0.8 + n.tags.get("outgoing", 0) * 0.5 - n.tags.get("shy", 0) * 0.4), NightOut, "The evening is young", building=e)
    # ---- the things of the room they are in
    if not sch["working"]:
        props = ctx.props_near(n)
        it = n.d.get("interests") or {}
        for a in props:
            u = USES.get(a.get("u"))
            if u is None:
                continue
            verb = a["u"]
            if verb == "stargaze" and not ctx.is_night() or verb == "toys" and n.age > 12 or verb == "cook" and n.body.hunger < 0.3 and random.random() > 0.2:
                continue
            w = u[4] * (0.5 + fun * 0.9) + (it.get(LIKES.get(verb, ""), 0) * 0.4 if isinstance(it, dict) else 0.0)
            if verb in ("drink", "tea", "brew", "brew_coffee"):
                w += n.body.thirst * 0.7
            elif verb in ("eat", "take_fruit"):
                w += n.body.hunger * 0.8
            elif verb == "clear":
                w = 0.22 + n.tags.get("neat", 0) * 0.4
            elif verb == "pray":
                w *= 0.3 + n.tags.get("pious", 0) * 1.6
            elif verb == "mirror":
                w *= 0.6 + n.tags.get("vain", 0)
            elif verb == "toys":
                w += 0.3
            add(w * 0.62, UseProp, "I'll %s" % {"drink": "have that", "eat": "eat that", "clear": "clear this away"}.get(verb, "do some %s" % u[0] if u[0].endswith("ing") else u[0]), anchor=a)
