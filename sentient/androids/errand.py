"""The yard machines at their work: twenty frames, a trade each, and whoever's head has ended up on them.

The yards make them out of what is left over (yard.py: whose).  What one goes about on - three legs and a gallows, eight hands, two backs
that run as tracks, a pair of lungs (catalog.CHASSIS) - is a body like any other, so the trade goes with the body: a nandroid's head put on
the maw eats what is lying in the road, because that is what the shafts under her do; and what she makes of that is hers (station.py
"c:errand:<model>", bond.grudge, errand_lines.py).

Nothing here is a mime.  The gibbet lamp puts real lights where it is dark; the floor behind the scour is clean because the blood is gone from
it, into the tank, and it can tell you whose it was; the courier swallows the thing in your hand and brings it up again in front of somebody by
name, and they have it, and remember whose voice it came in; the bearer closes its ribs round the dead, puts them in the ground and sets a stone
with their name on it; the knacker has the limbs off whatever is lying dark with nobody's name on it, and one of them on the next one who is
short of one; the paviour lays a road from where you said to where you stand.

  JOBS       by model: what it looks for (`find` -> how much it wants doing, and what), how it goes about it (`run`, a generator: duty.Flow),
             and what it can be asked for from its window (`asks`: (key, words))
  Errand     the action: one piece of that work, or what it was asked, or the way to the next street
  Errands    what they do without thinking (a skin over whoever is wet, an eye out in the dark, a floor that comes clean), the window's buttons,
             and the roads people have broken

A town's have the streets for their beat.  One's own does it about the place it was told to keep, or beside whoever it is following.
"""
import math
import random
import re

from ..core import turns as TURNS
from ..ai import actions as A
from ..ai import nav
from ..core import errors
from ..core.rng import clamp
from ..items import items as I
from ..world import blocks as B
from ..world import fauna as FA
from ..world.chunk import H
from . import HEAD, PART, LIMBS, SLOT_NAMES, is_android
from . import bond as BD
from . import catalog as K
from . import duty as DU
from . import parts as P
from . import persona as AP
from . import places as PL
from . import station as ST
from . import yard as YD

Bother = DU.Bother
DAY = 1200.0
WINDS = ("north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west")
LIGHTS = {"torch": "torch", "b:torch": "torch", "b:lantern": "lantern", "b:candle": "candle", "candle": "candle"}
STONES = ("b:cobble_road", "b:cobblestone", "b:stone", "b:gravel", "b:sidewalk", "b:brick_pavers", "b:mossy_cobblestone", "b:stone_bricks")
SOIL = {b["id"] for b in B.BLOCKS if b["mat"] in ("grass", "dirt", "sand", "gravel", "snow") and b["shape"] in ("cube", "farmland") and b["name"] not in ("adobe", "farmland")}
ROAD = {b["id"] for b in B.BLOCKS if "road" in b["tags"] and b["shape"] in ("cube", "farmland")}
PANES = {b["id"] for b in B.BLOCKS if "glass" in b["name"] and b["solid"] and b["shape"] in ("cube", "pane") and b["name"] not in ("glass_furnace", "hollow_glass")}
ORES = {b["id"]: b["label"].lower() for b in B.BLOCKS if b["name"].endswith("_ore")}
WATER = {b["id"] for b in B.BLOCKS if b["shape"] == "liquid" and "water" in b["name"]} | set(B.WATERY)
LAVA = {b["id"] for b in B.BLOCKS if b["shape"] == "liquid" and "lava" in b["name"]}
FARM = ("cow", "sheep", "pig", "goat", "chicken", "horse", "yak", "camel")
LADDER, GRAVE, COBBLE = B.bid("ladder"), B.bid("gravestone"), B.bid("cobble_road")


# ====================================================================== small helpers
def chassis(n):
    """Which of them (twenty, and the twelve of the great works) it goes about on, or None."""
    t = n.part("torso")
    return K.model("errand", t["m"])["key"] if t is not None and t["c"] == "errand" and t["q"] > 0 else None


def flag(n, k, v=1):
    """What the browser is to show of it besides (frames1.js, frames2.js: `sp`)."""
    d = n.__dict__.setdefault("_sp", {})
    if v:
        d[k] = v
    else:
        d.pop(k, None)


def caps(kw):
    out = dict(kw)
    for k, v in kw.items():
        if isinstance(v, str) and v:
            out.setdefault(k[0].upper() + k[1:], v[0].upper() + v[1:])
    return out


def way(a, b):
    """Which way b is from a, in words."""
    return WINDS[int(round(math.atan2(b[0] - a[0], -(b[2] - a[2])) / (math.tau / 8))) % 8]


def many(L):
    L = [x for x in L if x]
    return "" if not L else L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]


def cell(p):
    return int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))


def outdoors(ctx, p):
    return not ctx.s.weather.env_at((p[0] + 0.5, p[1] + 0.1, p[2] + 0.5) if isinstance(p[0], int) else p).get("sheltered")


def stands(w, x, y, z):
    """Can a body stand there, upright?"""
    ok = nav.node_ok(w, x, y, z)
    return bool(ok) and ok[1] >= nav.STAND_H


def ground(w, x, y, z, up=4, down=6):
    """The feet cell of that column nearest to height y, or None."""
    for d in range(0, max(up, down) + 1):
        for yy in ((y + d,) if d == 0 else (y - d, y + d)):
            if y - down <= yy <= y + up and stands(w, x, yy, z):
                return x, yy, z
    return None


def centre(n, ctx):
    """(what its work is round, how far from there it goes)."""
    p = ctx.s.player
    if n.id in p.party:
        return list(p.pos), 9.0
    post = n.ad.get("post")
    if post:
        return list(post[:3]), 15.0
    return list(n.pos), 15.0


def scan(n, ctx, key, c, r, lo, hi, test, every=40.0):
    """The cells round c whose block passes `test`; looked for again every so often (and when it has moved off)."""
    now = ctx.now()
    mem = n.__dict__.setdefault("_scan", {})
    old = mem.get(key)
    if old is not None and now - old[0] < every and math.dist(old[1], c) < r * 0.45:
        return old[2]
    w, out = ctx.world, []
    x0, y0, z0 = cell(c)
    for x in range(x0 - r, x0 + r + 1):
        for z in range(z0 - r, z0 + r + 1):
            for y in range(max(1, y0 + lo), min(H - 2, y0 + hi) + 1):
                v = w.get(x, y, z)
                if v and test(v):
                    out.append((x, y, z))
    mem[key] = (now, list(c), out)
    return out


def last(n, key):
    return n.__dict__.setdefault("_seen_to", {}).get(key, -1e9)


def did(n, key, now):
    d = n.__dict__.setdefault("_seen_to", {})
    d[key] = now
    if len(d) > 90:
        for k in sorted(d, key=d.get)[:30]:
            del d[k]


def people(ctx, pos, r, kids=None, droids=False, awake=True):
    """Whoever is about: [(distance, person)], the nearest first (the player is not one of them)."""
    out = []
    for o in ctx.active.values():
        if not o.alive or (is_android(o) and not droids) or awake and (o.sleeping or o.body.unconscious) or o.d.get("species"):
            continue
        d = math.dist(o.pos, pos)
        if d <= r and (kids is None or kids(o)):
            out.append((d, o))
    out.sort(key=lambda q: q[0])
    return out


def stores(n, ctx, c, r=14):
    """Boxes near there it may open: the player's own, or nobody's in the player's house."""
    p, w, out = ctx.s.player, ctx.world, []
    for q in scan(n, ctx, "stores", c, r, -4, 5, lambda v: B.CONTAINER[v] and not B.IS_STATION[v], 20.0):
        t = w.get_tile(*q) or {}
        e = ctx.s.townreg.building_at(q[0], q[2])
        if t.get("owner") == p.id or t.get("plot") and t["plot"] == p.home or e is not None and e.get("owner") == p.id or t.get("owner") is None and e is None:
            out.append(q)
    return out


def box(ctx, q):
    v = ctx.world.get(*q) or 0
    if not B.CONTAINER[v]:
        return None
    t = ctx.world.get_tile(*q) or {"type": "chest", "inv": [None] * B.CONTAINER[v], "owner": None}
    t.setdefault("inv", [None] * B.CONTAINER[v])
    return t


def put_in(inv, it):
    """Into a box's list of slots, with its like first.  What there was no room for, or None."""
    it, top = dict(it), int((I.get(it["k"]) or {}).get("stack", 64) or 64)
    plain = set(it) <= {"k", "n"}
    if plain:
        for s in inv:
            if s and s["k"] == it["k"] and set(s) <= {"k", "n"} and s["n"] < top:
                m = min(top - s["n"], it["n"])
                s["n"] += m
                it["n"] -= m
                if it["n"] <= 0:
                    return None
    for i, s in enumerate(inv):
        if s is None:
            inv[i] = it
            return None
    return it


def hand_over(n, ctx, keep=lambda it: False):
    """All it has on it, to the player: [the names of it], and whether something fell at their feet."""
    p, out = ctx.s.player, []
    for i, it in enumerate(list(n.inv.slots)):
        if it is None or keep(it):
            continue
        n.inv.slots[i] = None
        out.append(I.name_of(it) if it.get("n", 1) < 2 else "%d %s" % (it["n"], I.name_of(it)))
        left = p.inv.add({k: v for k, v in it.items() if k not in ("pl", "fr")})
        if left is not None:
            ctx.s.entities.drop(left, (p.pos[0], p.pos[1] + 0.9, p.pos[2]), vel=(0.0, 0.4, 0.0), owner=None, delay=0.8)
    n.inv._touch()
    ctx.s.push_inventory()
    return out


# ====================================================================== one piece of work
class _Du:
    """What duty.Chore wants to know of a duty, of an errand."""
    own = False

    def __init__(self, key, label):
        self.key, self.label = key, label


class Job:
    def __init__(self, key, label, asks=(), find=None, run=None, pal=False):
        self.key, self.asks, self.find, self.run, self.pal = key, tuple(asks), find, run, pal
        self.du = _Du("errand:" + key, label)
        self.fns = {}


JOBS = {}


def job(key, label, asks=(), pal=False):
    """asks: what it can be asked for from its window: (key, words[, "now": it answers where it stands])."""
    def put(fn):
        JOBS[key] = Job(key, label, asks, fn, None, pal)
        return fn
    return put


def runs(key, *fns):
    """How it is done (no fns), or how what it was asked is."""
    def put(fn):
        if not fns:
            JOBS[key].run = fn
        for f in fns:
            JOBS[key].fns[f] = fn
        return fn
    return put


@A.register
class Errand(DU.Chore):
    """At it: what it found that wanted doing, what somebody asked it for, or on its way to the next street."""
    name = "errand"
    label = "at its work"
    group = "work"

    def start(self, n, ctx):
        self.n, self.ctx, self.dt, self.m = n, ctx, 0.05, DU.M(ctx)
        now = ctx.now()
        self.pl, self.tg = None, self.kw.get("target") or {}
        self.kind, self.fn = self.kw["kind"], self.kw.get("fn")
        J = JOBS[self.kind]
        self.du = J.du
        self.label = "on its way" if self.fn == "roam" else J.du.label
        self.keen, self.did, self.quiet, self.rest, self.pushed, self.now0, self.back = 0.6, 0, 0.0, 0.0, 0.0, now, False
        self.grudge, self.way = BD.grudge(n, ctx, None, now)
        if self.grudge > 0.0 and not J.key == own_kind(n):
            v = ST.felt(n, "c:errand:" + J.key)[0]
            self.grudge = clamp(self.grudge - v * 0.5 * min(1.0, K.CLASS[n.ad["cls"]]["feel"] + 0.12))
            self.way = "shame" if v < -0.35 else self.way
        self.pace = clamp(0.7 + 0.5 * n.body.health(), 0.45, 1.2) * (BD.pace(n, ctx, self.grudge, None) if self.grudge > 0.05 else 1.0)
        g = _roam(self, self.tg) if self.fn == "roam" else J.fns[self.fn](self, self.tg) if self.fn in J.fns else J.run(self, self.tg)
        self.gen = self._heart(g) if self.grudge > 0.22 and self.fn != "roam" else g
        try:
            next(self.gen)
        except (StopIteration, Bother):
            self._done(now)
            return False
        self.begun = True
        return True

    def _done(self, now):
        a = self.n.ad.get("ask")
        if a and a.get("fn") == self.fn:
            self.n.ad["ask"] = None
        self.over = True
        self.n.next_think = min(getattr(self.n, "next_think", now), now + 0.4)

    def step(self, n, ctx, dt):
        self.t += dt
        self.dt = dt
        now = ctx.now()
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * 0.002)
        a = n.ad.get("ask")
        if a and a["t"] > self.now0 and a["fn"] != self.fn and ctx.engaged.get(n.id, 0) <= now:
            return "done"                                          # (asked for something: that first)
        if self.t > (240.0 if self.fn and self.fn != "roam" else 90.0):
            self._done(now)
            return "done"
        try:
            next(self.gen)
            return "run"
        except StopIteration:
            self._done(now)
            if self.did:
                n.mind.feel("contentment", 0.08, None, "that is done", None, now)
            return "done"
        except Bother:
            self._done(now)
            n.__dict__["_er_rest"] = now + random.uniform(3.0, 8.0)
            return "fail"

    def cut(self, n, ctx, now):
        pass

    def stop(self, n, ctx):
        super().stop(n, ctx)
        n.clinging = False
        flag(n, "cl", 0)
        n.pose = None

    def _stop_short(self, way, g):
        n, t, secs = self.n, 0.0, random.uniform(1.2, 2.8) * (0.5 + g)
        while t < secs:
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "look_down" if way in ("shame", "sulk") else "look_around"
            t += self.dt
            yield
        if random.random() < 0.3 * g:
            self.say("g_" + way, 0.6)

    # ---- the words
    def say(self, key, chance=0.3, **kw):
        n, now = self.n, self.ctx.now()
        if chance < 1.0 and now < getattr(n, "_talk", 0.0):
            return ""
        t = AP.say(self.ctx, n, key, chance, force=chance >= 1.0, **caps(kw))
        if t:
            n._talk = now + random.uniform(14.0, 30.0)
        return t

    def to_owner(self, dist=2.6, secs=30.0):
        """Back to whoever it does this for."""
        return (yield from self.up_to(self.ctx.s.player.id, dist, secs, run=True))


def own_kind(n):
    return K.model("errand", n.ad["mdl"])["key"] if n.ad["cls"] == "errand" else None


def _roam(c, tg):
    """The next street; or, about a place, somewhere else in it."""
    n, ctx = c.n, c.ctx
    at, r = centre(n, ctx)
    for _ in range(5):
        g = None
        if not n.ad.get("post"):
            g = ctx.patrol_point(n)
        if g is None:
            a, d = random.uniform(0, math.tau), random.uniform(3.0, r * 0.7)
            g = nav.nearest_standable(ctx.world, int(at[0] + math.sin(a) * d), int(at[1] + 0.05), int(at[2] + math.cos(a) * d), 2, ground=True)
        if g is None or c.kind in K.BIG and not outdoors(ctx, tuple(int(v) for v in g)):
            continue
        yield from c.walk(g, near=1.5)
        break
    yield from c.act("look_around" if random.random() < 0.4 else "idle", random.uniform(2.0, 6.0))
    if random.random() < 0.3:
        c.say("e_" + c.kind, 0.7)


# ====================================================================== the brain's candidates
def candidates(br, ctx, n, add, now):
    k = chassis(n)
    if k is None or n.d.get("pod") or n.ad.get("role") == "sale":
        return
    J, pal = JOBS[k], n.id in ctx.s.player.party
    a = n.ad.get("ask")
    if a:
        if now - a["t"] < 240.0 and a["fn"] in J.fns:
            return add(3.6, Errand, "They asked me", kind=k, fn=a["fn"], target=a.get("arg") or {})
        n.ad["ask"] = None
    if n.ad.get("rungs"):
        return add(1.6, A.Idle, "Somebody is on me", dur=5.0)          # (it is a ladder: it stands there and is one)
    if now < n.__dict__.get("_er_rest", 0.0):
        return
    try:
        got = J.find(n, ctx, *centre(n, ctx), now)
    except Exception:
        errors.report("a yard machine looking for its work: %s" % k, who=n.id)
        got = None
    if got:
        need, tg = got
        if pal and not J.pal and (tg.get("p") and math.dist(tg["p"], ctx.s.player.pos) > 11.0 or not DU._idle_beside(n, ctx, now)):
            return
        add(0.5 + 0.8 * need + (0.42 if pal and J.pal else 0.25 if pal else 0.0), Errand, J.du.label.capitalize(), kind=k, target=tg)
    elif not pal:
        add(0.62, Errand, "On to the next", kind=k, fn="roam")


def instead(n, act, ctx):
    """Something to be fought, and it has a trap for a mouth and no hands: it goes about that its own way."""
    if act is None or act.name not in ("fight", "attack") or not is_android(n):
        return act
    k = chassis(n)
    who = act.kw.get("target") or act.kw.get("foe") or act.kw.get("who")
    if k == "gullet" and who is not None and ctx.s.creatures.get(who) is not None:
        return Errand(kind="gullet", target={"c": who, "p": list(ctx.s.creatures.get(who).pos)})
    return act


def about(c, tg):
    """Where it is wanted: where whoever asked was standing, or what its work is round."""
    return list(tg["at"]) if tg.get("at") else centre(c.n, c.ctx)[0]


# ====================================================================== 1. the gibbet lamp
@job("gibbet", "seeing to the lamps", (("light", "Put a light wherever it is dark round here"),))
def _f_gibbet(n, ctx, c, r, now):
    L = scan(n, ctx, "lamps", c, 13, -3, 8, lambda v: PL.KIND[v] == "lamp", 60.0)
    L = [q for q in L if now - last(n, q) > 260.0]
    if not L:
        return None
    q = min(L, key=lambda q: math.dist(q, n.pos))
    return (0.8 if ctx.s.clock.daylight() < 0.4 else 0.5), {"p": list(q)}


@runs("gibbet")
def _r_gibbet(c, tg):
    q = tuple(tg["p"])
    g = ground(c.ctx.world, q[0], int(c.n.pos[1] + 0.05), q[2]) or nav.nearest_standable(c.ctx.world, q[0], int(c.n.pos[1] + 0.05), q[2], 3)
    did(c.n, q, c.ctx.now())
    if g is None:
        raise Bother("no way under it")
    yield from c.walk(g, near=1.7)
    c.say("e_gibbet", 0.3)
    yield from c.act("reach_up", 2.8, at=q)
    c.fx("glint", q)
    c.did += 1


@runs("gibbet", "light")
def _light(c, tg):
    """Real ones, where it is really dark: out of the hands round its mast, a few paces apart."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    x0, y0, z0 = cell(about(c, tg))
    lamps = [(q, B.LIGHT[w.get(*q)] / 15.0) for q in ((x, y, z) for x in range(x0 - 18, x0 + 19) for z in range(z0 - 18, z0 + 19) for y in range(max(1, y0 - 4), y0 + 8)) if w.get(*q) and B.LIGHT[w.get(*q)] > 3]
    lit = lambda g: max((v * (1.0 - math.dist(g, q) / 9.0) for q, v in lamps), default=0.0)
    spots = []
    for dx in range(-11, 12, 2):
        for dz in range(-11, 12, 2):
            g = ground(w, x0 + dx, y0, z0 + dz, 3, 4)
            if g is not None and not w.get(*g) and lit(g) < 0.3:
                spots.append(g)
    if not spots:
        return c.say("e_alllit", 1.0)
    k = 0
    while spots and k < 14:
        i = next((i for i, it in enumerate(n.inv.slots) if it and it["k"] in LIGHTS), None)
        if i is None:
            c.say("e_nolight" if not k else "e_lit", 1.0, n=k)
            return
        g = min(spots, key=lambda q: math.dist(q, n.pos))
        spots.remove(g)
        if lit(g) >= 0.3 or w.get(*g):
            continue
        try:
            yield from c.walk(g, near=2.0)
        except Bother:
            continue
        yield from c.act("reach", 1.1, at=g)
        bid = B.bid(LIGHTS[n.inv.slots[i]["k"]] if n.inv.slots[i] else "torch")
        if n.inv.slots[i] and ctx.s.place_block(g[0], g[1], g[2], bid, None, n.yaw, 1, actor=("npc", n.id)):
            n.inv.take_slot(i, 1)
            lamps.append((g, B.LIGHT[bid] / 15.0))
            k += 1
            c.did += 1
            c.fx("glint", g)
    if k:
        c.say("e_lit", 1.0, n=k)
        n.mind.feel("pride", 0.3, None, "I put the dark out", None, ctx.now())


# ====================================================================== 2. the glazier
def _window(w, q):
    """Which side of a pane is the street, and where one would start up the wall to it: (dx, dz, the foot of the wall), or None."""
    x, y, z = q
    for dx, dz in B.DIRS:
        if w.get(x + dx, y, z + dz) or w.get(x - dx, y, z - dz) in PANES:
            continue
        for yy in range(y, y - 9, -1):
            v = w.get(x + dx, yy, z + dz)
            if v and not B.REPLACEABLE[v]:
                break
            if stands(w, x + dx, yy, z + dz):
                return dx, dz, (x + dx, yy, z + dz)
    return None


@job("glazier", "washing windows", (("panes", "Do the windows here"), ("saw", "What have you seen through them?", "now")))
def _f_glazier(n, ctx, c, r, now):
    L = scan(n, ctx, "panes", c, 12, -1, 9, lambda v: v in PANES, 90.0)
    random.shuffle(L)
    for q in L[:26]:
        if now - last(n, q) < 420.0:
            continue
        g = _window(ctx.world, q)
        if g is not None and outdoors(ctx, g[2]):
            return 0.55, {"p": list(q), "g": g}
        did(n, q, now - 200.0)
    return None


@runs("glazier")
def _r_glazier(c, tg):
    """Up the wall on its hands, a pass with the blade, a look in while it is there, and down again."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    x, y, z = tg["p"]
    dx, dz, foot = tg["g"]
    did(n, (x, y, z), ctx.now())
    yield from c.walk(foot)
    y0, top = n.pos[1], y - 0.25
    want = math.atan2(dx, dz)
    try:
        if top > y0 + 0.6:
            for _ in range(12):
                n.yaw += clamp(((want - n.yaw + math.pi) % math.tau) - math.pi, -0.3, 0.3)
                n.anim = "idle"
                yield
            n.clinging = True
            flag(n, "cl")
            while n.pos[1] < top:
                n.pos[1] = min(top, n.pos[1] + 1.25 * c.pace * c.dt)
                n.vel, n.anim = [0.0, 0.0, 0.0], "walk"
                n.__dict__["_climb_v"] = 1.25
                yield
            n.__dict__["_climb_v"] = 0.0
        c.say("e_glazier", 0.35)
        c.fx("squeak", (x, y, z))
        yield from c.act("wipe", 3.4, at=(x, y, z))
        c.did += 1
        for o in ctx.s.stains.near((x + dx * 0.6 + 0.5, y, z + dz * 0.6 + 0.5), 1.8):
            ctx.s.stains.wash(o.id, 0.9)
        _peep(n, ctx, (x, y, z), (-dx, -dz))
        while n.clinging and n.pos[1] > y0 + 0.02:
            n.pos[1] = max(y0, n.pos[1] - 1.5 * c.pace * c.dt)
            n.vel, n.anim = [0.0, 0.0, 0.0], "walk"
            yield
    finally:
        n.clinging = False
        flag(n, "cl", 0)


@runs("glazier", "panes")
def _panes(c, tg):
    n, ctx = c.n, c.ctx
    k = 0
    for _ in range(7):
        n.__dict__.get("_scan", {}).pop("panes", None) if not k else None
        got = _f_glazier(n, ctx, about(c, tg), 15.0, ctx.now())
        if got is None:
            break
        try:
            yield from _r_glazier(c, got[1])
            k += 1
        except Bother:
            continue
    if not k:
        c.say("e_saw_none", 1.0)


def _peep(n, ctx, q, d):
    """What there is to see through a clean window.  (A drawn curtain it leaves drawn.)"""
    now, e = ctx.now(), ctx.s.townreg.building_at(q[0] + d[0] * 2, q[2] + d[1] * 2)
    if e is None:
        return
    for _, o in people(ctx, (q[0] + 0.5 + d[0] * 3.5, q[1] - 0.6, q[2] + 0.5 + d[1] * 3.5), 6.5, awake=False):
        br = ctx.brains.get(o.id)
        a = br.current if br is not None else None
        if a is not None and a.group in ("intimate", "romance", "hygiene") or o.modesty_exposure() > 0.25:
            continue
        L = n.ad.setdefault("saw", [])
        what = "fast asleep" if o.sleeping else "crying" if o.mind.emotions.get("sadness", 0) + o.mind.emotions.get("grief", 0) > 0.7 else str(o.d.get("activity") or "doing nothing at all")
        L.append([round(now, 1), o.id, what, (e.get("name") or str(e.get("label") or e.get("kind") or "a house")).replace("_", " ")])
        del L[:-10]
        n.mind.remember(now, "saw", "through the window at %s: %s, %s" % (L[-1][3], o.d["first"], what), o.id, [round(v) for v in n.pos], 0.05, 0.25, tags=["android", "gossip"])
        return


# ====================================================================== 3. the scour
@job("scour", "washing down", (("mop", "Wash the floor round here"),))
def _f_scour(n, ctx, c, r, now):
    for _, o in people(ctx, n.pos, 14.0, droids=True, awake=False):
        if o.d.get("fire"):
            return 1.3, {"p": list(o.pos), "burn": o.id}
    L = [o for o in ctx.s.stains.near(c, r) if o.w < 0.85 and now - last(n, "s%d" % o.id) > 30.0]
    if L:
        o = min(L, key=lambda o: math.dist((o.x, o.y, o.z), n.pos))
        return 0.85, {"p": [o.x, o.y, o.z], "s": o.id}
    return None


@runs("scour")
def _r_scour(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("burn"):
        if (yield from c.up_to(tg["burn"], 2.2, 14.0, run=True)):
            from ..sim import struck as SK
            o = ctx.active.get(tg["burn"])
            if o is not None and o.d.get("fire"):
                SK.put_out(o)
                o.body.wet = max(o.body.wet, 0.8)
                c.fx("wet")
                c.say("e_doused", 1.0)
                o.mind.feel("gratitude", 0.8, n.id, "%s put me out" % n.d["first"], None, ctx.now())
                o.mind.adjust(n.id, like=0.3, trust=0.2)
                yield from c.act("mop", 1.4, at=o.pos)
        return
    did(n, "s%d" % tg["s"], ctx.now())
    yield from c.walk(cell(tg["p"]), near=1.1)
    yield from _scrub(c, tg["p"])


def _scrub(c, p, r=1.8):
    n, ctx = c.n, c.ctx
    yield from c.act("mop", 2.3, at=p)
    L = ctx.s.stains.near(p, r)
    who = next((o.by for o in L if o.by and o.by not in (n.id, ctx.s.player.id) and o.by in ctx.index and o.c != _coolant()), None)
    for o in L:
        ctx.s.stains.wash(o.id, 1.0)
    if L:
        c.did += 1
        c.fx("wet", p)
        if who and ctx.now() - last(n, "blood" + who) > 400.0:
            did(n, "blood" + who, ctx.now())
            n.mind.remember(ctx.now(), "work", "I had %s up off the ground and into the tank" % ctx.name_of(who), who, [round(v) for v in p], -0.15, 0.35, tags=["android", "work"])
            c.say("e_blood", 1.0, who=ctx.name_of(who))
        else:
            c.say("e_scour", 0.3)


def _coolant():
    from ..sim import stains as SN
    return SN.COOLANT


@runs("scour", "mop")
def _mop(c, tg):
    n, ctx = c.n, c.ctx
    at = about(c, tg)
    for _ in range(30):
        L = [o for o in ctx.s.stains.near(at, 13.0) if o.w < 0.97]
        if not L:
            break
        o = min(L, key=lambda o: math.dist((o.x, o.y, o.z), n.pos))
        p = [o.x, o.y, o.z]
        try:
            yield from c.walk(cell(p), near=1.1)
        except Bother:
            ctx.s.stains.wash(o.id, 1.0)
            continue
        yield from _scrub(c, p)
    if not c.did:
        yield from c.act("mop", 3.0)
        c.say("e_scour", 1.0)


# ====================================================================== 4. the feeder
@job("feeder", "taking the broth round", (("pour", "Give me a cup of that"),), pal=True)
def _f_feeder(n, ctx, c, r, now):
    ad = n.ad
    if ad.get("tea", 12) <= 0:
        L = scan(n, ctx, "water", c, 14, -3, 2, lambda v: v in WATER or B.FURNITURE[v] in ("water_source", "sink", "trough"), 60.0)
        return (0.95, {"p": list(min(L, key=lambda q: math.dist(q, n.pos))), "fill": 1}) if L else None
    p, best = ctx.s.player, None
    if p.body.alive and math.dist(p.pos, n.pos) < 13.0 and now - last(n, p.id) > 200.0 and not p.sleeping:
        k = max(p.body.thirst - 0.3, (getattr(p.body, "cold_stress", 0.0) or 0.0) * 0.9 - 0.1)
        if k > 0.1:
            best = (k + 0.25, p.id, list(p.pos))
    for d, o in people(ctx, n.pos, 13.0, droids=True):
        if now - last(n, o.id) < 520.0 or o.combat or o is n or not is_android(o) and o.age < 4:
            continue
        if is_android(o):                                         # (it has a line for them as well: what goes in at the neck is another colour)
            k = 0.72 - float(getattr(o.body, "coolant", 1.0)) - d * 0.015
            if k > 0.14 and (best is None or k > best[0]):
                best = (k, o.id, list(o.pos))
            continue
        e = o.mind.emotions
        k = max(o.body.thirst - 0.25, getattr(o.body, "cold_stress", 0.0) * 0.8, e.get("sadness", 0.0) * 0.8, e.get("loneliness", 0.0) * 0.8, 0.5 - o.mind.needs.get("social", 0.6)) + 0.12 - d * 0.015
        if k > 0.14 and (best is None or k > best[0]):
            best = (k, o.id, list(o.pos))
    return (min(1.0, 0.45 + best[0] * 0.7), {"p": best[2], "who": best[1]}) if best else None


@runs("feeder")
def _r_feeder(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("fill"):
        q = tuple(int(v) for v in tg["p"])
        g = nav.nearest_standable(ctx.world, q[0], q[1], q[2], 2)
        if g is None:
            raise Bother("no way to the water")
        c.say("e_dry", 0.7)
        yield from c.walk(g, near=1.4)
        yield from c.act("work", 4.0, at=q)
        c.fx("pour")
        n.ad["tea"] = 12
        return
    if not (yield from c.up_to(tg["who"], 2.1, 16.0)):
        did(n, tg["who"], ctx.now() - 400.0)
        return
    yield from _pour(c, tg["who"])


def _pour(c, who):
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    now = ctx.now()
    did(n, who, now)
    if n.ad.get("tea", 12) <= 0:
        return c.say("e_dry", 1.0)
    pos = ctx.entity_pos(who)
    c.say("e_broth" if random.random() < 0.7 or who == p.id else "e_feeder", 1.0)
    c.fx("pour")
    yield from c.act("pour", 2.2, at=pos)
    if math.dist(ctx.entity_pos(who) or (0, -99, 0), n.pos) > 3.6:
        return
    n.ad["tea"] = n.ad.get("tea", 12) - 1
    c.did += 1
    b = p.body if who == p.id else ctx.active[who].body if who in ctx.active else None
    if b is None:
        return
    if who != p.id and is_android(ctx.active[who]):
        o = ctx.active[who]
        b.coolant = min(1.0, b.coolant + 0.4)
        o.mind.feel("contentment", 0.3, n.id, "something went in at the neck, and the heat went out of my head", None, now)
        o.mind.adjust(n.id, like=0.05, trust=0.05, familiarity=0.05)
        o.mind.remember(now, "kindness", "%s put a line in my neck and filled me up, and did not say with what" % n.d["first"], n.id, [round(v) for v in o.pos], 0.15, 0.35, tags=["android"])
        return
    b.thirst = max(0.0, b.thirst - 0.4)
    b.energy = min(1.0, b.energy + 0.05)
    if hasattr(b, "temp") and b.temp < 37.0:
        b.temp = min(37.0, b.temp + 0.35)
    if who == p.id:
        ctx.s.notify("info", "%s puts a tin cup in your hand and holds the hand shut round it. It is very hot. There is fat on the top. You are warmer for it." % n.d["first"])
        n.mind.adjust(who, like=0.02, familiarity=0.03)
        return
    o = ctx.active[who]
    o.mind.feel("contentment", 0.4, n.id, "somebody brought me something hot", None, now)
    o.mind.adjust(n.id, like=0.06, trust=0.04, familiarity=0.05)
    o.mind.needs["social"] = min(1.0, o.mind.needs.get("social", 0.5) + 0.1)
    o.mind.remember(now, "kindness", "%s came by on its arms and gave me something hot, and stood there till I had finished it" % n.d["first"], n.id, [round(v) for v in o.pos], 0.2, 0.35, tags=["android"])
    # (two people with a cup in their hands that neither of them wants to look into: they get talking)
    q = next((x for d, x in people(ctx, o.pos, 4.0) if x is not o and x.age > 12), None)
    if q is not None:
        for a, z in ((o, q), (q, o)):
            a.mind.adjust(z.id, like=0.03, familiarity=0.05)
            a.mind.needs["social"] = min(1.0, a.mind.needs.get("social", 0.5) + 0.2)


@runs("feeder", "pour")
def _tea(c, tg):
    if (yield from c.to_owner(2.4)):
        yield from _pour(c, c.ctx.s.player.id)


# ====================================================================== 5. the courier
@job("courier", "carrying the post", pal=False)
def _f_courier(n, ctx, c, r, now):
    mail = n.ad.get("mail") or []
    for m in mail:
        pos = ctx.entity_pos(m["to"])
        if pos is not None and ctx.entity_alive(m["to"]) and math.dist(pos, n.pos) < 90.0 and now - m.get("try", -1e9) > 25.0:
            return 1.0, {"p": list(pos), "m": m}
    if len(mail) < 3 and now - last(n, "ask") > 45.0:
        for d, o in people(ctx, n.pos, 13.0):
            if o.age < 7 or now - last(n, "w" + o.id) < 900.0 or o.combat:
                continue
            L = []
            for i, q in o.mind.rel.items():                       # (somebody they are fond of, who is about, and not already standing there)
                z = ctx.active.get(i)
                if q.get("like", 0) > 0.25 and z is not None and z.alive and i != n.id and not (is_android(z) and z.thing) and math.dist(z.pos, o.pos) > 9.0:
                    L.append((q["like"] + 0.4 * bool(q.get("kin")), i))
            if L:
                return 0.6, {"p": list(o.pos), "from": o.id, "to": max(L)[1]}
        did(n, "ask", now)
    return None


def _words_of(o, to, ctx):
    """What somebody has to say to somebody: out of what has happened to them."""
    now = ctx.now()
    L = [m for m in o.mind.memories if m.get("text") and abs(m.get("v", 0)) > 0.25 and to not in str(m.get("who") or "") and now - m.get("t", 0) < 4 * DAY and m.get("kind") not in ("intimacy", "romance", "secret", "letter")]
    m = max(L[-40:], key=lambda m: abs(m.get("v", 0)) * (0.6 + random.random())) if L else None
    if m is None:
        return random.choice(["I only wanted to say that I think of you.", "Nothing to tell. Come and tell me yours.", "Are you eating? Eat."]), 0.15
    t = str(m["text"]).strip().rstrip(".")
    return t[0].upper() + t[1:] + ". I thought you should hear it from me.", float(m.get("v", 0))


@runs("courier")
def _r_courier(c, tg):
    n, ctx = c.n, c.ctx
    now = ctx.now()
    if tg.get("from"):
        o = ctx.active.get(tg["from"])
        did(n, "w" + tg["from"], now)
        did(n, "ask", now)
        if o is None or not (yield from c.up_to(o.id, 2.2, 14.0)):
            return
        text, v = _words_of(o, tg["to"], ctx)
        yield from c.act("offer", 1.6, at=o.pos)
        n.ad.setdefault("mail", []).append({"to": tg["to"], "from": o.id, "text": text[:200], "v": round(v, 2), "t": round(ctx.now(), 1)})
        c.fx("post")
        c.say("e_letter", 0.8, who=ctx.name_of(tg["to"]))
        o.mind.feel("contentment", 0.12, n.id, "that's in the post", None, ctx.now())
        c.did += 1
        return
    m = tg["m"]
    m["try"] = now
    if (yield from c.up_to(m["to"], 2.2, 45.0)):
        yield from _deliver(c, m)


def _deliver(c, m):
    """Into their hands: the thing itself, or the words."""
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    now, frm = ctx.now(), ctx.name_of(m["from"])
    mail = n.ad.get("mail") or []
    if m in mail:
        mail.remove(m)
    it = m.get("it")
    c.say("e_post_give", 1.0, **{"from": frm})
    c.fx("face")
    yield from c.act("offer", 1.6, at=ctx.entity_pos(m["to"]), held=it["k"] if it else "letter")
    c.did += 1
    if m["to"] == p.id:
        got = it or I.make("letter", 1, name="Letter from %s" % frm, text=m.get("text") or "", author=frm)
        if got is not None and p.inv.add(dict(got)) is not None:
            ctx.s.entities.drop(got, (p.pos[0], p.pos[1] + 0.9, p.pos[2]), owner=None, delay=0.5)
        ctx.s.push_inventory()
        ctx.s.notify("info", "Post for you, from %s: %s." % (frm, I.name_of(got).lower() if it else "a letter"))
        return
    o = ctx.active.get(m["to"])
    if o is None:
        return
    r = o.mind.rel_of(m["from"])
    if it:
        d = I.get(it["k"]) or {}
        worth = clamp(0.1 + math.log1p(float(d.get("value", 1) or 1) * it.get("n", 1)) * 0.05, 0.08, 0.4)
        o.mind.feel("joy", 0.3 + worth, m["from"], "%s sent me %s" % (frm, I.name_of(it).lower()), None, now)
        o.mind.feel("gratitude", 0.25 + worth, m["from"], "%s sent me something" % frm, None, now)
        o.mind.adjust(m["from"], like=worth * 0.6, trust=0.05, familiarity=0.06)
        o.mind.remember(now, "gift", "%s sent me %s, by the post" % (frm, I.name_of(it).lower()), m["from"], [round(v) for v in o.pos], 0.5, 0.6, tags=["gift", "letter"])
        if o.inv.add(dict(it)) is not None:
            ctx.s.entities.drop(it, (o.pos[0], o.pos[1] + 0.9, o.pos[2]), owner=o.id, delay=0.5)
        ctx.say(o, random.choice(["For me? From %s?", "%s sent this?", "Well - from %s!"]) % frm)
    else:
        v = float(m.get("v", 0.1))
        o.mind.feel("joy" if v >= 0 else "worry", 0.2 + abs(v) * 0.4, m["from"], "a letter from %s" % frm, None, now)
        o.mind.adjust(m["from"], like=0.05, familiarity=0.05)
        o.mind.remember(now, "letter", "it turned up a face with its eyes shut, and said %s's letter to me in %s's own voice: \"%s\"" % (frm, frm, m.get("text", "")[:140]), m["from"], [round(q) for q in o.pos], v * 0.6 + 0.1, 0.5, tags=["letter"])
    o.mind.adjust(n.id, like=0.03, familiarity=0.05)
    # and an answer, from some
    if m["from"] == p.id and random.random() < 0.4 + 0.5 * max(0.0, r["like"]) and o.age > 6:
        text, v = _words_of(o, m["from"], ctx)
        gift = next((q for q in o.inv.slots if q and q["k"] in ("cookie", "candle", "feather", "pebble", "apple", "bread", "pendant", "thread", "soap") and random.random() < 0.6), None)
        back = {"to": p.id, "from": o.id, "t": round(now, 1), "text": "Thank you for the %s. %s" % (I.name_of(it).lower() if it else "letter", text)}
        if gift is not None and r["like"] > 0.15:
            i = o.inv.slots.index(gift)
            back["it"] = dict(gift, n=1)
            o.inv.take_slot(i, 1)
        n.ad.setdefault("mail", []).append(back)


# ====================================================================== 6. the maw
@job("maw", "eating what is dropped", (("fetch", "Bring me everything lying about"), ("cough", "Bring it all up", "now")), pal=True)
def _f_maw(n, ctx, c, r, now):
    p, best = ctx.s.player, None
    pal, mine = n.id in p.party, n.ad.get("own") == p.id
    for en in ctx.s.entities.near(c, r):
        k = en.item["k"]
        if k == HEAD or en.owner not in (None, n.id) or en.thrown_by == p.id and en.age < 45.0 or now - last(n, en.id) < 20.0:
            continue
        if not (mine and en.age > (4.0 if pal else 12.0) or en.age > (18.0 if k in PL.LITTER else 100.0)):
            continue
        d = math.dist(en.pos, n.pos)
        if best is None or d < best[0]:
            best = (d, en)
    if best is None or None not in n.inv.slots:
        return None
    return 0.9, {"p": list(best[1].pos), "e": best[1].id}


@runs("maw")
def _r_maw(c, tg):
    yield from _snatch(c, tg["e"])


def _snatch(c, eid):
    n, ctx = c.n, c.ctx
    en = ctx.s.entities.items.get(eid)
    did(n, eid, ctx.now())
    if en is None:
        return False
    yield from c.walk(cell(en.pos), near=2.5, run=True, nodes=3000)
    for _ in range(8):
        c.face(en.pos, 14.0)
        n.anim = "idle"
        yield
    if eid not in ctx.s.entities.items:
        return False
    c.fx("snatch", en.pos)
    yield from c.act("snatch", 0.55, at=en.pos)
    if eid not in ctx.s.entities.items or math.dist(en.pos, n.pos) > 5.5:
        return False
    it = dict(en.item)
    left = n.inv.add(dict(it))
    if left is not None and left.get("n") == it.get("n"):
        return False
    if left is None:
        ctx.s.entities.remove(eid)
    else:
        en.item["n"] = left["n"]
    ctx.s.app.broadcast({"t": "pickup", "id": eid, "by": n.id, "k": it["k"], "n": it["n"]})
    c.did += 1
    c.say("e_gulp" if random.random() < 0.6 else "e_maw", 0.3, thing=I.name_of(it).lower())
    if n.inv.slots.count(None) < 3 and n.ad.get("own") != ctx.s.player.id:
        for i, q in enumerate(n.inv.slots):
            if q and q["k"] in PL.LITTER:                        # (a town's: it goes down, and that is that)
                n.inv.slots[i] = None
        n.inv._touch()
    return True


@runs("maw", "fetch")
def _fetch(c, tg):
    n, ctx = c.n, c.ctx
    at, k = list(ctx.s.player.pos), 0
    bad = set()
    for _ in range(40):
        L = [en for en in ctx.s.entities.near(at, 20.0) if en.item["k"] != HEAD and en.owner in (None, n.id, ctx.s.player.id) and en.id not in bad and en.age > 0.5]
        if not L or None not in n.inv.slots:
            break
        en = min(L, key=lambda e: math.dist(e.pos, n.pos))
        bad.add(en.id)
        try:
            if (yield from _snatch(c, en.id)):
                k += 1
        except Bother:
            continue
    if not k:
        return c.say("e_fetch_none", 1.0)
    if (yield from c.to_owner(2.6, 40.0)):
        c.say("e_fetch", 1.0, n=k)
        c.fx("bale")
        yield from c.act("work", 0.9)
        hand_over(n, ctx)


# ====================================================================== 7. the vigil
@job("vigil", "on the night watch", (("scan", "What is out there?", "now"), ("watch", "Watch over me", "now")))
def _f_vigil(n, ctx, c, r, now):
    if ctx.s.clock.daylight() > 0.55 and not n.ad.get("watch"):
        return None
    if now - last(n, "turn") < 5.0:
        return None
    a = n.__dict__["_beat"] = n.__dict__.get("_beat", random.uniform(0, math.tau)) + 0.9
    at = [c[0] + math.sin(a) * r * 0.75, c[1], c[2] + math.cos(a) * r * 0.75]
    g = nav.nearest_standable(ctx.world, int(at[0]), int(at[1] + 0.05), int(at[2]), 3)
    return (0.75, {"p": list(g)}) if g is not None and outdoors(ctx, tuple(int(v) for v in g)) else None


@runs("vigil")
def _r_vigil(c, tg):
    did(c.n, "turn", c.ctx.now())
    yield from c.walk(cell(tg["p"]), near=1.4)
    c.say("e_vigil", 0.2)
    yield from c.act("look_around", random.uniform(2.0, 4.0))
    c.did += 1


# ====================================================================== 8. the lung
@job("lung", "crying the news", (("news", "What is the news?", "now"), ("survey", "What can you see from up there?", "now"), ("cry", "Say my name through the streets (¤5)")))
def _f_lung(n, ctx, c, r, now):
    if now - last(n, "cry") < 55.0:
        return None
    k = len(people(ctx, n.pos, 17.0)) + (1 if math.dist(ctx.s.player.pos, n.pos) < 17.0 else 0)
    return (min(0.9, 0.5 + 0.1 * k), {"p": list(n.pos)}) if k else None


@runs("lung")
def _r_lung(c, tg):
    n, ctx = c.n, c.ctx
    did(n, "cry", ctx.now())
    text, bad = news(n, ctx)
    c.fx("cry")
    c.say("e_news", 1.0, news=text)
    yield from c.act("call", 4.0)
    _heard(n, ctx, text, bad)
    c.did += 1


def _heard(n, ctx, text, bad):
    now = ctx.now()
    for _, o in people(ctx, n.pos, 18.0):
        if text in n.__dict__.setdefault("_told", {}).get(o.id, ()):
            continue
        n._told[o.id] = (n._told.get(o.id, ()) + (text,))[-4:]
        o.mind.remember(now, "news", "it cried out of the air: %s" % text.rstrip("."), None, None, -0.15 if bad else 0.1, 0.25, tags=["news"])
        o.mind.needs["social"] = min(1.0, o.mind.needs.get("social", 0.5) + 0.04)
        if bad:
            o.mind.feel("worry", 0.12, None, "what it cried", None, now)


def news(n, ctx):
    """(something that is so, is it bad news)."""
    s, now, out = ctx.s, ctx.now(), []
    st = s.weather.sample(n.pos[0], n.pos[2])
    up = s.weather.sample(n.pos[0] - st["wind"][0] * 60.0, n.pos[2] - st["wind"][1] * 60.0)                       # (what the wind is bringing)
    a, b = s.weather.describe(st).lower(), s.weather.describe(up).lower()
    out.append(("%s now, and %s on the way." % (a.capitalize(), b) if a != b else "%s, and more of the same behind it." % a.capitalize(), "storm" in b or "blizzard" in b))
    for x in s.director.news[-6:]:
        if now - x["t"] < 2 * DAY and x.get("text"):
            out.append((str(x["text"]), x.get("kind") in ("raid", "war", "crime", "death", "attack", "hollow")))
    dead = [q for q in ctx.index.values() if not q.get("alive") and q.get("town") == n.town and (q.get("corpse") or {}).get("t", -1e9) > now - DAY]
    if dead:
        q = random.choice(dead)
        out.append(("%s is dead. If you had anything to say to them, the ribs close at dusk." % q["name"], True))
    for c in ctx.s.creatures.near(n.pos, 60.0):
        if c.hostile and not ctx.is_vermin(c.id):
            out.append(("%s has been seen %s of here, %d paces off. It has eaten, and it is still walking." % (("a " + c.label()).capitalize() if hasattr(c, "label") else "A beast", way(n.pos, c.pos), math.dist(c.pos, n.pos)), True))
            break
    lost = _lost_heads(n, ctx, 120.0)
    if lost:
        out.append(("There is a head lying %s of here, and it is awake. Whoever it belongs to has until the cart comes." % way(n.pos, lost[0][1]), False))
    p = s.player
    if p.bounty > 5:
        out.append(("Wanted. ¤%d for %s. The body will do." % (p.bounty, p.name), True))
    L = [e for e in s.townreg.buildings.get(n.town, ()) if e.get("store") and e.get("status") == "built" and e.get("name")]
    if L:
        e = random.choice(L)
        out.append(("%s is open, and has paid to have you told." % e["name"], False))
    told = n.__dict__.setdefault("_said", [])
    fresh = [q for q in out if q[0] not in told] or out
    x = random.choice(fresh)
    told.append(x[0])
    del told[:-5]
    return x


@runs("lung", "cry")
def _name(c, tg):
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    c.fx("cry")
    c.say("e_name", 1.0, who=p.name)
    yield from c.act("call", 3.2)
    for _ in range(2):
        g = ctx.patrol_point(n)
        if g is not None:
            try:
                yield from c.walk(g, near=2.0)
            except Bother:
                continue
            c.fx("cry")
            c.say("e_name", 1.0, who=p.name)
            yield from c.act("call", 3.0)
        for _, o in people(ctx, n.pos, 18.0):
            o.mind.adjust(p.id, familiarity=0.04, like=0.01)
    if n.town:
        p.add_rep([n.town], 1.5)
        ctx.s.notify("info", "They have your name now, in %s. It was said over their houses in two dead people's breath." % ctx.town_name(n))


# ====================================================================== 9. the bearer
def _dead_near(n, ctx, c, r):
    now, L = ctx.now(), []
    for o in ctx.active.values():
        if not o.alive and o.d.get("corpse") and now - o.d["corpse"].get("t", now) > 6.0 and math.dist(o.pos, c) < r:
            L.append((math.dist(o.pos, n.pos), o))
    return min(L, key=lambda q: q[0])[1] if L else None


@job("bearer", "seeing to the dead", (("carry", "Take this one"), ("list", "Who have you carried?", "now")))
def _f_bearer(n, ctx, c, r, now):
    if n.ad.get("load"):
        return 1.25, {"bury": 1}
    for d, o in people(ctx, n.pos, 20.0, awake=False):
        if (o.body.unconscious and not o.sleeping or sum(q["bleed"] for q in o.body.parts.values()) > 0.35) and now - last(n, "h" + o.id) > 60.0:
            return 1.15, {"p": list(o.pos), "hurt": o.id}
    o = _dead_near(n, ctx, c, r + 14.0)
    return (1.0, {"p": list(o.pos), "dead": o.id}) if o is not None else None


@runs("bearer")
@runs("bearer", "carry")
def _r_bearer(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("hurt"):
        did(n, "h" + tg["hurt"], ctx.now())
        yield from _tie_up(c, tg["hurt"])
        return
    if not n.ad.get("load"):
        o = ctx.active.get(tg.get("dead")) if tg.get("dead") else _dead_near(n, ctx, ctx.s.player.pos, 12.0)
        if o is None or o.alive:
            return c.say("e_list_none", 1.0) if c.fn else None
        yield from _take_up(c, o)
    if n.ad.get("load"):
        yield from _bury(c)


def _tie_up(c, who):
    """Not one of its own yet."""
    n, ctx = c.n, c.ctx
    if not (yield from c.up_to(who, 2.0, 18.0, run=True)):
        return
    o = ctx.active.get(who)
    c.say("e_wounded", 1.0)
    yield from c.act("work", 3.4, at=o.pos)
    for q in o.body.parts.values():
        if q["bleed"] > 0:
            q["dressed"] = True
            q["bleed"] *= 0.15
    now = ctx.now()
    o.mind.feel("gratitude", 0.6, n.id, "it opened over me, and it didn't close", None, now)
    o.mind.feel("fear", 0.25, n.id, "it stopped, and it opened", None, now)
    o.mind.remember(now, "help", "the bearer stood over me with its ribs open, and tied up my wound, and said I was early", n.id, [round(v) for v in o.pos], 0.35, 0.8, tags=["android", "help"])
    c.did += 1


def _take_up(c, o):
    n, ctx = c.n, c.ctx
    yield from c.walk(cell(o.pos), near=1.8)
    c.say("e_dead", 1.0, who=o.d["first"])
    yield from c.act("look_down", 3.4, at=o.pos)
    if o.id not in ctx.active or not o.d.get("corpse"):
        return
    now = ctx.now()
    kin = [q for _, q in people(ctx, o.pos, 24.0) if (q.mind.rel.get(o.id) or {}).get("kin") or (q.mind.rel.get(o.id) or {}).get("like", 0) > 0.4]
    n.ad["load"] = {"id": o.id, "name": o.name, "first": o.d["first"], "age": int(o.age), "made": is_android(o)}
    ctx._remove_corpse(o)
    flag(n, "ld")
    c.fx("lid2")
    for q in kin:
        q.mind.feel("grief", 0.35, o.id, "they have come for %s" % o.d["first"], None, now)
        q.mind.remember(now, "death", "it came for %s with four lamps lit, and it knew the name, and it shut its ribs round them" % o.d["first"], o.id, [round(v) for v in q.pos], -0.2, 0.8, tags=["android"])
        q.mind.adjust(n.id, like=0.12, trust=0.1)
    yield


def _bury(c):
    """To the graveyard, if there is one; under the nearest open sky, if not.  And a stone."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    ld = n.ad["load"]
    flag(n, "ld")
    spots = []
    for e in ctx.s.townreg.buildings.get(n.town, ()):
        if e.get("kind") == "graveyard" and e.get("outside") and math.dist(e["outside"], n.pos) < 140.0:
            o = e["outside"]
            spots += [g for g in (nav.nearest_standable(w, int(o[0]) + random.randint(-7, 7), int(o[1]), int(o[2]) + random.randint(-7, 7), 2, ground=True) for _ in range(6)) if g]
    if not spots:
        at = n.pos
        for _ in range(26):
            a, d = random.uniform(0, math.tau), random.uniform(12.0, 30.0)
            g = nav.nearest_standable(w, int(at[0] + math.sin(a) * d), int(at[1] + 0.05), int(at[2] + math.cos(a) * d), 3, ground=True)
            if g is not None and w.get(g[0], g[1] - 1, g[2]) in SOIL and ctx.s.townreg.building_at(g[0], g[2]) is None and outdoors(ctx, g):
                spots.append(g)
    for g in spots[:5]:
        try:
            yield from c.walk(g, near=1.7)
            break
        except Bother:
            continue
    else:
        g = cell(n.pos)
    c.say("e_bearer", 0.5)
    yield from c.act("work", 5.0, at=g)
    now = ctx.now()
    put = next((q for q in [g] + [(g[0] + dx, g[1], g[2] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)] if not w.get(*q) and stands(w, *q) and not ctx.occupies(*q)), None)
    if put is not None:
        w.set(put[0], put[1], put[2], GRAVE, random.randint(0, 3), ("npc", n.id), tile={"type": "grave", "text": "%s\n%s" % (ld["name"].upper(), random.choice(
            ["Carried here", "Somebody came", "Was somebody's", "Said nothing to the last", "Kept whole"] + (["Was here all of %d years" % ld["age"]] if not ld.get("made") else ["Not for parts"])))})
        ctx.s._after_place(put[0], put[1], put[2], GRAVE, 0, ("npc", n.id))
    c.fx("thump", put or g)
    n.ad["load"] = None
    flag(n, "ld", 0)
    L = n.ad.setdefault("dead", [])
    L.append(ld["first"])
    del L[:-40]
    c.say("e_grave", 1.0, who=ld["first"])
    n.mind.remember(now, "work", "I buried %s, and said the name" % ld["name"], ld["id"], [round(v) for v in g], 0.1, 0.7, tags=["android", "work"])
    c.did += 1
    yield from c.act("look_down", 2.6, at=put or g)


# ====================================================================== 10. the scaffold
@job("scaffold", "putting things back up", (("mend", "Mend whatever is broken here"), ("climb", "Stand against a wall and let me up"), ("fold", "Let go of the wall", "now")))
def _f_scaffold(n, ctx, c, r, now):
    got = _broken(n, ctx, c, r + 6.0, now, 20.0)
    return (1.0, got) if got else None


def _broken(n, ctx, c, r, now, after):
    """A block somebody has taken out of a place that is kept (places.py `holes`), near enough and out of nobody's hands."""
    best = None
    for pl in list(DU.M(ctx).places.around(c, r)):
        for q, h in pl.holes.items():
            v = ctx.world.get(*q)
            if now - h[2] < after or v is None or v and not B.REPLACEABLE[v] or now - last(n, q) < 40.0:
                continue
            d = math.dist(q, n.pos)
            if d < r * 1.6 and (best is None or d < best[0]):
                best = (d, q, pl)
    return {"p": list(best[1]), "pl": best[2]} if best else None


@runs("scaffold")
def _r_scaffold(c, tg):
    n, ctx, w = c.n, c.ctx, c.ctx.world
    q, pl = tuple(tg["p"]), tg["pl"]
    did(n, q, ctx.now())
    h = pl.holes.get(q)
    g = ground(w, q[0], int(n.pos[1] + 0.05), q[2], 5, 8) or DU.beside(w, q, n) or nav.nearest_standable(w, q[0], q[1], q[2], 3)
    if h is None or g is None:
        raise Bother("no getting at it")
    yield from c.walk(g, near=1.8)
    c.fx("hammer", q)
    yield from c.act("build", 2.8, at=q)
    if pl.holes.get(q) is h and DU.restore(ctx, pl, q, h, n.id):
        c.did += 1
        ctx.hear_noise((q[0] + 0.5, q[1], q[2] + 0.5), 0.5, "work", n.id)
        c.say("e_mended" if random.random() < 0.6 else "e_scaffold", 0.7, thing=B.BLOCKS[h[0]]["label"].lower())
        n.mind.remember(ctx.now(), "work", "I put back a %s%s" % (B.BLOCKS[h[0]]["label"].lower(), " that %s broke" % ctx.name_of(h[3]) if h[3] and h[3] != n.id else ""), h[3], list(q), 0.25, 0.35, tags=["android", "work"])


@runs("scaffold", "mend")
def _mend_all(c, tg):
    n, ctx = c.n, c.ctx
    for _ in range(12):
        got = _broken(n, ctx, about(c, tg), 24.0, ctx.now(), 0.0)
        if got is None:
            break
        try:
            yield from _r_scaffold(c, got)
        except Bother:
            continue
    if not c.did:
        c.say("e_nofill", 1.0)


@runs("scaffold", "climb")
def _climb(c, tg):
    """Real rungs up a real wall, for as long as it is asked to stand there."""
    n, ctx, w, p = c.n, c.ctx, c.ctx.world, c.ctx.s.player
    x0, y0, z0 = cell(p.pos)
    best = None
    for dx in range(-4, 5):
        for dz in range(-4, 5):
            g = ground(w, x0 + dx, y0, z0 + dz, 1, 1)
            if g is None or w.get(*g):
                continue
            for i, (ax, az) in enumerate(B.DIRS):
                k = 0
                while k < 11 and not w.get(g[0], g[1] + k, g[2]) and _wall(w, g[0] + ax, g[1] + k, g[2] + az):
                    k += 1
                if k >= 2 and not w.get(g[0] + ax, g[1] + k, g[2] + az):
                    v = min(k, 9) - math.dist(g, p.pos) * 0.7
                    if best is None or v > best[0]:
                        best = (v, g, i, k)
    if best is None:
        return c.say("e_noclimb", 1.0)
    _, g, i, k = best
    stand = nav.nearest_standable(w, g[0] - B.DIRS[i][0], g[1], g[2] - B.DIRS[i][1], 1) or g
    yield from c.walk(stand, near=0.6)
    yield from c.act("build", 1.2, at=g)
    rungs = []
    for j in range(k):
        q = (g[0], g[1] + j, g[2])
        # (its back to the wall that is on side i: the ladder's own way round)
        if not w.get(*q) and w.set(q[0], q[1], q[2], LADDER, (i + 2) & 3, ("npc", n.id)) is not False:
            rungs.append(list(q))
            c.fx("rung", q)
        for _ in range(4):
            yield
    n.ad["rungs"] = rungs
    n._rung_t = ctx.now()
    c.say("e_climb", 1.0)
    c.did += 1


def _wall(w, x, y, z):
    v = w.get(x, y, z)
    return bool(v) and B.SOLID[v] and B.SHAPE[v] in ("cube", "slab", "stairs", "pillar", "log")


def fold(n, ctx, say=True):
    """The rungs in again."""
    w = ctx.world
    for q in n.ad.pop("rungs", None) or ():
        if w.get(*q) == LADDER:
            w.set(q[0], q[1], q[2], 0, 0, ("npc", n.id))
    if say:
        AP.say(ctx, n, "e_fold", force=True)


# ====================================================================== 11. the gullet
@job("gullet", "after vermin", (("below", "Go down the drain and see what is there"),), pal=True)
def _f_gullet(n, ctx, c, r, now):
    mine, best = n.ad.get("own") == ctx.s.player.id, None
    for q in ctx.s.creatures.near(c, r + 4.0):
        sp = q.spec
        if q.owner is not None or now - last(n, "c" + str(q.id)) < 14.0 or not (q.hostile and (ctx.is_vermin(q.id) or float(sp.get("mass", 50)) < (70 if mine else 30)) or q.species in ("scavenger_rat", "scorpion")):
            continue
        d = math.dist(q.pos, n.pos)
        if best is None or d < best[0]:
            best = (d, q)
    return (1.1, {"p": list(best[1].pos), "c": best[1].id}) if best else None


@runs("gullet")
def _r_gullet(c, tg):
    n, ctx = c.n, c.ctx
    cs, q = ctx.s.creatures, ctx.s.creatures.get(tg["c"])
    did(n, "c" + str(tg["c"]), ctx.now())
    if q is None or not (yield from c.up_to(q.id, 2.0, 12.0, run=True)):
        return
    what = "a " + (q.label() if callable(getattr(q, "label", None)) else str(q.species).replace("_", " ")).lower()
    c.say("e_gullet", 0.35)
    for _ in range(9):
        if not q.alive:
            break
        if math.dist(q.pos, n.pos) > 2.6 and not (yield from c.up_to(q.id, 2.0, 5.0, run=True)):
            return
        c.fx("bite", q.pos)
        yield from c.act("bite", 0.42, at=q.pos)
        if not q.alive or math.dist(q.pos, n.pos) > 3.4:
            continue
        dmg = random.uniform(6.0, 11.0) * (0.5 + 0.5 * n.body.health())
        q.body.hit(random.choice(["neck", "chest", "back"]), dmg, "bite", n.id, ctx.rng)
        q.wounds += dmg
        ctx.hear_noise(q.pos, 0.5, "animal", q.id)
        if q.wounds >= FA.kill_wounds(q.species, q.size) or not q.body.alive or q.body.health() < 0.25:
            cs.kill(q, n.id)
        else:
            cs.attacked(q.id, n.id)
    if not q.alive:
        c.did += 1
        c.say("e_bit", 0.8, what=what)
        n.mind.remember(ctx.now(), "work", "I bit %s until it stopped" % what, None, [round(v) for v in n.pos], -0.1 if AP.VANITY.get(n.ad["cls"], .3) > 0.5 else 0.1, 0.3, tags=["android", "work"])


@runs("gullet", "below")
def _below(c, tg):
    """What is under one's feet: the hollow places, the water, the ore in the wall of them."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    yield from c.act("look_down", 1.6)
    flag(n, "dn")
    c.fx("wet")
    yield from c.act("work", 3.0)
    x0, y0, z0 = cell(n.pos)
    got = {}
    for y in range(y0 - 3, max(1, y0 - 34), -1):
        for dx in range(-7, 8):
            for dz in range(-7, 8):
                v = w.get(x0 + dx, y, z0 + dz)
                if v is None:
                    continue
                k = "a hollow place" if v == 0 and dx * dx + dz * dz < 26 and w.get(x0 + dx, y + 1, z0 + dz) == 0 and w.get(x0 + dx, y - 1, z0 + dz) else "water" if v in WATER else "fire, the slow kind" if v in LAVA else ORES.get(v)
                if k and k not in got:
                    got[k] = (y0 - y, (x0 + dx, y, z0 + dz))
        yield
    flag(n, "dn", 0)
    if not got:
        return c.say("e_below_none", 1.0)
    L = sorted(got.items(), key=lambda q: q[1][0])[:5]
    c.say("e_below", 1.0, list=many(["%s, %d down%s" % (k, d, "" if math.hypot(q[0] - x0, q[2] - z0) < 2.5 else " and %s" % way((x0, 0, z0), q)) for k, (d, q) in L]))
    c.did += 1


# ====================================================================== 12. the reaper
@job("reaper", "at the rows", (("crop", "Cut the whole field"), ("give", "Give me what you have cut", "now"), ("shear", "Shear the sheep")))
def _f_reaper(n, ctx, c, r, now):
    L = scan(n, ctx, "crops", c, 11, -3, 3, lambda v: B.SHAPE[v] == "crop", 30.0)
    L = [q for q in L if now - last(n, q) > 120.0]
    if L:
        ripe = [q for q in L if (ctx.world.get_meta(*q) & 7) >= 7]
        q = min(ripe or L, key=lambda q: math.dist(q, n.pos))
        return (0.95 if ripe else 0.6), {"p": list(q)}
    got = DU._crops_near(n, ctx, DU.M(ctx).places.of(n) or DU.M(ctx).places.here(n) or _NoPlace, now) if not n.ad.get("post") else None
    return (0.6, {"p": list(got[1]["p"]), "far": 1}) if got and math.dist(got[1]["p"], n.pos) < 60.0 else None


class _NoPlace:
    @staticmethod
    def of(*k):
        return []


@runs("reaper")
def _r_reaper(c, tg, most=9):
    n, ctx = c.n, c.ctx
    if tg.get("far"):
        yield from c.walk(cell(tg["p"]), near=2.5)
        return
    L = scan(n, ctx, "crops", tg["p"], 11, -3, 3, lambda v: B.SHAPE[v] == "crop", 8.0)
    k = 0
    while L and k < most:
        q = min(L, key=lambda q: math.dist(q, n.pos) - (4.0 if (ctx.world.get_meta(*q) & 7) >= 7 else 0.0))
        L = [x for x in L if x != q]
        if ctx.now() - last(n, q) < 60.0:
            continue
        did(n, q, ctx.now())
        try:
            yield from c.walk(q, near=1.7, nodes=1800)
        except Bother:
            continue
        c.fx("shear", q)
        yield from c.act("farm", 0.85, at=q)
        ctx.tend_crop(n, *q)
        k += 1
        c.did += 1
        c.say("e_reaper", 0.12)
    # (what it has picked, into the nearest box that is its people's)
    if n.ad.get("own") == ctx.s.player.id and sum(1 for s in n.inv.slots if s) > 5:
        yield from _put_by(c, lambda it: True)
    return k


@runs("reaper", "crop")
def _field(c, tg):
    got = _f_reaper(c.n, c.ctx, about(c, tg), 15.0, c.ctx.now() + 500.0)
    if got is None:
        return c.say("e_nocrop", 1.0)
    k = yield from _r_reaper(c, got[1], 60)
    c.say("e_crop", 1.0, n=k or 0)


@runs("reaper", "shear")
def _shear(c, tg):
    n, ctx = c.n, c.ctx
    k, tries = 0, {}
    for _ in range(12):
        L = [q for q in ctx.s.creatures.near(about(c, tg), 30.0) if q.species in ("sheep", "yak") and ctx.now() - last(n, "shorn%s" % q.id) > DAY * 0.8 and tries.get(q.id, 0) < 4]
        if not L:
            break
        q = min(L, key=lambda q: math.dist(q.pos, n.pos))
        tries[q.id] = tries.get(q.id, 0) + 1
        if math.dist(q.pos, n.pos) > 9.0:
            yield from c.up_to(q.id, 6.0, 9.0, run=True)
        # (it stands still with the blades down and makes a low noise; sheep will come to a low noise)
        for _ in range(10):
            q.pull = (n.pos[0], n.pos[2], ctx.s.creatures.rt + 5.0, 1)
            if math.dist(q.pos, n.pos) < 2.8:
                break
            yield from c.act("idle", 0.8, at=q.pos)
        if math.dist(q.pos, n.pos) > 3.4 and not (yield from c.up_to(q.id, 2.0, 8.0)):
            continue
        did(n, "shorn%s" % q.id, ctx.now())
        for _ in range(4):
            q.pull = (n.pos[0], n.pos[2], ctx.s.creatures.rt + 3.0, 1)
            c.fx("shear", q.pos)
            yield from c.act("farm", 0.5, at=q.pos)
        left = n.inv.add(I.make("wool", random.randint(1, 3)))
        if left is not None:
            ctx.s.entities.drop(left, tuple(q.pos), owner=None)
        k += 1
        c.did += 1
    c.say("e_shorn" if k else "cant_reach" if tries else "e_herd_none", 1.0, n=k)


# ====================================================================== 13. the knacker
def _rail(n):
    """What hangs on it: the parts, in the order they were hung."""
    return [it for it in n.inv.slots if it and it["k"] == PART and P.ok(it.get("ap"))]


def _hang(n):
    flag(n, "n", min(7, len(_rail(n))) or -1)                     # (-1: the hooks are bare)


def _asks(it):
    """What he wants for one."""
    return max(4, int(round(P.value(it["ap"]) * 0.75)))


def _left_on(o):
    """What is still to be had of one: the limbs first; then the body, off the head.  The head he leaves where it is."""
    t = o.part("torso")
    return [s for s in LIMBS if (t.get("on") or {}).get(s)] or ["torso"] if t is not None else []


def _stock(o, ctx, asked=False):
    """Is this one dead stock?  Dark, and nobody's name on it.  (Asked: one's own as well, and whatever is lying there that cannot get up - awake or not.)"""
    p = ctx.s.player
    if not is_android(o) or o.ad.get("carried") or o.ad.get("at") or o.id in p.party or not _left_on(o):
        return False
    dark = not o.alive or o.body.unconscious
    if asked:
        return o.ad.get("own") in (None, p.id) and (dark or o.thing)
    return dark and o.ad.get("own") is None


def _gap(o, rail):
    """What there is on the rail for somebody with a socket that has nothing in it (its own kind for choice, the best of them), or None."""
    t = o.part("torso") if is_android(o) else None
    if t is None or not P.has_legs(t):
        return None
    L = [(it["ap"]["q"] + 2 * (it["ap"]["c"] == o.ad["cls"]), i) for i, it in enumerate(rail) if it["ap"]["s"] in LIMBS and it["ap"]["q"] > 0 and not (t.get("on") or {}).get(it["ap"]["s"])]
    return rail[max(L)[1]] if L else None


@job("knacker", "stripping the dead stock", (("strip", "Take apart whatever is lying dead here"), ("fit", "Fit something to whoever is short of it"), ("rail", "Give me what is on the hooks", "now")))
def _f_knacker(n, ctx, c, r, now):
    p, rail, best = ctx.s.player, _rail(n), None
    mine, full = n.ad.get("own") == p.id, len(rail) >= 6 or None not in n.inv.slots
    if not full:
        for en in ctx.s.entities.near(c, r):                      # (a limb somebody has got up and left without)
            it = en.item
            if it["k"] != PART or not P.ok(it.get("ap")) or en.owner not in (None, n.id) or en.thrown_by == p.id and en.age < 45.0 or en.age < (5.0 if mine else 40.0) or now - last(n, en.id) < 40.0:
                continue
            d = math.dist(en.pos, n.pos)
            if best is None or d < best[0]:
                best = (d, 0.95, {"p": list(en.pos), "e": en.id})
        for o in ctx.active.values():
            d = math.dist(o.pos, n.pos)
            if o is not n and math.dist(o.pos, c) < r + 4.0 and now - last(n, "x" + o.id) > 120.0 and _stock(o, ctx) and (best is None or d < best[0] + 4.0):
                best = (d, 1.1, {"p": list(o.pos), "x": o.id})
    if rail:
        for d, o in people(ctx, n.pos, 14.0, droids=True):
            if o is not n and is_android(o) and not o.thing and not o.combat and now - last(n, "f" + o.id) > 900.0 and _gap(o, rail) is not None and (best is None or d < best[0]):
                best = (d, 1.0, {"p": list(o.pos), "who": o.id})
    if best is not None:
        return best[1], best[2]
    return (0.8, {"p": list(n.pos), "tip": 1}) if full and now - last(n, "tip") > 60.0 else None


@runs("knacker")
def _r_knacker(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("who"):
        yield from _fit_on(c, tg["who"])
    elif tg.get("tip"):
        yield from _tip(c)
    elif tg.get("x"):
        yield from _strip(c, tg["x"])
    else:
        did(n, tg["e"], ctx.now())
        en = ctx.s.entities.items.get(tg["e"])
        if en is None:
            return
        yield from c.walk(cell(en.pos), near=1.9)
        yield from c.act("harvest", 1.5, at=en.pos)
        if tg["e"] not in ctx.s.entities.items or n.inv.add(dict(en.item)) is not None:
            return
        ctx.s.entities.remove(tg["e"])
        ctx.s.app.broadcast({"t": "pickup", "id": tg["e"], "by": n.id, "k": PART, "n": 1})
        _hang(n)
        c.fx("hook")
        c.did += 1
        c.say("e_found", 0.8, part=P.name(en.item["ap"]).lower())


def _strip(c, aid):
    """Off, one after another, and up on the rail.  Dark or not: the difference is what the ones standing round remember."""
    n, ctx, m = c.n, c.ctx, DU.M(c.ctx)
    o = ctx.active.get(aid)
    if o is None:
        return did(n, "x" + aid, ctx.now())
    try:
        yield from c.walk(cell(o.pos), near=2.0)
    except Bother:
        did(n, "x" + aid, ctx.now())
        raise
    did(n, "x" + aid, ctx.now())                                  # (once it is there: called away on the way, it has still to be done)
    awake = o.alive and not o.body.unconscious
    if awake and n.phen["temper"].get("empathy", 0.4) * K.CLASS[n.ad["cls"]]["feel"] > 0.36 and float(n.ad.get("gov", 0.6)) < 0.62:
        c.wont = True
        c.say("e_wont", 1.0, who=o.d["first"])                    # (there are heads that will not do that, whatever the frame is for)
        n.mind.remember(ctx.now(), "refused", "I would not cut up %s, who was looking at me" % o.d["first"], o.id, [round(v) for v in n.pos], 0.2, 0.7, tags=["android"])
        return
    c.say("e_strip", 1.0, who=o.d["first"])
    k = 0
    for s in _left_on(o):
        if None not in n.inv.slots:
            break
        c.fx("saw", o.pos)
        yield from c.act("harvest", 2.6, at=o.pos)
        if o.id not in ctx.active or math.dist(o.pos, n.pos) > 4.5:
            break
        part = m.take_off(o, s, by=n.id, consent=not awake)
        if part is None:
            continue
        left = n.inv.add(P.item(part))
        if left is not None:
            ctx.s.entities.drop(left, (o.pos[0], o.pos[1] + 0.6, o.pos[2]), owner=None)
        _hang(n)
        c.fx("hook")
        k += 1
        c.did += 1
        c.say("e_stripped", 0.6, part=P.name(part).lower())
        m.errands.yard.saw_it(n, o, part, awake)
    if k:
        n.mind.remember(ctx.now(), "work", "I took %s off %s, who %s" % ("the body" if o.part("torso") is None else "%d limb%s" % (k, "" if k == 1 else "s"), o.d["first"], "was looking at me" if awake else "had been dark a while"),
                        o.id, [round(v) for v in n.pos], -0.6 if awake else -0.15, 0.7 if awake else 0.4, tags=["android", "work"])


def _fit_on(c, who):
    """Something off the rail for somebody who is short of it.  Whose it was he will tell them if they ask."""
    n, ctx, m = c.n, c.ctx, DU.M(c.ctx)
    did(n, "f" + who, ctx.now())
    if not (yield from c.up_to(who, 2.0, 14.0)):
        return
    o = ctx.active.get(who)
    it = _gap(o, _rail(n)) if o is not None else None
    if it is None:
        return
    nm = SLOT_NAMES[it["ap"]["s"]]
    c.say("e_fit", 1.0, who=o.d["first"], part=nm)
    c.fx("saw", o.pos)
    yield from c.act("fit", 3.0, at=o.pos)
    i = next((j for j, x in enumerate(n.inv.slots) if x is it), None)
    if i is None or o.id not in ctx.active or math.dist(o.pos, n.pos) > 4.5 or m.fit(o, it["ap"]["s"], it["ap"], by=n.id):
        return
    n.inv.slots[i] = None
    n.inv._touch()
    _hang(n)
    c.did += 1
    o.mind.remember(ctx.now(), "fitted", "%s took a %s down off its rail and put it on me, and it was still warm" % (n.d["first"], nm), n.id, [round(v) for v in o.pos], 0.1, 0.7, tags=["android", "body"])


def _tip(c):
    """The rail is full.  One's own: into the boxes, like with like.  A town's: into the bins at the recycler's, or on to the cart that goes there."""
    n, ctx, m = c.n, c.ctx, DU.M(c.ctx)
    did(n, "tip", ctx.now())
    if n.ad.get("own") == ctx.s.player.id:
        yield from _put_by(c, lambda it: it["k"] == PART)
        return _hang(n)
    e = next((e for e in ctx.s.townreg.buildings.get(n.town, ()) if e.get("store") == "android_recycler" and e.get("status") == "built" and e.get("outside") and math.dist(e["outside"][:3], n.pos) < 150.0), None)
    if e is not None:
        try:
            yield from c.walk(tuple(int(v) for v in e["outside"][:3]), near=3.0)
        except Bother:
            e = None
    c.fx("hook")
    yield from c.act("work", 3.0)
    for i, it in enumerate(n.inv.slots):
        if it and it["k"] == PART and P.ok(it.get("ap")):
            if e is not None:
                m.works.stash(e, {a: v for a, v in it.items() if a not in ("pl", "fr")})
            n.inv.slots[i] = None
    n.inv._touch()
    _hang(n)
    c.did += 1
    c.say("e_tip", 0.8)


@runs("knacker", "strip")
def _strip_all(c, tg):
    n, ctx = c.n, c.ctx
    at = about(c, tg)
    for _ in range(4):
        L = [o for o in ctx.active.values() if o is not n and math.dist(o.pos, at) < 12.0 and _stock(o, ctx, asked=True) and ctx.now() - last(n, "x" + o.id) > 20.0]
        if not L or None not in n.inv.slots:
            break
        try:
            yield from _strip(c, min(L, key=lambda o: math.dist(o.pos, at)).id)
        except Bother:
            continue
    if not c.did and not getattr(c, "wont", False):
        c.say("e_strip_none", 1.0)


@runs("knacker", "fit")
def _fit_all(c, tg):
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    L = [o for _, o in people(ctx, p.pos, 16.0, droids=True) if o is not n and is_android(o) and not o.thing and o.ad.get("own") in (None, p.id) and _gap(o, _rail(n)) is not None]
    L.sort(key=lambda o: (o.ad.get("own") != p.id, math.dist(o.pos, p.pos)))
    if not L:
        return c.say("e_fit_none", 1.0)
    yield from _fit_on(c, L[0].id)


# ====================================================================== 14. the pall
def _wet(ctx, pos):
    """Is it coming down on whoever stands there (not counting what is held over them)?"""
    return ctx.s.weather.env_at(pos, bare=True)


@job("pall", "keeping people dry", (("open", "Open it over me", "now"), ("close", "Shut it", "now")), pal=True)
def _f_pall(n, ctx, c, r, now):
    p = ctx.s.player
    if n.ad.get("own") == p.id and (n.id in p.party or math.dist(p.pos, n.pos) < 12.0) and p.body.alive and not p.sleeping:
        e = _wet(ctx, p.pos)
        if e.get("raining") or n.ad.get("um") or not e.get("sheltered") and e.get("temp_c", 15) > 31 and ctx.s.clock.daylight() > 0.6:
            return 1.15, {"p": list(p.pos), "who": p.id}
        return None
    if not _wet(ctx, n.pos).get("raining"):
        return None
    for d, o in people(ctx, n.pos, 20.0):
        if now - last(n, o.id) > 60.0 and _wet(ctx, o.pos).get("raining") and not o.combat:
            return 0.95, {"p": list(o.pos), "who": o.id}
    return None


@runs("pall")
def _r_pall(c, tg):
    """Beside them, a hand's breadth off, for as long as it comes down."""
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    who, t, told = tg["who"], 0.0, False
    did(n, who, ctx.now())
    if not (yield from c.up_to(who, 1.5, 16.0, run=True)):
        return
    if who != p.id:
        c.say("e_shelter", 0.9, who=ctx.name_of(who))
    elif not n.__dict__.get("_sp", {}).get("um"):
        c.say("e_open", 1.0)
    flag(n, "um")
    c.fx("unfurl")
    try:
        while t < (80.0 if who == p.id else 26.0):
            pos = ctx.entity_pos(who)
            if pos is None or not ctx.entity_alive(who):
                return
            e = _wet(ctx, pos)
            if not e.get("raining") and not (who == p.id and (n.ad.get("um") or e.get("temp_c", 15) > 31 and not e.get("sheltered"))):
                break
            if math.dist(pos, n.pos) > 1.7:
                t0 = c.t
                if not (yield from c.up_to(who, 1.35, 6.0, run=math.dist(pos, n.pos) > 4.0)):
                    return
                t += max(0.05, c.t - t0)
            else:
                n.vel[0] = n.vel[2] = 0.0
                n.anim = "shelter"
                n.look, n.look_t = ("ent", who), ctx.now()
                t += c.dt
                yield
            o = ctx.active.get(who)
            if o is not None and t > 8.0 and not told:
                told = True
                o.mind.feel("gratitude", 0.35, n.id, "it kept the rain off me the whole way, and I did not look up", None, ctx.now())
                o.mind.adjust(n.id, like=0.08, trust=0.05, familiarity=0.05)
                o.mind.remember(ctx.now(), "kindness", "%s held a skin over me all the way through the rain, and it was warm under it, and I did not look up" % n.d["first"], n.id, [round(v) for v in o.pos], 0.4, 0.4, tags=["android"])
                c.did += 1
    finally:
        if not n.ad.get("um"):
            flag(n, "um", 0)


# ====================================================================== 15. the larder
@job("larder", "fetching and putting by", (("away", "Put my things away"), ("sort", "Sort the boxes")))
def _f_larder(n, ctx, c, r, now):
    # somebody sitting there with nothing in front of them
    for d, o in people(ctx, n.pos, 14.0):
        if o.sitting and max(o.body.hunger, o.body.thirst) > 0.4 and now - last(n, o.id) > 500.0:
            return 0.7, {"p": list(o.pos), "who": o.id}
    return None


@runs("larder")
def _r_larder(c, tg):
    n, ctx = c.n, c.ctx
    o = ctx.active.get(tg["who"])
    did(n, tg["who"], ctx.now())
    if o is None or not (yield from c.up_to(o.id, 2.1, 14.0)):
        return
    c.fx("drawer")
    c.say("e_larder", 0.8)
    yield from c.act("offer", 2.2, at=o.pos)
    o.body.hunger = max(0.0, o.body.hunger - 0.2)
    o.body.thirst = max(0.0, o.body.thirst - 0.15)
    o.mind.feel("contentment", 0.25, n.id, "it had kept something for me, cold", None, ctx.now())
    o.mind.adjust(n.id, like=0.04, familiarity=0.04)
    c.did += 1


def _put_by(c, want):
    """What it has on it, into the boxes near there: with its like, or where there is room.  -> how many things"""
    n, ctx = c.n, c.ctx
    boxes, k = stores(n, ctx, centre(n, ctx)[0]), 0
    if not boxes:
        return 0
    plan = {}
    for i, it in enumerate(n.inv.slots):
        if it is None or not want(it):
            continue
        like = [q for q in boxes if any(s and s["k"] == it["k"] for s in (box(ctx, q) or {}).get("inv", ()))]
        room = [q for q in like or boxes if None in (box(ctx, q) or {}).get("inv", ()) or q in like] or boxes
        plan.setdefault(min(room, key=lambda q: math.dist(q, n.pos)), []).append(it)
    for q, L in plan.items():
        g = nav.nearest_standable(ctx.world, q[0], q[1], q[2], 2)
        if g is None:
            continue
        try:
            yield from c.walk(g, near=1.4)
        except Bother:
            continue
        c.fx("drawer", q)
        yield from c.act("offer", 1.3, at=q)
        t = box(ctx, q)
        if t is None:
            continue
        for it in L:
            i = next((j for j, s in enumerate(n.inv.slots) if s is it), None)
            if i is None:
                continue
            left = put_in(t["inv"], {a: v for a, v in it.items() if a not in ("pl", "fr")})
            n.inv.slots[i] = left
            k += 1 if left is None else 0
        ctx.world.set_tile(q[0], q[1], q[2], t)
        n.inv._touch()
        c.did += 1
    return k


@runs("larder", "away")
def _away(c, tg):
    """Everything out of the bag but what is in the belt: where the rest of it is."""
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    if not (yield from c.to_owner(2.4)):
        return
    if not stores(n, ctx, centre(n, ctx)[0]):
        return c.say("e_put_none", 1.0)
    yield from c.act("offer", 1.4, at=p.pos)
    held = p.held()
    for i in range(9, len(p.inv.slots)):
        it = p.inv.slots[i]
        if it is None or it is held or it["k"] == HEAD or it.get("lock") or None not in n.inv.slots:
            continue
        p.inv.slots[i] = n.inv.add(it)
    p.inv._touch()
    ctx.s.push_inventory()
    k = yield from _put_by(c, lambda it: True)
    c.say("e_put" if k else "e_put_none", 1.0, n=k)
    if any(n.inv.slots) and (yield from c.to_owner(2.4)):
        hand_over(n, ctx)                                        # (what there was no room for)


@runs("larder", "sort")
def _sort(c, tg):
    n, ctx = c.n, c.ctx
    boxes = stores(n, ctx, centre(n, ctx)[0])
    if len(boxes) < 2:
        return c.say("e_put_none", 1.0)
    where, moved = {}, 0
    for q in boxes:                                              # (each kind goes where there is most of it already)
        for s in (box(ctx, q) or {}).get("inv", ()):
            if s:
                where.setdefault(s["k"], {}).setdefault(q, 0)
                where[s["k"]][q] += s["n"]
    home = {k: max(v, key=v.get) for k, v in where.items() if len(v) > 1}
    for q in boxes:
        t = box(ctx, q)
        if t is None or not any(s and home.get(s["k"], q) != q for s in t["inv"]):
            continue
        g = nav.nearest_standable(ctx.world, q[0], q[1], q[2], 2)
        if g is None:
            continue
        try:
            yield from c.walk(g, near=1.4)
        except Bother:
            continue
        yield from c.act("offer", 1.2, at=q)
        t = box(ctx, q)
        for i, s in enumerate(t["inv"]):
            if s and home.get(s["k"], q) != q and None in n.inv.slots:
                t["inv"][i] = n.inv.add(s)
                moved += 1
        ctx.world.set_tile(q[0], q[1], q[2], t)
    if moved:
        yield from _put_by(c, lambda it: True)
    c.say("e_sorted", 1.0, n=moved)


@runs("larder", "bring")
def _bring(c, tg):
    n, ctx = c.n, c.ctx
    k = tg.get("k")
    for q in stores(n, ctx, centre(n, ctx)[0]):
        t = box(ctx, q)
        if t is None or not any(s and s["k"] == k for s in t["inv"]):
            continue
        g = nav.nearest_standable(ctx.world, q[0], q[1], q[2], 2)
        if g is None:
            continue
        yield from c.walk(g, near=1.4)
        c.fx("drawer", q)
        yield from c.act("offer", 1.2, at=q)
        t = box(ctx, q)
        i = next((j for j, s in enumerate(t["inv"]) if s and s["k"] == k), None)
        if i is None:
            continue
        nm = I.name_of(t["inv"][i]).lower()
        t["inv"][i] = n.inv.add(t["inv"][i])
        ctx.world.set_tile(q[0], q[1], q[2], t)
        if (yield from c.to_owner(2.4)):
            hand_over(n, ctx, keep=lambda it: it["k"] != k)
            c.fx("drawer")
            c.say("e_bring", 1.0, thing=nm)
            c.did += 1
        return
    c.say("e_bring_none", 1.0)


# ====================================================================== 16. the breaking wheel
@job("wheel", "keeping them off the rows", (("herd", "Bring the animals in"),))
def _f_wheel(n, ctx, c, r, now):
    L = scan(n, ctx, "crops", c, 12, -3, 3, lambda v: B.SHAPE[v] == "crop", 40.0)
    rt, best = ctx.s.creatures.rt, None
    for q in ctx.s.creatures.near(c, r + 6.0):
        if q.owner is not None or q.pull is not None and q.pull[2] > rt or q.species in ("dog", "cat", "bee", "fish") or float(q.spec.get("mass", 1)) > 260:
            continue
        d = min((math.dist(x, q.pos) for x in L), default=99.0) if L else math.dist(q.pos, c) * 0.8
        if d < 8.0 and (best is None or d < best[0]):
            best = (d, q)
    return (1.05, {"p": list(best[1].pos), "c": best[1].id}) if best else None


@runs("wheel")
def _r_wheel(c, tg):
    n, ctx = c.n, c.ctx
    q = ctx.s.creatures.get(tg["c"])
    if q is None or not (yield from c.up_to(q.id, 4.6, 12.0, run=True)):
        return
    what = "a " + (q.label() if callable(getattr(q, "label", None)) else str(q.species).replace("_", " ")).lower()
    c.fx("shriek")
    c.say("e_shoo" if random.random() < 0.5 else "e_wheel", 0.6, what=what)
    for x in ctx.s.creatures.near(q.pos, 8.0):
        if x.owner is None:
            x.pull = (n.pos[0], n.pos[2], ctx.s.creatures.rt + 9.0, -1)
    yield from c.act("work", 1.8, at=q.pos)
    c.did += 1


@runs("wheel", "herd")
def _herd(c, tg):
    """Round the back of them, and home."""
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    at = list((n.ad.get("post") or p.pos)[:3])
    cs = ctx.s.creatures
    L = [q for q in cs.near(at, 48.0) if q.species in FARM and q.owner in (None, p.id) and math.dist(q.pos, at) > 4.0]
    if not L:
        return c.say("e_herd_none", 1.0)
    c.say("e_herd", 1.0, n=len(L))
    for _ in range(4):
        far = max(L, key=lambda q: math.dist(q.pos, at))
        dx, dz = far.pos[0] - at[0], far.pos[2] - at[2]
        d = math.hypot(dx, dz) or 1.0
        g = nav.nearest_standable(ctx.world, int(far.pos[0] + dx / d * 4), int(far.pos[1] + 0.05), int(far.pos[2] + dz / d * 4), 3, ground=True)
        for q in L:
            q.pull = (at[0], at[2], cs.rt + 26.0, 1)
        if g is not None:
            try:
                yield from c.walk(g, near=2.0, run=True)
            except Bother:
                pass
        c.fx("shriek")
        yield from c.act("work", 1.6, at=far.pos)
        L = [q for q in L if q.alive and math.dist(q.pos, at) > 5.0]
        if not L:
            break
    c.did += 1


# ====================================================================== 17. the clinker
@job("clinker", "raking out flues", (("brush", "Scrape me clean"), ("flues", "Rake out the flues here"), ("give", "Give me the coal you have found", "now")))
def _f_clinker(n, ctx, c, r, now):
    L = scan(n, ctx, "flues", c, 11, -3, 5, lambda v: PL.KIND[v] in ("hearth", "stove") or B.BLOCKS[v]["name"] in ("furnace", "smelter", "forge", "blast_furnace", "campfire"), 60.0)
    L = [q for q in L if now - last(n, q) > DAY * 0.7]
    if L:
        return 0.7, {"p": list(min(L, key=lambda q: math.dist(q, n.pos)))}
    for d, o in people(ctx, n.pos, 11.0, droids=True):
        if o is not n and o.body.hygiene < 0.42 and now - last(n, o.id) > 600.0 and not o.combat:
            return 0.62, {"p": list(o.pos), "who": o.id}
    return None


@runs("clinker")
def _r_clinker(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("who"):
        did(n, tg["who"], ctx.now())
        if (yield from c.up_to(tg["who"], 1.9, 12.0)):
            yield from _brush(c, tg["who"])
        return
    q = tuple(int(v) for v in tg["p"])
    did(n, q, ctx.now())
    g = nav.nearest_standable(ctx.world, q[0], q[1], q[2], 2)
    if g is None:
        raise Bother("no way to it")
    yield from c.walk(g, near=1.5)
    c.say("e_clinker", 0.4)
    c.fx("soot", q)
    yield from c.act("sweep", 3.6, at=q)
    k = random.randint(1, 3)
    n.inv.add(I.make("coal", k))
    n.body.hygiene = max(0.1, n.body.hygiene - 0.05)
    c.did += 1
    c.say("e_soot", 0.4, n=k)


def _brush(c, who):
    n, ctx, p = c.n, c.ctx, c.ctx.s.player
    pos = ctx.entity_pos(who)
    c.say("e_brush", 1.0 if who == p.id else 0.6)
    c.fx("soot", pos)
    yield from c.act("sweep", 2.8, at=pos)
    b = p.body if who == p.id else ctx.active[who].body if who in ctx.active else None
    if b is None or math.dist(ctx.entity_pos(who) or (0, -99, 0), n.pos) > 4.0:
        return
    b.hygiene = min(1.0, b.hygiene + 0.4)
    c.did += 1
    if who == p.id:
        ctx.s.notify("info", "It has had the top layer off you, with wire. What is under it is clean.")
        n.mind.adjust(who, like=0.02, familiarity=0.03)
    else:
        o = ctx.active[who]
        o.mind.feel("contentment", 0.25, n.id, "it took the dirt off, and stopped when it got to me", None, ctx.now())
        o.mind.adjust(n.id, like=0.04, familiarity=0.05)
        if is_android(o):
            DU.M(ctx).look_changed(o)


@runs("clinker", "brush")
def _brush_me(c, tg):
    if (yield from c.to_owner(2.0)):
        yield from _brush(c, c.ctx.s.player.id)


@runs("clinker", "flues")
def _flues(c, tg):
    n, ctx = c.n, c.ctx
    for _ in range(8):
        got = _f_clinker(n, ctx, about(c, tg), 15.0, ctx.now())
        if got is None or got[1].get("who"):
            break
        try:
            yield from _r_clinker(c, got[1])
        except Bother:
            continue
    if not c.did:
        c.say("e_clinker", 1.0)


# ====================================================================== 18. the choir
@job("choir", "singing", (("tune", "Have them sing something else"), ("purse", "Open the hand", "now")))
def _f_choir(n, ctx, c, r, now):
    if now - last(n, "play") < 60.0:
        return None
    k = len(people(ctx, n.pos, 15.0)) + (1 if math.dist(ctx.s.player.pos, n.pos) < 15.0 else 0)
    return (min(0.95, 0.5 + 0.1 * k), {"p": list(n.pos)}) if k else None


@runs("choir")
@runs("choir", "tune")
def _r_choir(c, tg):
    n, ctx = c.n, c.ctx
    did(n, "play", ctx.now())
    if c.fn == "tune" or random.random() < 0.4:
        n.ad["tune_n"] = (int(n.ad.get("tune_n", 0)) + 1) % 9
    k = int(n.ad.get("tune_n", 0))
    c.say("e_tune" if c.fn == "tune" else "e_choir", 1.0 if c.fn == "tune" else 0.6, n=k + 1)
    c.fx("choir", tune=k)
    for i in range(7):
        yield from c.act("play", 3.0)
        now = ctx.now()
        for d, o in people(ctx, n.pos, 13.0):
            o.mind.needs["fun"] = min(1.0, o.mind.needs.get("fun", 0.5) + 0.04 + 0.03 * (o.phen or {}).get("temper", {}).get("musicality", 0.5))
            o.mind.feel("joy", 0.12, n.id, "thirteen of them, in the street, all together", None, now)
            if d < 9.0 and o.age > 10 and o.wallet > 2.0 and random.random() < 0.05 + 0.08 * o.tags.get("generous", 0) + 0.05 * o.tags.get("kind", 0) and now - last(n, "¤" + o.id) > 300.0:
                did(n, "¤" + o.id, now)
                o.wallet -= 1.0
                n.ad["purse"] = round(float(n.ad.get("purse", 0.0)) + 1.0, 2)
                c.fx("coin")
                c.say("e_coin", 0.7)
    c.did += 1


# ====================================================================== 19. the paviour
@job("paviour", "mending the road", (("fill", "Fill the holes round here"), ("mark", "Start a road here", "now"), ("pave", "Lay it to where I stand")))
def _f_paviour(n, ctx, c, r, now):
    E = DU.M(ctx).errands
    best = None
    for q, h in E.roads.items():
        if now - h[2] > 14.0 and math.dist(q, n.pos) < 45.0 and not ctx.world.get(*q) and now - last(n, q) > 30.0:
            d = math.dist(q, n.pos)
            if best is None or d < best[0]:
                best = (d, q)
    if best:
        return 1.1, {"p": list(best[1]), "road": 1}
    L = [q for q in scan(n, ctx, "road", c, 9, -3, 1, lambda v: v in ROAD, 50.0) if now - last(n, q) > 500.0 and stands(ctx.world, q[0], q[1] + 1, q[2])]
    return (0.42, {"p": list(random.choice(L))}) if L else None


@runs("paviour")
def _r_paviour(c, tg):
    n, ctx, w = c.n, c.ctx, c.ctx.world
    q = tuple(int(v) for v in tg["p"])
    did(n, q, ctx.now())
    g = nav.nearest_standable(w, q[0], q[1] + 1, q[2], 2)
    if g is None:
        raise Bother("no way to it")
    yield from c.walk(g, near=1.7 if tg.get("road") else 0.8)
    c.say("e_paviour", 0.3)
    for _ in range(3):
        c.fx("thump", q)
        yield from c.act("work", 1.0, at=q)
    E = DU.M(ctx).errands
    h = E.roads.get(q)
    if h is not None and not w.get(*q) and not ctx.occupies(*q):
        w.set(q[0], q[1], q[2], int(h[0]), int(h[1]), ("npc", n.id))
        E.roads.pop(q, None)
        c.did += 1


def _setts(n):
    return int(n.ad.get("setts", 40)) + sum(it["n"] for it in n.inv.slots if it and it["k"] in STONES)


def _sett(n):
    """One stone, out of the jaws - or out of its bag."""
    for i, it in enumerate(n.inv.slots):
        if it and it["k"] in STONES:
            n.inv.take_slot(i, 1)
            return True
    if n.ad.get("setts", 40) > 0:
        n.ad["setts"] = n.ad.get("setts", 40) - 1
        return True
    return False


def _indoors(ctx, x, y, z):
    """Is that somebody's floor?  (A plot is wider than its house: a palace has lawns, and a road may cross them.)"""
    return ctx.s.townreg.building_at(x, z) is not None and not outdoors(ctx, (x, y, z))


@runs("paviour", "pave")
def _pave(c, tg):
    """From where they said to where they stand: two stones wide, along the way one would walk it."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    a, b = n.ad.get("road"), cell(ctx.s.player.pos)
    if not a or math.dist(a, b) < 3.0:
        return c.say("e_nopave", 1.0)
    if _setts(n) < 2:
        return c.say("e_nostone", 1.0)
    path = nav.PathSearch(w, tuple(a), b, 14000, near=1.0)                 # (across a field that is a second's work: some of it a step, as everybody's)
    while not path.step(ctx.path_budget(n, 400) if TURNS.few(c.dt) else 1 << 30):
        n.vel[0] = n.vel[2] = 0.0
        n.anim, n.pose = "look_around", None
        yield
    path = [tuple(q[:3]) for q in path.result] if path.result else None
    if not path:
        return c.say("e_nopave", 1.0)
    k = 0
    for i, q in enumerate(path):
        nx = path[min(i + 1, len(path) - 1)]
        dx, dz = nx[0] - q[0], nx[2] - q[2]
        side = (-(dz > 0) + (dz < 0), (dx > 0) - (dx < 0)) if dx or dz else (1, 0)
        cells = [(q[0], q[1] - 1, q[2]), (q[0] + side[0], q[1] - 1, q[2] + side[1])]
        todo = [x for x in cells if w.get(*x) in SOIL and (not w.get(x[0], x[1] + 1, x[2]) or B.REPLACEABLE[w.get(x[0], x[1] + 1, x[2])]) and not _indoors(ctx, x[0], x[1] + 1, x[2])]
        if not todo:
            continue
        if math.dist(q, n.pos) > 2.2:
            try:
                yield from c.walk(q, near=1.6, nodes=1500)
            except Bother:
                continue
        for x in todo:
            if not _sett(n):
                n.ad["road"] = list(q)
                c.say("e_pave", 1.0, n=k)
                c.say("e_nostone", 1.0)
                return
            if w.get(x[0], x[1] + 1, x[2]):
                w.set(x[0], x[1] + 1, x[2], 0, 0, ("npc", n.id))
            w.set(x[0], x[1], x[2], COBBLE, 0, ("npc", n.id))
            k += 1
        if i % 2 == 0:
            c.fx("thump", q)
        yield from c.act("work", 0.34, at=q)
    n.ad["road"] = None
    c.did += 1
    c.say("e_pave", 1.0, n=k)
    n.mind.feel("pride", 0.4, None, "there's a road there now", None, ctx.now())
    n.mind.remember(ctx.now(), "work", "I laid a road, %d stones of it" % k, ctx.s.player.id, list(b), 0.5, 0.6, tags=["android", "work"])


@runs("paviour", "fill")
def _fill(c, tg):
    """Pits (not steps, not ditches, not somebody's cellar): brought up level with what is round them."""
    n, ctx, w = c.n, c.ctx, c.ctx.world
    x0, y0, z0 = cell(about(c, tg))
    top = {}
    for dx in range(-10, 11):
        for dz in range(-10, 11):
            g = ground(w, x0 + dx, y0, z0 + dz, 3, 6)
            if g is not None:
                top[(x0 + dx, z0 + dz)] = g[1]
    pits = []
    for (x, z), y in top.items():
        ring = [top.get((x + dx, z + dz)) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if dx or dz]
        ring = [v for v in ring if v is not None]
        hi = sorted(ring)[len(ring) // 2] if len(ring) >= 6 else y
        if 1 <= hi - y <= 4 and sum(1 for v in ring if v >= hi) >= 4 and not _indoors(ctx, x, hi, z) and w.get(x, y, z) in (0, None) and w.get(x, y - 1, z) in SOIL | {B.bid("stone"), COBBLE}:
            pits.append((x, y, z, hi))
    k = 0
    for x, y, z, hi in sorted(pits, key=lambda q: math.dist(q[:3], n.pos))[:24]:
        g = nav.nearest_standable(w, x, hi, z, 2) or (x, y, z)
        try:
            yield from c.walk(g, near=1.8, nodes=1800)
        except Bother:
            continue
        like = w.get(x, y - 1, z)
        for yy in range(y, hi):
            if ctx.occupies(x, yy, z) or not _sett(n):
                break
            w.set(x, yy, z, like if like in SOIL else B.bid("dirt"), 0, ("npc", n.id))
            k += 1
        c.fx("thump", (x, hi, z))
        yield from c.act("work", 0.8, at=(x, hi, z))
    if k:
        c.did += 1
    c.say("e_fill" if k else "e_nofill" if _setts(n) else "e_nostone", 1.0, n=k)


# ====================================================================== 20. the courser
def _lost_heads(n, ctx, r):
    """The ones nobody has picked up: [(id, where)], the nearest first."""
    m, out = DU.M(ctx), []
    for aid in m.ids:
        sm = ctx.index.get(aid) or {}
        o = ctx.active.get(aid)
        pos = o.pos if o is not None else sm.get("pos")
        if not sm.get("alive") or not pos or not (o.thing if o is not None else sm.get("thing")) or math.dist(pos, n.pos) > r:
            continue
        ad = o.ad if o is not None else {}
        if ad.get("at") or ad.get("carried") or sm.get("carrier") or sm.get("at") or o is not None and o.form() != "head":
            continue
        if ad.get("own") in (None,) or o is None and not sm.get("own"):
            out.append((aid, list(pos)))
    out.sort(key=lambda q: math.dist(q[1], n.pos))
    return out


LEADS = (("home", "Take me home"), ("clinic", "Take me to a doctor"), ("tavern", "Take me somewhere warm"), ("store", "Take me to a shop"), ("android_factory", "Take me to the Android Factory"), ("town", "Take me to the nearest town"))
STORE_OF = {"clinic": ("clinic",), "tavern": ("tavern", "inn", "coffee_shop", "eatery"), "store": ("general_store", "convenience_store", "market_hall"), "android_factory": ("android_factory",)}


def _where(n, ctx, k):
    """(what it is called, the cell to go to), or None."""
    p, reg = ctx.s.player, ctx.s.townreg
    if k == "home":
        e = reg.by_key.get(p.home) if p.home else None
        if e is not None and e.get("outside"):
            return "home", list(e["outside"][:3])
        at = p.waypoint or (p.spawn if isinstance(p.spawn, (list, tuple)) else None)
        return ("home", [int(v) for v in at[:3]]) if at else None
    if k == "town":
        L = [t for t in ctx.s.towns if t.get("status") != "ruins" and t.get("type") != "ruins"]
        t = min(L, key=lambda t: math.hypot(t["x"] - n.pos[0], t["z"] - n.pos[2]), default=None)
        return (t["name"], [int(t["x"]), int(t.get("h", n.pos[1]) or n.pos[1]) + 1, int(t["z"])]) if t else None
    best = None
    for L in reg.buildings.values():
        for e in L:
            if e.get("status") == "built" and (e.get("store") in STORE_OF[k] or e.get("kind") in STORE_OF[k]) and e.get("outside"):
                d = math.dist(e["outside"][:3], n.pos)
                if d < 260.0 and (best is None or d < best[0]):
                    best = (d, e)
    return (best[1].get("name") or "the " + str(best[1].get("label") or k).replace("_", " ").lower(), list(best[1]["outside"][:3])) if best else None


@job("courser", "going ahead with the light", (("lost", "Is anybody lying about out there?"),), pal=False)
def _f_courser(n, ctx, c, r, now):
    if n.id in ctx.s.player.party or ctx.s.clock.daylight() > 0.45:
        return None
    for d, o in people(ctx, n.pos, 16.0, kids=lambda o: o.age > 5):
        if outdoors(ctx, list(o.pos)) and now - last(n, o.id) > 300.0 and o.anim in ("walk", "idle") and not o.combat:
            return 0.7, {"p": list(o.pos), "who": o.id}
    return None


@runs("courser")
def _r_courser(c, tg):
    """Somebody walking home in the dark: a light, a little way in front of them."""
    n, ctx = c.n, c.ctx
    o = ctx.active.get(tg["who"])
    did(n, tg["who"], ctx.now())
    if o is None or not (yield from c.up_to(o.id, 3.0, 12.0, run=True)):
        return
    c.say("e_courser", 0.6)
    t0 = c.t
    while c.t - t0 < 28.0 and o.alive and o.id in ctx.active:
        v = [o.vel[0], o.vel[2]]
        sp = math.hypot(*v)
        if sp < 0.3 and math.dist(o.pos, n.pos) < 5.0:
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "idle"
            yield
            continue
        ah = [o.pos[0] + (v[0] / sp * 4.0 if sp > 0.3 else 0), o.pos[1], o.pos[2] + (v[1] / sp * 4.0 if sp > 0.3 else 0)]
        g = nav.nearest_standable(ctx.world, int(ah[0]), int(ah[1] + 0.05), int(ah[2]), 2)
        if g is None:
            break
        yield from c.walk(g, near=1.0, run=True, nodes=1200)
    now = ctx.now()
    o.mind.needs["safety"] = min(1.0, o.mind.needs.get("safety", 0.6) + 0.15) if "safety" in o.mind.needs else o.mind.needs.get("safety", 0.6)
    if o.mind.emotions.get("fear"):
        o.mind.emotions["fear"] *= 0.5
    o.mind.adjust(n.id, like=0.06, trust=0.06, familiarity=0.05)
    o.mind.remember(now, "kindness", "%s went in front of me with a cold light, all the way, and never once looked round to see if I was there" % n.d["first"], n.id, [round(q) for q in o.pos], 0.35, 0.35, tags=["android"])
    c.did += 1


@runs("courser", "lead")
@runs("courser", "lost")
def _lead(c, tg):
    """In front, and standing at every corner till they have caught up."""
    n, ctx, p, w = c.n, c.ctx, c.ctx.s.player, c.ctx.world
    if c.fn == "lost":
        L = [q for q in _lost_heads(n, ctx, 170.0)]
        if not L:
            return c.say("e_lost_none", 1.0)
        aid, at = L[0]
        c.say("e_lost", 1.0, dir=way(n.pos, at), dist=int(math.dist(at, n.pos)))
        name = ctx.name_of(aid)
    else:
        got = _where(n, ctx, tg.get("k"))
        if got is None:
            return c.say("e_nolead", 1.0)
        name, at = got
        c.say("e_lead", 1.0, where=name, dist=int(math.dist(at, n.pos)))
    c.fx("tone")
    waited, bad = 0.0, 0
    c.t = 0.0
    while math.hypot(at[0] - n.pos[0], at[2] - n.pos[2]) > 3.4:
        dx, dz = at[0] - n.pos[0], at[2] - n.pos[2]
        d = math.hypot(dx, dz)
        leg = min(d, 15.0 if bad < 2 else 8.0)
        a = math.atan2(dx, dz) + (0.0 if not bad else random.uniform(-0.9, 0.9))
        x, z = int(n.pos[0] + math.sin(a) * leg), int(n.pos[2] + math.cos(a) * leg)
        g = nav.nearest_standable(w, x, int(n.pos[1] + 0.05), z, 5, ground=True) if d > 3.4 else cell(at)
        if g is None:
            y = w.surface_y(x, z)
            g = nav.nearest_standable(w, x, int(y) + 1, z, 4) if y else None
        try:
            if g is None:
                raise Bother("no ground there")
            yield from c.walk(g, near=1.4, run=math.dist(p.pos, n.pos) < 14.0, nodes=6000)
            bad = 0
        except Bother:
            bad += 1
            if bad > 7:
                return c.say("e_nolead", 1.0)
            continue
        while math.dist(p.pos, n.pos) > 8.0:
            n.vel[0] = n.vel[2] = 0.0
            n.anim = "idle"
            n.look, n.look_t = ("ent", p.id), ctx.now()
            waited += c.dt
            if waited > 9.0 and random.random() < c.dt * 0.12:
                c.fx("tone")
                c.say("e_wait", 1.0)
            if waited > 150.0:
                return
            c.t = min(c.t, 60.0)
            yield
        c.t = min(c.t, 60.0)
    c.fx("tone")
    flag(n, "hp")
    c.say("e_there", 1.0)
    c.did += 1
    yield from c.act("work", 2.5)
    flag(n, "hp", 0)


# ====================================================================== the lot of them
class Errands:
    def __init__(self, m):
        self.m = m
        self.roads = {}                       # cell -> [block, meta, when]: streets with a hole in them (the paviour's)
        self.t = self.t2 = 0.0
        self.spots = {}                       # what has been called out, and when
        self.yard = YD.Yard(m)                # whose they are made of, and who says so

    @property
    def s(self):
        return self.m.s

    @property
    def mgr(self):
        return self.m.s.npcs

    def to_json(self):
        return {"roads": [[list(k), v] for k, v in list(self.roads.items())[-200:]]}

    def load(self, d):
        self.roads = {tuple(k): v for k, v in (d or {}).get("roads") or ()}

    def on_broken(self, c, bid, meta, now):
        """A hole in a street of a town."""
        if bid in ROAD and self.s.townreg.town_at(c[0], c[2]) is not None and self.s.townreg.building_at(c[0], c[2]) is None:
            self.roads[c] = [bid, meta, round(now, 1)]
            if len(self.roads) > 260:
                self.roads.pop(next(iter(self.roads)))

    # ------------------------------------------------------------------ without thinking
    def step(self, dt, now):
        self.t += dt
        self.t2 += dt
        if self.t < 0.5:
            return
        tick, self.t = self.t, 0.0
        covers, slow = [], self.t2 > 1.6
        if slow:
            self.t2 = 0.0
        for n in list(self.mgr.active.values()):
            if not is_android(n) or not n.alive:
                continue
            k = chassis(n)
            if k is None:
                continue
            try:
                if n.ad.get("load"):
                    flag(n, "ld")
                if k == "knacker" and slow:
                    _hang(n)
                elif k == "scaffold":
                    flag(n, "rg", 1 if n.ad.get("rungs") else 0)
                if n.thing or n.body.unconscious:
                    if n.ad.get("rungs"):
                        fold(n, self.mgr, say=False)
                    continue
                if k == "pall" and n.__dict__.get("_sp", {}).get("um"):
                    covers.append((n.pos[0], n.pos[1], n.pos[2], 1.95))
                elif k == "scour" and abs(n.vel[0]) + abs(n.vel[2]) > 0.1:
                    for o in self.s.stains.near(n.pos, 0.8):
                        self.s.stains.wash(o.id, 0.6)
                elif k == "scaffold" and n.ad.get("rungs") and (math.dist(self.s.player.pos, n.pos) > 34.0 or now - n.__dict__.setdefault("_rung_t", now) > 420.0):
                    fold(n, self.mgr)
                elif k == "paviour" and n.ad.get("setts", 40) < 40:
                    n.ad["setts"] = min(40, n.ad["setts"] + tick * 60.0 / DAY)
                if slow and k in ("vigil", "courser"):
                    self.keep_watch(n, k, now)
            except Exception:
                errors.report("a yard machine by itself: %s" % k, who=n.id)
        self.s.weather.covers = covers
        if slow:
            self.yard.step(now)

    def keep_watch(self, n, k, now):
        """An eye out: whatever means harm and is near, called out once - with a light on it."""
        far = 28.0 if k == "vigil" else 17.0
        if k == "vigil" and self.s.clock.daylight() > 0.55 and not n.ad.get("watch"):
            return
        p, got = self.s.player, None
        for c in self.s.creatures.near(n.pos, far):
            if (c.hostile or c.state in ("hunt", "charge", "attack") and c.target is not None and c.target not in self.s.creatures.items) and not self.mgr.is_vermin(c.id) and now - self.spots.get((n.id, c.id), -1e9) > 45.0:
                got = (c.id, c.pos, "a " + (c.label() if callable(getattr(c, "label", None)) else str(c.species).replace("_", " ")).lower())
                break
        if got is None:
            for o in self.mgr.active.values():
                if o.alive and o is not n and (o.combat == p.id or o.d.get("species") == "hollow" and o.d.get("temper") != "kind") and math.dist(o.pos, n.pos) < far and now - self.spots.get((n.id, o.id), -1e9) > 60.0:
                    got = (o.id, o.pos, "one of the Hollow" if o.d.get("species") == "hollow" else o.d["first"] + ", with a face on")
                    break
        if got is None:
            return
        self.spots[(n.id, got[0])] = now
        if len(self.spots) > 200:
            self.spots = {q: t for q, t in self.spots.items() if now - t < 120.0}
        d, w = int(math.dist(got[1], n.pos)), way(n.pos, got[1])
        AP.say(self.mgr, n, "e_spot", force=True, **caps({"what": got[2], "dir": w, "dist": d}))
        self.fx(n, "spot" if k == "vigil" else "tone", got[1])
        self.mgr.hear_noise(n.pos, 1.3, "alarm", n.id)
        n.look, n.look_t = ("ent", got[0]), now
        for _, o in people(self.mgr, n.pos, 30.0):
            lk = o.d.setdefault("lkp", {})
            lk[got[0]] = [[round(v, 1) for v in got[1]], round(now, 1), False]      # (told of it, not seen: npcs.known_pos)
        if n.ad.get("own") == p.id and math.dist(p.pos, n.pos) < 60.0:
            words = "%s: %s, %s, %d paces." % (n.d["first"], got[2], w, d)
            if p.sleeping:
                self.s.interact.wake(None, words)
            else:
                self.s.notify("warn", words)

    def fx(self, n, a, pos=None, **kw):
        self.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": n.id, "pos": [round(v, 2) for v in (pos or n.pos)]}, **kw))

    # ------------------------------------------------------------------ from its window
    def view(self, n):
        """A line about how its work stands, and the buttons that go with it: (note, [[op, words, "job"]])."""
        k = chassis(n)
        if k is None or n.thing or n.body.unconscious:
            return None, []
        ad, p, J = n.ad, self.s.player, JOBS[k]
        mine = ad.get("own") == p.id
        out = []
        for q in J.asks:
            now_ = len(q) > 2
            if not mine and k not in ("feeder", "choir", "lung", "courser", "bearer", "glazier", "clinker") or q[0] == "fold" and not ad.get("rungs") or q[0] == "climb" and ad.get("rungs") \
                    or q[0] == "pave" and not ad.get("road") or q[0] == "open" and ad.get("um") or q[0] == "close" and not ad.get("um") or q[0] == "purse" and not mine or q[0] == "mark" and ad.get("road") \
                    or q[0] == "watch" and (ad.get("watch") or not mine) or not mine and q[0] in ("panes", "flues", "give", "carry", "tune"):
                continue
            out.append(["ask:" + q[0], q[1], "now" if now_ else "job"])
        if k == "vigil" and mine and ad.get("watch"):
            out.append(["ask:unwatch", "Stand down", "now"])
        if k == "paviour" and mine and ad.get("road"):
            out.append(["ask:unmark", "Never mind the road", "now"])
        if k == "courier":
            it = p.held()
            for i in self._known(n):
                out.append(["ask:send:" + i, ("Take my %s to %s" % (I.name_of(it).lower(), self.mgr.name_of(i))) if it else "Something for %s" % self.mgr.name_of(i), "job"])
        if k == "knacker" and not mine:                           # (what he has on the rail he will part with: it is what it is there for)
            for i, it in enumerate(n.inv.slots):
                if it and it["k"] == PART and P.ok(it.get("ap")):
                    out.append(["ask:buy:%d" % i, "The %s, %s (¤%d)" % (P.name(it["ap"]).lower(), P.q_word(it["ap"]).lower(), _asks(it)), "now"])
            out = out[:7]
        if k == "larder" and mine:
            seen = {}
            for q in stores(n, self.mgr, centre(n, self.mgr)[0]):
                for s in (box(self.mgr, q) or {}).get("inv", ()):
                    if s:
                        seen[s["k"]] = seen.get(s["k"], 0) + s["n"]
            rank = lambda kk: ((I.get(kk) or {}).get("cat") in ("food", "ammo", "medical", "weapon", "tool"), seen[kk])
            for kk in sorted(seen, key=rank, reverse=True)[:6]:
                out.append(["ask:bring:" + kk, "Bring me the %s (%d)" % (I.label(kk).lower() if hasattr(I, "label") else (I.get(kk) or {}).get("name", kk).lower(), seen[kk]), "job"])
        if k == "courser" and mine:
            out += [["ask:lead:" + a, b, "job"] for a, b in LEADS]
        note = {"feeder": lambda: "%d cups left in the boiler." % ad.get("tea", 12), "courier": lambda: "%d in the tubes." % len(ad.get("mail") or ()), "maw": lambda: "%d things in the hopper." % sum(1 for s in n.inv.slots if s),
                "choir": lambda: "¤%d in the hand." % ad.get("purse", 0), "paviour": lambda: "%d stones in the jaws." % _setts(n), "gibbet": lambda: "%d lights in its hands." % sum(s["n"] for s in n.inv.slots if s and s["k"] in LIGHTS),
                "bearer": lambda: "Closed round %s." % ad["load"]["name"] if ad.get("load") else "%d carried." % len(ad.get("dead") or ()), "vigil": lambda: "All its eyes on you." if ad.get("watch") else None,
                "knacker": lambda: "%d on the rail." % len(_rail(n)), "scaffold": lambda: "Holding on to the wall." if ad.get("rungs") else None, "pall": lambda: "Open." if n.__dict__.get("_sp", {}).get("um") else "Shut."}.get(k, lambda: None)()
        return note, out

    def _known(self, n):
        """Whom a letter could go to: whoever here knows whoever is sending it best."""
        p, L = self.s.player, []
        for o in self.mgr.active.values():
            if o is n or not o.alive or is_android(o) and o.thing or o.d.get("species"):
                continue
            r = o.mind.rel.get(p.id)
            if r and r.get("familiarity", 0) > 0.02:
                L.append((r["familiarity"] + max(0.0, r.get("like", 0)), o.id))
        L.sort(reverse=True)
        return [i for _, i in L[:4]]

    def ask(self, conn, n, op, now):
        """A button: done where it stands, or taken on as the next thing it does."""
        k = chassis(n)
        if k is None or n.thing or n.body.unconscious:
            return
        fn, _, arg = op.partition(":")
        p, ad, mgr = self.s.player, n.ad, self.mgr
        if "ask:" + op not in [b[0] for b in self.view(n)[1]]:
            return
        say = lambda key, **kw: AP.say(mgr, n, key, force=True, **caps(kw))
        if fn == "saw":
            L = [q for q in ad.get("saw") or () if now - q[0] < 3 * DAY]
            if not L:
                return say("e_saw_none")
            t, who, what, where = L.pop()
            ad["saw"] = L
            self.m.notify(conn, "%s, %s: %s." % (mgr.name_of(who), where, what))
            return say("e_saw", who=mgr.name_of(who), what=what, where=where)
        if fn == "cough" or fn == "give":
            if not any(s for s in n.inv.slots):
                return say("e_fetch_none" if fn == "cough" else "e_give_none")
            L = hand_over(n, mgr)
            self.m.notify(conn, "%s gives you %s." % (n.d["first"], many(L[:5]) + (" and more" if len(L) > 5 else "")))
            self.fx(n, "bale" if fn == "cough" else "pick")
            return say("e_cough" if fn == "cough" else "e_give")
        if fn in ("watch", "unwatch"):
            ad["watch"] = fn == "watch"
            return say("e_vigil") if fn == "watch" else say("r_rest")
        if fn == "scan":
            L = []
            for c in self.s.creatures.near(n.pos, 48.0):
                if c.hostile and not mgr.is_vermin(c.id):
                    L.append((math.dist(c.pos, n.pos), "a " + (c.label() if callable(getattr(c, "label", None)) else str(c.species)).lower().replace("_", " "), c.pos))
            for o in mgr.active.values():
                if o.alive and o.d.get("species") == "hollow" and math.dist(o.pos, n.pos) < 48.0:
                    L.append((math.dist(o.pos, n.pos), "one of the Hollow", o.pos))
            L.sort(key=lambda q: q[0])
            self.fx(n, "spot", L[0][2] if L else None)
            return say("e_scan", list=many(["%s, %s, %d paces" % (w, way(n.pos, q), d) for d, w, q in L[:4]])) if L else say("e_scan_none")
        if fn == "news":
            did(n, "cry", now)
            text, bad = news(n, mgr)
            self.fx(n, "cry")
            _heard(n, mgr, text, bad)
            return say("e_news", news=text)
        if fn == "survey":
            return self.survey(conn, n, say)
        if fn == "list":
            return say("e_list", names=many((ad.get("dead") or [])[-6:])) if ad.get("dead") else say("e_list_none")
        if fn == "rail":
            if not _rail(n):
                return say("e_rail_none")
            L = hand_over(n, mgr, keep=lambda it: it["k"] != PART)
            _hang(n)
            self.m.notify(conn, "Off the hooks: %s." % many([x.lower() for x in L]))
            self.fx(n, "hook")
            return say("e_rail")
        if fn == "buy":
            it = n.inv.slots[int(arg)] if arg.isdigit() and int(arg) < len(n.inv.slots) else None
            if it is None or it["k"] != PART:
                return say("e_rail_none")
            if p.wallet < _asks(it):
                return self.m.notify(conn, "It wants ¤%d for that." % _asks(it))
            p.wallet -= _asks(it)
            n.ad["purse"] = round(float(n.ad.get("purse", 0.0)) + _asks(it), 2)
            n.inv.slots[int(arg)] = None
            n.inv._touch()
            _hang(n)
            left = p.inv.add({a: v for a, v in it.items() if a not in ("pl", "fr")})
            if left is not None:
                self.s.entities.drop(left, (p.pos[0], p.pos[1] + 0.9, p.pos[2]), owner=None, delay=0.8)
            self.s.push_inventory(conn)
            self.fx(n, "hook")
            return say("e_sold", part=P.name(it["ap"]).lower())
        if fn == "fold":
            return fold(n, mgr)
        if fn in ("open", "close"):
            ad["um"] = 1 if fn == "open" else 0
            flag(n, "um", ad["um"])
            self.fx(n, "unfurl")
            return say("e_open" if ad["um"] else "e_close")
        if fn == "purse":
            k_ = int(ad.get("purse", 0))
            ad["purse"] = 0
            if not k_:
                return say("e_purse_none")
            p.wallet += k_
            self.fx(n, "coin")
            self.s.push_inventory(conn)
            return say("e_purse", n=k_)
        if fn == "mark":
            ad["road"] = list(cell(p.pos))
            self.m.notify(conn, "From here. Walk to where it is to end, and tell %s." % n.d["first"])
            return self.fx(n, "thump", p.pos)
        if fn == "unmark":
            ad["road"] = None
            return
        # ---- and what takes a while
        if fn == "send":
            it = p.held()
            if it is None or it["k"] == HEAD:
                return say("e_post_none")
            one = dict(it, n=1)
            slot = next((i for i, q in enumerate(p.inv.slots) if q is it), None)
            if slot is None:
                return say("e_post_none")
            p.inv.take_slot(slot, 1)
            self.s.push_inventory(conn)
            ad.setdefault("mail", []).insert(0, {"to": arg, "from": p.id, "it": one, "t": round(now, 1)})
            self.fx(n, "post")
            n.next_think = min(getattr(n, "next_think", now), now + 0.6)
            mgr.engaged[n.id] = min(mgr.engaged.get(n.id, 0), now + 1.0)
            return say("e_post_take", thing=I.name_of(one).lower(), who=mgr.name_of(arg))
        if fn == "cry":
            if p.wallet < 5.0:
                return self.m.notify(conn, "It wants ¤5 for that.")
            p.wallet -= 5.0
        ad["ask"] = {"fn": fn, "t": round(now, 1), "arg": dict({"at": [round(v, 1) for v in p.pos]}, **({"k": arg} if arg else {}))}
        mgr.engaged[n.id] = min(mgr.engaged.get(n.id, 0), now + 1.0)
        n.next_think = min(getattr(n, "next_think", now), now + 1.0)
        if n.ad.get("own") == p.id:
            g, w = BD.grudge(n, mgr, None, now)
            say("g_" + w if g > 0.45 and w else "r_yes" if g < 0.25 else "r_gov", what=JOBS[k].du.label)

    def survey(self, conn, n, say):
        """From up there: what there is to see, how far, and a mark on the map for the first of it."""
        p, s, L = self.s.player, self.s, []
        for t in s.towns:
            d = math.hypot(t["x"] - n.pos[0], t["z"] - n.pos[2])
            if 60.0 < d < 1100.0:
                L.append((d, "%s%s" % (t["name"], ", what is left of it" if t.get("type") == "ruins" or t.get("status") == "ruins" else ""), (t["x"], 0, t["z"]), t["name"]))
        for q in getattr(s.wm, "pois", None) or ():
            d = math.hypot(q["x"] - n.pos[0], q["z"] - n.pos[2])
            if 30.0 < d < 700.0:
                nm = str(q.get("name") or q.get("kind") or "something").replace("_", " ")
                L.append((d * 1.15, ("a " + nm.lower()) if not q.get("name") else nm, (q["x"], 0, q["z"]), nm.capitalize()))
        L.sort(key=lambda q: q[0])
        if not L:
            return say("e_scan_none")
        out = L[:4]
        known = {(round(b["x"]), round(b["z"])) for b in p.bookmarks}
        for d, w, q, nm in out:
            if (round(q[0]), round(q[2])) not in known:
                p.bookmarks.insert(0, {"id": "spot:%d,%d" % (q[0], q[2]), "kind": "spot", "name": nm[:32], "x": round(q[0], 1), "z": round(q[2], 1), "sub": None, "at": round(self.mgr.now(), 1)})
                from ..sim.player import clean_bookmarks
                p.bookmarks = clean_bookmarks(p.bookmarks)
                s.app.broadcast({"t": "bookmarks", "list": p.bookmarks})
                self.m.notify(conn, "%s is marked on your map." % nm)
                break
        self.fx(n, "cry")
        return say("e_survey", list=many(["%s, %s, %d paces" % (w, way(n.pos, q), d) for d, w, q, _ in out]))


# ====================================================================== asked in words
WORDS = {
    "gibbet": ((r"\b(light|lamps?|torch\w*|dark)\b", "light"),),
    "glazier": ((r"\b(what|who|anything)\b.*\b(see|seen|saw|know)\b|\bgossip\b", "saw"), (r"\b(windows?|panes?|glass)\b", "panes")),
    "scour": ((r"\b(mop|wash|clean|scrub|blood|floor|mess)\b", "mop"),), "feeder": ((r"\b(broth|soup|cup|drink|thirsty|hungry|cold|warm me|feed me)\b", "pour"),),
    "maw": ((r"\b(cough|spit|up again|give)\b", "cough"), (r"\b(fetch|bring|pick|collect|tidy|gather)\b", "fetch")),
    "vigil": ((r"\bstand down|that('ll| will) do\b", "unwatch"), (r"\b(watch|guard|keep an eye)\b", "watch"), (r"\bout there\b|\b(what|anything).*(see|near|about)\b|\bscan\b", "scan")),
    "lung": ((r"\b(news|happening|heard)\b", "news"), (r"\b(cry|shout|tell every\w+)\b", "cry"), (r"\b(see|look|where)\b", "survey")),
    "bearer": ((r"\bwho\b", "list"), (r"\b(carry|take|bury|body|dead)\b", "carry")),
    "scaffold": ((r"\b(fold|let go|that('ll| will) do|down now)\b", "fold"), (r"\b(climb|let me up|get up|ladder)\b", "climb"), (r"\b(mend|fix|repair|put .* back)\b", "mend")),
    "gullet": ((r"\b(down|below|under|drain|beneath)\b", "below"),), "reaper": ((r"\b(shear|sheep|wool)\b", "shear"), (r"\bgive\b", "give"), (r"\b(crops?|field|harvest|garden|rows?|wheat|cut)\b", "crop")),
    "knacker": ((r"\b(strip|salvage|harvest|scrap|take .* (apart|to pieces))\b", "strip"), (r"\b(fit|attach|put .* on)\b", "fit"), (r"\b(give|hooks?|rail|limbs?|parts?)\b", "rail")),
    "pall": ((r"\b(close|shut|furl|down)\b", "close"), (r"\b(open|up|rain\w*|wet|cover)\b", "open")),
    "larder": ((r"\bput .*(away|by)\b|\b(store|unload)\b", "away"), (r"\b(sort|tidy)\b", "sort")), "wheel": ((r"\b(herd|round (them|the)|animals|cows|sheep|bring them)\b", "herd"),),
    "clinker": ((r"\b(brush|clean|scrape) me\b", "brush"), (r"\b(flues?|chimneys?|sweep|rake|soot)\b", "flues"), (r"\b(coal|give)\b", "give")),
    "choir": ((r"\b(money|hand|earned|takings)\b", "purse"), (r"\b(play|sing|tune|music|song|hymn|another)\b", "tune")),
    "paviour": ((r"\b(fill|holes?|level)\b", "fill"), (r"\b(start|from here)\b", "mark"), (r"\b(pave|road|lay|street)\b", "pave")),
    "courser": ((r"\b(lost|lying|anybody|anyone)\b", "lost"), (r"\bhome\b", "lead:home"), (r"\b(doctor|clinic|hospital|nurse)\b", "lead:clinic"), (r"\b(factory|android)\b", "lead:android_factory"),
                (r"\b(tavern|inn|warm|bar)\b", "lead:tavern"), (r"\b(shop|store|market)\b", "lead:store"), (r"\b(town|city|village)\b", "lead:town")),
}


def heard(n, ctx, who, text, now):
    """Asked for its trade in so many words: {"say", ...}, or None."""
    k = chassis(n)
    if k is None or not text or who != ctx.s.player.id or n.thing:
        return None
    t, E, op = " " + text.lower() + " ", DU.M(ctx).errands, None
    if k == "courier":
        op = next(("send:" + i for i in E._known(n) if ctx.name_of(i).lower() in t and re.search(r"\b(take|bring|give|send|deliver|carry|for|to)\b", t)), None)
    elif k == "larder" and re.search(r"\b(bring|fetch|get|want|need)\b", t):
        ops = [b for b in E.view(n)[1] if b[0].startswith("ask:bring:")]
        op = next((b[0][4:] for b in ops if any(w in t for w in b[1].lower()[13:].split(" (")[0].split() if len(w) > 3)), None)
    op = op or next((fn for rx, fn in WORDS.get(k, ()) if re.search(rx, t)), None)
    if op is None or "ask:" + op not in [b[0] for b in E.view(n)[1]]:
        return None
    n.speech = None
    E.ask(None, n, op, now)
    return {"say": n.speech or AP.X.pick(random, n, "r_yes"), "emotion": None, "like": 0.01, "act": "work"}


def words(n, ctx):
    """For the language model: what it goes about on, and what those legs are for."""
    k = chassis(n)
    if k is None:
        return ""
    J, v = JOBS[k], ST.view(n, "c:errand:" + k)
    return "What you go about on was put together at a yard for one trade, %s, and you do it all day, whoever you were before. It leaves you %s (%s). %s You can be asked to: %s." % (
        J.du.label, v[1], v[2], YD.told(n, ctx), "; ".join(a[1].lower() for a in J.asks) or "do just that")


from . import errand2 as _E2                                                          # noqa: E402,F401  (the twelve of the great works, when they are anywhere else)

__all__ = ["Errands", "Errand", "JOBS", "chassis", "candidates", "flag", "fold", "caps"]
