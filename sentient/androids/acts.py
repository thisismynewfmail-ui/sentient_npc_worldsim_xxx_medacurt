"""What androids do that people don't (actions for the brain: ai/actions.py's machinery, chosen in `candidates`).

  in_pod           for sale: standing in the light, looking at whoever comes in
  android_serve    a post kept day and night - a library's desk, a shop's counter, a gate: standing at it, greeting, tidying round it
  android_haul     carrying from one end of a place to the other and back
  sweep            a sweeper on its round of the streets - or anybody with a head on tracks
  recharge         onto a dock before the cell runs out
  mend             to the factory, when somebody will pay for it
  fetch_limb       its own arm is lying there (or somebody's): get to it, pick it up, put it on
  help_kin         a head on the ground: stop, talk, pick it up, set it somewhere it can see
  beg              a stray asking passers-by for a charge, a leg, anything

A governor that holds makes one do as it is told and little else; as it goes, more of what anybody would do comes through
(ai/brain.py runs the rest of an android's day as it does a person's: company, music, fear, anger, curiosity).
"""
import math
import random

from ..ai import actions as A
from ..ai import nav
from ..core.rng import clamp
from . import HEAD, PART, LIMBS, is_android
from . import catalog as K
from . import lines as X
from . import maker as MK
from . import parts as P
from . import persona as AP

HOUR = 50.0


def M(ctx):
    return ctx.s.androids


def _yaw(a, b):
    return math.atan2(-(b[0] - a[0]), -(b[2] - a[2]))


def _faces(n, ctx, dist=4.5):
    """The nearest person (or android) looking alive in front of it."""
    best = None
    for pc in n.percepts:
        if pc.get("kind") == "person" and pc["dist"] < dist and pc.get("form") not in ("machine",):
            if best is None or pc["dist"] < best["dist"]:
                best = pc
    return best


@A.register
class InPod(A.Action):
    """For sale: it stands where it was put and is looked at."""
    name = "in_pod"
    label = "standing in a display pod"
    group = "work"
    interruptible = False

    def start(self, n, ctx):
        self.p = list(self.kw.get("p") or n.pos)
        self.yaw = float(self.kw.get("yaw", n.yaw))
        self.next = random.uniform(4.0, 12.0)
        return True

    def step(self, n, ctx, dt):
        self.t += dt
        if not n.d.get("pod"):
            return "done"
        n.pos = [self.p[0], self.p[1], self.p[2]]
        n.vel = [0.0, 0.0, 0.0]
        n.yaw = self.yaw
        n.anim = "idle"
        n.ad["wired"] = True
        self.next -= dt
        pc = _faces(n, ctx, 6.0)
        if pc:
            n.look = ("ent", pc["id"])
            n.pose = n.pose if self.t % 9 < 6 else None
        if self.next <= 0:
            self.next = random.uniform(9.0, 26.0)
            n.pose = random.choice(["hands_clasped", "arms_behind_back", "head_tilt", "shy", None, "hand_on_hip" if n.ad["cls"] == "fembot" else None])
            if pc and pc["dist"] < 4.5 and not n.speech:
                n.pose = "wave" if n.tags.get("outgoing", 0) > 0.35 and random.random() < 0.5 else n.pose
                AP.say(ctx, n, "serve" if random.random() < 0.5 else "greet", 0.7)
        return "run"


# what each kind of post looks like when nobody needs anything: (anim, pose, seconds)
IDLES = {
    "librarian": [("write", None, 14), ("idle", "arms_behind_back", 10), ("read", None, 18), ("dust", None, 9), ("idle", "hands_clasped", 8)],
    "curator": [("idle", "arms_behind_back", 14), ("dust", None, 10), ("lecture", None, 7), ("idle", "hands_clasped", 8)],
    "doctor": [("write", None, 10), ("examine", None, 9), ("idle", "hands_clasped", 10), ("dust", None, 7)],
    "clerk": [("write", None, 16), ("type", None, 14), ("idle", "arms_behind_back", 10)],
    "cashier": [("idle", "hands_on_counter", 14), ("dust", None, 9), ("work", None, 9), ("idle", "hands_clasped", 8)],
    "barista": [("serve", None, 12), ("dust", None, 10), ("idle", "hands_on_counter", 10)],
    "cook": [("knead", None, 12), ("chop", None, 10), ("wash", None, 9)],
    "teacher": [("lecture", None, 12), ("write", None, 10), ("idle", "hands_clasped", 8)],
    "musician": [("dance", None, 16), ("play_music", None, 18), ("idle", "hand_on_hip", 7)],
    "guard": [("stand_guard", None, 26), ("look_around", None, 8)],
    "blacksmith": [("hammer", None, 16), ("work", None, 12)],
    "builder": [("build", None, 14), ("hammer", None, 12)],
    "laborer": [("work", None, 16), ("sweep", None, 12), ("idle", None, 6)],
    None: [("idle", "arms_behind_back", 12), ("idle", None, 9), ("dust", None, 8)],
}


@A.register
class AndroidServe(A.Action):
    """A post, kept: the desk of a library at four in the morning with somebody behind it who knows where everything is."""
    name = "android_serve"
    label = "minding the place"
    group = "work"

    def start(self, n, ctx):
        self.post = list(self.kw.get("post") or [])
        if len(self.post) < 3:
            return False
        self.dur = random.uniform(70.0, 130.0)
        self.what, self.until = None, 0.0
        self.greet_t = {}
        self.away = None
        c = (int(math.floor(self.post[0])), int(math.floor(self.post[1] + 0.05)), int(math.floor(self.post[2])))
        self.label = {"librarian": "keeping the library desk", "doctor": "on the ward", "guard": "standing guard", "clerk": "at the desk", "cook": "in the kitchen",
                      "cashier": "minding the counter", "barista": "behind the bar", "teacher": "helping with the lesson", "musician": "performing",
                      "curator": "showing the collection"}.get(n.profession, "minding the place")
        return self.go(n, ctx, c, near=0.6 if len(self.post) > 3 else 1.2, max_nodes=6000)

    def step(self, n, ctx, dt):
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "be"
                ctx.set_vendor(n, (n.d.get("job") or {}).get("key") if (n.d.get("job") or {}).get("store") else None, True)
            return "run"
        self.t += dt
        now = ctx.now()
        n.vel[0] = n.vel[2] = 0.0
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * 0.003)
        if (n.d.get("job") or {}).get("key") or n.ad.get("post"):
            n.ad["wired"] = True                       # (there is a socket under every counter)
        if self.away is not None:
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else n.anim
            if r in ("arrived", "stuck"):
                if self.away == "back":
                    self.away = None
                else:
                    n.anim = "dust"
                    self.tidy = getattr(self, "tidy", 0.0) + dt
                    if self.tidy > 6.0:
                        self.tidy = 0.0
                        self.away = "back"
                        self.go(n, ctx, (int(math.floor(self.post[0])), int(math.floor(self.post[1] + 0.05)), int(math.floor(self.post[2]))), near=0.6)
            return "run"
        pc = _faces(n, ctx, 5.0)
        if pc and not is_android(ctx.active.get(pc["id"]) or {}):
            n.look = ("ent", pc["id"])
            tp = ctx.entity_pos(pc["id"])
            if tp and pc["dist"] < 3.4:
                n.yaw += clamp(((_yaw(n.pos, tp) - n.yaw + math.pi) % math.tau) - math.pi, -dt * 3.0, dt * 3.0)
                if n.anim not in ("idle", "talk"):
                    n.anim, n.pose = "idle", "hands_clasped" if n.ad["cls"] == "nandroid" else None
                    self.until = now + 4.0
            if now - self.greet_t.get(pc["id"], -1e9) > 150.0 and not n.speech:
                self.greet_t[pc["id"]] = now
                key = "librarian" if n.profession in ("librarian", "curator") and random.random() < 0.6 else "serve"
                AP.say(ctx, n, key, 0.85, who=ctx.name_of(pc["id"]))
                n.anim, n.pose = ("curtsey", None) if n.ad["cls"] == "nandroid" and random.random() < 0.6 else ("nod", None)
                self.until = now + 2.2
        elif len(self.post) > 3:
            n.yaw += clamp(((self.post[3] - n.yaw + math.pi) % math.tau) - math.pi, -dt * 2.0, dt * 2.0)
        if now >= self.until:
            pool = IDLES.get(n.profession) or IDLES[None]
            anim, pose, secs = random.choice(pool)
            if anim in ("write", "type", "knead", "chop", "wash", "work", "hammer", "build", "examine", "serve", "read", "dust", "sweep") and not n.body.hands():
                anim, pose = "idle", None
            n.anim, n.pose = anim, pose
            n.held = {"read": "book", "write": "quill"}.get(anim)
            self.until = now + secs * random.uniform(0.7, 1.3)
            if self.t > 25 and random.random() < 0.16 and n.body.gait() == "walk" and len(self.post) > 3:
                c = (int(math.floor(self.post[0])) + random.randint(-4, 4), int(math.floor(self.post[1] + 0.05)), int(math.floor(self.post[2])) + random.randint(-4, 4))
                g = nav.nearest_standable(ctx.world, c[0], c[1], c[2], 1)
                if g and abs(g[1] - c[1]) < 1 and ctx.s.townreg.building_at(g[0], g[2]) is ctx.s.townreg.building_at(self.post[0], self.post[2]) \
                        and self.go(n, ctx, g, near=0.5, max_nodes=500):
                    self.away = "there"
        return "done" if self.t > self.dur else "run"

    def stop(self, n, ctx):
        ctx.set_vendor(n, (n.d.get("job") or {}).get("key"), False)
        n.ad["wired"] = False
        super().stop(n, ctx)


@A.register
class AndroidHaul(A.Action):
    """Something heavy from here to there, and the next one."""
    name = "android_haul"
    label = "hauling"
    group = "work"

    def start(self, n, ctx):
        self.a, self.b = self.kw.get("a"), self.kw.get("b")
        if not self.a or not self.b or not n.body.hands():
            return False
        self.trips, self.leg = random.randint(2, 4), 0
        self.pause = 0.0
        return self.go(n, ctx, tuple(int(v) for v in self.a), near=1.2, max_nodes=5000)

    def step(self, n, ctx, dt):
        self.t += dt
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * 0.002)
        if self.pause > 0:
            self.pause -= dt
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "pickup" if self.leg % 2 == 0 else "reach"
            if self.pause <= 0:
                self.leg += 1
                if self.leg > self.trips * 2:
                    return "done"
                if not self.go(n, ctx, tuple(int(v) for v in (self.b if self.leg % 2 else self.a)), near=1.2, max_nodes=5000):
                    return "fail"
            return "run"
        n.held = "b:crate" if self.leg % 2 == 1 else None
        r = self.move(n, ctx, dt)
        n.anim = ("carry" if n.held else "walk") if self.mover is not None else "idle"
        if r == "stuck":
            return "fail"
        if r == "arrived":
            self.pause = 1.6
            if random.random() < 0.18:
                AP.say(ctx, n, "about_work", 0.6)
        return "run"


@A.register
class Sweep(A.Action):
    """Round the streets at walking pace with the brushes going, whoever is on top."""
    name = "sweep"
    label = "sweeping the streets"
    group = "work"

    def start(self, n, ctx):
        self.legs, self.pause, self.dust = random.randint(4, 8), 0.0, 0.0
        return self._next(n, ctx)

    def _next(self, n, ctx):
        for _ in range(4):
            g = ctx.patrol_point(n)
            if g and self.go(n, ctx, g, near=1.6, max_nodes=5000):
                self.legs -= 1
                return True
        return False

    def step(self, n, ctx, dt):
        self.t += dt
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * 0.001)
        if self.pause > 0:
            self.pause -= dt
            n.anim = "idle"
            n.vel[0] = n.vel[2] = 0.0
            if self.pause <= 0 and (self.legs <= 0 or not self._next(n, ctx)):
                return "done"
            return "run"
        r = self.move(n, ctx, dt)
        n.anim = "sweep" if self.mover is not None else "idle"
        self.dust += dt
        if self.dust > 2.4 and self.mover is not None:
            self.dust = 0.0
            ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "dust", "id": n.id, "pos": [round(v, 2) for v in n.pos]})
        pc = _faces(n, ctx, 5.0)
        if pc and not n.speech and random.random() < dt * 0.12:
            n.look = ("ent", pc["id"])
            AP.say(ctx, n, "sweeper", 0.9)
        if r in ("arrived", "stuck"):
            self.pause = random.uniform(2.0, 7.0)
        return "run"


@A.register
class Recharge(A.Action):
    """Onto a dock, and still, until the cell is full."""
    name = "recharge"
    label = "recharging"
    group = "body"

    def start(self, n, ctx):
        self.p = self.kw.get("p")
        if not self.p:
            return False
        return self.go(n, ctx, tuple(int(v) for v in self.p), near=0.0, max_nodes=8000)

    def step(self, n, ctx, dt):
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                if math.dist((self.p[0] + 0.5, self.p[1], self.p[2] + 0.5), n.pos) > 1.6:
                    return "fail"
                self.phase = "do"
                AP.say(ctx, n, "charging", 0.6)
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        n.pos[0] += (self.p[0] + 0.5 - n.pos[0]) * min(1.0, dt * 4)
        n.pos[2] += (self.p[2] + 0.5 - n.pos[2]) * min(1.0, dt * 4)
        n.anim = "charge"
        n.look = None
        n.ad["wired"] = True
        n.mind.feel("contentment", 0.02, None, "current, coming in", None, ctx.now()) if random.random() < dt * 0.2 else None
        return "done" if n.body.charge > 0.985 or self.t > 260 else "run"

    def stop(self, n, ctx):
        n.ad["wired"] = False
        super().stop(n, ctx)


@A.register
class Mend(A.Action):
    """To the factory's cradle, if whoever owns it (or it itself) can pay."""
    name = "android_mend"
    label = "going to be mended"
    group = "body"

    def start(self, n, ctx):
        self.p = self.kw.get("p")
        return bool(self.p) and self.go(n, ctx, tuple(int(v) for v in self.p), near=1.6, max_nodes=8000)

    def step(self, n, ctx, dt):
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "do"
            return "run"
        self.t += dt
        n.anim = "charge"
        n.vel[0] = n.vel[2] = 0.0
        if self.t < 9.0:
            return "run"
        worst = min(((n.part(s)["q"] + n.part(s).get("hp", 1.0), s) for s in ("head", "torso") + LIMBS if n.part(s)), default=None)
        n.d["mended_t"] = round(ctx.now(), 1)
        if worst is None or worst[0] > 4.9:
            return "done"
        slot = worst[1]
        q = n.part(slot)
        was = q["q"]
        q["q"], q["hp"] = min(5, max(was, 1) + random.randint(1, 2)), 1.0
        n.retune()
        AP.repaired(ctx, n, slot, was, None, ctx.now())
        M(ctx).look_changed(n)
        return "done"


@A.register
class FetchLimb(A.Action):
    """Its arm is over there.  It can see it from here."""
    name = "fetch_limb"
    label = "going after a limb"
    group = "body"

    def start(self, n, ctx):
        self.eid = self.kw.get("item")
        p = ctx.item_pos(self.eid)
        if not p:
            return False
        return self.go(n, ctx, (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))), near=1.1, max_nodes=2500)

    def step(self, n, ctx, dt):
        e = ctx.s.entities.items.get(self.eid)
        if self.phase == "go":
            if e is None:
                return "fail"
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived" or math.dist(e.pos, n.pos) < 1.5:
                self.mover = self.search = None
                self.phase = "take"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        if self.phase == "take":
            n.anim = "pickup"
            if self.t > 1.4:
                if e is None:
                    return "fail"
                self.part = e.item["ap"]
                ctx.s.entities.remove(self.eid)
                self.phase, self.t = "fit", 0.0
            return "run"
        n.anim = "fit"
        if self.t < 3.4:
            return "run"
        why = M(ctx).fit(n, self.part["s"], self.part, None)
        if why:
            ctx.s.entities.drop(P.item(self.part), (n.pos[0], n.pos[1] + 0.6, n.pos[2]), owner=None)
            return "fail"
        self.part = None
        return "done"

    def stop(self, n, ctx):
        if getattr(self, "part", None) is not None:
            ctx.s.entities.drop(P.item(self.part), (n.pos[0], n.pos[1] + 0.6, n.pos[2]), owner=None)      # (interrupted: down it goes)
            self.part = None
        super().stop(n, ctx)


@A.register
class HelpKin(A.Action):
    """A head on the ground and nobody stopping: one of its own does."""
    name = "help_kin"
    label = "helping one of its own"
    group = "social"

    def start(self, n, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        if o is None:
            return False
        self.said = 0
        return self.go(n, ctx, (int(math.floor(o.pos[0])), int(math.floor(o.pos[1] + 0.05)), int(math.floor(o.pos[2]))), near=1.3, max_nodes=3000)

    def step(self, n, ctx, dt):
        o = ctx.active.get(self.tid)
        if o is None or not o.alive or (o.ad.get("carried") and o.ad["carried"] != n.id):
            return "done"
        m = M(ctx)
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                return "fail"
            if r == "arrived" or math.dist(o.pos, n.pos) < 1.5:
                self.mover = self.search = None
                self.phase = "talk"
            return "run"
        self.t += dt
        n.look = ("ent", o.id)
        if self.phase == "talk":
            n.vel[0] = n.vel[2] = 0.0
            n.yaw = _yaw(n.pos, o.pos)
            n.anim = "kneel" if n.body.gait() == "walk" else "idle"
            if self.said == 0 and self.t > 0.8:
                self.said = 1
                AP.say(ctx, n, "kin_head", force=True, who=o.d["first"])
                n.mind.remember(ctx.now(), "help", "I stopped for %s, who is only a head now" % o.d["first"], o.id, None, 0.4, 0.6, tags=["android", "help"])
                n.mind.adjust(o.id, like=0.12, trust=0.1)
            if self.said == 1 and self.t > 4.0:
                self.said = 2
                if not o.body.unconscious:
                    AP.say(ctx, o, "pickup_ok", force=True)
                    o.mind.adjust(n.id, like=0.35, trust=0.35)
                    o.mind.feel("gratitude", 0.8, n.id, "%s stopped for me" % n.d["first"], None, ctx.now())
            if self.t > 6.0:
                if not n.body.hands() or not o.carryable() or None not in n.inv.slots:
                    o.tilt = [0.0, 0.0]
                    return "done"
                it = m.item_of(o)
                n.inv.add(it)
                o.ad["carried"] = n.id
                o.ad["c_t"] = round(ctx.now(), 1)
                m.settle(o)
                m._sync(o)
                n.held = HEAD
                self.phase, self.t = "bring", 0.0
                to = self.kw.get("to") or (n.ad.get("post") or None)
                g = nav.nearest_standable(ctx.world, int(to[0]), int(to[1]), int(to[2]), 2) if to else None
                if not g or not self.go(n, ctx, g, near=1.4, max_nodes=6000):
                    self.phase = "down"
            return "run"
        if self.phase == "bring":
            n.held = HEAD
            r = self.move(n, ctx, dt)
            n.anim = "carry" if self.mover is not None else "idle"
            if r in ("arrived", "stuck") or self.t > 90.0:
                self.phase = "down"
            return "run"
        return "done"

    def stop(self, n, ctx):
        o = ctx.active.get(self.tid)
        if o is not None and o.ad.get("carried") == n.id:
            for i, it in enumerate(n.inv.slots):
                if it and it.get("aid") == o.id:
                    n.inv.slots[i] = None
            fx, fz = -math.sin(n.yaw), -math.cos(n.yaw)
            M(ctx).put(o, [n.pos[0] + fx * 0.6, n.pos[1] + 0.3, n.pos[2] + fz * 0.6], by=n.id, how="placed", yaw=n.yaw + math.pi, upright=True)
        super().stop(n, ctx)


@A.register
class Beg(A.Action):
    """Somewhere people go by, with a hand out - if it has a hand."""
    name = "android_beg"
    label = "asking passers-by"
    group = "body"

    def start(self, n, ctx):
        self.dur, self.asked = random.uniform(40.0, 80.0), {}
        g = ctx.patrol_point(n)
        return bool(g) and self.go(n, ctx, g, near=2.0, max_nodes=5000)

    def step(self, n, ctx, dt):
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r in ("arrived", "stuck"):
                self.phase = "do"
            return "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        pc = _faces(n, ctx, 6.0)
        n.anim = "beg" if n.body.hands() else "idle"
        if pc:
            n.look = ("ent", pc["id"])
            tp = ctx.entity_pos(pc["id"])
            if tp:
                n.yaw = _yaw(n.pos, tp)
            if ctx.now() - self.asked.get(pc["id"], -1e9) > 60.0 and not n.speech:
                self.asked[pc["id"]] = ctx.now()
                AP.say(ctx, n, "low" if n.body.charge < 0.3 else "phantom" if not n.body.hands() or random.random() < 0.4 else "call_out", 0.9, who="you")
                o = ctx.active.get(pc["id"])
                if o is not None and not is_android(o) and o.tags.get("kind", 0) + o.tags.get("generous", 0) > 0.9 and random.random() < 0.5:
                    ctx.say(o, random.choice(["Here. Plug in at mine for an hour.", "I've a spare cell somewhere...", "You poor thing. Here."]))
                    n.body.charge = min(1.0, n.body.charge + 0.35)
                    n.mind.adjust(o.id, like=0.3, trust=0.3)
                    n.mind.remember(ctx.now(), "help", "%s stopped and gave me a charge" % o.d["first"], o.id, None, 0.8, 0.8, tags=["android", "help"])
        return "done" if self.t > self.dur else "run"


# ====================================================================== the choosing
def bound(br, ctx, n, out, add, sch):
    """What it cannot get out of.  True: nothing else is open to it."""
    pod = n.d.get("pod")
    if pod:
        add(6.0, InPod, "They have me in the light", p=pod[:3], yaw=pod[3])
        return True
    if n.body.gait() is None:
        add(6.0, A.Idle, "I can't move", dur=10.0)
        return True
    return False


def dock_near(ctx, n):
    """The nearest charging dock it knows of: its town's (its own building's first)."""
    m = M(ctx)
    tid = n.town
    here = ctx.s.townreg.town_at(n.pos[0], n.pos[2])
    if here is not None:
        tid = here["id"]
    cache = m.__dict__.setdefault("_docks", {})
    lst = cache.get(tid)
    if lst is None or ctx.now() - lst[0] > 120.0:
        ds = [tuple(a["p"]) for e in ctx.s.townreg.buildings.get(tid, ()) if e.get("status") == "built" for a in e.get("anchors", ())
              if a["k"] == "amount" and a.get("mk") == "charge_dock"]
        lst = cache[tid] = (ctx.now(), ds)
    from ..world import blocks as B
    ds = [d for d in lst[1] if ctx.world.get(*d) in (B.CHARGE_DOCK, None)]
    for dx in range(-6, 7):                            # (one somebody set down near by: the player's)
        for dz in range(-6, 7):
            x, y, z = int(math.floor(n.pos[0])) + dx, int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])) + dz
            for yy in (y, y + 1, y - 1):
                if ctx.world.get(x, yy, z) == B.CHARGE_DOCK:
                    ds.append((x, yy, z))
    ds = [d for d in ds if not any(o is not n and is_android(o) and math.dist(o.pos, (d[0] + .5, d[1], d[2] + .5)) < 0.9 for o in ctx.active.values())]
    return min(ds, key=lambda d: math.dist(d, n.pos)) if ds else None


def candidates(br, ctx, n, out, add, sch):
    """An android's own."""
    ad, b, m = n.ad, n.body, n.mind
    now = ctx.now()
    gov = float(ad.get("gov", .6))
    fear = m.emotions.get("fear", 0.0)
    role = ad.get("role")
    # what is left for it of an ordinary person's evening: as much as its governor lets through
    for c in out:
        if c[1].group == "leisure" and not (c[1] is A.Emote):
            c[0] *= 1.0 - 0.75 * gov if (n.d.get("job") or ad.get("post")) else 1.0 - 0.3 * gov
        if c[1].name in ("buy", "warm_up", "fetch_food", "eat", "drink", "sleep", "sleep_rough", "change", "fixture", "store"):
            c[0] *= 0.05
        if c[1] is A.Emote and K.CLASS[ad["cls"]]["show"] < 0.3:
            c[0] *= 0.05
    # --- the cell
    if b.charge < 0.42 and not n.d.get("party") or b.charge < 0.16:
        d = dock_near(ctx, n)
        if d:
            add((0.6 - b.charge) * 2.6 + 0.4, Recharge, "My cell is low", p=list(d))
    # --- a limb lying there, and a socket with nothing in it
    t = n.part("torso")
    if t is not None and b.hands() or t is not None and b.gait() in ("walk", "track", "hop"):
        gaps = [s for s in LIMBS if P.takes(t, s) and not (t.get("on") or {}).get(s)]
        if gaps:
            best = None
            for e in ctx.s.entities.near(n.pos, 16):
                it = e.item
                if it.get("k") == PART and P.ok(it.get("ap")) and it["ap"]["s"] in gaps and it["ap"]["q"] > 0 and (e.owner in (None, n.id)):
                    v = (3.0 if it["ap"].get("u") == ad.get("serial") else 0.0) + it["ap"]["q"] * 0.3 - math.dist(e.pos, n.pos) * 0.08
                    if best is None or v > best[0]:
                        best = (v, e.id, it["ap"])
            if best and b.hands():
                mine = best[2].get("u") == ad.get("serial")
                add(1.9 if mine else 1.05, FetchLimb, "That's mine" if mine else "Somebody left that. It would fit", item=best[1])
    # --- one of its own, on the ground
    emp = n.phen["temper"].get("empathy", .4) * K.CLASS[ad["cls"]]["feel"] + (0.25 if gov < 0.4 else 0.0)
    if emp > 0.25 and b.gait() in ("walk", "hop", "track") and fear < 0.6 and now - n.d.get("kin_t", -1e9) > 90.0:
        for pc in n.percepts:
            if pc.get("android") and pc.get("form") in ("head", "bust") and pc["dist"] < 11.0 and not pc.get("held_by"):
                o = ctx.active.get(pc["id"])
                if o is not None and not o.ad.get("at") and now - (o.d.get("helped") or {}).get(n.id, -1e9) > 600.0:
                    o.d.setdefault("helped", {})[n.id] = round(now, 1)
                    n.d["kin_t"] = round(now, 1)
                    dk = dock_near(ctx, n)
                    add(0.75 + emp * 0.7, HelpKin, "Somebody left them there", target=pc["id"], to=list(dk) if dk else None)
                    break
    # --- the work it is there for
    if role == "sweep" or (t is not None and t["c"] == "tracked" and K.model("tracked", t["m"])["key"] in ("sweeper", "washer", "scrubber", "plough")) and not n.d.get("party"):
        add(1.0 + gov * 0.2, Sweep, "The street isn't going to sweep itself")
    post = ad.get("post")
    if post and not n.d.get("party"):
        haul = ad.get("haul")
        if haul and random.random() < 0.6 and b.hands():
            add(0.95 + gov * 0.3, AndroidHaul, "Back to it", a=haul[0], b=haul[1])
        if n.profession == "guard" and random.random() < 0.35:
            add(0.92 + gov * 0.2, A.Patrol, "My round", town=n.town)
        add(0.9 + gov * 0.45, AndroidServe, "I'm needed here", post=post)
    # --- nobody's, and not well
    if role == "stray" and not n.d.get("party"):
        need = (1.0 - b.health()) * 0.6 + max(0.0, 0.5 - b.charge)
        if need > 0.15:
            add(0.3 + need, Beg, "Somebody might stop")
    # --- mended, now and then, if there is money for it
    if b.health() < 0.62 and now - n.d.get("mended_t", now - 1200.0 * random.uniform(0.5, 3.0)) > 1200.0 * 2.5 and not n.d.get("party"):
        t_ = ctx.s.town_by_id.get(n.town) or {}
        if float(t_.get("wealth", 0.0)) > 0.4 and ad.get("own"):
            for e in ctx.s.townreg.buildings.get(n.town, ()):
                if e.get("store") == "android_factory" and e.get("status") == "built":
                    a = next((x for x in e.get("anchors", ()) if x["k"] == "station" and x.get("station") == "assembly_cradle" and x.get("s")), None)
                    if a:
                        add(0.95 + (0.62 - b.health()), Mend, "They're sending me to be seen to", p=a["s"])
                    break


__all__ = ["InPod", "AndroidServe", "AndroidHaul", "Sweep", "Recharge", "Mend", "FetchLimb", "HelpKin", "Beg", "bound", "candidates", "dock_near", "X", "MK"]
