"""What an android does about a place, and why that and not something else.

Nobody tells it to dust at ten past four.  Everything there is to do about where it belongs (places.py: the shelf that has gone longest,
the plate somebody left, the door standing open, the hole where a window was, the visitor nobody has spoken to) pulls at it at once,
and `weigh` is how hard - out of what the thing needs and who is looking:

    how much it wants doing   x   what the work here is   x   who it is (temperament: the exact one dusts, the warm one goes to whoever is crying)
      x   how it is bound (its governor, its owner, wanting to be of use - or, for a thing of its own, how far all that has let go)
      x   what it is used to (praised for it, told off for it)   x   what its arms are good for   /   how far off it is

The strongest pulls go to the brain as candidates (`candidates`) and stand there against everything else a mind has to answer: fear, a
fight, a friend, a flat cell, a gunshot.  So a library's nandroid shelves books because she cannot leave them lying, stops when somebody
needs her more, drops them when a gun goes off, and comes back to them - `was` keeps the place - when her hands have stopped shaking.
A unit whose governor has burnt out does the same work, or doesn't; it reads the book instead.

  duty        one kind of thing to do: where it finds its work (`find`), how it is done (`run`: written as the steps it takes)
  Chore       a duty being done: a walk, a pair of hands, the world changed by it.  What it carries is in its own inventory (flagged with
              the place it belongs to): whatever interrupts, nothing is lost, and what is still in its arms is the next thing to see to
  orders      "could you sweep up?" - asked, weighed, promised or refused (`heard`, `willing`)
  assign      told to keep a place, or what it is to be there: what that makes of it
  heart       the way it is done: one that belongs to whoever gave it the work, and would rather not, does it all the same - and it shows
              (bond.py grudge: slower, a stop in the middle, a look at the door, a word under its breath)
"""
import math
import random
import re

from ..ai import actions as A
from ..ai import nav
from ..core.rng import clamp
from ..items import items as I
from ..world import blocks as B
from . import HEAD, is_android
from . import catalog as K
from . import lines as X
from . import livery as AL
from . import persona as AP
from . import places as PL
from . import station as ST
from . import bond as BD


def M(ctx):
    return ctx.s.androids


class Bother(Exception):
    """It can't be done like this: no way there, it's gone, there is nothing to do it with."""


class Du:
    __slots__ = ("key", "label", "w", "hands", "kind", "own", "find", "run", "cls")


DU = {}
# temperament behind each sort of work: (trait: how much it counts)
NEAT = {"conscientiousness": 0.75, "neuroticism": 0.3, "impulsivity": -0.3, "openness": -0.12}
KIND = {"empathy": 0.95, "agreeableness": 0.4, "extraversion": 0.15}
FRONT = {"extraversion": 0.75, "agreeableness": 0.35, "neuroticism": -0.25}
STEADY = {"conscientiousness": 0.5, "impulsivity": -0.25}
WATCH = {"conscientiousness": 0.3, "neuroticism": 0.45, "risk": 0.25}
SHOW = {"musicality": 0.55, "creativity": 0.35, "extraversion": 0.35}

# the work there is in a place, by what the place is: duty -> how much it counts there (what every place has is in EVERY)
EVERY = {"gather": 0.85, "putaway": 1.15, "return": 0.9, "sweep": 0.5, "doors": 0.55, "mend": 0.85, "clear": 0.62, "lamps": 0.28, "machine": 0.34, "comfort": 0.55, "greet": 0.5}
WORK = {
    "library": {"mind": 0.7, "greet": 0.8, "recommend": 0.72, "read_to": 0.6, "loans": 0.7, "dust": 0.88, "desk": 0.76, "seats": 0.5, "wipe": 0.42, "plants": 0.35, "round": 0.24, "hearth": 0.25},
    "museum": {"mind": 0.5, "greet": 0.85, "guide": 0.9, "dust": 1.0, "round": 0.5, "desk": 0.4, "seats": 0.22, "wipe": 0.4},
    "clinic": {"mind": 0.5, "greet": 0.6, "beds": 0.85, "desk": 0.5, "bench": 0.7, "comfort": 1.1, "wipe": 0.7, "round": 0.45, "read_to": 0.4, "plants": 0.25},
    "hotel": {"mind": 0.9, "greet": 0.85, "beds": 0.85, "dust": 0.5, "wipe": 0.45, "plants": 0.4, "hearth": 0.45, "haul": 0.6, "round": 0.4, "seats": 0.35},
    "clerk": {"mind": 0.85, "desk": 1.0, "greet": 0.6, "wipe": 0.38, "dust": 0.32, "seats": 0.3, "bench": 0.4},
    "shop": {"mind": 0.95, "greet": 0.82, "stock": 0.85, "wipe": 0.6, "dust": 0.5, "desk": 0.4, "bench": 0.55},
    "tavern": {"mind": 0.8, "greet": 0.8, "serve_table": 0.95, "wipe": 0.95, "seats": 0.6, "wash": 0.6, "hearth": 0.5, "bench": 0.55, "stock": 0.35, "dust": 0.25},
    "kitchen": {"bench": 0.9, "stove": 1.0, "wash": 0.85, "wipe": 0.75, "serve_table": 0.5, "mind": 0.35, "stock": 0.35},
    "maid": {"beds": 0.95, "dust": 0.85, "wipe": 0.75, "stove": 0.7, "wash": 0.75, "sweep": 0.85, "seats": 0.5, "lamps": 0.45, "plants": 0.6, "hearth": 0.6, "round": 0.3},
    "school": {"read_to": 0.95, "guide": 0.6, "desk": 0.65, "seats": 0.65, "wipe": 0.5, "dust": 0.45, "mind": 0.4, "greet": 0.65},
    "stage": {"rehearse": 1.0, "greet": 0.55, "seats": 0.45, "lamps": 0.5, "dust": 0.3, "mind": 0.35},
    "guard": {"round": 1.1, "mind": 0.8, "doors": 0.85, "greet": 0.3},
    "builder": {"bench": 0.9, "haul": 0.8, "mend": 1.3, "stock": 0.55, "mind": 0.2}, "laborer": {"haul": 1.0, "bench": 0.75, "stock": 0.65, "sweep": 0.6, "hearth": 0.4, "mind": 0.2},
    "porter": {"haul": 1.0, "stock": 0.6, "greet": 0.55, "doors": 0.6, "mind": 0.55, "bench": 0.4}, "farm": {"crops": 1.25, "trough": 0.8, "plants": 0.6, "haul": 0.5, "mind": 0.2},
    "dock": {"haul": 1.1, "stock": 0.7, "bench": 0.5, "mind": 0.25}, "forge": {"bench": 1.1, "hearth": 0.95, "haul": 0.5, "stock": 0.4, "mind": 0.2},
    "scrap": {"haul": 0.7, "stock": 0.6, "sweep": 0.6, "mind": 0.3},
    # nobody's, and nowhere in particular: what it cannot leave alone all the same
    None: {"gather": 0.5, "putaway": 0.9, "return": 0.8, "doors": 0.35, "comfort": 0.85, "machine": 0.45, "greet": 0.0, "sweep": 0.12, "seats": 0.25, "mend": 0.25, "clear": 0.0, "lamps": 0.0},
}
OWN = {"own_read": 0.55, "own_window": 0.36, "own_hum": 0.36, "own_draw": 0.36, "own_sit": 0.34, "own_self": 0.42, "own_check": 0.3}


def duty(key, label, w=None, hands=1, kind="fine", own=False, find=None):
    """A kind of thing to do.  `find(n, ctx, pl, now)` -> (how much it is wanted 0..1, what: {"id", "k", "p"...}) or None;  the function is
    a generator: `run(c, target)`, c the Chore, one `yield` a tick."""
    def deco(fn):
        d = Du()
        d.key, d.label, d.w, d.hands, d.kind, d.own, d.find, d.run = key, label, w or {}, hands, kind, own, find, fn
        d.cls = type("Chore_" + key, (Chore,), {"name": "chore_" + key, "label": label, "du": d, "group": "leisure" if own else "work"})
        A.register(d.cls)
        DU[key] = d
        return fn
    return deco


# ====================================================================== small things
def temper(n):
    return (n.phen or {}).get("temper") or {}


def assigned(n):
    return bool(n.ad.get("post") or (n.d.get("job") or {}).get("key"))


def carrying(n):
    """[(slot, item)] of what it has in its arms that belongs somewhere here."""
    return [(i, it) for i, it in enumerate(n.inv.slots) if it and it.get("pl")]


def beside(w, q, n, r=2):
    """Where one stands to get at a cell: near it, on the floor one is on sooner than up on top of the thing.  None: nowhere."""
    best, fy = None, int(math.floor(n.pos[1] + 0.05))
    for dy in (0, -1, 1, -2, 2, -3, 3):
        for dx in range(-r, r + 1):
            for dz in range(-r, r + 1):
                if not dx and not dz and dy >= 0:
                    continue
                ok = nav.node_ok(w, q[0] + dx, q[1] + dy, q[2] + dz)
                if ok and ok[1] >= nav.STAND_H:
                    d = dx * dx + dz * dz + dy * dy * 0.6 + abs(q[1] + dy - fy) * 2.5
                    if best is None or d < best[0]:
                        best = (d, (q[0] + dx, q[1] + dy, q[2] + dz))
    return best[1] if best else None


def armful(n):
    """How many things it can take at once."""
    h = n.body.hands()
    return 0 if not h else max(1, int(round((1.4 if h == 1 else 3.2) + n.body.strength() * 3.0)))


def cell_of(p):
    return (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2])))


def thing(it):
    return I.name_of(it).lower() if isinstance(it, dict) else str(it)


def a_(s):
    return ("an " if s[:1].lower() in "aeiou" else "a ") + s


def cap(s):
    return s[:1].upper() + s[1:]


def fill(**kw):
    """Fill-ins for a line, each with its capital: thing, what, place, doing."""
    out = dict(kw)
    for k, v in kw.items():
        if isinstance(v, str) and k in ("thing", "what", "place", "doing"):
            out[cap(k)] = cap(v)
            if k == "thing":
                out["a_thing"] = a_(v)
    return out


def able(n, d):
    """0..1.3: what its limbs are good for in this."""
    b = n.body
    if b.unconscious or b.gait() is None or d.hands and not b.hands():
        return 0.0
    k = clamp(0.35 + b.dexterity() * 0.75, 0.15, 1.2) if d.kind == "fine" else clamp(0.3 + b.strength() * 1.05, 0.15, 1.35) if d.kind == "heavy" else 1.0
    if d.hands > b.hands():
        k *= 0.6
    return k * {"hop": 0.6, "crawl": 0.4, "track": 0.85}.get(b.gait(), 1.0)


def habit(n, key):
    return float((n.ad.get("lw") or {}).get(key, 1.0))


def learn(n, key, k):
    """It has been praised, thanked, told off, hurt over this: it pulls more, or less, from now on."""
    lw = n.ad.setdefault("lw", {})
    lw[key] = round(clamp(lw.get(key, 1.0) * k, 0.45, 1.9), 3)


# ====================================================================== the weighing
def weigh(n, d, need, base, dist, now, tg=None):
    """How hard one thing pulls at this one: (how hard, [(what about it, how much)]).  Around 1 is hard to leave alone."""
    ab = able(n, d)
    if ab <= 0.0 or base <= 0.0 or need <= 0.0:
        return 0.0, []
    ad, m, tp = n.ad, n.mind, temper(n)
    gov = float(ad.get("gov", 0.6))
    # the anxious see more of it than there is; the easy-going, less
    fuss = clamp(0.72 - (tp.get("neuroticism", 0.5) - 0.5) * 0.55 - (tp.get("conscientiousness", 0.5) - 0.5) * 0.3, 0.3, 1.2)
    want = clamp(need, 0.0, 1.0) ** fuss
    me = clamp(1.0 + sum((tp.get(k, 0.5) - 0.5) * 2.0 * v for k, v in d.w.items()), 0.2, 2.2)
    own = ad.get("own")
    like = m.rel[own]["like"] if own in m.rel else 0.0
    if d.own:
        bound = 0.36 + 0.66 * (1.0 - gov) + 0.3 * (1.0 - m.needs["fun"]) + 0.3 * n.tags.get("rebellious", 0)
    else:
        bound = (0.42 + (0.2 + 0.62 * gov) * (1.0 if assigned(n) else 0.4) + 0.24 * (1.0 - m.needs["purpose"])) * (1.0 + 0.22 * like)
    # nothing twice running if there is anything else
    last = getattr(n, "_did", {}).get(d.key)
    fresh = 1.0 - 0.42 * math.exp(-max(0.0, now - last) / 50.0) if last is not None else 1.0
    low = 1.0 - 0.3 * min(1.0, m.emotions.get("sadness", 0.0) + m.emotions.get("grief", 0.0)) - (0.35 if n.body.charge < 0.2 else 0.0)
    if n.ad["cls"] == "nandroid" and d.kind == "heavy":
        low *= 0.62                                          # (made for better things, and knows it)
    # what it makes of being put to that (station.py): proud of it, it goes looking for it; ashamed of it, it finds something else to do
    # first - as far as whoever it belongs to leaves it the choice
    f = ST.felt(n, "d:" + d.key)[0] if not d.own else 0.0
    face = 1.0 + (0.3 * f if f > 0 else 0.34 * f * (1.0 - 0.6 * gov))
    b = BD.mine(n)
    if b is not None:
        slack = n.__dict__.get("_slack", 0.0)                # (nobody watching: the idle and the sore take their time about it)
        face *= 1.0 + 0.7 * slack if d.own else 1.0 - 0.22 * slack
        if not d.own:
            bound = max(bound, 0.72)                         # (it is theirs, and this is what it is for)
    u = want * base * me * bound * ab * habit(n, d.key) * fresh * max(0.3, low) * face / (1.0 + dist / 32.0)
    why = [("it wants doing", want), ("the work here", base), ("who I am", me), ("wanting to" if d.own else "whose I am" if b is not None else "how I'm bound", bound), ("what I'm used to", habit(n, d.key)), ("my hands", ab)]
    if abs(f) > 0.25:
        why.append(("proud to" if f > 0 else "ashamed to, and told to", 1.0 + abs(f) * 0.6))
    was = ad.get("was")
    if was and was[0] == d.key and now - was[2] < 420.0:
        k = 0.42 * math.exp(-(now - was[2]) / 200.0) * (1.0 if (tg or {}).get("id") == was[1] else 0.6)
        u += k * ab
        why.append(("I was in the middle of it", 1.0 + k))
    for o in ad.get("orders") or ():
        if o["d"] == d.key and now - o["t"] < 600.0:
            u += 0.95 * ab
            why.append(("I was asked", 1.95))
            break
    return u, why


def role_of(n, pl):
    return (n.ad.get("role") if n.ad.get("role") in WORK else None) if assigned(n) else None


def weighed(n, ctx, now, k=None):
    """Everything here that it could do, the hardest pull first: [(how hard, duty, target, why)]."""
    c = getattr(n, "_pulls", None)
    if c is not None and 0.0 <= now - c[0] < 1.0:
        return c[1][:k]
    out = []
    pl = M(ctx).places.of(n)
    post = pl is not None
    if pl is None:
        pl = M(ctx).places.here(n)
    if pl is not None:
        pl.kept_t = now
        pl.fresh(now)
        role = role_of(n, pl) if post else None
        if post:
            pl.role = role or pl.role
        tab = dict(EVERY, **WORK.get(role, {})) if role else dict(WORK[None])
        if not role and BD.kept(n, ctx) and not n.d.get("party"):
            tab = {k: 0.8 * v for k, v in dict(EVERY, **WORK["maid"]).items()}       # (whoever's it is did not say: a house wants keeping, then)
        asked = {}
        for o in n.ad.get("orders") or ():
            tab[o["d"]] = max(tab.get(o["d"], 0.0), 0.8)
            asked[o["d"]] = o.get("by")
        for key, w in list(tab.items()) + list(OWN.items()):
            d = DU.get(key)
            if d is None or w <= 0.0 or able(n, d) <= 0.0:
                continue
            n._for = asked.get(key)
            try:
                r = d.find(n, ctx, pl, now)
            except Exception:
                from ..core import errors
                errors.report("a duty looked for: %s" % key, who=n.id)
                r = None
            if not r:
                continue
            need, tg = r
            dist = math.dist(tg["p"], n.pos) if tg.get("p") else 0.0
            jit = 0.94 + 0.12 * ((hash((n.id, key, int(now / 7.0))) % 100) / 100.0)      # (never quite the same twice)
            u, why = weigh(n, d, need, w * jit, dist, now, tg)
            if u > 0.04:
                out.append((u, d, tg, why))
        out.sort(key=lambda r: -r[0])
    n._pulls = (now, out)
    return out[:k]


def candidates(br, ctx, n, out, add, sch):
    """The strongest pulls, to the brain."""
    now = ctx.now()
    if n.d.get("pod") or n.ad.get("role") == "sale":
        return
    pal = n.d.get("party")
    if BD.mine(n) is not None:
        tg = n.tags
        n._slack = 0.0 if BD.watched(n, ctx) else clamp(0.25 + tg.get("lazy", 0) * 0.6 + tg.get("rebellious", 0) * 0.4 + 0.4 * n.ad["bond"]["sore"] - temper(n).get("conscientiousness", 0.5) * 0.7)
    if pal and (now - getattr(n, "_still", now) < 0 or not _idle_beside(n, ctx, now)):
        return
    for u, d, tg, why in weighed(n, ctx, now, 4):
        if pal and (u < 0.55 or d.key not in ("gather", "putaway", "return", "seats", "dust", "doors", "comfort", "own_hum") or tg.get("p") and math.dist(tg["p"], n.pos) > 7.0):
            continue
        s = (0.32 + 0.85 * min(1.15, u) if d.own else 0.42 + 0.92 * min(1.15, u)) + (0.22 if pal else 0.0) \
            + (0.6 if any(o["d"] == d.key for o in n.ad.get("orders") or ()) else 0.0)                       # (what somebody has asked for comes first)
        kw = fill(thing=PL.WORDS.get(tg.get("k"), "thing") if d.key == "dust" or not tg.get("n") else str(tg.get("l") or tg["n"]).replace("_", " "))
        th = random.choice(X.WHY.get(d.key) or [d.label])
        try:
            th = th.format_map(kw)
        except (KeyError, ValueError, IndexError):
            pass
        add(s, d.cls, th, target=tg)


def _idle_beside(n, ctx, now):
    """With somebody who has stopped: they have been standing about long enough for it to notice the state of the chairs."""
    p = ctx.s.player
    q = getattr(n, "_pp", None)
    if q is None or math.dist(q[0], p.pos) > 0.6:
        n._pp = (list(p.pos), now)
        return False
    return now - q[1] > 11.0 and math.dist(p.pos, n.pos) < 9.0


def view(n, ctx, k=5):
    """What pulls at it, for whoever looks (the android window, the language model): [[label, how hard 0..1, [the two things most behind it]]]."""
    out = []
    for u, d, tg, why in weighed(n, ctx, ctx.now(), k):
        top = sorted(why, key=lambda w: -w[1])[:2]
        out.append([d.label if not tg.get("n") or d.key in ("mind",) else "%s (%s)" % (d.label, str(tg.get("l") or tg["n"]).replace("_", " ")), round(clamp(u / 1.3), 2), [w[0] for w in top]])
    return out


# ====================================================================== where work is found
def spot(kinds, floor=0.2, shy=True, ok=None):
    """The thing of these kinds that wants it most, the near before the far."""
    def find(n, ctx, pl, now):
        best = None
        role = n.ad.get("role")
        for s in pl.of(*kinds):
            if shy and s.get("pv") and role not in ("maid", "hotel", "clinic") or not pl.free(s["id"], n.id, now):
                continue
            v = pl.need(s, now)
            if v < floor or ok is not None and not ok(n, ctx, pl, s, now):
                continue
            q = v / (1.0 + math.dist(s["p"], n.pos) / 18.0)
            if best is None or q > best[0]:
                best = (q, v, s)
        if best is None:
            return None
        s = best[2]
        if pl.stand(s) is None:
            pl.bad[s["id"]] = now + 400.0
            return None
        return best[1], s
    return find


def _things(n, ctx, pl, now):
    """What lies about in it that this one would pick up: nearest first."""
    p = ctx.s.player
    brave = n.stats.get("courage", 0.5) > 0.45 or n.ad["cls"] in ("labor", "basic", "tracked", "errand")
    out = []
    for en in pl.lying(now):
        it = en.item
        if pl.marks.get(en.id) == "set" or not pl.free("i:" + en.id, n.id, now):
            continue
        cat = (I.get(it["k"]) or {}).get("cat")
        if (cat == "weapon" or it.get("w")) and not brave:
            continue                                          # (she won't touch that)
        if en.thrown_by == p.id and en.age < 90.0 and _keeps(it) and math.dist(p.pos, en.pos) < 24.0 and now - pl.arr.get("no:" + it["k"], -1e9) > 150.0:
            continue                                          # (they've only just dropped it: `return` runs after them)
        out.append((math.dist(en.pos, n.pos), en))
    out.sort(key=lambda r: r[0])
    return [en for _, en in out]


def _keeps(it):
    """Is it a thing somebody would want back?"""
    return it["k"] not in PL.LITTER and (I.value_of(it) >= 1.0 or it.get("text") or it.get("name"))


def _lying(n, ctx, pl, now):
    if len(carrying(n)) >= armful(n):
        return None
    L = _things(n, ctx, pl, now)
    if not L:
        return None
    en = L[0]
    return min(1.0, 0.44 + 0.16 * min(4, len(L))), {"id": "i:" + en.id, "k": "item", "p": list(en.pos), "n": thing(en.item), "e": en.id}


def _dropped(n, ctx, pl, now):
    p = ctx.s.player
    if not p.body.alive or len(carrying(n)) >= armful(n) or (n.mind.rel.get(p.id) or {}).get("like", 0.0) < -0.35:
        return None
    for en in pl.lying(now):
        if en.thrown_by == p.id and 5.0 < en.age < 90.0 and _keeps(en.item) and 3.0 < math.dist(p.pos, en.pos) < 24.0 and pl.free("i:" + en.id, n.id, now) \
                and now - pl.arr.get("no:" + en.item["k"], -1e9) > 150.0 and en.item["k"] != HEAD and not en.item.get("w"):
            return 0.75, {"id": "i:" + en.id, "k": "item", "p": list(en.pos), "n": thing(en.item), "e": en.id}
    return None


def goes(pl, it, pos):
    """Where a thing goes in this place: the spot, or None (nowhere: on a table, then)."""
    for k in PL.GOES.get(it["k"], ("store", "robe")):
        L = pl.store_at() if k == "store" else pl.of(k)
        L = [s for s in L if pl.stand(s) is not None]
        if L:
            return min(L, key=lambda s: math.dist(s["p"], pos))
    L = [s for s in pl.of("counter", "table", "desk") if pl.stand(s) is not None]
    return min(L, key=lambda s: math.dist(s["p"], pos)) if L else None


def _loaded(n, ctx, pl, now):
    L = carrying(n)
    if not L:
        return None
    s = goes(pl, L[0][1], n.pos) or {"id": "here", "k": "floor", "p": A.feet_cell(n), "s": A.feet_cell(n)}
    return min(1.0, 0.72 + 0.06 * len(L)), dict(s, n=thing(L[0][1]))


def _person(test, need=0.6, far=14.0):
    """Somebody in the place that `test` holds for: (n, ctx, pl, id, position, npc or None, visit, now)."""
    def find(n, ctx, pl, now):
        best = None
        fear = n.mind.emotions.get("fear", 0.0)
        if fear > 0.45:
            return None
        for pid, pos, o in pl.people(now):
            d = math.dist(pos, n.pos)
            r = n.mind.rel.get(pid) or {}
            mine = pid == getattr(n, "_for", None)                # (they asked for it)
            if d > (far if not mine else 30.0) or not mine and (r.get("like", 0.0) < -0.35 or r.get("fear", 0.0) > 0.5) or not pl.free("p:" + pid, n.id, now):
                continue
            k = 1.0 if mine else test(n, ctx, pl, pid, pos, o, pl.visits.get(pid) or {}, now)
            if k and (best is None or k - d * 0.02 > best[0]):
                best = (k - d * 0.02, k, pid, pos)
        if best is None:
            return None
        return min(1.0, need * best[1]), {"id": "p:" + best[2], "k": "person", "p": list(best[3]), "who": best[2], "n": ctx.name_of(best[2])}
    return find


# ====================================================================== something done in steps
class Flow(A.Action):
    """Written as the steps it takes: a generator, one `yield` a tick (Chore, and wits.py's Attend)."""
    n = ctx = m = pl = tg = gen = hold = None
    begun = over = False
    dt, pace, rest = 0.05, 1.0, 0.0

    # ---- the steps things are done in
    def walk(self, cell, near=0.0, run=False, nodes=5000):
        """Go there.  In its arms, whatever is in its arms; with somebody in the way, it says so and goes round."""
        n, ctx = self.n, self.ctx
        if not self.go(n, ctx, (int(cell[0]), int(cell[1]), int(cell[2])), near=near, run=run, max_nodes=nodes):
            raise Bother("no way there")
        was, still = list(n.pos), 0.0
        while True:
            r = self.move(n, ctx, self.dt)
            if r == "arrived":
                break
            if r == "stuck":
                raise Bother("no way there")
            load = carrying(n)
            n.held = load[0][1]["k"] if load else self.hold
            n.anim = ("run" if run else "carry" if load and len(load) > 1 or n.held and str(n.held).startswith("b:") else "walk") if self.mover is not None else "idle"
            n.pose = None
            self.look(ctx)
            still = still + self.dt if math.dist(was, n.pos) < 0.03 else 0.0
            was = list(n.pos)
            if still > 0.7 and self.mover is not None:
                still = 0.0
                self.m.wits.in_the_way(n, ctx.now())
            yield
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "idle"

    def look(self, ctx):
        """A glance at whoever it passes."""
        n = self.n
        self.rest -= self.dt
        if self.rest <= 0.0:
            self.rest = random.uniform(2.5, 7.0)
            pc = min((q for q in n.percepts if q.get("kind") == "person" and q["dist"] < 5.0), key=lambda q: q["dist"], default=None)
            if pc is not None:
                n.look, n.look_t = ("ent", pc["id"]), ctx.now()
            elif n.look and n.look[0] == "ent":
                n.look = None

    def to(self, s):
        """To where one stands to see to it - and is it still there?"""
        st = self.pl.stand(s)
        if st is None:
            raise Bother("no reaching it")
        yield from self.walk(st)
        if not self.pl.there(s):
            self.pl.dirty = True
            nm = str(s.get("l") or s.get("n") or "thing").replace("_", " ")
            self.say("gone", 0.9, thing=nm)
            self.n.mind.feel("surprise", 0.3, None, "the %s was gone" % nm, None, self.ctx.now())
            for _ in range(24):
                self.n.anim, self.n.pose = "look_around", None
                yield
            raise Bother("gone")

    def face(self, p, k=6.0):
        n = self.n
        x = p[0] + (0.5 if isinstance(p[0], int) else 0.0)
        z = p[2] + (0.5 if isinstance(p[2], int) else 0.0)
        if abs(x - n.pos[0]) + abs(z - n.pos[2]) > 0.05:
            want = math.atan2(-(x - n.pos[0]), -(z - n.pos[2]))
            n.yaw += clamp(((want - n.yaw + math.pi) % math.tau) - math.pi, -self.dt * k, self.dt * k)

    def act(self, anim, secs, at=None, held=None, pose=None, until=None):
        """Do that for so long (longer with poor hands), turned to it."""
        n, t = self.n, 0.0
        secs /= self.pace
        while t < secs:
            n.vel[0] = n.vel[2] = 0.0
            n.anim, n.pose, n.held = anim, pose, held
            if at is not None:
                self.face(at)
                n.look, n.look_t = ("pos", (at[0] + 0.5, at[1] + 0.6, at[2] + 0.5)), self.ctx.now()
            if until is not None and until():
                break
            t += self.dt
            yield
        n.pose = None

    def up_to(self, pid, dist=2.4, secs=12.0, run=False):
        """Up to somebody who may be on the move.  False: they have gone, or won't be caught.  (Not called "near": that is how close
        Action.go is asked to come, kept on the action itself.)"""
        ctx, n, t, aim = self.ctx, self.n, 0.0, None
        while t < secs:
            pos = ctx.entity_pos(pid)
            if pos is None or not ctx.entity_alive(pid):
                return False
            if math.dist(pos, n.pos) <= dist:
                break
            if aim is None or math.dist(aim, pos) > 1.6 or self.mover is None and self.search is None:
                aim = list(pos)
                c = (int(math.floor(pos[0])), int(math.floor(pos[1] + 0.05)), int(math.floor(pos[2])))
                g = nav.nearest_standable(ctx.world, c[0], c[1], c[2], 1) or nav.nearest_standable(ctx.world, c[0], c[1], c[2], 3)
                if g is None or not self.go(n, ctx, g, near=max(1.2, dist * 0.7), run=run, max_nodes=2500):
                    return math.dist(pos, n.pos) <= 4.5       # (up on a shelf, behind a counter: as near as one gets)
            r = self.move(n, ctx, self.dt)
            if r == "stuck" or r == "arrived" and math.dist(pos, n.pos) > dist:
                return math.dist(pos, n.pos) <= 4.5
            load = carrying(n)
            n.held = load[0][1]["k"] if load else self.hold
            n.anim = ("run" if run else "walk") if self.mover is not None else "idle"
            n.look, n.look_t = ("ent", pid), ctx.now()
            t += self.dt
            yield
        else:
            return False
        self.mover = self.search = None
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "idle"
        return True

    def say(self, key, chance=0.3, **kw):
        now = self.ctx.now()
        if chance < 1.0 and now < getattr(self.n, "_talk", 0.0):
            return ""
        t = AP.say(self.ctx, self.n, key, chance, **fill(**dict({"place": self.pl.name() if self.pl is not None else "here", "secs": int(self.t) + 5}, **kw)))
        if t:
            self.n._talk = now + random.uniform(16.0, 34.0)
        return t

    def fx(self, a, p=None, **kw):
        n = self.n
        self.ctx.s.app.broadcast(dict({"t": "fx", "kind": "andr", "a": a, "id": n.id, "pos": [round(v, 2) for v in (p or n.pos)]}, **kw))


# ====================================================================== a duty being done
class Chore(Flow):
    """One of them, from the walk there to the thing being different."""
    du = None
    group = "work"
    vend = None

    def start(self, n, ctx):
        self.n, self.ctx, self.dt, self.m = n, ctx, 0.05, M(ctx)
        now = ctx.now()
        self.pl = self.m.places.of(n) or self.m.places.here(n)
        self.tg = self.kw.get("target")
        if self.pl is None or self.tg is None:
            return False
        if self.tg.get("id") and not self.pl.claim(self.tg["id"], n.id, now, 45.0):
            return False
        tp = temper(n)
        self.keen = clamp(tp.get("conscientiousness", 0.5) * 0.7 + tp.get("neuroticism", 0.5) * 0.3)
        self.grudge, self.way = BD.grudge(n, ctx, self.du.key, now) if not self.du.own else (0.0, None)
        self.pace = clamp(0.55 + 0.6 * able(n, self.du), 0.4, 1.4) * (BD.pace(n, ctx, self.grudge, self.du.key) if self.grudge > 0.05 else 1.0)
        self.did, self.quiet, self.rest, self.pushed = 0, 0.0, 0.0, 0.0
        self.now0 = now
        was = n.ad.get("was")
        self.back = bool(was and was[0] == self.du.key and now - was[2] < 420.0)
        self.gen = self._heart(self.du.run(self, self.tg)) if self.grudge > 0.22 else self.du.run(self, self.tg)
        try:
            next(self.gen)
        except StopIteration:
            return False
        except Bother:
            self._cannot(now)
            return False
        self.begun = True
        n.ad["was"] = None
        if self.back and random.random() < 0.55:
            self.say("resume", 1.0, what=self.du.label)
        return True

    # ---- against its will, and all the same
    LOOKS = {"home": ("idle", "look_out"), "shame": ("look_down", None), "fear": ("look_around", None), "sulk": ("idle", "arms_crossed"), "cold": ("idle", None)}

    def _heart(self, gen):
        """The duty as somebody does it who would rather not: a moment before it, stops in the middle of it, a word when it is done."""
        n, ctx, g, way = self.n, self.ctx, self.grudge, self.way
        n.ad["gr"] = [round(g, 2), way]                       # (how it carries itself meanwhile: hooks.snapshot, moves.js)
        try:
            for _ in range(int((0.5 + 2.2 * g * random.random()) / 0.05)):
                n.vel[0] = n.vel[2] = 0.0
                n.anim, n.pose = "idle", None
                yield
            if BD.near_owner(n, ctx, 11.0) or random.random() < 0.3:
                self.say("g_" + way, 0.3 + 0.4 * g)
            until = self.t + random.uniform(9.0, 20.0) / (0.5 + g)
            for _ in gen:
                yield
                if self.t > until:
                    until = self.t + random.uniform(12.0, 26.0) / (0.5 + g)
                    yield from self._stop_short(way, g)
            if self.did and random.random() < 0.35 * g + 0.1:
                self.say("g_" + way, 0.5)
            if self.did:
                BD.spite(n, ctx, ctx.now())
        finally:
            gen.close()
            n.ad.pop("gr", None)

    def _stop_short(self, way, g):
        """A hand still in the middle of it, looking at something that is not here."""
        n, ctx = self.n, self.ctx
        anim, pose = self.LOOKS.get(way, ("idle", None))
        to = None
        if way == "home":
            L = [s for s in self.pl.of("door") if math.dist(s["p"], n.pos) < 14.0]
            to = min(L, key=lambda s: math.dist(s["p"], n.pos))["p"] if L else None
            pose = None
        elif way in ("fear", "sulk"):
            to = ctx.entity_pos(n.ad.get("own"))
        held = n.held
        t, secs = 0.0, random.uniform(1.4, 3.4) * (0.5 + g)
        while t < secs:
            n.vel[0] = n.vel[2] = 0.0
            n.anim, n.pose, n.held = anim, pose if n.body.hands() == 2 else None, held
            if to is not None and math.dist(to, n.pos) < 20.0:
                n.look, n.look_t = ("pos", (to[0] + (0.5 if isinstance(to[0], int) else 0.0), to[1] + 1.2, to[2] + (0.5 if isinstance(to[2], int) else 0.0))), ctx.now()
            t += self.dt
            yield
        n.pose = None
        if random.random() < 0.3 * g:
            self.say("g_" + way, 0.6)

    def step(self, n, ctx, dt):
        self.t += dt
        self.dt = dt
        now = ctx.now()
        self.pl.kept_t = now
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + dt * (0.0022 if not self.du.own else 0.0004))
        if self.t > 150.0:
            self.over = True
            return "done"
        L = n.ad.get("orders")
        if L and L[-1]["t"] > self.now0 and self.du.key not in [o["d"] for o in L] and ctx.engaged.get(n.id, 0) <= now:
            return "done"                                     # (asked for something else since: that first, and back to this after)
        try:
            next(self.gen)
            return "run"
        except StopIteration:
            self.over = True
            self._finished(now)
            return "done"
        except Bother:
            self._cannot(now)
            return "fail"

    def _finished(self, now):
        n = self.n
        n.__dict__.setdefault("_did", {})[self.du.key] = now
        n._pulls = None
        if self.did and not self.du.own:
            learn(n, self.du.key, 1.004)
            n.mind.feel("contentment", 0.06 + 0.1 * self.keen, None, "that is done", None, now)
        L = n.ad.get("orders")
        if L:
            for o in L:
                if o["d"] == self.du.key:
                    o["n"] -= 1
            n.ad["orders"] = [o for o in L if o["n"] > 0]

    def _cannot(self, now):
        sid = (self.tg or {}).get("id")
        if sid and self.pl is not None:
            self.pl.bad[sid] = now + random.uniform(90.0, 200.0)
        self.n._pulls = None
        self.over = True

    def stop(self, n, ctx):
        now = ctx.now()
        if self.vend:
            ctx.set_vendor(n, self.vend, False)
            self.vend = None
        if self.pl is not None:
            self.pl.let_go(n.id)
        if self.gen is not None:
            self.gen.close()
        if self.begun and not self.over:
            self.cut(n, ctx, now)
        super().stop(n, ctx)

    def cut(self, n, ctx, now):
        """Broken off in the middle.  Where it was is kept; what it is carrying it keeps hold of - unless it was frightened out of its
        wits, or struck: then it is all over the floor."""
        n._pulls = None
        if not self.du.own:
            n.ad["was"] = [self.du.key, (self.tg or {}).get("id"), round(now, 1)]
        if carrying(n) and (n.mind.emotions.get("fear", 0.0) > 0.5 or now - getattr(n, "struck_t", -1e9) < 2.5 or n.body.unconscious or n.body.glitch > 0.5):
            spill(n, ctx, self.pl, now)

    def tended(self, s, k=1.0):
        now = self.ctx.now()
        self.pl.did(s, now, k)
        self.did += 1
        self.n._pulls = None

    def round_of(self, kinds, first, count):
        """That one, and then what is next to it, while they want it."""
        seen, s = set(), first
        n = self.n
        for _ in range(count):
            yield s
            seen.add(s["id"])
            now = self.ctx.now()
            L = [q for q in self.pl.of(*kinds) if q["id"] not in seen and math.dist(q["p"], n.pos) < 6.5 and abs(q["p"][1] - n.pos[1]) < 3.2 and self.pl.free(q["id"], n.id, now)
                 and self.pl.need(q, now) > 0.32 - 0.2 * self.keen and self.pl.stand(q) is not None and bool(q.get("pv")) == bool(first.get("pv"))]
            if not L:
                return
            s = min(L, key=lambda q: math.dist(q["p"], n.pos) - self.pl.need(q, now) * 2.0)
            if not self.pl.claim(s["id"], n.id, now, 30.0):
                return

    # ---- things
    def take(self, en):
        """Into its arms."""
        n = self.n
        if None not in n.inv.slots:
            raise Bother("no room")
        it = dict(en.item, pl=self.pl.key)
        if en.thrown_by:
            it["fr"] = en.thrown_by
        self.ctx.s.entities.remove(en.id)
        i = n.inv.slots.index(None)
        n.inv.slots[i] = it
        n.inv._touch()
        self.pl._lie = (-1e9, [])
        self.ctx.s.app.broadcast({"t": "pickup", "id": en.id, "by": n.id, "k": it["k"], "n": it["n"]})
        n.held = it["k"]
        self.did += 1
        self.fumble(i)
        return it

    def fumble(self, i):
        """Hands that are not its own, or not what they were: things come apart in them."""
        n, ctx = self.n, self.ctx
        it = n.inv.slots[i]
        if it is None:
            return False
        frail = {"plate": 1.0, "glass_goblet": 1.25, "glass_bottle": 0.8, "book": 0.35, "cloth_linen": 0.1}.get(it["k"], 0.12)
        b = n.body
        strong = max(0.0, b.strength() - 0.62) * 0.3 if n.ad["cls"] != "labor" else max(0.0, b.strength() - 0.9) * 0.2
        nerves = 0.03 * getattr(self, "grudge", 0.0) if getattr(self, "way", None) == "fear" and BD.watched(n, ctx) else 0.0       # (hands that shake: somebody is standing over them)
        p = frail * (0.004 + nerves + strong * clamp(1.2 - b.dexterity()) + b.glitch * 0.3 + max(0.0, 0.42 - b.dexterity()) * 0.2)
        if random.random() > p:
            return False
        now, nm = ctx.now(), thing(it)
        if it["k"] == "book":
            it["name"] = I.name_of(it) + " (torn)" if "(torn)" not in I.name_of(it) else I.name_of(it)
        elif it["k"] in ("plate", "glass_goblet", "glass_bottle"):
            n.inv.slots[i] = None
            n.inv._touch()
            ctx.hear_noise(n.pos, 0.5, "break", n.id)
            self.fx("clonk")
        else:
            return False
        self.say("clumsy", 1.0, thing=nm)
        v = AP.VANITY.get(n.ad["cls"], 0.3)
        own = [s for s in ("l_arm", "r_arm") if n.part(s) and n.part(s).get("u") != n.ad.get("serial")]
        n.mind.feel("embarrassment", 0.3 + v * 0.4, None, "I broke a %s" % nm, None, now)
        n.mind.feel("sadness", 0.15 + v * 0.2, None, "these hands do what they like" if own else "I broke a %s" % nm, None, now)
        n.mind.remember(now, "clumsy", "I broke a %s%s" % (nm, " - the %s they gave me is too strong for it" % ("arm" if own else "") if own and b.strength() > 0.6 else ""), None,
                        [round(x) for x in n.pos], -0.35, 0.4, tags=["android", "body"])
        learn(n, self.du.key, 0.97)
        return True


def spill(n, ctx, pl, now):
    """Everything in its arms, on the floor."""
    L = carrying(n)
    for i, it in L:
        n.inv.slots[i] = None
        it = {k: v for k, v in it.items() if k not in ("pl", "fr")}
        en = ctx.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.9, n.pos[2]), vel=(random.uniform(-2.0, 2.0), random.uniform(1.0, 2.6), random.uniform(-2.0, 2.0)), owner=None)
        if pl is not None:
            pl.marks[en.id] = "left"
    n.inv._touch()
    n.held = None
    AP.say(ctx, n, "spill", 0.9, force=True)
    ctx.s.app.broadcast({"t": "fx", "kind": "andr", "a": "clonk", "id": n.id, "pos": [round(v, 2) for v in n.pos]})
    n.mind.feel("embarrassment", 0.2 * AP.VANITY.get(n.ad["cls"], 0.3), None, "I dropped everything", None, now)


# ====================================================================== the duties: things that lie about
@duty("gather", "picking up after people", NEAT, find=_lying)
def _gather(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    ents = ctx.s.entities.items
    en = ents.get(tg.get("e"))
    while en is not None and len(carrying(n)) < armful(n):
        eid = en.id
        yield from c.walk(cell_of(en.pos), near=1.45, nodes=3000)
        if eid in ents:
            yield from c.act("pickup", 0.95, at=en.pos)
        if eid in ents and math.dist(en.pos, n.pos) < 3.2:
            it = c.take(en)
            c.say("d_gather", 0.4, thing=thing(it))
        elif eid not in ents:
            c.say("gone", 0.35, thing=thing(en.item))          # (somebody else has had it)
        L = [q for q in _things(n, ctx, pl, ctx.now()) if q.id != eid and math.dist(q.pos, n.pos) < 12.0]
        en = L[0] if L else None
        if en is not None:
            pl.claim("i:" + en.id, n.id, ctx.now(), 20.0)


@duty("putaway", "putting things back where they go", NEAT, find=_loaded)
def _putaway(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    p = ctx.s.player
    while carrying(n):
        L = carrying(n)
        i, it = L[0]
        s = goes(pl, it, n.pos)
        if s is None:
            # nowhere for it: set down where it will not be trodden on
            yield from c.act("pickup", 0.8)
            _set_down(c, i, n.pos, 0.1)
            continue
        yield from c.to(s)
        same = [q for q in L if (goes(pl, q[1], n.pos) or {}).get("id") == s["id"] or goes(pl, q[1], n.pos) is not None and goes(pl, q[1], n.pos)["k"] == s["k"] and s["k"] == "shelf"]
        for i, it in same:
            if n.inv.slots[i] is not it:
                continue
            yield from c.act("reach" if s["k"] not in ("sink",) else "wash", 1.5, at=s["p"], held=it["k"])
            if n.inv.slots[i] is not it or c.fumble(i) and n.inv.slots[i] is None:
                continue
            _put(c, i, s, p, ctx.now())
            c.did += 1
            c.say("d_putaway", 0.22, thing=thing(it))
        pl.wear(s, -20.0)


def _set_down(c, i, pos, up):
    """Put down on purpose, where it can be found."""
    n = c.n
    it = {k: v for k, v in n.inv.slots[i].items() if k not in ("pl", "fr")}
    n.inv.slots[i] = None
    n.inv._touch()
    en = c.ctx.s.entities.drop(it, (pos[0], pos[1] + up, pos[2]), vel=(0.0, 0.0, 0.0), owner=None, delay=0.3)
    c.pl.marks[en.id] = "set"
    return en


def _put(c, i, s, p, now):
    """Where it goes, for good: onto the shelves, into the sink, the box, the wardrobe."""
    n, pl, ctx = c.n, c.pl, c.ctx
    it = n.inv.slots[i]
    k, w = it["k"], ctx.world
    clean = {a: v for a, v in it.items() if a not in ("pl", "fr")}
    if k == "book" and s["k"] == "shelf":
        n.inv.slots[i] = None
        ln = next((q for q, v in pl.loans.items() if v[0] == I.name_of(it)), None)
        if ln is not None:
            del pl.loans[ln]
            c.say("loan_back", 1.0, title=I.name_of(it))
        if clean.get("lib") != pl.key or clean.get("text") and clean.get("author") == p.name:
            pl.books.append(clean)                            # (somebody's own, handed in: it is on the shelf from now on)
        n.inv._touch()
        return
    if s["k"] == "store" and B.CONTAINER[w.get(*s["p"]) or 0]:
        tile = w.get_tile(*s["p"]) or {"type": "chest", "inv": [None] * B.CONTAINER[w.get(*s["p"])], "owner": None}
        inv = tile.setdefault("inv", [None] * 27)
        if None in inv:
            inv[inv.index(None)] = clean
            w.set_tile(s["p"][0], s["p"][1], s["p"][2], tile)
            n.inv.slots[i] = None
            n.inv._touch()
            return
    if s["k"] in ("sink", "keg", "bed", "robe", "desk", "bench") and (k in PL.GOES or k in PL.LITTER) and not clean.get("text"):
        n.inv.slots[i] = None                                 # (washed and in the rack; folded; filed)
        n.inv._touch()
        return
    if k in PL.LITTER and not clean.get("text"):
        n.inv.slots[i] = None
        n.inv._touch()
        return
    _set_down(c, i, (s["p"][0] + 0.5 + random.uniform(-0.25, 0.25), s["p"][1], s["p"][2] + 0.5 + random.uniform(-0.25, 0.25)), 1.06 if s["k"] != "floor" else 0.1)


@duty("return", "running after somebody with what they dropped", KIND, find=_dropped)
def _return(c, tg):
    n, ctx, pl, p = c.n, c.ctx, c.pl, c.ctx.s.player
    ents = ctx.s.entities.items
    en = ents.get(tg.get("e"))
    if en is None:
        return
    yield from c.walk(cell_of(en.pos), near=1.4, run=True, nodes=3000)
    yield from c.act("pickup", 0.8, at=en.pos)
    if en.id not in ents:
        return
    it = c.take(en)
    ok = yield from c.up_to(p.id, 2.1, 16.0, run=True)
    if not ok:
        return                                                # (too quick for it: it goes with the rest, and will be found in the box)
    i = next((j for j, q in enumerate(n.inv.slots) if q is it), None)
    if i is None:
        return
    c.face(p.pos, 60.0)
    yield from c.act("offer", 0.9, held=it["k"])
    now, clean = ctx.now(), {a: v for a, v in it.items() if a not in ("pl", "fr")}
    if math.dist(p.pos, n.pos) < 3.4 and p.inv.add(clean) is None:
        n.inv.slots[i] = None
        n.inv._touch()
        ctx.s.push_inventory()
        ctx.s.notify("info", "%s hands you back your %s." % (n.d["first"], thing(it)))
        c.say("d_return", 1.0, thing=thing(it))
        n.mind.adjust(p.id, like=0.03, trust=0.02, familiarity=0.03)
        n.mind.remember(now, "help", "%s dropped a %s and I ran after them with it" % (p.name, thing(it)), p.id, [round(v) for v in n.pos], 0.3, 0.3, tags=["android", "kindness"])
        pl.arr["no:" + it["k"]] = now                          # (dropped again, it is because they don't want it)
        c.did += 1
    yield from c.act("nod" if n.ad["cls"] != "nandroid" else "curtsey", 1.4)


# ====================================================================== ... shelves, tables, floors
@duty("dust", "dusting", NEAT, find=spot(("shelf", "decor")))
def _dust(c, tg):
    for s in c.round_of(("shelf", "decor"), tg, 1 + int(round(c.keen * 4))):
        yield from c.to(s)
        c.say("d_dust", 0.16)
        yield from c.act("dust", random.uniform(2.6, 4.6), at=s["p"])
        c.fx("dust", s["p"])
        c.tended(s)


@duty("wipe", "wiping down", NEAT, find=spot(("counter", "table", "desk")))
def _wipe(c, tg):
    for s in c.round_of(("counter", "table", "desk"), tg, 1 + int(round(c.keen * 3))):
        yield from c.to(s)
        c.say("d_wipe", 0.14)
        yield from c.act("wipe", random.uniform(2.4, 4.0), at=s["p"])
        c.tended(s)


@duty("sweep", "sweeping the floor", NEAT, find=spot(("floor",), 0.28))
def _sweep(c, tg):
    n = c.n
    for s in c.round_of(("floor",), tg, 2 + int(round(c.keen * 4))):
        for _ in c.walk(s["p"], nodes=2500):
            n.anim = "sweep" if c.mover is not None else n.anim
            yield
        c.say("d_sweep", 0.12)
        yield from c.act("sweep", random.uniform(2.2, 3.8))
        c.fx("dust")
        c.tended(s)


@duty("seats", "putting the chairs straight", NEAT, find=spot(("seat",), 0.3, ok=lambda n, ctx, pl, s, now: not any(isinstance(o.sitting, tuple) and tuple(o.sitting) == tuple(s["p"]) for o in ctx.active.values())))
def _seats(c, tg):
    for s in c.round_of(("seat",), tg, 2 + int(round(c.keen * 4))):
        yield from c.to(s)
        c.say("d_seats", 0.12)
        yield from c.act("reach", 1.1, at=s["p"])
        c.tended(s)


def _bed_free(n, ctx, pl, s, now):
    return not any(o.sleeping and math.dist(o.pos, s["p"]) < 2.4 for o in ctx.active.values())


@duty("beds", "making the beds", NEAT, find=spot(("bed",), 0.3, ok=_bed_free))
def _beds(c, tg):
    for s in c.round_of(("bed",), tg, 1 + int(round(c.keen * 2))):
        yield from c.to(s)
        c.say("d_beds", 0.2)
        yield from c.act("make_bed", random.uniform(4.0, 6.0), at=s["p"])
        c.tended(s)


@duty("lamps", "seeing to the lamps", STEADY, find=spot(("lamp",), 0.35))
def _lamps(c, tg):
    for s in c.round_of(("lamp",), tg, 1 + int(round(c.keen * 2))):
        yield from c.to(s)
        c.say("d_lamps", 0.2)
        yield from c.act("reach_up" if s["p"][1] > c.n.pos[1] + 1.4 else "reach", 2.0, at=s["p"])
        c.tended(s)


@duty("plants", "watering the plants", dict(KIND, conscientiousness=0.4), find=spot(("plant",), 0.35))
def _plants(c, tg):
    for s in c.round_of(("plant",), tg, 3):
        yield from c.to(s)
        c.say("d_plants", 0.4)
        yield from c.act("water", 2.4, at=s["p"], held="water_flask")
        c.tended(s)


@duty("hearth", "minding the fire", STEADY, find=spot(("hearth", "stove"), 0.35))
def _hearth(c, tg):
    yield from c.to(tg)
    c.say("d_hearth", 0.3)
    yield from c.act("stoke", random.uniform(3.0, 5.0), at=tg["p"])
    c.tended(tg)


@duty("wash", "washing up", STEADY, find=spot(("sink",), 0.3))
def _wash(c, tg):
    yield from c.to(tg)
    c.say("d_wash", 0.25)
    yield from c.act("wash", random.uniform(5.0, 8.0), at=tg["p"])
    c.tended(tg)


@duty("trough", "filling the trough", KIND, kind="heavy", find=spot(("trough",), 0.35))
def _trough(c, tg):
    yield from c.to(tg)
    c.say("d_trough", 0.5)
    yield from c.act("work", 3.5, at=tg["p"])
    c.tended(tg)


@duty("desk", "at the paperwork", STEADY, find=spot(("desk",), 0.25))
def _desk(c, tg):
    n = c.n
    yield from c.to(tg)
    end = c.t + random.uniform(9.0, 17.0)
    typ = "terminal" in tg.get("n", "")
    while c.t < end:
        c.say("d_desk", 0.18)
        yield from c.act("type" if typ else "write", random.uniform(3.0, 6.0), at=tg["p"], held=None if typ else "quill")
        if not typ:
            yield from c.act("stamp", 0.9, at=tg["p"])
        c.ctx.produce(n, {"k": "station", "station": tg.get("n"), "p": list(tg["p"]), "tier": 1}, 6.0) if tg.get("n") in PL._DESKS else None
    c.tended(tg)


STATION_ANIM = {"smithing_anvil": "hammer", "carpentry_bench": "saw", "bakery_oven": "knead", "butcher_block": "chop", "loom": "weave", "sewing_table": "sew", "printing_press": "press",
                "music_stand": "play_music", "medical_station": "examine", "guard_post": "stand_guard", "cooking_range": "knead", "chopping_block": "chop", "stonecutter": "hammer",
                "builder_table": "write", "tinker_bench": "work", "assembly_cradle": "work", "recycler_press": "work", "kiln": "work", "millstone": "work", "alchemy_table": "examine"}
STATION_HELD = {"smithing_anvil": "iron_hammer", "carpentry_bench": "iron_saw", "butcher_block": "iron_knife", "music_stand": "lute", "stonecutter": "iron_hammer"}


@duty("bench", "at the bench", STEADY, kind="heavy", find=spot(("bench",), 0.2))
def _bench(c, tg):
    n, st = c.n, tg.get("n", "")
    yield from c.to(tg)
    if n.ad["cls"] == "nandroid" and random.random() < 0.3:
        n.mind.feel("embarrassment", 0.2, None, "I was not made for this", None, c.ctx.now())
    end = c.t + random.uniform(11.0, 22.0)
    while c.t < end:
        c.say("d_bench", 0.16)
        yield from c.act(STATION_ANIM.get(st, "work"), 3.5, at=tg["p"], held=STATION_HELD.get(st))
        c.ctx.produce(n, {"k": "station", "station": st, "p": list(tg["p"]), "tier": 1}, 3.5 * able(n, c.du))
    c.tended(tg)


@duty("stove", "cooking", dict(STEADY, creativity=0.3), find=spot(("stove", "hearth"), 0.25))
def _stove(c, tg):
    n = c.n
    yield from c.to(tg)
    c.say("d_stove", 0.35)
    yield from c.act("knead", random.uniform(4.0, 7.0), at=tg["p"])
    yield from c.act("stoke", 2.0, at=tg["p"])
    c.tended(tg)
    # what comes of it goes in the larder, for whoever lives there
    L = c.pl.store_at(n.pos)
    if L and random.random() < 0.35 and None in n.inv.slots:
        it = I.make(random.choice(["stew", "bread", "porridge", "baked_potato"]), 1)
        if it and I.get(it["k"]):
            it["pl"] = c.pl.key
            n.inv.slots[n.inv.slots.index(None)] = it


@duty("stock", "filling the front", STEADY, kind="heavy", find=spot(("store",), 0.3))
def _stock(c, tg):
    n = c.n
    yield from c.to(tg)
    yield from c.act("pickup", 1.4, at=tg["p"])
    L = [s for s in c.pl.of("counter", "shelf", "table") if c.pl.stand(s) is not None and not s.get("pv")]
    c.say("d_stock", 0.25)
    if L:
        s = max(L, key=lambda q: c.pl.need(q, c.ctx.now()) - math.dist(q["p"], n.pos) * 0.02)
        c.hold = "b:crate"
        yield from c.to(s)
        c.hold = None
        yield from c.act("reach", 3.0, at=s["p"])
        c.pl.did(s, c.ctx.now(), 0.3)
    c.tended(tg)


def _crops_near(n, ctx, pl, now):
    if pl.of("crop"):
        return spot(("crop",), 0.2)(n, ctx, pl, now)
    best = None
    for be in ctx.s.townreg.buildings.get(n.town, ()):
        if be.get("kind") == "field":
            for a in be.get("anchors", ()):
                if a["k"] == "field" and (best is None or math.dist(a["p"], n.pos) < math.dist(best["p"], n.pos)):
                    best = a
    if best is None or math.dist(best["p"], n.pos) > 70.0:
        return None
    return 0.7, {"id": "field:%d,%d" % (best["p"][0], best["p"][2]), "k": "crop", "p": list(best["p"]), "field": best, "n": "rows"}


@duty("crops", "walking the rows", STEADY, kind="heavy", find=_crops_near)
def _crops(c, tg):
    n, ctx = c.n, c.ctx
    if tg.get("field"):
        cells = list(ctx.field_cells(tg["field"]) or ())
        random.shuffle(cells)
        cells = sorted(cells[:14])
    else:
        cells = [s["p"] for s in c.round_of(("crop",), tg, 10)]
    for x, y, z in cells:
        yield from c.walk((x, y, z), near=1.5, nodes=1800)
        yield from c.act("farm", 0.9, at=(x, y, z), held="iron_hoe")
        ctx.tend_crop(n, x, y, z)
        s = next((q for q in c.pl.of("crop") if tuple(q["p"]) == (x, y, z)), None)
        if s:
            c.pl.did(s, ctx.now())
        c.did += 1


# ====================================================================== ... doors, holes, what is in the way
def _open_door(n, ctx, pl, now):
    w = ctx.world
    seen = pl.__dict__.setdefault("ajar", {})
    best = None
    for s in pl.of("door"):
        x, y, z = s["p"]
        if B.SHAPE[w.get(x, y, z) or 0] != "door" or not (w.get_meta(x, y, z) & 4):
            seen.pop(s["id"], None)
            continue
        t = seen.setdefault(s["id"], now)
        if now - t < 7.0 or not pl.free(s["id"], n.id, now) or any(math.dist(pos, (x + 0.5, y, z + 0.5)) < 2.2 for _, pos, _ in pl.people(now)):
            continue
        d = math.dist(s["p"], n.pos)
        if best is None or d < best[0]:
            best = (d, s)
    if best is None or pl.stand(best[1]) is None:
        return None
    wx = ctx.weather_here(n)
    return min(1.0, 0.42 + (0.22 if ctx.s.clock.is_night() else 0.0) + (0.25 if wx.get("raining") or wx.get("temp_c", 15) < 6 else 0.0)), dict(best[1], n="door")


def shut(ctx, x, y, z, who):
    """Both halves of a door to."""
    w = ctx.world
    for yy in (y, y + 1):
        v = w.get(x, yy, z)
        m = w.get_meta(x, yy, z) if v else 0
        if v and B.SHAPE[v] == "door" and m & 4:
            w.set(x, yy, z, v, m & ~4, ("npc", who))
    ctx.hear_noise((x + 0.5, y, z + 0.5), 0.3, "door", who)


@duty("doors", "shutting doors", NEAT, find=_open_door)
def _doors(c, tg):
    x, y, z = tg["p"]
    yield from c.walk(c.pl.stand(tg), near=1.6)
    yield from c.act("reach", 0.8, at=tg["p"])
    if c.ctx.world.get_meta(x, y, z) & 4 and not c.ctx.door_occupied(x, y, z, c.n):
        shut(c.ctx, x, y, z, c.n.id)
        c.did += 1
        c.say("d_doors", 0.4)
        c.pl.__dict__.setdefault("ajar", {}).pop(tg["id"], None)


@duty("round", "going round the doors", WATCH, hands=0, kind="legs", find=spot(("door", "floor"), 0.3))
def _round(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    doors = [s for s in pl.of("door") if pl.stand(s) is not None]
    fl = pl.of("floor")
    random.shuffle(doors)
    way = (doors[:3] + random.sample(fl, min(len(fl), 2 + int(c.keen * 3))))[:6] or [tg]
    way.sort(key=lambda s: pl.last.get("r" + s["id"], -1e9))
    for s in way:
        yield from c.walk(pl.stand(s) if s["k"] != "floor" else s["p"], near=1.0)
        yield from c.act("look_around", 1.8)
        pl.last["r" + s["id"]] = ctx.now()
        pl.did(s, ctx.now(), 0.5 if s["k"] == "floor" else 1.0)
        c.did += 1
        c.say("d_round", 0.16)


def _hole(n, ctx, pl, now):
    p, w = ctx.s.player, ctx.world
    best = None
    for q, h in pl.holes.items():
        sid = "h:%d,%d,%d" % q
        if not pl.free(sid, n.id, now) or now - h[2] < 6.0:
            continue
        if w.get(*q) is None or w.get(*q) and not B.REPLACEABLE[w.get(*q)]:
            continue
        src = _spare(ctx, pl, n, h, now)
        if src is None:
            continue
        d = math.dist(q, n.pos)
        if best is None or d < best[0]:
            best = (d, q, h, sid)
    if best is None:
        return None
    _, q, h, sid = best
    g = beside(w, q, n)
    if g is None or abs(g[1] - q[1]) > 3:
        pl.bad[sid] = now + 300.0
        return None
    v = B.BLOCKS[h[0]]
    return 0.95 if PL.KIND[h[0]] or v["shape"] == "door" else 0.75, {"id": sid, "k": "hole", "p": list(q), "s": list(g), "n": v["label"].lower(), "c": q}


def _spare(ctx, pl, n, h, now):
    """What to mend it with: the block itself, lying there or in its arms; one out of the stores; or, after a while, one sent for."""
    k = "b:" + B.BLOCKS[h[0]]["name"]
    if any(it and it["k"] == k for it in n.inv.slots):
        return "arms"                                         # (picked up, or given to it)
    for en in ctx.s.entities.near(pl.mid, pl.rad):
        if en.item["k"] == k and en.owner in (None, n.id):
            return en
    for s in pl.store_at():
        t = ctx.world.get_tile(*s["p"]) or {}
        if any(it and it["k"] == k for it in t.get("inv") or ()):
            return s
    late = 60.0 if any(o["d"] == "mend" for o in n.ad.get("orders") or ()) else 170.0
    return "sent" if now - h[2] > late and pl.e is not None else None


def _wanting(n, ctx, now):
    """What stands between it and the mending it is asked for: (the thing's name, does whoever asks have it on them), or None."""
    pl = M(ctx).places.of(n) or M(ctx).places.here(n)
    if pl is None or not pl.holes or any(_spare(ctx, pl, n, h, now) for h in pl.holes.values()):
        return None
    h = max(pl.holes.values(), key=lambda v: v[2])
    k = "b:" + B.BLOCKS[h[0]]["name"]
    return B.BLOCKS[h[0]]["label"].lower(), any(it and it["k"] == k for it in ctx.s.player.inv.slots)


def restore(ctx, pl, q, h, who):
    """The block back where it was, as it was."""
    s, w = ctx.s, ctx.world
    x, y, z = q
    bid, meta, tile = int(h[0]), int(h[1]), h[4]
    if w.get(x, y, z) is None or w.get(x, y, z) and not B.REPLACEABLE[w.get(x, y, z)] or B.SOLID[bid] and ctx.occupies(x, y, z):
        return False
    if tile and tile.get("type") == "station":
        tile = dict(tile, inv=[])
    elif B.CONTAINER[bid]:
        tile = dict(tile or {"type": "chest"}, inv=[None] * B.CONTAINER[bid])
    by = ("npc", who)
    if B.SHAPE[bid] == "door":
        meta &= ~16 & ~4
        if w.get(x, y + 1, z) and not B.REPLACEABLE[w.get(x, y + 1, z)]:
            return False
        w.set(x, y, z, bid, meta, by)
        w.set(x, y + 1, z, bid, meta | 16, by)
    elif B.SHAPE[bid] == "bed":
        dx, dz = B.DIRS[meta & 3]
        if meta & 4:
            x, z, meta = x - dx, z - dz, meta & ~4
        w.set(x, y, z, bid, meta, by)
        w.set(x + dx, y, z + dz, bid, meta | 4, by)
    else:
        w.set(x, y, z, bid, meta, by, tile=dict(tile) if tile else None)
    s._after_place(x, y, z, bid, meta, by)
    pl.holes.pop(q, None)
    pl.extra.pop(q, None)
    pl.dirty = True
    return True


@duty("mend", "putting it back as it was", STEADY, kind="heavy", find=_hole)
def _mend(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    q = tuple(tg["c"])
    h = pl.holes.get(q)
    if h is None:
        return
    k = "b:" + B.BLOCKS[h[0]]["name"]
    src = _spare(ctx, pl, n, h, ctx.now())
    if src is None:
        raise Bother("nothing to mend it with")
    if src not in ("arms", "sent"):
        if isinstance(src, dict):
            yield from c.to(src)
            yield from c.act("pickup", 1.2, at=src["p"])
            t = ctx.world.get_tile(*src["p"]) or {}
            inv = t.get("inv") or []
            i = next((j for j, it in enumerate(inv) if it and it["k"] == k), None)
            if i is None or None not in n.inv.slots:
                raise Bother("somebody has had it")
            it = dict(inv[i], n=1, pl=pl.key)
            inv[i] = dict(inv[i], n=inv[i]["n"] - 1) if inv[i]["n"] > 1 else None
            ctx.world.set_tile(src["p"][0], src["p"][1], src["p"][2], t)
            n.inv.slots[n.inv.slots.index(None)] = it
        else:
            yield from c.walk(cell_of(src.pos), near=1.4)
            yield from c.act("pickup", 1.0, at=src.pos)
            if src.id not in ctx.s.entities.items:
                raise Bother("somebody has had it")
            c.take(src)
    c.hold = k
    yield from c.walk(tg["s"], near=1.2)
    c.hold = None
    yield from c.act("build", 2.2 + 0.4 * float(B.BLOCKS[h[0]].get("hardness") or 1.0), at=q)
    if pl.holes.get(q) is not h:
        return                                                # (somebody has seen to it meanwhile)
    if not restore(ctx, pl, q, h, n.id):
        raise Bother("something is in the way")
    i = next((j for j, it in enumerate(n.inv.slots) if it and it["k"] == k), None)
    if i is not None:
        it = n.inv.slots[i]
        it["n"] -= 1
        if it["n"] <= 0:
            n.inv.slots[i] = None
        n.inv._touch()
    now = ctx.now()
    ctx.hear_noise((q[0] + 0.5, q[1], q[2] + 0.5), 0.4, "work", n.id)
    c.did += 1
    c.say("d_mend", 0.8, thing=tg["n"])
    n.mind.feel("pride", 0.25, None, "I put the %s back" % tg["n"], None, now)
    n.mind.remember(now, "work", "I mended the %s%s" % (tg["n"], " that %s broke" % ctx.name_of(h[3]) if h[3] and h[3] != n.id else ""), h[3], list(q), 0.3, 0.4, tags=["android", "work"])


def _foreign(n, ctx, pl, now):
    """A block somebody has set down in here that does not belong."""
    w, p = ctx.world, ctx.s.player
    gov = float(n.ad.get("gov", 0.6))
    asked = any(o["d"] == "clear" for o in n.ad.get("orders") or ())
    best = None
    for q, h in list(pl.extra.items()):
        sid = "x:%d,%d,%d" % q
        if w.get(*q) != h[0]:
            if w.get(*q) is not None:
                pl.extra.pop(q, None)
            continue
        if not asked and h[2] is not None and h[2] == n.ad.get("own") and (gov > 0.3 or n.mind.rel_of(h[2])["like"] > 0.1):
            continue                                          # (it is theirs to put where they like - until they say otherwise)
        if not asked and now - h[1] < 25.0 or not pl.free(sid, n.id, now) or float(B.BLOCKS[h[0]].get("hardness") or 1.0) > 2.0 + n.body.strength() * 8.0:
            continue
        near = h[2] == p.id and math.dist(p.pos, q) < 9.0
        r = n.mind.rel.get(h[2]) or {} if h[2] else {}
        if near and not asked and (r.get("fear", 0.0) > 0.35 or temper(n).get("risk", 0.5) < 0.3):
            continue                                          # (not with them standing there)
        d = math.dist(q, n.pos)
        if best is None or d < best[0]:
            best = (d, q, h, sid)
    if best is None:
        return None
    _, q, h, sid = best
    g = beside(w, q, n)
    if g is None or abs(g[1] - q[1]) > 3:
        pl.bad[sid] = now + 300.0
        return None
    return min(1.0, 0.5 + 0.1 * len(pl.extra)), {"id": sid, "k": "extra", "p": list(q), "s": list(g), "n": B.BLOCKS[h[0]]["label"].lower(), "c": q}


@duty("clear", "clearing out of the way what doesn't belong", STEADY, kind="heavy", find=_foreign)
def _clear(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    q = tuple(tg["c"])
    yield from c.walk(tg["s"], near=1.2)
    c.say("d_clear", 0.6, thing=tg["n"])
    yield from c.act("work", 1.5 + 1.2 * float(B.BLOCKS[ctx.world.get(*q) or 0].get("hardness") or 1.0) / max(0.35, n.body.strength()), at=q)
    if q not in pl.extra:
        return
    ctx.s.break_block(q[0], q[1], q[2], cause=("npc", n.id), actor_pos=n.pos)
    ctx.hear_noise((q[0] + 0.5, q[1], q[2] + 0.5), 0.45, "break", n.id)
    pl.extra.pop(q, None)
    c.did += 1


# ====================================================================== ... the people in it
def _new_here(n, ctx, pl, pid, pos, o, v, now):
    if not v or v.get("g") or now - v["t"] < 1.2 or o is not None and o.sleeping:
        return 0.0
    r = n.mind.rel.get(pid) or {}
    return 0.75 + 0.25 * max(0.0, r.get("like", 0.0)) + (0.2 if o is None else 0.0)


@duty("greet", "seeing who has come in", FRONT, hands=0, kind="voice", find=_person(_new_here, 0.8, 11.0))
def _greet(c, tg):
    n, ctx, pl, who = c.n, c.ctx, c.pl, tg["who"]
    ok = yield from c.up_to(who, 3.6, 8.0)
    v = pl.visits.get(who)
    if not ok or v is None or v.get("g"):
        return
    v["g"] = ctx.now()
    r = n.mind.rel_of(who)
    old = r["familiarity"] > 0.25 and r["like"] > 0.15
    key = "greet_friend" if old else "librarian" if n.ad.get("role") in ("library", "museum") and random.random() < 0.6 else "serve"
    AP.say(ctx, n, key, 1.0, force=True, who=ctx.name_of(who))
    pos = ctx.entity_pos(who)
    n.look, n.look_t = ("ent", who), ctx.now()
    t0 = c.t
    while c.t - t0 < 1.9:
        if pos:
            c.face(ctx.entity_pos(who) or pos)
        n.anim = ("curtsey" if n.ad["cls"] == "nandroid" else "wave" if n.tags.get("outgoing", 0) > 0.4 else "nod") if n.body.gait() == "walk" else "nod"
        yield
    n.mind.adjust(who, familiarity=0.04, like=0.01)
    n.mind.needs["social"] = min(1.0, n.mind.needs["social"] + 0.06)
    o = ctx.active.get(who)
    if o is not None and not o.sleeping:
        o.mind.adjust(n.id, familiarity=0.04, like=0.01 + 0.02 * pl.state(ctx.now()))
        o.look, o.look_t = ("ent", n.id), ctx.now()
    c.did += 1


def _at_leisure(n, ctx, pl, pid, pos, o, v, now):
    """Somebody who has been in a little while and has not settled to anything."""
    if not v or v.get("r") or not v.get("g") and now - v["t"] < 20.0 or now - v["t"] < 9.0:
        return 0.0
    if o is not None:
        br = ctx.brains.get(pid)
        if o.sleeping or o.age < 4 or br is None or br.current is not None and br.current.group in ("work", "safety"):
            return 0.0
        return 0.7
    p = ctx.s.player
    return 0.9 if ctx.engaged.get(n.id, 0) <= now and not p.weapon_drawn and pid not in pl.loans else 0.0


@duty("recommend", "finding somebody a book", dict(FRONT, openness=0.35, intellect=0.3), find=_person(_at_leisure, 0.7, 16.0))
def _recommend(c, tg):
    n, ctx, pl, who = c.n, c.ctx, c.pl, tg["who"]
    L = [s for s in pl.of("shelf") if pl.stand(s) is not None]
    if not L or None not in n.inv.slots:
        raise Bother("no shelves")
    v = pl.visits.get(who)
    if v:
        v["r"] = ctx.now()
    s = min(L, key=lambda q: math.dist(q["p"], n.pos) + random.random() * 5.0)
    yield from c.to(s)
    yield from c.act("reach_up" if random.random() < 0.5 else "reach", 1.8, at=s["p"])
    want = n.ad.pop("want", None)
    it = next((pl.books.pop(k) for k, b in enumerate(pl.books) if want and want[0] == who and I.name_of(b) == want[1]), None) or pl.shelf_book()
    it["pl"] = pl.key
    i = n.inv.slots.index(None)
    n.inv.slots[i] = it
    title = I.name_of(it)
    yield from c.act("read", 1.8, held="book")
    ok = yield from c.up_to(who, 2.2, 18.0)
    if n.inv.slots[i] is not it:
        return
    if not ok:
        L = pl.of("table", "desk", "counter")
        if want and L:
            # (no getting to them - up on the roof, behind a wall: it is left for them, and they are told where)
            s = min(L, key=lambda q: math.dist(q["p"], ctx.entity_pos(who) or n.pos))
            yield from c.to(s)
            _set_down(c, i, (s["p"][0] + 0.5, s["p"][1], s["p"][2] + 0.5), 1.06)
            c.say("left_for", 1.0, title=title, thing=str(s.get("l") or s["n"]).replace("_", " "))
            c.did += 1
            return
        n.mind.think(ctx.now(), "They've gone. And it was just the book for them.")
        return                                                # (it is in her arms: it goes back on the shelf next)
    c.say("d_recommend", 1.0, title=title)
    pos = ctx.entity_pos(who)
    if pos:
        c.face(pos, 60.0)
    yield from c.act("offer", 1.4, held="book")
    now, p = ctx.now(), ctx.s.player
    clean = {a: q for a, q in it.items() if a not in ("pl", "fr")}
    if who == p.id:
        if math.dist(p.pos, n.pos) > 5.0 or p.inv.add(clean) is not None:
            return
        n.inv.slots[i] = None
        ctx.s.push_inventory()
        ctx.s.notify("info", "%s lends you '%s'." % (n.d["first"], title))
        pl.loans[who] = [title, round(now, 1), 0]
        for _ in range(34):
            n.anim = "idle"
            yield
        c.say("loan", 1.0)
    else:
        o = ctx.active.get(who)
        if o is None:
            return
        n.inv.slots[i] = None
        if clean.get("lib") != pl.key:
            pl.books.append(clean)                            # (somebody's own, that was handed in: they bring it back)
        o.held = "book"
        o.mind.feel("joy", 0.2 + 0.2 * o.tags.get("bookish", 0), n.id, "%s found me a book" % n.d["first"], None, now)
        o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.15)
        o.mind.adjust(n.id, like=0.05, trust=0.03, familiarity=0.05)
        pl.using[who] = ["book", 20.0, [round(q, 2) for q in o.pos]]     # (and leaves it on a table, as people do)
    n.inv._touch()
    n.mind.adjust(who, familiarity=0.05, like=0.02)
    n.mind.feel("contentment", 0.3, who, "I found them the right book", None, now)
    n.mind.remember(now, "work", "I lent %s '%s'" % (ctx.name_of(who), title), who, [round(q) for q in n.pos], 0.35, 0.4, tags=["android", "book"])
    c.did += 1


@duty("guide", "showing somebody round", dict(FRONT, intellect=0.3), hands=0, kind="voice", find=_person(_at_leisure, 0.75, 16.0))
def _guide(c, tg):
    n, ctx, pl, who = c.n, c.ctx, c.pl, tg["who"]
    ok = yield from c.up_to(who, 3.2, 14.0)
    v = pl.visits.get(who)
    if not ok or v is None:
        return
    v["r"] = ctx.now()
    L = [s for s in pl.of("decor", "shelf", "desk", "machine") if pl.stand(s) is not None and not s.get("pv")]
    L.sort(key=lambda s: math.dist(s["p"], n.pos))
    for s in L[:2 + int(c.keen * 2)]:
        yield from c.to(s)
        AP.say(ctx, n, "d_guide", 1.0, force=True)
        yield from c.act("lecture", 4.5, at=s["p"])
        t = 0.0
        while t < 5.0:                                        # (are they coming?)
            pos = ctx.entity_pos(who)
            if pos is None or math.dist(pos, n.pos) > 14.0:
                return
            if math.dist(pos, n.pos) < 5.5:
                break
            n.anim, n.look, n.look_t = "wave", ("ent", who), ctx.now()
            t += c.dt
            yield
        o = ctx.active.get(who)
        if o is not None:
            o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.06)
            o.mind.adjust(n.id, like=0.02, familiarity=0.04)
        c.did += 1


def _listener(n, ctx, pl, pid, pos, o, v, now):
    if o is None:
        return 0.0
    child = o.age < 13
    if o.sleeping or o.body.unconscious or not (child or o.sitting) or now - (o.d.get("read_t") or -1e9) < 500.0:
        return 0.0
    return 1.0 if child else 0.55


@duty("read_to", "reading aloud", dict(KIND, creativity=0.35, extraversion=0.3), find=_person(_listener, 0.8, 16.0))
def _read_to(c, tg):
    n, ctx, who = c.n, c.ctx, tg["who"]
    ok = yield from c.up_to(who, 2.6, 12.0)
    if not ok:
        return
    o = ctx.active.get(who)
    if o is not None:
        o.d["read_t"] = round(ctx.now(), 1)
    end, said = c.t + random.uniform(13.0, 22.0), -1e9
    while c.t < end:
        o = ctx.active.get(who)
        if o is None or math.dist(o.pos, n.pos) > 7.0:
            break
        if c.t - said > 6.5:
            said = c.t
            AP.say(ctx, n, "d_read_to", 1.0, force=True)
        c.face(o.pos)
        n.vel[0] = n.vel[2] = 0.0
        n.anim, n.held = "read", "book"
        for q in ctx.active.values():
            if q.alive and not is_android(q) and math.dist(q.pos, n.pos) < 5.0:
                q.mind.needs["fun"] = min(1.0, q.mind.needs["fun"] + c.dt * 0.006)
                q.mind.needs["social"] = min(1.0, q.mind.needs["social"] + c.dt * 0.004)
                if q.look is None or q.look[0] != "ent":
                    q.look, q.look_t = ("ent", n.id), ctx.now()
        yield
    o = ctx.active.get(who)
    if o is not None:
        now = ctx.now()
        o.mind.adjust(n.id, like=0.08, trust=0.05, familiarity=0.08)
        o.mind.remember(now, "kindness", "%s read to me" % n.d["first"], n.id, None, 0.5, 0.45, tags=["android"])
        n.mind.feel("joy", 0.3, who, "they listened to the end", None, now)
        c.did += 1


def _weeping(n, ctx, pl, pid, pos, o, v, now):
    if o is None:
        return 0.0
    if o.anim in ("cry", "despair") or o.mind.emotions.get("grief", 0) > 0.6 or o.mind.emotions.get("sadness", 0) > 0.75:
        return 1.0 if now - (o.d.get("comfort_t") or -1e9) > 120.0 else 0.0
    return 0.0


@duty("comfort", "sitting with somebody", KIND, hands=0, kind="voice", find=_person(_weeping, 0.95, 16.0))
def _comfort(c, tg):
    n, ctx, who = c.n, c.ctx, tg["who"]
    ok = yield from c.up_to(who, 1.7, 14.0)
    o = ctx.active.get(who)
    if not ok or o is None:
        return
    now = ctx.now()
    o.d["comfort_t"] = round(now, 1)
    AP.say(ctx, n, "d_comfort", 1.0, force=True)
    t = 0.0
    while t < 9.0:
        o = ctx.active.get(who)
        if o is None or math.dist(o.pos, n.pos) > 4.5:
            break
        c.face(o.pos)
        n.anim, n.look, n.look_t = "kneel" if o.sitting or o.age < 13 else "embrace" if t % 6 < 3 and n.ad["cls"] in ("nandroid", "fembot") else "idle", ("ent", who), ctx.now()
        n.pose = None
        for e in ("sadness", "grief", "loneliness", "fear"):
            if o.mind.emotions.get(e, 0) > 0.1:
                o.mind.emotions[e] = max(0.0, o.mind.emotions[e] - c.dt * 0.045)
        t += c.dt
        yield
    if o is not None:
        o.mind.adjust(n.id, like=0.14, trust=0.14, familiarity=0.08)
        o.mind.remember(ctx.now(), "kindness", "%s stayed with me when I was in a bad way. An android." % n.d["first"], n.id, None, 0.7, 0.6, tags=["android", "help"])
        n.mind.remember(ctx.now(), "help", "I stayed with %s until it passed" % ctx.name_of(who), who, None, 0.5, 0.5, tags=["android", "help"])
        n.mind.feel("contentment", 0.35, who, "I was some use to somebody", None, ctx.now())
        c.did += 1


def _thirsty(n, ctx, pl, pid, pos, o, v, now):
    if o is None or not o.sitting or o.age < 14 or o.sleeping or o.held in ("ale", "wine", "coffee", "tea"):
        return 0.0
    return 0.85 if now - (o.d.get("served_t") or -1e9) > 160.0 else 0.0


@duty("serve_table", "waiting on tables", dict(FRONT, conscientiousness=0.3), find=_person(_thirsty, 0.8, 18.0))
def _serve_table(c, tg):
    n, ctx, pl, who = c.n, c.ctx, c.pl, tg["who"]
    L = [s for s in pl.of("keg", "counter", "stove", "sink") if pl.stand(s) is not None]
    if L:
        s = min(L, key=lambda q: (0 if q["k"] == "keg" else 3) + math.dist(q["p"], n.pos))
        yield from c.to(s)
        yield from c.act("serve", 1.8, at=s["p"])
    what = random.choice(["ale", "ale", "coffee", "tea"]) if n.ad.get("role") != "kitchen" else random.choice(["tea", "coffee"])
    what = what if I.get(what) else "ale"
    c.hold = what
    ok = yield from c.up_to(who, 1.9, 16.0)
    o = ctx.active.get(who)
    if ok and o is not None and o.sitting:
        c.say("d_serve_table", 0.6)
        yield from c.act("offer", 1.0, held=what)
        now = ctx.now()
        o.held, o.d["served_t"] = what, round(now, 1)
        o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.08)
        o.mind.adjust(n.id, like=0.02, familiarity=0.03)
        if o.wallet > 3:
            o.wallet -= 2
            ctx.pay_building(pl.key, 2)
        pl.using[who] = ["glass_goblet", 15.0, [round(q, 2) for q in o.pos]]
        c.did += 1
    c.hold = None


def _overdue(n, ctx, pl, pid, pos, o, v, now):
    ln = pl.loans.get(pid)
    return 0.9 if ln and now - ln[1] > PL.DUE and now - ln[2] > 1200.0 else 0.0


@duty("loans", "asking after a book", STEADY, hands=0, kind="voice", find=_person(_overdue, 0.8, 14.0))
def _loans(c, tg):
    n, ctx, pl, who = c.n, c.ctx, c.pl, tg["who"]
    ok = yield from c.up_to(who, 3.0, 12.0)
    ln = pl.loans.get(who)
    if not ok or ln is None:
        return
    ln[2] = round(ctx.now(), 1)
    c.say("loan_due", 1.0, title=ln[0])
    yield from c.act("idle", 2.0, pose="hands_clasped")
    c.did += 1


def _fellow(n, ctx, pl, now):
    """A head in one of the place's machines: nobody ever cleans round its eyes."""
    for s in pl.of("machine"):
        t = ctx.world.get_tile(*s["p"]) or {}
        o = ctx.active.get(t.get("occ") or "")
        if o is None or o is n or not is_android(o) or not pl.free(s["id"], n.id, now) or pl.stand(s) is None:
            continue
        v = pl.need(s, now)
        if v > 0.3:
            return v, dict(s, who=o.id, n=B.BLOCKS[ctx.world.get(*s["p"])]["label"].lower())
    return None


@duty("machine", "seeing to one of its own", dict(KIND, conscientiousness=0.3), find=_fellow)
def _machine(c, tg):
    n, ctx = c.n, c.ctx
    yield from c.to(tg)
    o = ctx.active.get(tg["who"])
    if o is None:
        return
    AP.say(ctx, n, "d_machine", 0.8, force=True, **fill(thing=tg["n"]))
    yield from c.act("dust", 4.0, at=tg["p"])
    c.tended(tg)
    now = ctx.now()
    if not o.body.unconscious:
        o.body.hygiene = min(1.0, o.body.hygiene + 0.2)
        o.mind.feel("gratitude", 0.4, n.id, "%s cleaned round my eyes" % n.d["first"], None, now)
        o.mind.adjust(n.id, like=0.1, trust=0.08, familiarity=0.06)
        o.look, o.look_t = ("ent", n.id), now
        AP.say(ctx, o, "praised", 0.5)
    n.mind.adjust(o.id, like=0.05, familiarity=0.06)


# ====================================================================== ... being there; and performing
IDLES = {
    "librarian": [("idle", "arms_behind_back", 9), ("read", None, 12), ("idle", "hands_clasped", 8), ("stamp", None, 3)], "curator": [("idle", "arms_behind_back", 12), ("idle", "hands_clasped", 8)],
    "doctor": [("write", None, 8), ("idle", "hands_clasped", 9)], "clerk": [("write", None, 9), ("idle", "arms_behind_back", 9), ("stamp", None, 3)],
    "cashier": [("idle", "hands_on_counter", 12), ("idle", "hands_clasped", 8)], "barista": [("serve", None, 8), ("idle", "hands_on_counter", 9), ("wipe", None, 4)],
    "cook": [("idle", None, 7), ("knead", None, 6)], "teacher": [("idle", "hands_clasped", 8), ("write", None, 7)], "musician": [("idle", "hand_on_hip", 8), ("dance", None, 6)],
    "guard": [("stand_guard", None, 22), ("look_around", None, 6)], None: [("idle", "arms_behind_back", 10), ("idle", None, 8)],
}


def _post(n, ctx, pl, now):
    post = n.ad.get("post")
    if not post:
        return None
    # the longer it has been away from it, the more it ought to be there; and somebody waiting at the counter is worse
    away = 1.0 - 0.5 ** ((now - getattr(n, "_post_t", now - 60.0)) / 70.0)
    waits = any(math.dist(pos, post[:3]) < 3.0 for _, pos, _ in pl.people(now))
    return min(1.0, 0.34 + 0.4 * away + (0.35 if waits else 0.0)), {"id": "post:" + n.id, "k": "post", "p": list(post[:3]), "post": post}


@duty("mind", "minding the place", STEADY, hands=0, kind="legs", find=_post)
def _mind(c, tg):
    n, ctx, pl = c.n, c.ctx, c.pl
    post = tg["post"]
    cell = (int(math.floor(post[0])), int(math.floor(post[1] + 0.05)), int(math.floor(post[2])))
    if nav.node_ok(ctx.world, *cell) is None and ctx.world.get(*cell) is not None:
        # somebody has built on the very spot: the nearest there is
        g = nav.nearest_standable(ctx.world, cell[0], cell[1], cell[2], 2)
        if g is None:
            raise Bother("nowhere to stand")
        n.ad["post"] = post = [g[0] + 0.5, g[1] + 0.02, g[2] + 0.5] + list(post[3:4])
        cell = g
    yield from c.walk(cell, near=0.5, nodes=6000)
    job = n.d.get("job") or {}
    if job.get("store"):
        c.vend = job.get("key")
        ctx.set_vendor(n, c.vend, True)
    end, until, idle = c.t + random.uniform(22.0, 46.0), 0.0, ("idle", None, 5)
    while c.t < end:
        now = ctx.now()
        n._post_t = now
        n.vel[0] = n.vel[2] = 0.0
        n.ad["wired"] = pl.e is not None                       # (there is a socket under every counter)
        near = min(((math.dist(pos, n.pos), pid, pos) for pid, pos, _ in pl.people(now)), default=None)
        if near is not None and near[0] < 3.6:
            n.look, n.look_t = ("ent", near[1]), now
            c.face(near[2], 3.0)
            end = max(end, c.t + 3.0) if c.t < 110.0 else end  # (nobody walks off from a customer)
            if idle[0] not in ("idle",):
                idle, until = ("idle", "hands_clasped" if n.ad["cls"] == "nandroid" else None, 4), c.t + 4.0
        elif len(post) > 3:
            n.yaw += clamp(((post[3] - n.yaw + math.pi) % math.tau) - math.pi, -c.dt * 2.0, c.dt * 2.0)
        if c.t >= until:
            idle = random.choice(IDLES.get(n.profession) or IDLES[None])
            if idle[0] not in ("idle", "look_around", "stand_guard") and not n.body.hands():
                idle = ("idle", None, 6)
            until = c.t + idle[2] * random.uniform(0.7, 1.3)
            c.say("d_mind", 0.05)
        n.anim, n.pose = idle[0], idle[1]
        n.held = {"read": "book", "write": "quill"}.get(idle[0])
        yield
    c.did += 1


@duty("rehearse", "going through the number", SHOW, hands=0, kind="legs", find=spot(("floor",), 0.0))
def _rehearse(c, tg):
    n, ctx = c.n, c.ctx
    post = n.ad.get("post")
    yield from c.walk(post[:3] if post else tg["p"], near=1.0)
    play = n.body.hands() == 2 and temper(n).get("musicality", 0.5) > 0.55
    c.say("d_rehearse", 0.4)
    end, beat = c.t + random.uniform(14.0, 26.0), 0.0
    while c.t < end:
        n.vel[0] = n.vel[2] = 0.0
        n.anim, n.held = ("play_music", "lute") if play else ("dance", None)
        beat -= c.dt
        if beat <= 0.0:
            beat = 3.0
            if play:
                ctx.hear_noise(n.pos, 0.5, "music", n.id)
            for _, pos, o in c.pl.people(ctx.now()):
                if o is not None and math.dist(pos, n.pos) < 12.0:
                    o.mind.needs["fun"] = min(1.0, o.mind.needs["fun"] + 0.03)
                    o.mind.adjust(n.id, familiarity=0.01, like=0.004)
        n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + c.dt * 0.004)
        yield
    c.did += 1


# ====================================================================== wants of its own
def _own(need, kinds=None, test=None):
    """A thing nobody asked for: as pressing as `need(n, now)` says; at one of those, if there has to be one."""
    def find(n, ctx, pl, now):
        if n.mind.emotions.get("fear", 0.0) > 0.4 or test is not None and not test(n, ctx, pl, now):
            return None
        v = need(n, now)
        if v <= 0.05:
            return None
        if kinds is None:
            c = A.feet_cell(n)
            return v, {"id": None, "k": "here", "p": c, "s": c}
        L = [s for s in pl.of(*kinds) if not s.get("pv") and pl.free(s["id"], n.id, now)]
        L.sort(key=lambda s: math.dist(s["p"], n.pos))
        for s in L[:4]:
            if pl.stand(s) is not None:
                return v, s
        return None
    return find


def _since(n, key, now, half):
    t = getattr(n, "_did", {}).get(key)
    return 1.0 if t is None else 1.0 - 0.5 ** (max(0.0, now - t) / half)


@duty("own_read", "reading, on nobody's time", {"openness": 0.7, "intellect": 0.5, "conscientiousness": -0.2}, own=True,
      find=_own(lambda n, now: 0.75 * _since(n, "own_read", now, 300.0), ("shelf",)))
def _o_read(c, tg):
    n, ctx = c.n, c.ctx
    yield from c.to(tg)
    yield from c.act("reach", 1.6, at=tg["p"])
    book = PL.make_book(random, (ctx.s.town_by_id.get(n.town) or {}).get("culture") or "hearth")
    c.say("o_read", 0.6)
    n.mind.think(ctx.now(), "'%s'. Only the first page." % I.name_of(book))
    end = c.t + random.uniform(14.0, 34.0)
    while c.t < end:
        yield from c.act("read", 4.0, held="book")
        n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.03)
    n.mind.think(ctx.now(), book["text"].split("\n\n")[-1])
    if temper(n).get("openness", 0.5) > 0.6 and random.random() < 0.4:
        n.mind.favorites["book"] = I.name_of(book)
    yield from c.act("reach", 1.0, at=tg["p"])


@duty("own_window", "looking out", {"openness": 0.5, "romance": 0.4, "neuroticism": 0.2}, hands=0, kind="legs", own=True,
      find=_own(lambda n, now: 0.6 * _since(n, "own_window", now, 260.0) * (0.6 + 0.6 * n.mind.emotions.get("loneliness", 0.0) + 0.5 * n.mind.emotions.get("sadness", 0.0)), ("door",)))
def _o_window(c, tg):
    n = c.n
    yield from c.walk(c.pl.stand(tg), near=0.8)
    c.say("o_window", 0.5)
    yield from c.act("idle", random.uniform(7.0, 15.0), at=tg["p"], pose="arms_behind_back")
    n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.05)


@duty("own_hum", "humming", {"musicality": 0.9, "extraversion": 0.2}, hands=0, kind="voice", own=True,
      find=_own(lambda n, now: 0.6 * _since(n, "own_hum", now, 220.0) * (0.5 + 0.6 * n.mind.emotions.get("joy", 0.0) + 0.3 * n.mind.emotions.get("contentment", 0.0))))
def _o_hum(c, tg):
    n, ctx = c.n, c.ctx
    AP.say(ctx, n, "o_hum", 1.0)
    ctx.hear_noise(n.pos, 0.18, "music", n.id)
    yield from c.act("idle", random.uniform(3.5, 6.5), pose="head_tilt")
    n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.05)
    for q in ctx.active.values():
        if q is not n and q.alive and math.dist(q.pos, n.pos) < 6.0:
            q.mind.feel("contentment", 0.05, n.id, "somebody was humming", None, ctx.now())


SUBJECTS = ("a gull", "a door", "a hand", "the moon with a face", "a very small house", "somebody laughing", "a cat, probably", "the sea, from a description", "itself, whole")


@duty("own_draw", "drawing something", {"creativity": 0.95, "openness": 0.3}, own=True,
      find=_own(lambda n, now: 0.55 * _since(n, "own_draw", now, 700.0), ("desk", "table", "counter")))
def _o_draw(c, tg):
    n, ctx = c.n, c.ctx
    yield from c.to(tg)
    c.say("o_draw", 0.5)
    yield from c.act("write", random.uniform(10.0, 18.0), at=tg["p"], held="quill")
    if None in n.inv.slots and sum(1 for it in n.inv.slots if it and it.get("art")) < 5:
        b = BD.mine(n)
        what = random.choice(SUBJECTS) if b is None or b.get("life", 0) < 0 or random.random() > 0.3 + 0.6 * b["sore"] else "%s, from memory" % b["fromw"]
        n.inv.slots[n.inv.slots.index(None)] = I.make("paper", 1, name="Drawing of %s" % what, text="A drawing of %s, by %s. The line does not shake." % (what, n.d["first"]), art=1, author=n.name)
        n.inv._touch()
        n.mind.feel("pride", 0.3, None, "I made something nobody asked for", None, ctx.now())
        n.mind.think(ctx.now(), "I made %s. Out of nothing. Nobody asked." % what)
    n.mind.needs["fun"] = min(1.0, n.mind.needs["fun"] + 0.12)


@duty("own_sit", "sitting down", {"conscientiousness": -0.5, "impulsivity": 0.3}, hands=0, kind="legs", own=True,
      find=_own(lambda n, now: 0.5 * _since(n, "own_sit", now, 400.0) * (1.0 + 0.4 * (1.0 - n.body.health())), ("seat",),
                lambda n, ctx, pl, now: n.body.gait() == "walk"))
def _o_sit(c, tg):
    n, ctx = c.n, c.ctx
    yield from c.to(tg)
    if any(isinstance(o.sitting, tuple) and tuple(o.sitting) == tuple(tg["p"]) for o in ctx.active.values()):
        return
    p, f = tg["p"], ctx.world.get_meta(*tg["p"]) & 3
    c.say("o_sit", 0.5)
    end = c.t + random.uniform(10.0, 24.0)
    try:
        while c.t < end:
            n.pos, n.vel = [p[0] + 0.5, p[1] + 0.5, p[2] + 0.5], [0.0, 0.0, 0.0]
            n.yaw = {0: 0.0, 1: -math.pi / 2, 2: math.pi, 3: math.pi / 2}.get(f, 0.0)
            n.sitting, n.anim, n.pose = tuple(p), "sit", None
            n.mind.needs["comfort"] = min(1.0, n.mind.needs["comfort"] + c.dt * 0.004)
            yield
    finally:
        # (up, whatever it was that made it get up)
        if n.sitting:
            st = c.pl.stand(tg) or A.feet_cell(n)
            n.pos, n.sitting = [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5], None


def _not_mine(n, now):
    L = [s for s in ("l_arm", "r_arm", "l_leg", "r_leg") if n.part(s) and n.part(s).get("u") != n.ad.get("serial")]
    return 0.7 * _since(n, "own_self", now, 260.0) if L else 0.0


@duty("own_self", "looking at its own hands", {"neuroticism": 0.5, "openness": 0.3}, hands=0, kind="voice", own=True, find=_own(_not_mine))
def _o_self(c, tg):
    from . import SLOT_NAMES
    n = c.n
    L = [s for s in ("l_arm", "r_arm", "l_leg", "r_leg") if n.part(s) and n.part(s).get("u") != n.ad.get("serial")]
    if not L:
        return
    s = random.choice(L)
    c.say("o_self", 0.7, thing=SLOT_NAMES[s])
    v, why = AP.opinion(n, s)
    n.mind.think(c.ctx.now(), cap(why) + ".")
    yield from c.act("look_down", random.uniform(3.0, 5.5))


def _doubt(n, now):
    L = getattr(n, "_did", {})
    k = max(0.0, temper(n).get("neuroticism", 0.5) - 0.55) * 2.2
    return k * _since(n, "own_check", now, 150.0) if any(now - t < 60.0 for a, t in L.items() if a in ("dust", "seats", "doors", "wipe", "beds", "hearth", "lamps")) else 0.0


@duty("own_check", "making sure", {"neuroticism": 0.9}, hands=0, kind="legs", own=True, find=_own(_doubt, ("door", "seat", "shelf", "table")))
def _o_check(c, tg):
    now = c.ctx.now()
    L = [s for s in c.pl.of("door", "seat", "shelf", "table", "bed", "lamp") if c.pl.need(s, now) < 0.12 and c.pl.stand(s) is not None and math.dist(s["p"], c.n.pos) < 14.0]
    s = random.choice(L) if L else tg                          # (it is one she has only just done: that is the point)
    yield from c.walk(c.pl.stand(s), near=0.8)
    c.say("o_check", 0.7)
    yield from c.act("look_down" if s["k"] != "door" else "reach", 2.0, at=s["p"])
    c.n.mind.approach("anxiety", 0.1, 0.5, None, "it was done after all", None, now)


# ====================================================================== given a place; asked for a thing
def role_for(ctx, pl):
    """What the work is in a place, by what it is - or by what is in it."""
    from . import populate as PO
    e = pl.e
    if e is not None:
        w = PO.ARCH_WORK.get(e.get("arch")) or PO.WORK.get(e.get("store")) or PO.KIND_WORK.get(e.get("kind"))
        if w:
            return w[0]
        k = {"library": "library", "school": "school", "clinic": "clinic", "tavern": "tavern", "guardhouse": "guard", "farmhouse": "farm", "music_hall": "stage", "townhall": "clerk",
             "house": "maid", "manor": "maid", "palace": "maid", "temple": "museum", "shop": "shop", "workshop": "laborer"}.get(e.get("kind"))
        if k:
            return k
    pl.fresh(ctx.now())
    n = {k: len(v) for k, v in pl.by.items()}
    g = n.get
    for k, ok in (("library", g("shelf", 0) >= 3), ("farm", g("crop", 0) >= 6 or g("trough", 0) >= 1), ("maid", g("bed", 0) and (g("stove", 0) or g("table", 0) or g("sink", 0))),
                  ("tavern", g("keg", 0) and g("seat", 0) >= 2), ("shop", g("counter", 0) >= 1), ("laborer", g("bench", 0) >= 1), ("clerk", g("desk", 0) >= 1), ("maid", g("bed", 0) or g("seat", 0) or g("table", 0))):
        if ok:
            return k
    return "guard"


def assign(n, ctx, by, now, role=None, quiet=False):
    """Told to keep a place: its post is where it stands, and what the place is makes what it is for - or it is told that too (`role`)."""
    from . import maker as MK
    ad = n.ad
    ad["post"] = [round(v, 2) for v in n.pos] + [round(n.yaw, 2)]
    e = ctx.s.townreg.building_at(n.pos[0], n.pos[2])
    if e is not None and (e.get("kind") in ("plaza", "field", "graveyard", "garden", "camp") or e.get("status") != "built"):
        e = None
    n.d["job"] = {"key": e["key"], "store": e.get("store")} if e is not None else None
    pl = M(ctx).places.of(n)
    pl.fresh(now)
    role = role if role and role in WORK else role_for(ctx, pl)
    ad["role"], pl.role = role, role
    n.d["profession"] = MK.ROLES[role][0] or n.d.get("profession")
    ad["was"], ad["orders"] = None, []
    n._pulls = None
    n.d.pop("follow_commit", None)
    br = ctx.brains.get(n.id)
    if br is not None and br.current is not None and br.current.name in ("follow", "idle", "wander"):
        br.finish(ctx, interrupted=True)                       # (no more trailing after anybody: there is work)
        n.next_think = min(getattr(n, "next_think", now), now + 1.2)
    todo = len([1 for r in weighed(n, ctx, now) if not r[1].own])
    v, _, why = BD.role_feel(n, role)
    if quiet:
        return role
    if BD.mine(n) is not None and BD.grudge(n, ctx, None, now)[0] > 0.3 and v < 0.3 or abs(v) > 0.3:
        AP.say(ctx, n, "job_proud" if v > 0.3 else "job_low" if v < -0.12 else "job_fine", force=True, **fill(place=pl.name()))
    else:
        AP.say(ctx, n, "posted", force=True, **fill(place=pl.name(), count2=max(todo, 2)))
    AP.hist(n, now, "given %s to keep%s" % (pl.name(), " by %s" % ctx.name_of(by) if by else ""))
    if v > -0.1:
        n.mind.feel("pride", 0.3 + 0.4 * max(0.0, v), by, "I have a place to look after", None, now)
    else:
        n.mind.feel("embarrassment", min(0.7, -v * (0.4 + AP.VANITY.get(ad["cls"], 0.3))), by, "%s" % why, None, now)
    if v:
        BD.treated(n, by, 0.08 * v, now, "given work")
    n.mind.remember(now, "assigned", "%s gave me %s to look after%s" % (ctx.name_of(by) if by else "somebody", pl.name(), ": %s" % why if abs(v) > 0.2 else ""), by, [round(q) for q in n.pos], clamp(0.3 + v * 0.6, -0.7, 0.8), 0.7,
                    tags=["android", "work"])
    return role


ASK = (("recommend", ("recommend", "a good book", "find me a book", "bring me a book", "get me a book", "something to read")), ("read_to", ("read to", "read me", "read us", "read aloud", "a story")),
       ("sweep", ("sweep", "mop", "the floor", "broom")), ("dust", ("dust",)), ("wipe", ("wipe", "polish the", "clean the table", "clean the counter", "scrub the")),
       ("beds", ("make the bed", "make my bed", "the beds")), ("plants", ("water the", "the plants", "the flowers")), ("seats", ("the chairs", "the seats")), ("wash", ("the dishes", "wash up", "washing up", "the washing")),
       ("doors", ("the door", "the doors")), ("hearth", ("the fire", "stoke", "the hearth")), ("stove", ("cook", "make dinner", "make some food", "make supper", "make breakfast")),
       ("mend", ("fix the", "fix it", "fix that", "repair the", "mend", "put it back", "rebuild")), ("clear", ("get rid of", "clear that", "clear it", "move that", "take that away")),
       ("round", ("keep watch", "guard the", "guard this", "stand guard", "patrol", "look round", "check the doors", "keep an eye")), ("mind", ("mind the", "watch the shop", "the counter", "the desk", "stay at your")),
       ("stock", ("stock the", "restock", "fill the shelves")), ("desk", ("paperwork", "the forms", "write it up", "do the books")), ("crops", ("the fields", "the crops", "the rows", "harvest")),
       ("serve_table", ("serve the", "wait on", "the tables")), ("rehearse", ("dance for", "perform", "play something", "a song", "play us", "play me")), ("comfort", ("comfort", "talk to them", "cheer them up")),
       ("lamps", ("the lamps", "the lights")), ("bench", ("the bench", "get to work", "back to work")), ("putaway", ("put those away", "put the books", "put them back", "put that away", "put that back", "shelve")),
       ("gather", ("tidy", "clean up", "clean this", "pick up", "pick that up", "pick those up", "this mess")))
REQUEST = re.compile(r"\b(please|can you|could you|would you|will you|go and|i want you to|i need you to|you should|you must|start|would you mind)\b|^\s*(sweep|dust|wipe|tidy|clean|pick|put|fix|mend|repair|cook|"
                     r"guard|keep|mind|read|bring|find|get|wash|water|shut|close|make|play|dance|serve|stock|clear|move|stoke|go|check|recommend)\b", re.I)
STOP = re.compile(r"\b(stop (that|it|working|cleaning|dusting|sweeping|what you)|leave (it|that|them)( alone)?|never mind that|don'?t (do|touch|clean|move) )", re.I)
REST = re.compile(r"\b(take a break|have a rest|you can rest|get some rest|take the (day|night|evening) off|sit down for a|do what(ever)? you like|enjoy yourself|you deserve a)\b", re.I)
PRAISE = re.compile(r"\b(thank(s| you)|well done|good job|good work|nice work|great work|lovely (work|job)|looks? (great|lovely|wonderful|beautiful|perfect|good)|spotless|proud of you|you'?re (so )?(good|great|wonderful|helpful|amazing))\b", re.I)
SCOLD = re.compile(r"\b(bad job|you missed|do it again|not good enough|useless|clumsy|sloppy|that'?s wrong|you'?re (slow|terrible|bad) at|what a mess you)\b", re.I)


DOING = re.compile(r"\bwhat(('?s| is| are|'?re) (you|that you|it you)|cha| you)?('?re)? ?(are |you )*(doing|up to|busy with|working on)\b", re.I)


def asked_for(text):
    """Which duty somebody is asking for, or None."""
    t = " " + (text or "").lower().strip() + " "
    if not REQUEST.search(text or ""):
        return None
    for k, ws in ASK:
        if any(w in t for w in ws):
            return k
    return None


def _titled(pl, text):
    """One of the books that were handed in here, asked for by its name."""
    t = (text or "").lower()
    return next((I.name_of(b) for b in pl.books if len(I.name_of(b)) > 3 and I.name_of(b).lower() in t), None)


def willing(n, ctx, who, key):
    """"yes", "gov" (it would rather not, and the governor says yes for it), "no" or "cant"."""
    d = DU[key]
    if able(n, d) <= 0.12 or n.thing:
        return "cant"
    ad, r = n.ad, n.mind.rel_of(who)
    gov, own = float(ad.get("gov", 0.6)), ad.get("own") == who
    heart = 0.22 + r["like"] * 0.55 + r["trust"] * 0.3 - r["fear"] * 0.1 - n.mind.emotions.get("anger", 0.0) * 0.45 + temper(n).get("agreeableness", 0.5) * 0.25 \
        - 0.35 * n.tags.get("rebellious", 0) * (1.0 - gov) - (0.18 if n.ad["cls"] == "nandroid" and d.kind == "heavy" else 0.0) - (0.25 if n.body.charge < 0.15 else 0.0)
    if heart > 0.36:
        return "yes"
    if own and BD.mine(n) is not None and gov > 0.03:
        return "gov"                                          # (it is theirs: it does what it is given.  How is another matter)
    must = (0.95 * gov if own else 0.4 * gov if ad.get("own") is None or str(ad.get("own")).startswith(("town:", "shop:")) else 0.12 * gov)
    return "gov" if heart + must > 0.46 else "no"


def order(n, ctx, who, key, now):
    """Taken on: it pulls as hard as anything can until it is done."""
    L = [o for o in n.ad.get("orders") or [] if o["d"] != key]
    once = key in ("recommend", "guide", "read_to", "comfort", "greet", "loans", "clear", "rehearse")       # (done, it is done; the rest is a round of things)
    n.ad["orders"] = (L + [{"d": key, "by": who, "t": round(now, 1), "n": 1 if once else 2}])[-3:]
    n._pulls = None
    pl = M(ctx).places.of(n) or M(ctx).places.here(n)
    if pl is not None:
        for s in pl.spots:                                    # (somebody wants it done: it wants doing)
            if key in ("dust", "wipe", "sweep", "seats", "beds", "lamps", "plants", "hearth", "stove", "wash", "stock", "desk", "bench", "round"):
                kinds = {"dust": ("shelf", "decor"), "wipe": ("counter", "table", "desk"), "sweep": ("floor",), "round": ("door", "floor"), "stove": ("stove", "hearth"), "wash": ("sink",),
                         "stock": ("store",), "seats": ("seat",), "beds": ("bed",), "lamps": ("lamp",), "plants": ("plant",), "hearth": ("hearth", "stove"), "desk": ("desk",), "bench": ("bench",)}[key]
                if s["k"] in kinds:
                    pl.last[s["id"]] = min(pl.last.get(s["id"], now), now - PL.HALF.get(s["k"], 600.0) * 1.2)
    ctx.engaged[n.id] = min(ctx.engaged.get(n.id, 0), now + 1.6)       # (off it goes)
    n.next_think = min(getattr(n, "next_think", now), now + 1.7)


def doing(n, ctx):
    br = ctx.brains.get(n.id)
    cur = br.current if br is not None else None
    return cur if isinstance(cur, Chore) else None


def last_done(n, now, secs=75.0):
    L = [(t, k) for k, t in getattr(n, "_did", {}).items() if now - t < secs and not k.startswith("own_")]
    return max(L)[1] if L else None


def heard(n, ctx, who, text, now):
    """Something said to it about its work: {"say", "emotion", "like", "act"}, or None (it was about something else)."""
    n._heard = text
    if n.body.unconscious:
        return None
    cur = doing(n, ctx)
    kw = lambda **k: fill(**dict({"place": (M(ctx).places.of(n).name() if assigned(n) and M(ctx).places.of(n) else "this place"), "hands": n.body.hands()}, **k))
    ln = lambda key, **k: X.pick(random, n, key, **kw(**k))
    if DOING.search(text or "") and not n.thing:
        what = cur.du.label if cur is not None else str(n.d.get("activity") or "").strip()
        th = next((t[1] for t in reversed(list(n.mind.thoughts)[-4:]) if len(t[1]) < 90), "")
        return {"say": ln("r_doing", what=what, why=th).strip() if what else ln("r_idle"), "emotion": None, "like": 0.01, "act": "doing"}
    if REST.search(text or "") and not n.thing:
        v = willing(n, ctx, who, "own_sit") if "own_sit" in DU else "yes"
        if v in ("yes", "gov"):
            n.ad["orders"] = [{"d": random.choice(("own_read", "own_sit", "own_window", "own_draw")), "by": who, "t": round(now, 1), "n": 2}]
            if cur is not None:
                ctx.brains[n.id].finish(ctx, interrupted=True)
            n._pulls = None
        n.mind.feel("gratitude", 0.4, who, "%s told me to rest" % ctx.name_of(who), None, now)
        BD.treated(n, who, 0.03, now, "told to rest")
        return {"say": ln("r_rest"), "emotion": "joy", "like": 0.06, "act": "rest"}
    if STOP.search(text or "") and (cur is not None or n.ad.get("orders")):
        n.ad["orders"] = []
        if cur is not None:
            sid = (cur.tg or {}).get("id")
            learn(n, cur.du.key, 0.93)
            ctx.brains[n.id].finish(ctx, interrupted=True)
            if sid and cur.pl is not None:
                cur.pl.bad[sid] = now + 300.0
        n.ad["was"], n._pulls = None, None
        return {"say": ln("r_stop"), "emotion": None, "like": -0.01, "act": "stop"}
    if n.ad.get("own") == who and not n.thing:
        role = BD.asked_role(text)
        if role:
            p = ctx.s.player
            if n.id in p.party:
                p.party.remove(n.id)
            n.d["party"] = False
            if ctx.index.get(n.id):
                ctx.index[n.id]["party"] = False
            assign(n, ctx, who, now, role=role, quiet=True)
            v = BD.role_feel(n, role)[0]
            AP.hist(n, now, "told to be the %s" % MK_LABEL(role))
            BD.treated(n, who, 0.08 * v, now, "given work")
            return {"say": ln("job_proud" if v > 0.3 else "job_low" if v < -0.12 else "job_fine", place=M(ctx).places.of(n).name()), "emotion": "pride" if v > 0.3 else "embarrassment" if v < -0.12 else None,
                    "like": 0.05 * v, "act": "assigned", "duty": role}
    pl = M(ctx).places.of(n)
    title = _titled(pl, text) if pl is not None and pl.books else None
    k = "recommend" if title else asked_for(text)
    if k:
        v = willing(n, ctx, who, k)
        if title and v in ("yes", "gov"):
            n.ad["want"] = [who, title]
        if v in ("yes", "gov"):
            order(n, ctx, who, k, now)
            n.mind.remember(now, "asked", "%s asked me to see to it: %s" % (ctx.name_of(who), DU[k].label), who, [round(q) for q in n.pos], 0.1, 0.35, tags=["android", "work"])
            if v == "gov":
                n.mind.feel("anger", 0.12, who, "I was told, not asked", None, now)
        key = {"yes": "r_yes", "gov": "r_gov", "no": "r_no", "cant": "r_cant"}[v]
        lack = _wanting(n, ctx, now) if k == "mend" and v in ("yes", "gov") else None
        if lack:                                              # (glad to - if it had it to do it with)
            return {"say": ln("r_you_have" if lack[1] else "r_need", thing=lack[0]), "emotion": None, "like": 0.0, "act": v}
        return {"say": ln(key, what="finding '%s'" % title if title else DU[k].label), "emotion": "contentment" if v == "yes" else None, "like": 0.02 if v == "yes" else -0.03 if v == "gov" else 0.0, "act": v, "duty": k}
    lately = cur.du.key if cur is not None and not cur.du.own else last_done(n, now)
    if PRAISE.search(text or "") and lately:
        learn(n, lately, 1.09)
        v = AP.VANITY.get(n.ad["cls"], 0.3)
        n.mind.feel("joy", 0.25 + 0.35 * v, who, "%s noticed" % ctx.name_of(who), None, now)
        BD.treated(n, who, 0.035, now, "a word of thanks")
        n.mind.feel("pride", 0.2 + 0.2 * v, who, "I did it well", None, now)
        n.mind.needs["purpose"] = min(1.0, n.mind.needs["purpose"] + 0.2)
        return {"say": ln("r_thanked"), "emotion": "joy", "like": 0.05, "act": "thanked"}
    if SCOLD.search(text or "") and lately:
        learn(n, lately, 0.92 if temper(n).get("neuroticism", 0.5) < 0.55 else 1.06)       # (the anxious do it twice as hard)
        n.mind.feel("sadness", 0.2 + 0.3 * AP.VANITY.get(n.ad["cls"], 0.3), who, "I didn't do it well enough", None, now)
        BD.treated(n, who, -0.03, now, "told off")
        return {"say": ln("r_scolded"), "emotion": "sadness", "like": -0.05, "act": "scolded"}
    return None


def MK_LABEL(role):
    from . import maker as MK
    return MK.ROLES.get(role, (None, role))[1]


def words(n, ctx, who=None):
    """For the language model: what it keeps, what pulls at it, and what it has just decided about what it was asked."""
    now = ctx.now()
    pl = M(ctx).places.of(n)
    out = []
    if n.thing:
        return ""
    if pl is not None:
        st = pl.state(now)
        out.append("You keep %s; it is %s just now." % (pl.name(), "spotless" if st > 0.85 else "in fair order" if st > 0.6 else "in need of you" if st > 0.35 else "a disgrace, and it weighs on you"))
    cur = doing(n, ctx)
    if cur is not None:
        out.append("You are in the middle of %s." % cur.du.label)
    L = view(n, ctx, 3)
    if L:
        out.append("What pulls at you, hardest first: %s." % ", ".join("%s (because of %s)" % (a, " and ".join(w)) for a, _, w in L))
    k = asked_for(getattr(n, "_chat_query", ""))
    if k and who:
        v = willing(n, ctx, who, k)
        out.append("They have just asked you to see to this: %s. %s" % (DU[k].label, {"yes": "You will, gladly: say so.", "gov": "You would rather not, but your governor makes you agree: let that show.",
                                                                                       "no": "You refuse; say why in your own way.", "cant": "You can't, in the shape you are in: say so."}[v]))
    return " ".join(out)


def number(n):
    return AL.worn_by(n.ad)[1]


__all__ = ["DU", "WORK", "EVERY", "OWN", "Chore", "weigh", "weighed", "candidates", "view", "assign", "role_for", "asked_for", "willing", "order", "heard", "words", "carrying", "spill", "learn",
           "restore", "doing", "duty", "Bother", "fill", "K"]
