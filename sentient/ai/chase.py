"""Somebody runs, and somebody runs after them.

  the one after them    keeps at it as long as it is worth it to them: temper, what the other has done, what their breath and their
                        legs are good for, whether there is a guard about.  Then they stop - a word after them, bent over with their
                        hands on their knees if it was far - and leave it at that, until the other one comes back.  An animal
                        that turns tail is let go sooner, somebody whose work it is keeps on longer, and few people go on
                        shooting at a back.  Within reach they strike without stopping, and lose a stride by it (ai/melee.py)
  the one who runs      does not stop because they have got as far as they first thought: on they go for as long as the other is
                        behind them - to a guard, in through a door, round a corner, away - with a look over their shoulder now and
                        then, and what breath they have left for shouting.  When there is nobody there any more they stop and look
                        back, and get their breath
  somebody coming       for them with nothing but fists: up go their own, or they run, or they give ground with their hands open
                        and ask what it is about - and some are talked out of it by that.  (With a weapon: ai/gunpoint.py)
  a brawl               is not to the death.  Sooner or later one of the two has had enough of it: a step back, their hands open;
                        and most people leave it at that, as they do with somebody who only curls up under it
  afterwards            they keep out of that one's way for a while: they see them, and walk off somewhere else with an eye on them.
                        (And they go and tell the watch: ai/law.py complains)

ai/actions.py Fight asks pursuit() at every step, Flee and ai/gunpoint.py's running ask flight(); ai/brain.py asks candidates().
The Hollow's own kinds, and whoever they hold, have no part in any of it."""
import math
import random

from ..core.rng import clamp
from . import actions as A
from . import gunpoint as GP
from . import gunpoint_lines as GL
from . import handling as HD
from . import melee as ML
from . import nav
from . import outofreach as OOR

UNIFORM = GP.UNIFORM
GROWN = 14                              # (nobody younger puts their fists up, or stands there with open hands: they run)
LEGS = 8                                # so many times they go on from where they first meant to stop


# ================================================================== who is after whom
def goes_for(mgr, n, tid, now):
    """Said at every step by whoever fights somebody: they are after them this very moment."""
    st = getattr(mgr, "after_who", None)
    if st is None:
        st = mgr.after_who = {}
    L = st.setdefault(tid, {})
    e = L.get(n.id)
    if e is None or now - e[1] > 4.0:
        L[n.id] = [now, now]
        if len(st) > 60:
            for k in [k for k, q in st.items() if all(now - x[1] > 8.0 for x in q.values())]:
                del st[k]
    else:
        e[1] = now


def after(mgr, n, now, far=14.0):
    """Who is going for them right now, as far as they can know of it: (who, how far off), or None."""
    L = (getattr(mgr, "after_who", None) or {}).get(n.id)
    best = None
    for who, (_, last) in (L or {}).items():
        p = mgr.entity_pos(who) if now - last < 0.6 else None
        if p is None:
            continue
        d = math.dist(p, n.pos)
        if d < far and (best is None or d < best[1]) and (d < 2.4 or n.combat == who or GP._aware(n, who) >= 0.3):
            best = (who, d)
    return best


def behind(mgr, n, who, now):
    """Is whoever it is they are running from still after them?"""
    p = mgr.entity_pos(who) if who else None
    if p is None or not mgr.entity_alive(who):
        return False
    d = math.dist(p, n.pos)
    e = ((getattr(mgr, "after_who", None) or {}).get(n.id) or {}).get(who)
    if e is not None and now - e[1] < 1.2:
        return d < 18.0
    if who == mgr.s.player.id:
        g, was = getattr(n, "gp", None), getattr(n, "struck", None)
        if g is not None and g.h.id == who and g.h.out and g.aim > 0:
            return d < 14.0
        return d < 8.0 and was is not None and was[4] == who and now - was[0] < 14.0
    c = ML._beast(mgr, who)
    return c is not None and c.target == n.id and c.state in ("hunt", "charge", "attack") and d < 16.0


# ================================================================== the one after them
def patience(act, n, ctx, beast):
    """How long somebody runs after somebody who runs from them, without getting at them (s)."""
    T = lambda *k: GP.lean(n, *k)
    b, em, courage = act.bout, n.mind.emotions, n.stats.get("courage", 0.5)
    if act.kw.get("cornered"):
        return 0.5                                                    # (there was nowhere to go, and now there is)
    duty = n.profession in UNIFORM
    if beast:
        s = 0.7 + 2.0 * b.press + (3.5 if duty or n.profession == "hunter" else 0.0)
    elif duty:
        s = 9.0 + 8.0 * courage
    else:
        hate = max(0.0, -(n.mind.rel.get(act.target) or {}).get("like", 0.0))
        s = (0.8 + 3.4 * b.press + 4.0 * em.get("anger", 0.0) + 4.0 * hate + 2.2 * T("aggressive", "menacing", "rough") + T("sporty", "impulsive")
             - 1.8 * T("lazy", "calm", "gentle", "kind") - 3.0 * em.get("fear", 0.0) + 2.5 * (b.known or 0))
    s *= (0.7 + 0.6 * n.stats.get("endurance", 0.5)) * (0.35 + 0.65 * n.body.legs()) * (0.65 if n.age > 58 else 1.0)
    return clamp(s * random.uniform(0.8, 1.2), 0.6, 24.0)


def runs(ctx, n, tp, d, v, tid, beast):
    """Is the one they are fighting running from them?"""
    if beast is not None:                                             # (run for good, or off for the moment: sim/beasts.py)
        return beast.state == "flee" or beast.off is not None and math.hypot(beast.vel[0], beast.vel[2]) > 1.3
    vel = v.vel if v is not None else ctx.s.player.vel
    if math.hypot(vel[0], vel[2]) < 1.3:
        return False
    away = (vel[0] * (tp[0] - n.pos[0]) + vel[2] * (tp[2] - n.pos[2])) / max(d, 0.2)
    if away > 2.2:
        return True
    if v is None:
        return d > 6.0 and away > 1.0
    br = ctx.brains.get(v.id)
    c = br.current if br is not None else None
    return c is not None and (c.name in ("flee", "shelter", "escape", "hide") or c.name == "gunpoint" and c.mode in ("run", "go", "leave"))


def pursuit(act, n, ctx, dt, now, tp, d, gun=False):
    """At every step of a fight.  None: on with it; "done": they let the other one go."""
    b, tid = act.bout, act.target
    goes_for(ctx, n, tid, now)
    if n.d.get("species"):
        return None
    v, beast = ctx.active.get(tid), ML._beast(ctx, tid)
    if v is None and beast is None and tid != ctx.s.player.id:
        return None
    if v is not None and _talked_out(act, n, ctx, v, now):
        return _calms(act, n, ctx, v, now, tp)
    if v is not None and _had_enough(act, n, ctx, v, now, d):
        return "done"
    if not runs(ctx, n, tp, d, v, tid, beast):
        b.run = max(0.0, b.run - dt * (2.0 if d < 2.4 else 0.4))
        return None
    b.run += dt
    b.ran += dt
    if b.keep is None:
        b.keep = patience(act, n, ctx, beast is not None)
    k = b.keep * (0.55 if gun else 1.0)                              # (at a back, and from a distance: not for long)
    if n.profession not in UNIFORM:
        if n.body.stamina < 0.06 and b.ran > 4.0:
            k = 0.0                                                   # (not another step)
        if beast is None and now >= b.look_t:
            b.look_t = now + 0.7
            b.eyes = any(q["kind"] == "person" and q["dist"] < 13.0 and getattr(ctx.active.get(q["id"]), "profession", None) in UNIFORM for q in (n.percepts or ()))
        if b.eyes:
            k *= 0.3                                                  # (with one of the watch looking on)
    if b.run < k and b.ran < 2.6 * k + 2.0 or b.wind:                 # (at one go - or all of it together, however often they had them)
        return None
    return lets_go(act, n, ctx, now, tp, beast is not None)


def lets_go(act, n, ctx, now, tp, beast):
    """That is enough: they have gone, and good riddance."""
    b, tid = act.bout, act.target
    puffed = (n.body.stamina < 0.4 or b.ran > 6.0) and not n.d.get("android")
    OOR.letbe(n, tid, tp, now, random.uniform(50.0, 110.0), ran=now)
    n.combat = None if n.combat == tid else n.combat
    em = n.mind.emotions
    if em.get("anger", 0.0) > 0.0:
        em["anger"] *= 0.7
    also = ("duty",) if n.profession in UNIFORM else ("scared",) if em.get("fear", 0.0) > 0.45 else ("puffed",) if puffed and random.random() < 0.6 else ()
    HD.say(ctx, n, "c_beast" if beast else "c_off", None, now, also=also, force=True, by=None if beast else tid, loud=True)
    if b.ran > 1.5 and n.age >= 5:
        n.mind.remember(now, "fight", "I %s off" % ("drove the %s" % ctx.name_of(tid) if beast else "ran %s" % (ctx.name_of(tid) or "somebody")), None if beast else tid,
                        [round(x) for x in n.pos], 0.05, 0.35, tags=["violence"])
    n.gp_want = ("rest", (tid, False, puffed))
    return "done"


SMALL = ("cower", "ward", "sob", "pray", "wall")


def _talked_out(act, n, ctx, v, now):
    """The other one gives ground, their hands open, or says that they have had enough, or only curls up under it: some leave it at that."""
    br = ctx.brains.get(v.id)
    c = br.current if br is not None else None
    if c is None:
        return False
    if c.name == "give_ground" and c.who == n.id:
        what, k = ("gave", 0.5) if c.gave else ("back", 0.0)
    elif (c.name == "gunpoint" and c.mode in SMALL and c.mt > 0.8 or c.name == "cower") and act.t > 2.5:
        what, k = "small", 0.2
    else:
        return False
    b = act.bout
    if b.soft_k != what:
        T = lambda *q: GP.lean(n, *q)
        hate = max(0.0, -(n.mind.rel.get(v.id) or {}).get("like", 0.0))
        k += (0.42 + 0.35 * T("kind", "empathetic", "calm") + 0.15 * T("lawful", "disciplined") + 0.3 * (v.stats.get("charisma", 0.5) - 0.5)
              - 0.35 * T("aggressive", "menacing") - 0.45 * n.mind.emotions.get("anger", 0.0) - 0.5 * hate - 0.2 * ((b.known or 0) > 1))
        b.soft_k, b.soft = what, now + random.uniform(1.0, 2.4) if random.random() < k else math.inf
    return now > b.soft and not b.wind


def _had_enough(act, n, ctx, v, now, d):
    """In a brawl - fists, a stick, nothing that is meant to kill: is this as much of it as they are good for?"""
    b = act.bout
    if b.wind or n.age < GROWN or n.profession in UNIFORM or act.t < 3.0 or d > 3.0 or act.oor is not None or act.oor_n:
        return False
    back = ((getattr(ctx, "after_who", None) or {}).get(n.id) or {}).get(v.id)
    if b.took <= 0.0 and (back is None or now - back[1] > 0.6):
        return False                                                  # (it takes two to make a brawl)
    if b.will is None:
        T = lambda *k: GP.lean(n, *k)
        hate = max(0.0, -(n.mind.rel.get(v.id) or {}).get("like", 0.0))
        b.will = (6.0 + 9.0 * n.stats.get("courage", 0.5) + 8.0 * n.mind.emotions.get("anger", 0.0) + 6.0 * hate + 5.0 * T("aggressive", "menacing", "rough")
                  + 3.0 * T("proud", "sporty", "martial") - 4.0 * T("gentle", "anxious", "kind")) * random.uniform(0.8, 1.3)
    if act.t + 1.3 * b.took - 0.6 * b.gave < b.will:
        return False
    mine, theirs = ML.harm_of(ctx._held_inst(n)), ML.harm_of(ctx._held_inst(v)) if getattr(v, "wdrawn", False) else 0
    if b.far >= 3 or mine > 1 or theirs > 1 or ML.is_down(ctx, v.id):
        b.will += 6.0                                                 # (this is not a brawl; or it is won)
        return False
    n.combat = None if n.combat == v.id else n.combat
    n.gp_want = ("enough", v.id)
    enough(n, v.id, now, random.uniform(150.0, 300.0))
    return True


def _calms(act, n, ctx, v, now, tp):
    OOR.letbe(n, v.id, tp, now, random.uniform(50.0, 110.0), ran=now)
    n.combat = None if n.combat == v.id else n.combat
    em = n.mind.emotions
    if em.get("anger", 0.0) > 0.0:
        em["anger"] *= 0.55
    HD.say(ctx, n, "c_fine", None, now, force=True, by=v.id)
    GP.overlay(n, random.choice(("disapprove", "scold", "defy")), random.uniform(1.6, 2.4), 0.0, now)
    ctx.gp_q.append((now + random.uniform(1.0, 1.8), v.id, _phew, {"by": n.id}))
    return "done"


def _phew(mgr, v, now, by):
    HD.say(mgr, v, "c_phew", None, now, force=True, by=by)
    GP.overlay(v, random.choice(("relief", "brow", "nervous")), random.uniform(1.8, 2.6), 0.2, now)


# ================================================================== the one who runs
class Flight:
    """What there is to one flight: when they last knew somebody behind them, how often they have gone on, the next look back."""
    __slots__ = ("t0", "hot", "was", "legs", "look", "back", "cry", "chk", "on", "watch")

    def __init__(self, now):
        self.t0, self.hot, self.was, self.legs, self.chk, self.on, self.watch = now, 0.0, 0.0, 0, 0.0, False, None
        self.look, self.back, self.cry = now + random.uniform(0.8, 2.0), 0.0, now + random.uniform(2.0, 5.0)


def flight(act, n, ctx, dt, r, who, now):
    """At every step of running from somebody.  r: what came of the step ('moving', 'arrived', 'stuck'); the same, once more."""
    f = getattr(act, "fl", None)
    if f is None:
        f = act.fl = Flight(now)
    if now >= f.chk:
        f.chk = now + 0.25
        f.on = behind(ctx, n, who, now)
        if f.on:
            f.hot, f.was = now, f.was + 0.25
            _hears(ctx, n, who, now, f)
    m = act.mover
    if m is not None:                                                 # (as fast as they can: a little faster than ever, and slower as their breath goes)
        m.speed = n.walk_speed() * 2.3 * (1.0 + 0.12 * clamp(n.body.adrenaline))
    if now >= f.look:
        f.look, f.back = now + random.uniform(1.6, 3.4), now + random.uniform(0.35, 0.6)
    n.look = ("ent", who) if now < f.back and who else None          # (over their shoulder)
    if r == "moving":
        if f.hot and now - f.hot > 2.5 and now - f.t0 > 3.0 and math.dist(ctx.entity_pos(who) or (1e6, 0, 0), n.pos) > 9.0:
            return "away"                                             # (there is nobody behind them any more)
        if f.on and f.legs < LEGS and m is not None and act.search is None and len(m.path) - m.i <= 3:
            _on(act, n, ctx, who, now, f)                             # (and on from there, before they have to stop and think about it)
        return r
    hot = f.hot and now - f.hot < 1.3
    if hot and f.watch is None and f.legs < LEGS and _on(act, n, ctx, who, now, f):
        return "moving"
    return "stuck" if hot and f.watch is None else "away" if f.hot else r


def _hears(ctx, n, who, now, f):
    """Feet behind them, a voice, somebody's breath: they need not turn round to know."""
    p = ctx.entity_pos(who)
    d = math.dist(p, n.pos)
    if d < 7.0:
        n.d.setdefault("aware", {})[who] = max(0.7, GP._aware(n, who))
        n.d.setdefault("lkp", {})[who] = [list(p), now, False]
    if n.combat is None and ctx.active.get(who) is not None:
        n.combat = who
    if d < 10.0 and now >= f.cry and n.age >= 4 and n.body.stamina > 0.03:
        f.cry = now + random.uniform(5.0, 10.0)
        HD.say(ctx, n, "c_run", None, now, also=("kid",) if n.age < 13 else (), force=True, by=who if ctx.active.get(who) is not None else None, loud=True)


def _places(ctx, n, who, p):
    """Where to, with somebody behind them: [(cell, how near to it, the guard it is or None)], the best of it first."""
    d = math.hypot(n.pos[0] - p[0], n.pos[2] - p[2]) or 1.0
    ux, uz = (n.pos[0] - p[0]) / d, (n.pos[2] - p[2]) / d
    out, now = [], ctx.now()

    def add(c, near, score, guard=None):
        ax, az = c[0] + 0.5 - n.pos[0], c[2] + 0.5 - n.pos[2]
        a = math.hypot(ax, az)
        if a > 3.5 and (ax * ux + az * uz) / a > (0.1 if d < 3.0 else -0.25):          # (not past whoever it is)
            out.append((score - a / 70.0 + random.uniform(0.0, 0.25), c, near, guard))
    lkp = n.d.get("lkp") or {}
    for o in ctx.active.values():
        if o.profession in UNIFORM and o is not n and o.id != who and GP._can(o) and math.dist(o.pos, n.pos) < 45.0 and now - (lkp.get(o.id) or (0, -1e9))[1] < 90.0:
            add(A._cell_of(o.pos), 2.2, 1.25, o.id)
    if hasattr(ctx, "shelter_spot") and n.town and not ctx.indoors(n):
        c = ctx.shelter_spot(n, who)
        if c is not None:
            add(c, 0.8, 0.85)
    c, hid = GP.cover_from(ctx, n, p, 10.0, 20.0)
    if c is not None:
        add(c, 0.9, 0.7 if hid else 0.45)
    a0, s, left = math.atan2(uz, ux) + random.uniform(-0.4, 0.4), random.choice((-1.0, 1.0)), 2
    for a, r in ((0.0, 16.0), (0.6 * s, 16.0), (-0.6 * s, 15.0), (1.2 * s, 13.0), (-1.2 * s, 13.0), (0.0, 8.0), (0.8 * s, 7.0), (-0.8 * s, 7.0)):
        c = nav.nearest_standable(ctx.world, int(math.floor(n.pos[0] + math.cos(a0 + a) * r)), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2] + math.sin(a0 + a) * r)), 3)
        if c is not None:                                             # (away: straight, or to one side of it, or not so far)
            add(c, 1.5, 0.5 - 0.12 * abs(a) - (0.15 if r < 10.0 else 0.0))
            left -= 1
            if left <= 0:
                break
    out.sort(key=lambda e: -e[0])
    return [e[1:] for e in out[:4]]


def _on(act, n, ctx, who, now, f):
    """On, to somewhere else."""
    p = ctx.entity_pos(who)
    if p is None:
        return False
    old = act.mover if act.mover is not None and not act.mover.done else None
    for c, near, guard in _places(ctx, n, who, p):
        if act.go(n, ctx, c, near=near, run=True, max_nodes=1800) and (act.mover is not None or act.search is not None):
            if act.mover is None:
                act.mover = old                                       # (along the way they had, while they work it out)
            f.legs, f.watch = f.legs + 1, guard
            return True
    act.mover = old
    return False


def anywhere(act, n, ctx, who, now):
    """There is no way to where they first thought of: where, then?"""
    f = act.fl = Flight(now)
    return _on(act, n, ctx, who, now, f)


def got_away(act, n, ctx, who, now):
    """Nobody behind them any more - or one of the watch in front of them."""
    f = act.fl
    who_ = ctx.active.get(who)
    g = ctx.active.get(f.watch) if f.watch else None
    if g is not None and math.dist(g.pos, n.pos) < 5.0 and now - f.hot < 2.5:
        HD.say(ctx, n, "c_watch", None, now, also=("kid",) if n.age < 13 else (), force=True, by=who if who_ is not None else None, loud=True)
    if f.was > 2.0 and who_ is not None and now - (getattr(n, "struck", None) or (-1e9,))[0] > 40.0 and n.age >= 4:
        # (and never touched: but they know who it was)
        n.mind.remember(now, "threat", "%s came after me, and I ran" % who_.d["first"], who, [round(x) for x in n.pos], -0.5, 0.5, tags=["violence"])
        n.mind.adjust(who, like=-0.2, trust=-0.25, fear=0.15)
    n.ch_off = (who, now + random.uniform(80.0, 170.0))
    n.gp_want = ("rest", (who, True, n.body.stamina < 0.5))


# ================================================================== afterwards: out of that one's way
def sour(n, o, now, secs=240.0):
    """There has been a fight between these two, or one of them has just run from the other: no small talk for a while."""
    for a, b in ((n, o), (o, n)):
        x = getattr(a, "ch_off", None)
        if now - (getattr(a, "fought", None) or {}).get(b.id, -1e9) < secs or x is not None and x[0] == b.id and now < x[1]:
            return True
    return False


def enough(n, tid, now, secs):
    """It has been fought out, or it has sunk in what they have done: that old grudge does not start it all over again for a while."""
    e = n.__dict__.setdefault("ch_even", {})
    e[tid] = max(e.get(tid, 0.0), now + secs)
    if len(e) > 12:
        for k in sorted(e, key=e.get)[:6]:
            del e[k]


def even(n, tid, now):
    e = getattr(n, "ch_even", None)
    return e is not None and now < e.get(tid, 0.0)


def _shy_of(ctx, n, now):
    """Whose way do they keep out of, after what there has been between them - and how much of a mind have they for it?"""
    o, was, who = getattr(n, "ch_off", None), getattr(n, "struck", None), None
    if o is not None and now < o[1]:
        who = o[0]
    elif was is not None and was[4] and now - was[0] < 100.0 and was[4] not in (getattr(n, "fought", None) or ()):
        who = was[4]
    if who is None or who != ctx.s.player.id and who not in ctx.active or GP.settled(ctx, who):
        return None
    if now < getattr(n, "ch_kept", -1e9) + 12.0:
        return None
    ran = o is not None and o[0] == who
    p = ctx.known_pos(n, who, 25.0 if ran else 5.0)                    # (whoever has run from them knows where they were last)
    if p is None or math.dist(p, n.pos) > (11.0 if ran else 8.0) or abs(p[1] - n.pos[1]) > 3.0:
        return None
    st = n.stats
    k = 0.75 + 0.55 * (1.0 - st.get("courage", 0.5)) + 0.5 * n.mind.emotions.get("fear", 0.0) + 0.25 * GP.lean(n, "anxious", "shy", "cautious") - 0.5 * GP.lean(n, "aggressive", "menacing", "proud")
    return (who, k) if k > 0.6 else None


@A.register
class KeepOff(A.Action):
    """There they are again: off somewhere else, not at a run, with an eye on them - and a while there before they come back."""
    name = "keep_off"
    label = "keeping out of somebody's way"
    group = "safety"

    def start(self, npc, ctx):
        self.who, now = self.kw.get("who"), ctx.now()
        p = ctx.known_pos(npc, self.who, 8.0) or ctx.entity_pos(self.who)
        npc.ch_kept = now
        if p is None:
            return False
        self.look, self.back, self.at, self.secs, self.legs = now + random.uniform(0.5, 1.4), 0.0, None, random.uniform(8.0, 18.0), 0
        if random.random() < 0.6:
            npc.mind.think(now, random.choice(("There they are. I'm not going near them.", "Don't look at them. Just keep walking.", "Not again. Not today.", "I'll go the other way.")))
        return self._off(npc, ctx, p)

    def _off(self, npc, ctx, p):
        for c, near, _ in _places(ctx, npc, self.who, p):
            if self.go(npc, ctx, c, near=near, run=False, max_nodes=1500) and (self.mover is not None or self.search is not None):
                self.legs += 1
                return True
        return False

    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        p = ctx.entity_pos(self.who)
        npc.ch_kept = now
        if p is None or self.t > 60.0:
            return "done"
        d = math.dist(p, npc.pos)
        if behind(ctx, npc, self.who, now) and d < 10.0:
            npc.gp_want = ("run", self.who)
            return "done"
        npc.expression = ("worried", 0.55)
        if self.at is None:
            r = self.move(npc, ctx, dt)
            if self.mover is not None:
                self.mover.speed = npc.walk_speed() * 1.3                 # (not at a run: but they do not dawdle)
            npc.anim = "walk" if self.mover is not None else "idle"
            if now >= self.look:
                self.look, self.back = now + random.uniform(2.2, 4.4), now + random.uniform(0.5, 0.9)
            npc.look = ("ent", self.who) if now < self.back else None
            if r != "moving":
                self.at = now
                GP.overlay(npc, "wary", random.uniform(2.0, 3.5), npc.mind.emotions.get("fear", 0.0), now)
            return "run"
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        q = ctx.known_pos(npc, self.who, 6.0)
        if q is not None:
            GP._turn(npc, math.atan2(npc.pos[0] - q[0], npc.pos[2] - q[2]), min(1.0, dt * 4.0))
            npc.look = ("ent", self.who) if math.dist(q, p) < 1.5 else None
            if d < 5.0 and self.legs < 4 and self._off(npc, ctx, p):
                self.at = None                                            # (they come closer: on, then)
                return "run"
        return "done" if now - self.at > (self.secs if q is not None else self.secs * 0.5) else "run"


@A.register
class Breather(A.Action):
    """The moment after it: where have they gone? - and then bent over, for breath."""
    name = "breather"
    label = "getting their breath back"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.who, self.fled, self.puffed = self.kw.get("who"), bool(self.kw.get("fled")), bool(self.kw.get("puffed"))
        fear = npc.mind.emotions.get("fear", 0.0)
        now = ctx.now()
        if self.fled:
            self.steps = [("wary", random.uniform(0.9, 1.5), "scared")]
            self.steps.append(("sag", random.uniform(2.0, 3.6), "worried") if self.puffed or fear < 0.5 else
                              (random.choice(("sob", "shake", "nervous")) if npc.age >= 6 else "sob", random.uniform(2.4, 4.0), "worried"))
        else:
            hot = fear < 0.45 and npc.profession not in UNIFORM
            self.steps = [(random.choice(("shout", "defy", "point", "disapprove")) if hot else "wary", random.uniform(1.2, 2.0), "angry" if hot else "worried")]
            if self.puffed:
                self.steps.append(("sag", random.uniform(1.8, 3.2), "worried"))
        self.i, self.till, self.said = -1, now, False
        return True

    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if self.fled and self.who and behind(ctx, npc, self.who, now) and math.dist(ctx.entity_pos(self.who), npc.pos) < 9.0:
            npc.gp_want = ("run", self.who)                           # (they have not gone at all)
            return "done"
        if now >= self.till:
            self.i += 1
            if self.i >= len(self.steps):
                return "done"
            pose, secs, self.face = self.steps[self.i]
            self.till = now + secs
            GP.overlay(npc, pose, secs, npc.mind.emotions.get("fear", 0.0), now)
        npc.expression = (self.face, 0.6)
        p = ctx.entity_pos(self.who) if self.who else None
        if p is not None and self.i == 0:
            GP._turn(npc, math.atan2(npc.pos[0] - p[0], npc.pos[2] - p[2]), min(1.0, dt * 6.0))
        seen = any(q.get("id") == self.who for q in (npc.percepts or ()))
        npc.look = ("ent", self.who) if seen and self.i == 0 else None
        if self.fled and not self.said and self.t > 1.2:
            self.said = True
            HD.say(ctx, npc, "c_safe", None, now, also=("seen",) if seen else (), force=True, by=self.who if ctx.active.get(self.who) is not None else None)
        return "run"


# ================================================================== somebody coming at them with their bare hands
def begins(mgr, n, tid, now):
    """Somebody goes for somebody (ai/actions.py Fight): what the other one makes of it, as soon as they have seen it."""
    v = mgr.active.get(tid)
    if v is None or v.d.get("species") or n.d.get("species"):
        return
    goes_for(mgr, n, tid, now)
    GP._state(mgr)
    mgr.gp_q.append((now + random.uniform(0.3, 0.6) + 0.4 * (1.0 - v.stats.get("perception", 0.5)), tid, _coming, {"by": n.id}))


def _coming(mgr, v, now, by):
    w = after(mgr, v, now)
    br = mgr.brains.get(v.id)
    if w is None or w[0] != by or br is None or GP._busy(mgr, v) and br.current.name not in ("investigate", "breather") or not _mine(v, by):
        return
    if w[1] > 2.0 and not ML._sees(mgr, v, by):
        return
    how = way(mgr, v, by, now)
    br.switch(A.Fight(target=by) if how == "stand" else GiveGround(who=by) if how == "back" else A.Flee(threat=by), mgr)


def _mine(n, who):
    """Is it for this module to say what they do about that one?  (The watch goes by its own rules, ai/law.py; and a weapon held on
    somebody is ai/gunpoint.py's.)"""
    g = getattr(n, "gp", None)
    return not (n.profession in UNIFORM and n.age >= 18) and not (g is not None and g.h.id == who and g.aim > 0) and not n.d.get("species")


def way(mgr, n, who, now):
    """What somebody does about somebody coming for them: 'stand', 'back' or 'run'.  (Made up once, and not over again every second.)"""
    w = getattr(n, "ch_way", None)
    was = (getattr(n, "struck", None) or (-1e9,))[0]
    if w is not None and w[0] == who and now < w[2] and not (w[1] == "back" and was > w[3]):
        return w[1]
    T, em, st, R = (lambda *k: GP.lean(n, *k)), n.mind.emotions, n.stats, random.uniform
    o = mgr.active.get(who)
    fear, anger, courage, hurt = em.get("fear", 0.0), em.get("anger", 0.0), st.get("courage", 0.5), 1.0 - n.body.health()
    harm = ML.harm_of(mgr._held_inst(o)) if o is not None and getattr(o, "wdrawn", False) else 0
    size = st.get("strength", 0.5) - (o.stats.get("strength", 0.5) if o is not None else 0.6)
    late = now - was < 8.0                                              # (it is past asking)
    W = {"stand": 0.1 + courage * 0.8 + anger * 0.5 + T("aggressive", "menacing", "rough") * 0.45 + T("martial", "proud") * 0.2 + size * 0.5
                  - fear * 0.7 - T("gentle", "shy", "anxious") * 0.35 - harm * 0.3 - hurt * 0.6 - (0.45 if n.age > 66 or n.age < 16 else 0.0) - (0.6 if getattr(n, "preg", 0.0) > 0.3 else 0.0) + R(-0.22, 0.22),
         "run": 0.25 + (1.0 - courage) * 0.6 + fear * 0.7 + T("anxious", "shy", "cautious") * 0.35 + harm * 0.3 + hurt * 0.4 - T("proud") * 0.2 + R(-0.22, 0.22),
         "back": 0.42 + T("calm", "kind", "empathetic", "friendly") * 0.35 + st.get("charisma", 0.5) * 0.3 + max(0.0, (n.mind.rel.get(who) or {}).get("like", 0.0)) * 0.4
                 - fear * 0.3 - harm * 0.25 - anger * 0.35 - (0.7 if late else 0.0) + R(-0.22, 0.22)}
    how = "run" if n.age < GROWN or n.body.health() < 0.35 or OOR.left(mgr, n, who, now) else max(W, key=W.get)
    n.ch_way = (who, how, now + R(6.0, 11.0), now)
    return how


def candidates(ctx, n, add, fear):
    """In the brain: somebody is after them, this moment."""
    if not hasattr(ctx, "entity_pos") or n.sleeping:
        return
    now = ctx.now()
    w = after(ctx, n, now)
    if w is None:
        o = _shy_of(ctx, n, now) if n.age >= 4 and not (n.profession in UNIFORM) and not n.d.get("species") else None
        if o is not None:
            add(o[1], KeepOff, "%s again - I'll keep out of their way" % ctx.name_of(o[0]), who=o[0])
        return
    if not _mine(n, w[0]):
        return
    who, name = w[0], ctx.name_of(w[0])
    br = ctx.brains.get(n.id)
    c = br.current if br is not None else None
    how = ("run" if c is not None and c.name == "flee" and c.threat == who else "stand" if c is not None and c.name == "fight" and c.target == who
           else way(ctx, n, who, now))                                # (in the middle of it already)
    if how == "stand":
        add(1.9, A.Fight, "%s won't leave me be" % name, target=who)
    elif how == "back":
        add(1.85, GiveGround, "what does %s want with me?" % name, who=who)
    elif now - n.d.get("flee_fail", -1e9) > 4.0 or c is not None and c.name == "flee":
        if br is not None:
            br.cooldown.pop("flee", None)                             # (that there was no way just now does not mean there is none any more)
        add(1.85 + fear * 0.4, A.Flee, "%s is after me" % name, threat=who)
    elif n.age >= GROWN and n.stats.get("courage", 0.5) + GP.lean(n, "aggressive", "menacing") * 0.5 > 0.7 and n.body.health() > 0.35:
        add(1.9, A.Fight, "there's nowhere to go", target=who, cornered=True)
    else:
        add(1.8 + fear * 0.3, A.Cower, "there's nowhere to go", threat=who)


@A.register
class GiveGround(A.Action):
    """Backwards, their eyes on whoever is coming and their hands open: what did I do?  It goes on for as long as they are let."""
    name = "give_ground"
    label = "backing away with open hands"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.who, self.gave = self.kw.get("who"), bool(self.kw.get("gave"))
        self.secs, self.side, self.word, self.wall = random.uniform(2.6, 4.8), random.choice((-1.0, 1.0)), 0.15, 0.0
        return self.who is not None and ctx.entity_pos(self.who) is not None

    def step(self, npc, ctx, dt):
        now = ctx.now()
        self.t += dt
        p, w = ctx.entity_pos(self.who), after(ctx, npc, now)
        npc.vel[0] = npc.vel[2] = 0.0
        npc.anim = "idle"
        if p is None or w is None or w[0] != self.who:
            return "done"                                             # (that was all, then)
        dx, dz = npc.pos[0] - p[0], npc.pos[2] - p[2]
        d = math.hypot(dx, dz) or 1e-3
        ux, uz = dx / d, dz / d
        GP._turn(npc, math.atan2(ux, uz), min(1.0, dt * 9.0))
        npc.look = ("ent", self.who)
        npc.expression = ("worried", 0.7)
        GP.show(npc, "away", npc.mind.emotions.get("fear", 0.0), now, self.side)
        v = clamp((3.2 - d) * 0.9 + 0.5, 0.0, 1.75)
        if v > 0.05 and self.t > 0.2:
            for a in (0.0, 0.6 * self.side, -0.6 * self.side, 1.2 * self.side, -1.2 * self.side):
                if GP._slide(ctx, npc, ux * math.cos(a) - uz * math.sin(a), uz * math.cos(a) + ux * math.sin(a), v):
                    break
            else:
                self.wall += dt                                       # (and there is the wall)
        if self.t >= self.word:
            self.word = self.t + random.uniform(2.0, 3.4)
            HD.say(ctx, npc, "c_enough" if self.gave else "c_easy", None, now, also=("friend_",) if (npc.mind.rel.get(self.who) or {}).get("like", 0.0) > 0.25 else (), force=True, by=self.who)
        if self.t > self.secs or self.wall > 0.6:
            # it does not help: they put up with it, or they do not
            npc.ch_way = None
            how = way(ctx, npc, self.who, now)
            if how == "back":
                how = "run" if npc.mind.emotions.get("fear", 0.0) + 0.4 > npc.stats.get("courage", 0.5) or self.wall <= 0.0 else "stand"
                npc.ch_way = (self.who, how, now + 8.0, now)
            npc.gp_want = ("fight" if how == "stand" else "run", self.who)
            return "done"
        return "run"

    def stop(self, npc, ctx):
        wp = getattr(npc, "wp", None)
        if wp is not None and wp[0] == "away":
            npc.wp = None
        super().stop(npc, ctx)


GL.LINES.update({
    # ---- whoever ran after them, and has had enough of it
    "c_off": {"any": ["Yeah, run! Run!", "And don't come back!", "Go on, then! Run!", "That's right! Keep running!", "You're not worth it!", "Next time I'll be quicker!"],
              "rough": ["Run, you coward!", "I'll find you!", "Go on, run home!"], "proud": ["I don't run after people like you.", "I have better things to do.", "Run, then. It suits you."], "calm": ["Let them go.", "That'll do."],
              "kind": ["Just - go. Go home."], "old": ["Off with you! Oh, my knees..."], "teen": ["Ha! Look at them go!", "Yeah! And stay gone!"], "drunk": ["Where are you... wait... oh, forget it."],
              "scared": ["Stay away from me!", "And leave me alone!", "Just stay away!"], "puffed": ["Forget... forget it...", "I can't... they're too quick...", "Wait... let me... oh, damn it."],
              "duty": ["I know who you are! You'll be hearing from us!", "That's right, keep going!", "We'll have you yet!"]},
    "c_beast": {"any": ["And stay out!", "Go on! Get!", "That's it! Run!", "It's off. It's off!"], "calm": ["It's had enough.", "Let it go."], "duty": ["It's running! Eyes open - there may be more.", "That's seen it off."],
                "scared": ["It's going. Oh, thank goodness, it's going.", "Go! Go on! Go away!"], "rough": ["Yeah, you'd better run!"], "puffed": ["Go... go on... get..."]},
    "c_fine": {"any": ["Fine. FINE. Just watch yourself.", "...Forget it.", "Get out of my sight.", "Next time, then."], "kind": ["...I don't know what got into me."], "calm": ["All right. All right. Leave it at that."],
               "rough": ["You're lucky I'm in a good mood."], "proud": ["I should think so, too."]},
    "c_phew": {"any": ["What was THAT about?", "Phew...", "All right. All right. That's better.", None], "anxious": ["My heart... oh, my heart..."], "rough": ["Yeah. Thought so."], "calm": ["Thank you."]},
    # ---- whoever is being run after
    "c_run": {"any": ["Help! Somebody help me!", "Leave me alone!", "Get away from me!", "Somebody stop them!", "Help!"], "kid": ["Help! HELP!", "Mum! Dad!", "Go away! Go AWAY!"],
              "proud": ["Will somebody do something!"], "old": ["Help me! Somebody!"], "rough": ["Get off my back!"], "friend": ["{who}, stop it! STOP!"], "kin": ["{who}! Stop! It's me!"], "uniform": ["To me! To me!"]},
    "c_watch": {"any": ["Help me! {who} is after me!", "There! It's them! They're after me!", "Stop them! Please!"], "kid": ["They're going to hit me!"], "proud": ["Officer! Do your duty!"]},
    "c_safe": {"any": ["Are they gone?", "Oh... oh, I can't breathe...", "I think I've lost them.", "What did I do? What did I ever do?"], "seen": ["They've stopped. They've stopped.", "Yes, you stay there!"],
               "kid": ["Are they gone?", "I want to go home."], "rough": ["Too slow! Ha!"], "teen": ["Too slow! Loser!"], "old": ["I'm too old... for this..."], "anxious": ["They're coming back. They're coming back, aren't they."],
               "kin": ["{who}... my own {who}..."]},
    # ---- whoever has had as much of a brawl as they are good for
    "c_enough": {"any": ["Enough! That's enough!", "All right! All right, you win!", "I'm done! I'm done!", "Stop - stop. I've had enough."], "proud": ["This is beneath me. Enough."],
                 "rough": ["Fine. FINE. You hit like a mule."], "calm": ["That's enough now. For both of us."], "teen": ["Okay! Okay! I give up!"], "old": ["Enough... my heart won't stand it."],
                 "friend": ["{who}. Enough. Look at us."], "kin": ["{who}, please. Enough."], "anxious": ["Please - no more. No more."], "funny": ["I surrender! Is there a white flag about?"]},
    # ---- whoever stands there with their hands open
    "c_easy": {"any": ["Hey - easy! What did I do?", "Whoa, whoa! Calm down!", "Let's talk about this!", "I don't want to fight you!", "What's got into you?"],
               "friend_": ["{who}! It's me! What's wrong with you?", "{who}, stop. Please. It's me."], "kind": ["Whatever it is, I'm sorry, all right?"], "calm": ["Breathe. Nobody has to get hurt."],
               "proud": ["Don't you dare touch me!"], "funny": ["Not the face! Anything but the face!"], "anxious": ["No, no, no - please don't!"], "old": ["You'd hit an old body like me?"]},
})
