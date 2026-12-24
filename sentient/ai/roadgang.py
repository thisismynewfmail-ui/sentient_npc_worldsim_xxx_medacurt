"""Making roads (generation 4, sim/roadworks.py): a town's builders at the head of a lane or a high road.

Whoever is a builder by trade - or willing enough, and near enough to feel the call on the swarm field - walks out to where the way has
got to, takes a place in the line behind its head, and digs, fills and lays it a pace at a time.  Several together get on faster: each
takes the next pace as they finish their own.  What they are about to lay, who is with them and why they came is in the debug overlay
as a builder's plan is (F10: "bld").
"""
import math
import random

from . import actions as A

STROKE = 3.4                         # seconds a pace of the road takes one pair of hands
SAY = {
    "start": ["Right. From here.", "Mind the line - straight on to the peg.", "Who's got the level?", "Another pace, and another."],
    "work": ["This'll see carts by the new year.", "Dig it out - more - that'll do.", "My back.", "Somebody will walk on this and never think of us.", "Stone here!", "It's a good line, this."],
    "bridge": ["Don't look down.", "Hold the plank!", "Deep, that. Deeper than it looks."],
    "far": ["I can't see the town from here any more.", "We'll be sleeping out at this rate."],
    "done": ["That's the last of it.", "Done. Go on - walk on it."],
    "ashen": ["Dig round it. Don't look what it is.", "Bones again. Fill it in.", "There's wire in this ground."],
}


@A.register
class LayWay(A.Action):
    """At the head of a way: dig, fill, lay, a pace on."""
    name = "roadwork"
    label = "making a road"
    group = "work"

    def start(self, n, ctx):
        rw = getattr(ctx.s, "roadworks", None)
        self.w = rw.find(n.town, self.kw.get("way")) if rw is not None else None
        if self.w is None or self.w.get("status") == "done":
            return False
        self.label = ("laying %s" if self.w["kind"] == "lane" else "building the road to %s") % self.w["name"]
        self.laid, self.fails, self.phase, self.t = 0, 0, "go", 0.0
        self.slot = self._slot(n, rw)
        n.d["bld"] = {"proj": self.w["id"], "kind": self.w["kind"], "why": self.kw.get("joined"), "state": "on the way out"}
        ctx.s.npcs.swarm.deposit(n.town, n.pos, "build", 0.4)
        return self._to_head(n, ctx)

    def _slot(self, n, rw):
        g = rw.gang(self.w)
        used = {(self.w.get("slots") or {}).get(k) for k in g if k != n.id}
        s = next((k for k in range(6) if k not in used), 0)
        self.w.setdefault("slots", {})[n.id] = s
        return s

    def _place(self, rw):
        """Where this one stands: behind the head, beside whoever is there already."""
        i, x, z, y, _h = rw.head(self.w)
        c = self.w["c"]
        back = max(0, i - 2 - self.slot // 3 * 2)
        q = c[back]
        a, b_ = c[max(0, back - 1)], c[min(len(c) - 1, back + 1)]
        dx, dz = b_[0] - a[0], b_[1] - a[1]
        side = (0, 1, -1)[self.slot % 3]
        ox, oz = (0, side) if abs(dx) >= abs(dz) else (side, 0)
        if i < 2:                                                 # (nothing laid yet: from the street it leaves)
            q = c[0]
            ox -= (dx > 0) - (dx < 0)
            oz -= (dz > 0) - (dz < 0)
        return (q[0] + ox, (q[2] >> 1) + 1, q[1] + oz)

    def _to_head(self, n, ctx):
        rw = ctx.s.roadworks
        p = self._place(rw)
        st = ctx.stand_near([p[0], p[1], p[2]]) or p
        self.phase = "go"
        ok = self.go(n, ctx, tuple(int(v) for v in st), near=1.4, max_nodes=9000)
        if not ok:
            self.fails += 1
        return ok

    def step(self, n, ctx, dt):
        rw, w = ctx.s.roadworks, self.w
        if w.get("status") == "done":
            if self.laid:
                n.mind.feel("pride", 0.3, None, "we finished %s" % w["name"], None, ctx.now())
                n.mind.remember(ctx.now(), "achievement", "I helped to make %s" % w["name"], None, None, 0.6, 0.6)
                if random.random() < 0.6:
                    ctx.say(n, random.choice(SAY["done"]))
            return "done"
        w.setdefault("gang", {})[n.id] = ctx.now() + 8.0
        d = n.d.setdefault("bld", {})
        i, x, z, y, h = rw.head(w)
        self.t += dt
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "stuck":
                self.fails += 1
                if self.fails > 3 or not self._to_head(n, ctx):
                    return "fail"
                return "run"
            if r == "arrived":
                self.phase, self.t = "work", 0.0
                n.held = "iron_shovel" if self.slot % 2 == 0 else "iron_pickaxe"
                if random.random() < 0.3:
                    ctx.say(n, random.choice(SAY["start"]))
            return "run"
        if math.hypot(x + 0.5 - n.pos[0], z + 0.5 - n.pos[2]) > 5.2:
            if not self._to_head(n, ctx):
                return "fail"
            return "run"
        n.vel[0] = n.vel[2] = 0.0
        n.yaw = math.atan2(-(x + 0.5 - n.pos[0]), -(z + 0.5 - n.pos[2]))
        n.look = None
        n.anim = "mine" if self.slot % 2 else "hammer"
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * 0.002)
        d["state"] = "bridging the water" if w["c"][i][3] else "laying"
        skill = 0.7 + 0.6 * float((n.d.get("skills") or {}).get("building", (n.d.get("skills") or {}).get("craft", 0.3)))
        if self.t * skill > STROKE:
            self.t = 0.0
            rw.advance(n.town, w, 1.0)
            self.laid += 1
            ctx.s.npcs.swarm.deposit(n.town, (x, y, z), "build", 0.25)
            ctx.s.app.broadcast({"t": "fx", "kind": "build", "pos": [x + 0.5, y, z + 0.5]})
            if random.random() < 0.1 and not n.speech:
                k = "bridge" if w["c"][i][3] else "ashen" if n.d.get("culture") == "ashen" and random.random() < 0.6 else "far" if math.hypot(x - ctx.s.town_by_id[n.town]["x"], z - ctx.s.town_by_id[n.town]["z"]) > 150 and random.random() < 0.3 else "work"
                ctx.say(n, random.choice(SAY[k]))
            if self.laid >= 24 or n.body.energy < 0.25:
                return "done"
        return "run"

    def stop(self, n, ctx):
        (self.w.get("gang") or {}).pop(n.id, None) if self.w else None
        (self.w.get("slots") or {}).pop(n.id, None) if self.w else None
        n.d.pop("bld", None)
        n.held = None
        super().stop(n, ctx)


def candidate(br, ctx, n, add, sch):
    """Would they go out to the road?  (ai/brain.py, among the work there is.)"""
    rw = getattr(ctx.s, "roadworks", None)
    if rw is None or not rw.enabled or n.age < 16 or n.age > 72 or n.body.health() < 0.5 or n.d.get("exp") or n.d.get("party"):
        return
    trade = n.profession in ("builder", "mason", "carpenter", "laborer")
    sig = 0.0 if trade else ctx.swarm.sense(n.town, n.pos, "build", 40)[0]
    if not trade and sig <= 0.2:
        return
    w = rw.site_for(n)
    if w is None:
        return
    willing = ctx.willing(n, "build")
    from . import buildmind as BM
    n.d["build_signal"] = round(max(sig, n.d.get("build_signal") or 0.0), 3)
    joined = BM.why_joined(n, willing, n.d.get("build_signal", 0.0))
    add(willing * 0.58 + (0.3 if trade and sch["working"] else -0.1 if not sch["working"] else 0.0), LayWay,
        "%s wants making" % w["name"] if w["kind"] == "lane" else "There's a road to be made to %s" % w["name"], way=w["id"], joined=joined)


def view(n, br, ctx):
    """F10, as a builder's plan: the next paces of the way, where they stand, who is with them and why they came."""
    a = br.current if br else None
    if a is None or getattr(a, "name", None) != "roadwork" or not getattr(a, "w", None):
        return None
    w, rw, d = a.w, ctx.s.roadworks, n.d.get("bld") or {}
    i = int(w.get("n", 0))
    name = rw._name_at(w, i)
    nxt = [[c[0], c[2] >> 1, c[1], "bridge deck" if c[3] else name + (" + half step" if c[2] & 1 else "")] for c in w["c"][i:i + 10]]
    crew = []
    for k in rw.gang(w):
        o = ctx.active.get(k)
        if o is not None and k != n.id:
            crew.append([k, o.name.split(" ")[0], round(o.pos[0], 1), round(o.pos[1], 1), round(o.pos[2], 1)])
    mats = [m for _k, m in w["mats"]]
    return {"proj": w["id"], "kind": w["kind"] if w["kind"] == "lane" else "road to " + w["name"], "state": d.get("state"), "next": nxt, "spot": [round(v, 1) for v in n.pos], "depot": None, "crew": crew[:6],
            "why": d.get("why"), "wait": None, "subst": {mats[0]: mats[-1]} if mats[-1] != mats[0] else {}, "done": [i, len(w["c"])], "plan": ("%s: %s" % (w["name"], w.get("why"))) if w.get("why") else w["name"],
            "carry": 0, "scaffold": 0}
