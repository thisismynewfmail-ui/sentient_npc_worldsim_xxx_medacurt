"""What people do with what a great works makes (stations2.py WARES; what each of them does in the world: sim/made.py).  They come in for one as one comes in for a lamp.

  wishes    who would have which of them, and how badly
  Fancy     to the shop's counter, for a face that isn't theirs, a chest to go to work in, an organ for the front room.  What is worn goes on there and then; what
            is furniture goes home under an arm (n.d["putup"])
  PutUp     at home, with it: on the wall where one sees it from the table, in a corner nobody has to climb over - or, a fence with hands, by the front door
"""
import math
import random

from ...ai import actions as A
from ...ai import nav
from ...items import items as I
from ...world import blocks as B, kit as K
from .. import is_android
from . import stations2 as S2
from . import talk2 as T2

SIDES = ((0, -1), (1, 0), (0, 1), (-1, 0))
SIDE_FACE = {0: 2, 2: 3, 3: 4, 1: 5}                 # its front, as the side of the wall it was put to (session.py _kit_stands)
SELLS = ("cashier", "clerk", "merchant", "barkeep", "jeweler", "gunsmith", "banker")


def wishes(n, ctx):
    """[(how much, which)] - what somebody like that would want of what there is."""
    t, job = n.tags, n.profession
    g = lambda *ks: sum(t.get(k, 0.0) for k in ks)                                                                                                       # noqa: E731
    home = (n.d.get("home") or {}).get("key")
    w = {"face": 0.05 + 0.5 * g("menacing") + 0.35 * g("flashy") + 0.3 * g("shy") + 0.25 * g("rebellious"),
         "carapace": (1.5 if job in ("guard", "soldier") else 0.0) + 0.4 * g("martial", "aggressive"),
         "organ": 0.08 + 0.7 * g("musical") + 0.3 * g("pious", "aristocratic"), "quorum": 0.05 + 0.35 * g("curious", "anxious", "bookish"),
         "rail": 0.05 + (0.5 if job in SELLS else 0.0) + 0.4 * g("cautious", "greedy"), "relief": 0.4 + 0.4 * g("elegant", "aristocratic", "creative", "refined"),
         "gait": 1.3 if any(is_android(o) and o.ad.get("own") == n.id and not o.thing for o in ctx.active.values()) else 0.0}
    for k in ("face", "carapace"):
        if (n.outfit or {}).get("face" if k == "face" else "jacket", {}).get("k") == S2.WARES[k][0]:
            w[k] = 0.0
    if not home:
        for k in ("organ", "quorum", "rail", "relief", "gait"):
            w[k] = 0.0
    if (n.d.get("home") or {}).get("unit") is not None:
        w["rail"] = 0.0                                                                     # (the front door is everybody's)
    return sorted(((v * random.uniform(0.6, 1.4), k) for k, v in w.items() if v > 0.0), reverse=True)


def visit(p, T, n, ctx):
    """What they would go in for today, or None: nothing they want that they can pay for."""
    k = T.markup(p)
    for v, key in wishes(n, ctx)[:3]:
        if v > 0.25 and p.wares.get(key, 0) >= S2.WARES[key][1] and T.ware_price(key, k) <= n.wallet:
            return Fancy(works=p.key, what=key)
    return None


def say(ctx, n, key, **kw):
    L = T2.FOLK2.get(key)
    if L:
        ctx.say(n, random.choice(L).format(**kw))


# ================================================================================================ at the counter
from .trade import Trade, _Visit  # noqa: E402


@A.register
class Fancy(_Visit):
    """In for one of the things that are made there."""
    name = "plant_fancy"
    label = "buying something at the works"

    def start(self, n, ctx):
        self.what = self.kw.get("what")
        return self.what in S2.WARES and self.plant(ctx) is not None and self.walk_to(n, ctx, "store", 1.4)

    def step(self, n, ctx, dt):
        p = self.plant(ctx)
        if p is None or not hasattr(p, "wares"):
            return "done"
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "arrived":
                self.phase, self.t = "pick", 0.0
            return "fail" if r == "stuck" else "run"
        T = ctx.s.androids.plants.trade
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        self.look_at(n, Trade.spot(p, "tube"))
        n.anim = "talk" if self.t % 4.0 < 1.8 else "reach" if self.t % 4.0 > 3.0 else "idle"
        name = S2.WARES[self.what][2]
        if self.once("ask", self.t, 0.8):
            say(ctx, n, "w_" + self.what)
        if self.once("clerk", self.t, 4.6):
            L = p.names.get(self.what) or []
            T.ps.staff.at_counter(p, "s_ware", what=name.lower(), who=S2.names_of(L[0].get("who")) if L and L[0].get("who") else "nobody you'd know")
        if self.t < 8.0:
            return "run"
        price = T.ware_price(self.what, T.markup(p))
        it = T.take_ware(p, self.what) if n.wallet >= price else None
        if it is None:
            say(ctx, n, "w_none")
            return "done"
        n.wallet = max(0.0, n.wallet - price)
        if p.entry is not None and p.entry.get("owner"):
            ctx.add_money(p.entry["owner"], price * 0.3)
        T.sold(p, self.what, n)
        now = ctx.now()
        if it["k"].startswith("cloth:"):
            wear(ctx, n, it)
            say(ctx, n, "w_on_" + self.what)
            n.mind.feel("pride" if self.what == "carapace" else "contentment", 0.4, None, "it fits as if I had been measured for it", None, now)
            n.mind.remember(now, "bought", "I bought a %s at the works, that was %s" % (name.lower(), it.get("who") or "somebody"), None, [round(v) for v in n.pos], 0.3, 0.5, tags=["android", "shopping"])
        elif n.inv.add(it) is None:
            n.held = it["k"]
            n.d["putup"] = {"k": it["k"], "t": round(now, 1)}
            say(ctx, n, "w_took", who=it.get("who") or "it")
        return "done"


def wear(ctx, n, it):
    """On it goes, and it is one of their things from now on: with what they wear to work, if that is what it is for."""
    wd = n.d.setdefault("wardrobe", {})
    for k in ("work", "casual") if it["k"] != "cloth:carapace" or n.profession in ("guard", "soldier") else ("casual",):
        if isinstance(wd.get(k), dict):
            wd[k][it["slot"]] = it
    ctx._put_on(n, dict(n.outfit or {}, **{it["slot"]: it}))
    n.d["app_v"] = n.d.get("app_v", 0) + 1
    ctx.s.app.broadcast({"t": "npc_look", "id": n.id, "app": n.appearance()})


# ================================================================================================ at home
def floor_of(world, start, most=260):
    """The cells one gets about on from here without opening a door: {cell}, and the doors met on the way."""
    seen, doors, dq = {start}, set(), [start]
    while dq and len(seen) < most:
        nxt = []
        for x, y, z in dq:
            for dx, dz in SIDES:
                c = (x + dx, y, z + dz)
                if c in seen:
                    continue
                b_ = world.get(*c)
                if b_ and B.SHAPE[b_] == "door":
                    doors.add(c)
                    continue
                ok = nav.node_ok(world, *c)
                if ok and ok[1] >= nav.STAND_H and max(abs(c[0] - start[0]), abs(c[2] - start[2])) < 12:
                    seen.add(c)
                    nxt.append(c)
        dq = nxt
    return seen, doors


def wall(world, x, y, z):
    b_ = world.get(x, y, z)
    return bool(b_) and B.SOLID[b_] and B.OPAQUE[b_] and B.SHAPE[b_] == "cube"


def corner(world, start, kind, taken=(), rng=random):
    """Where a piece could stand, or hang, in the rooms round here: (cell, its front, where one stands to put it there), or None."""
    F, doors = floor_of(world, start)
    near = {(d[0] + a, d[2] + b_) for d in doors for a in (-1, 0, 1) for b_ in (-1, 0, 1)}
    hung = K.BY_KIND[kind]["mount"] == "wall"
    best = None
    for c in F:
        x, y, z = c
        if (x, z) in near or c in taken or c == start:
            continue
        S = [f for f, (dx, dz) in enumerate(SIDES) if wall(world, x + dx, y, z + dz) and wall(world, x + dx, y + 1, z + dz)]
        if not S:
            continue
        if hung:
            if world.get(x, y + 1, z) or any(world.get(x + dx, y + 1, z + dz) and B.BLOCKS[world.get(x + dx, y + 1, z + dz)].get("kit") for dx, dz in SIDES):
                continue
            f = rng.choice(S)
            v = 1.0 + rng.random() * 2.0
            got = ((x, y + 1, z), (f + 2) & 3, c)
        else:
            if world.get(x, y, z) or world.get(x, y + 1, z):
                continue
            f = S[0]
            g = (x - SIDES[f][0], y, z - SIDES[f][1])
            if g not in F or len(S) < 2 and rng.random() < 0.5:
                continue
            v = len(S) * 1.5 + rng.random() - 0.04 * math.dist(c, start)
            got = (c, (f + 2) & 3, g)
        if best is None or v > best[0]:
            if not hung and not _open_without(F, c):
                continue
            best = (v, got)
    return best[1] if best else None


def _open_without(F, c):
    """Can one still get everywhere with something standing on that cell?"""
    G = F - {c}
    if not G:
        return False
    s = next(iter(G))
    seen, dq = {s}, [s]
    while dq:
        x, y, z = dq.pop()
        for dx, dz in SIDES:
            q = (x + dx, y, z + dz)
            if q in G and q not in seen:
                seen.add(q)
                dq.append(q)
    return len(seen) == len(G)


def beside_door(ctx, e):
    """Two places against the front of a house, one either side of its door: [(cell, front, where one stands)]."""
    a = next((q for q in e.get("anchors") or () if q["k"] == "door" and q.get("main") and q.get("o")), None)
    if a is None:
        return []
    w, o, d = ctx.world, [int(v) for v in a["o"]], [int(v) for v in a["p"]]
    dx, dz = o[0] - d[0], o[2] - d[2]
    f = max(range(4), key=lambda q: SIDES[q][0] * dx + SIDES[q][1] * dz)
    out = []
    for s in (-1, 1):
        x, z = o[0] + SIDES[(f + 1) & 3][0] * s, o[2] + SIDES[(f + 1) & 3][1] * s
        c = nav.nearest_standable(w, x, o[1], z, 0) or (x, o[1], z)
        if c[0] == x and c[2] == z and abs(c[1] - o[1]) <= 1 and not w.get(*c) and nav.node_ok(w, *c) and wall(w, x - SIDES[f][0], c[1], z - SIDES[f][1]):
            out.append((c, f, tuple(o)))
    return out


@A.register
class PutUp(A.Action):
    """Home, and it has to go somewhere."""
    name = "put_up"
    label = "finding a place for something"
    group = "home"
    interruptible = True

    def start(self, n, ctx):
        self.item = (n.d.get("putup") or {}).get("k")
        i = self.slot(n)
        e = ctx.s.townreg.building_at(int(n.pos[0]), int(n.pos[2]))
        if i is None or e is None:
            n.d.pop("putup", None)
            return False
        self.kind = B.BLOCKS[I.get(self.item)["block"]].get("kit")
        here = nav.nearest_standable(ctx.world, int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])), 1)
        if self.kind == "grasp_rail":
            self.at = beside_door(ctx, e)
        else:
            taken = {tuple(int(v) for v in a["s"]) for a in e.get("anchors") or () if a.get("s")}
            q = corner(ctx.world, here, self.kind, taken) if here else None
            if q is None:                                                                  # (not up here: by the front door, then)
                door = next((a for a in e.get("anchors") or () if a["k"] == "door" and a.get("main") and a.get("i")), None)
                q = corner(ctx.world, tuple(int(v) for v in door["i"]), self.kind, taken) if door else None
            self.at = [q] if q else []
        if not self.at:
            say(ctx, n, "w_nowhere")
            n.d.pop("putup", None)
            n.held = None
            return False
        return self.next(n, ctx)

    def slot(self, n):
        return next((i for i, it in enumerate(n.inv.slots) if it and it["k"] == self.item), None)

    def next(self, n, ctx):
        self.cell, self.front, self.stand = self.at.pop(0)
        self.phase, self.t, self.tries = "go", 0.0, 0
        n.held = self.item
        return self.go(n, ctx, self.stand, near=0.6, max_nodes=2500)

    def step(self, n, ctx, dt):
        if self.phase == "go":
            r = self.move(n, ctx, dt)
            n.anim = "walk" if self.mover is not None else "idle"
            if r == "arrived":
                self.phase, self.t = "up", 0.0
            return "fail" if r == "stuck" else "run"
        self.t += dt
        n.vel[0] = n.vel[2] = 0.0
        c = self.cell
        n.look = ("pos", [c[0] + 0.5, c[1] + 0.6, c[2] + 0.5])
        n.yaw = math.atan2(-(c[0] + 0.5 - n.pos[0]), -(c[2] + 0.5 - n.pos[2])) if (c[0], c[2]) != (self.stand[0], self.stand[2]) else {0: math.pi, 1: math.pi / 2, 2: 0.0, 3: -math.pi / 2}[self.front]
        n.anim = "hammer" if K.BY_KIND[self.kind]["mount"] == "wall" and self.t > 1.6 else "reach"
        if n.anim == "hammer" and int(self.t * 2.0) != int((self.t - dt) * 2.0):
            ctx.hear_noise(n.pos, 0.35, "work", n.id)
        if self.t < 4.2:
            return "run"
        i = self.slot(n)
        if i is None:
            return "done"
        it = n.inv.slots[i]
        yaw = {0: math.pi, 1: math.pi / 2, 2: 0.0, 3: -math.pi / 2}[self.front]             # (session.place_block turns a piece's front to whoever sets it down)
        ok = ctx.s.place_block(c[0], c[1], c[2], I.get(self.item)["block"], dict(it), yaw, SIDE_FACE[self.front] if K.BY_KIND[self.kind]["mount"] == "wall" else 1, actor=("npc", n.id))
        if not ok and self.tries < 4:                                                       # (they are standing in its place, or somebody is)
            self.tries, self.t = self.tries + 1, 3.3
            dx, dz = n.pos[0] - c[0] - 0.5, n.pos[2] - c[2] - 0.5
            q = max(0.2, math.hypot(dx, dz))
            to = [n.pos[0] + dx / q * 0.3, n.pos[1], n.pos[2] + dz / q * 0.3]
            if not nav.embedded(ctx.world, to):
                n.pos[0], n.pos[2] = to[0], to[2]
            return "run"
        if ok:
            n.inv.take_slot(i, 1)
            who = it.get("who")
            say(ctx, n, "w_up_" + ("wall" if self.kind == "relief" else "rail" if self.kind == "grasp_rail" else "organ" if self.kind == "throat_organ" else "any"), who=(who or "it").split(",")[0].split(" and ")[0])
            n.mind.feel("contentment", 0.35, None, "it looks as if it had always been there", None, ctx.now())
            n.mind.needs["beauty"] = min(1.0, n.mind.needs.get("beauty", 0.5) + 0.2)
        if self.slot(n) is not None and self.at and ok:
            return "run" if self.next(n, ctx) else "done"
        n.held = None
        n.d.pop("putup", None)
        return "done"

    def stop(self, n, ctx):
        n.held = None
        super().stop(n, ctx)


def home_with_it(ctx):
    """Whoever is at home with something of ours under their arm puts it up (sim/made.py, once a second)."""
    for n in ctx.active.values():
        q = n.d.get("putup")
        if not q or not n.alive or n.sleeping or n.body.unconscious or getattr(n, "combat", None):
            continue
        e = ctx.s.townreg.building_at(int(n.pos[0]), int(n.pos[2]))
        br = ctx.brains.get(n.id)
        cur = getattr(br, "current", None)
        if e is None or e["key"] != (n.d.get("home") or {}).get("key") or br is None or isinstance(cur, PutUp) or cur is not None and (not getattr(cur, "interruptible", True) or cur.group in ("combat", "body", "sleep")):
            continue
        br.switch(PutUp(), ctx)
        return


__all__ = ["Fancy", "PutUp", "wishes", "visit", "home_with_it"]
