"""Somebody they cannot get at: the far side of a fence, behind glass, up on a wall or a roof, down in a pit.

  over it           it is not always out of reach.  What shows above a rail, the legs of somebody up on a ledge, the head of
                    somebody in a ditch: whatever the thing in their hand gets to from where they stand - and a thrust goes
                    between the bars (parts)
  something else    a gun, if they go as far as that with this one; a longer thing than the one they have out; and for those
                    who have neither, a stone off the ground
  or nothing        they look along it for a way round; they hit what is in the way - the fence, the door, the pane - with
                    what they hold, with a fist, with a boot; they tell the other one what they think of them.  Some fold their
                    arms and wait.  It wears off: a word, and they leave it at that, and do not begin again the moment they
                    look round (left)
  a gun over there  and nothing here that answers it: nobody stands about in front of that
  the other one     has something to say as well, now that nothing can be done to them - or begs them to go away

ai/melee.py step() asks within() before it says that there is no getting there from here, and then ai/actions.py Fight asks
step().  The Hollow's own kinds and the animals see to it in their own way."""
import math
import random

from ..core.rng import clamp
from ..items import items as I
from ..items import weapongen as WG
from ..world import blocks as B
from . import gunpoint as GP
from . import gunpoint_lines as GL
from . import handling as HD
from . import nav
from . import perception as P
from . import weaponmind as WM

UNIFORM = GP.UNIFORM

# how high above the ground they stand on each part of somebody is (metres, of a grown person on their feet)
HIGH = {"head": 1.62, "neck": 1.45, "chest": 1.25, "l_upper_arm": 1.3, "r_upper_arm": 1.3, "l_forearm": 1.05, "r_forearm": 1.05, "abdomen": 1.05,
        "pelvis": 0.92, "l_hand": 0.84, "r_hand": 0.84, "l_thigh": 0.7, "r_thigh": 0.7, "l_shin": 0.32, "r_shin": 0.32, "l_foot": 0.08, "r_foot": 0.08}
THRUST = ("spear", "shockstick", "knife")                       # (goes in between two rails)
RAIL = 1.02                                                     # what a fence is really high: it stops a body to 1.5


# ================================================================== what a blow gets to from here
def _at(world, x, y, z, through=False):
    """Is there something at that point that would stop a hand, or what is in it?  (A fence only as high as it looks.)"""
    cx, cy, cz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    bid = world.get(cx, cy, cz)
    if bid is None:
        return True
    if not bid:
        return False
    fence = B.IS_FENCE_LIKE[bid]
    if fence and through and B.BLOCKS[bid].get("mat") != "glass":
        return False
    x, y, z = x - cx, y - cy, z - cz
    for b in nav.block_boxes(world, cx, cy, cz, bid):
        if b[0] - 0.02 <= x <= b[3] + 0.02 and b[1] <= y <= (min(b[4], RAIL) if fence else b[4]) and b[2] - 0.02 <= z <= b[5] + 0.02:
            return True
    return False


def _free(world, a, b, through=False, arch=0.0):
    """Nothing in the way from a to b (arch: thrown, so much higher in the middle)."""
    d = math.dist(a, b)
    k = max(2, int(d / 0.09))
    for i in range(1, k):
        t = i / k
        if _at(world, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4.0 * arch * t * (1.0 - t), a[2] + (b[2] - a[2]) * t, through):
            return False
    return True


def parts(act, n, ctx, kind, far, tp, d, dy, at=None):
    """What of them can be got at from here (or from at) with that in the hand."""
    if d > far + 0.35:
        return ()
    at = n.pos if at is None else at
    sh, long = (1.38 if n.age >= 16 else 1.2), max(0.6, far - 0.15) + 0.25           # the shoulder it is swung from; how far that gets
    v = ctx.active.get(act.target)
    k = clamp(float((v.phen or {}).get("height", 1.7)) / 1.72, 0.4, 1.2) if v is not None else 1.0
    if v is not None and (v.d.get("kd") is not None or v.body.unconscious):
        k *= 0.12
    elif v is None and act.target != ctx.s.player.id:
        k *= 0.45                                                    # (an animal)
    y0, seen, out = n.pos[1], {}, []
    for part, h in HIGH.items():
        y = dy + h * k
        if math.hypot(max(0.0, d - 0.22), y - sh) > long:
            continue
        q = round(y * 5.0)
        ok = seen.get(q)
        if ok is None:
            ok = seen[q] = _free(ctx.world, (at[0], y0 + sh, at[2]), (tp[0], y0 + y, tp[2]), kind in THRUST)
        if ok:
            out.append(part)
    return tuple(out)


def _clear(w, x, y, z):
    """Room for a body to stand there, and something to stand on."""
    return not (_at(w, x, y + 0.3, z) or _at(w, x, y + 0.9, z) or _at(w, x, y + 1.4, z)) and (_at(w, x, y - 0.1, z) or _at(w, x, y - 0.45, z))


def within(act, n, ctx, kind, best, far, tp, d, dy, now):
    """Where to stand for it on the straight way to them - as near as whatever is in between lets them - and what can be got at from
    there: (parts, how far off).  Looked into twice a second."""
    if now < act.oor_no:
        return (), d                                                 # (it is a hand's breadth too far, and they have found that out)
    c = act.oor_p
    if c is not None and now < c[0] and c[1] == kind:
        return c[2], c[3]
    w, y0 = ctx.world, n.pos[1]
    ux, uz = ((tp[0] - n.pos[0]) / d, (tp[2] - n.pos[2]) / d) if d > 0.05 else (0.0, 0.0)
    near = d
    while near > 0.45 and _clear(w, tp[0] - ux * (near - 0.42), y0, tp[2] - uz * (near - 0.42)):
        near -= 0.08
    near = min(d, near + 0.04)
    got = ((), d)
    for q in sorted({round(x, 2) for x in (max(near, min(best, far)), near, near + 0.25, near + 0.5, d) if near <= x + 0.01 and x <= far + 0.3}, key=lambda x: abs(x - best)):
        P_ = parts(act, n, ctx, kind, far, tp, q, dy, (tp[0] - ux * q, y0, tp[2] - uz * q))
        if len(P_) > len(got[0]):
            got = (P_, q)
        if len(P_) > 3:
            break
    act.oor_p = (now + 0.5, kind, got[0], got[1])
    return got


def up_to(n, ctx, ux, uz, v):
    """Right up against whatever is in the way - closer than a step at a time gets them (melee.py _go) - but not over an edge."""
    s = 1.0 if v >= 0.0 else -1.0
    if abs(v) < 0.05 or not _clear(ctx.world, n.pos[0] + ux * s * 0.36, n.pos[1], n.pos[2] + uz * s * 0.36):
        n.vel[0] = n.vel[2] = 0.0
        return False
    n.vel[0], n.vel[2] = ux * v * 2.0, uz * v * 2.0
    return True


def too_far(act, now):
    """They stand as near as it lets them, and it is not near enough."""
    act.oor_no, act.oor_p, act.oor_n = now + 6.0, None, 2


def at_hand(ctx, n, p, far=2.0):
    """Could they lay a hand on whoever is there?"""
    d, dy = math.hypot(p[0] - n.pos[0], p[2] - n.pos[2]), p[1] - n.pos[1]
    return d < far and abs(dy) < 1.4 and (d < 0.7 or _free(ctx.world, (n.pos[0], n.pos[1] + 1.35, n.pos[2]), (p[0], p[1] + 1.2, p[2])))


# ================================================================== a gun, and nothing to be seen of them
def _line(w, p, tp):
    e = (p[0], p[1] + 1.6, p[2])
    return P.raycast_visibility(w, e, (tp[0], tp[1] + 1.25, tp[2])) > 0.3 or P.raycast_visibility(w, e, (tp[0], tp[1] + 1.6, tp[2])) > 0.3


def sights(act, n, ctx, dt, tp, d, now, reach, reloading=False):
    """In range, with a gun, and they cannot see them: they turn to where the other is; or there is something in between, and they go
    where there is not - out from under a wall, along a fence.  False: neither, and they have to get nearer."""
    s = act.oor_s
    if s is None:
        s = act.oor_s = [0.0, 0.0, False, 0.0]                       # how long they have stood looking; when to look for another place again; on the way to one; when it ends
    if s[2]:
        if (act.mover is not None or act.search is not None) and now < s[3]:
            act.move(n, ctx, dt)
            n.anim = "reload" if reloading else "run" if act.mover is not None else "aim"
            return True
        s[2], act.mover, act.search = False, None, None
    if _line(ctx.world, n.pos, tp):
        act.mover = act.search = None
        n.vel[0] = n.vel[2] = 0.0
        n.anim = "reload" if reloading else "aim"
        GP._turn(n, math.atan2(-(tp[0] - n.pos[0]), -(tp[2] - n.pos[2])), min(1.0, dt * 10.0))
        n.look = ("pos", (tp[0], tp[1] + 1.2, tp[2]))
        s[0] += dt
        return s[0] < 2.2
    if now < s[1]:
        return act.mover is None and act.search is None and s[0] < 0.0
    s[0], s[1] = 0.0, now + 1.6
    c = vantage(ctx, n, tp, reach)
    if c is None or not act.go(n, ctx, c, near=0.35, run=True, max_nodes=900):
        return False
    s[2], s[3] = True, now + 6.0
    return True


def vantage(ctx, n, tp, reach):
    """Somewhere near by from where they can be seen, and shot at."""
    w, y = ctx.world, int(math.floor(n.pos[1] + 0.05))
    got, a0 = None, random.uniform(0.0, math.tau)
    up = tp[1] - n.pos[1] > 1.2
    for r in (1.4, 2.6, 4.2, 6.5):
        for i in range(10):
            a = a0 + r + i * math.tau / 10
            x, z = int(math.floor(n.pos[0] + math.cos(a) * r)), int(math.floor(n.pos[2] + math.sin(a) * r))
            c = next(((x, yy, z) for yy in (y, y + 1, y - 1) if nav.node_ok(w, x, yy, z)), None)
            if c is None:
                continue
            f = nav.node_ok(w, *c)
            p = (x + 0.5, f[0], z + 0.5)
            q = math.hypot(p[0] - tp[0], p[2] - tp[2])
            if q < (2.4 if up else 1.8) or q > reach * 0.9 or f[1] < 1.7 or not _line(w, p, tp):
                continue
            s = math.dist(p, n.pos) + max(0.0, 3.4 - q) * 1.2 + random.uniform(0.0, 0.8)
            if got is None or s < got[0]:
                got = (s, c)
        if got is not None:
            return got[1]
    return None


# ================================================================== left at that
def letbe(n, tid, at, now, secs, ran=None):
    """They have had enough of trying - or the other one ran, just now (ran), and they let them (ai/chase.py)."""
    t = n.__dict__.setdefault("oor_left", {})
    t[tid] = (now + secs, (at[0], at[1], at[2]), ran)
    if len(t) > 12:
        del t[min(t, key=lambda k: t[k][0])]


def left(ctx, n, tid, now=None):
    """Have they tried, and had enough of it?  (Until the other one is somewhere else - or, if they had run, is back.)"""
    t = getattr(n, "oor_left", None)
    e = t.get(tid) if t else None
    if e is None:
        return False
    p = ctx.entity_pos(tid)
    now = ctx.now() if now is None else now
    if now <= e[0] and p is not None:
        if e[2] is None:
            if math.dist(p, e[1]) <= 2.5:
                return True
        else:
            c = ctx.s.creatures.get(tid) if ctx.is_creature(tid) else None
            if now - e[2] < 3.0 or math.dist(p, n.pos) > (3.5 if c is None or c.state == "flee" or c.off is not None else 9.0):
                return True
    del t[tid]
    return False


def foes(ctx, n, tid, now=None):
    """Is that one somebody they were after a moment ago, or cannot stand?  (Nobody goes and lets them out, or has a chat with them.)"""
    now = ctx.now() if now is None else now
    t = getattr(n, "fought", None)
    if left(ctx, n, tid, now) or t and now - t.get(tid, -1e9) < 150.0:
        return True
    r = n.mind.rel.get(tid)
    return bool(r) and r.get("like", 0.0) < -0.5


# ================================================================== no way there
def looks(act, n, tp):
    """They set off for the other once more (ai/actions.py Fight): from the very place they set off from the last time?"""
    w = act.oor_at
    act.oor_n = act.oor_n + 1 if w is not None and math.dist(w[0], n.pos) < 0.45 and math.dist(w[1], tp) < 1.6 else 0
    act.oor_at = (tuple(n.pos), tuple(tp))


class Shut:
    """What they have found out about whatever is in the way, and how long they have been at it."""

    def __init__(self, act, n, ctx, now):
        T = lambda *k: GP.lean(n, *k)
        em = n.mind.emotions
        self.t, self.mode, self.mt, self.until = 0.0, "look", 0.0, random.uniform(0.6, 1.1)
        self.look_t, self.again, self.search, self.unseen = 0.0, now + random.uniform(2.2, 3.2), None, 0.0
        self.what, self.p, self.bid, self.top, self.see = "gap", None, 0, 0.0, True
        self.beast = ctx.is_creature(act.target) if hasattr(ctx, "is_creature") else False
        self.left = clamp(7.0 + (T("aggressive", "menacing") * 6.0 + n.stats.get("willpower", 0.5) * 7.0 + T("proud", "serious") * 3.0 + em.get("anger", 0.0) * 6.0
                                 - em.get("fear", 0.0) * 7.0 - T("lazy") * 4.0 - T("cautious", "gentle") * 3.0) + random.uniform(-2.0, 3.0), 4.5, 26.0)
        if n.profession in UNIFORM:
            self.left += 9.0                              # (it is what they are there for)
        if self.beast:
            self.left = random.uniform(4.0, 7.0)
        self.did, self.last, self.side = {}, None, random.choice((-1.0, 1.0))
        self.talk = now + random.uniform(2.0, 4.5)        # when the other one next has something to say about it
        self.blows, self.due, self.how, self.at, self.stone, self.told = 0, 0.0, None, None, None, False


def step(act, n, ctx, dt, tp, d, now, reloading=False):
    """What they do about somebody they cannot get at.  None: they have not found that out yet - or there is a way after all."""
    if act.oor_n < 2 or act.bout is None:
        return None
    sh = act.oor
    if sh is None:
        sh = act.oor = Shut(act, n, ctx, now)
        act.mover = act.search = None
    sh.t += dt
    sh.mt += dt
    if now >= sh.look_t:
        sh.look_t = now + 0.6
        between(sh, n, ctx, tp, d)
    sh.unseen = 0.0 if getattr(act, "sure", True) else sh.unseen + dt
    if sh.unseen > (7.0 if sh.what == "up" else 3.0):
        sh.left = min(sh.left, sh.t)                     # (and now they cannot even see them)
    # a way round, after all?
    if sh.search is None and now >= sh.again:
        cell = (int(math.floor(tp[0])), int(math.floor(tp[1] + 0.05)), int(math.floor(tp[2])))
        c0 = (int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2])))
        sh.search = nav.PathSearch(ctx.world, c0, cell, max_nodes=1500, cost_fn=ctx.path_cost(n), near=0.95)
    if sh.search is not None:
        if not sh.search.done:
            sh.search.step(ctx.path_budget(n, 160))
        if sh.search.done:
            way, sh.search, sh.again = sh.search.result, None, now + random.uniform(2.4, 3.8)
            if way:
                if sh.t > 4.0:
                    HD.say(ctx, n, "r_way", None, now)
                act.oor, act.oor_n, act.oor_at, act.repath = None, 0, None, 0.0
                act.mover = act.search = None
                return None
    if now >= sh.talk:
        sh.talk = now + random.uniform(4.0, 7.5)
        _they(ctx, n, sh, act.target, now)
    if now < getattr(n, "reel_until", 0.0):
        n.vel[0] = n.vel[2] = 0.0
        return "run"
    if MODES[sh.mode](act, n, ctx, sh, tp, d, dt, now):
        return "run"
    return _next(act, n, ctx, sh, tp, d, now)


def opened(act, n, ctx, now):
    """And there they are, within reach again."""
    sh, act.oor, act.oor_n, act.oor_at = act.oor, None, 0, None
    if sh is not None and sh.t > 3.0:
        _down(n)
        HD.say(ctx, n, "r_there", None, now, force=True, loud=True)


def _down(n):
    """(whatever they were in the middle of showing them, or picking up)"""
    wp = getattr(n, "wp", None)
    if wp is not None and wp[2] is not None and wp[0] in ("scoop",) + SHOWS:
        n.wp = None


# ================================================================== what is in the way
def between(sh, n, ctx, tp, d):
    w, y0 = ctx.world, n.pos[1]
    ux, uz = ((tp[0] - n.pos[0]) / d, (tp[2] - n.pos[2]) / d) if d > 0.05 else (-math.sin(n.yaw), -math.cos(n.yaw))
    dy, hit = tp[1] - y0, None
    for h in (0.5, 0.92, 1.4):
        for i in range(2, int(min(d, 4.2) / 0.1) + 1):
            x, z = n.pos[0] + ux * i * 0.1, n.pos[2] + uz * i * 0.1
            if hit is not None and i * 0.1 >= hit[0]:
                break
            if _at(w, x, y0 + h, z):
                hit = (i * 0.1, x - ux * 0.04, z - uz * 0.04, (int(math.floor(x)), int(math.floor(y0 + h)), int(math.floor(z))))
                break
    sh.p, sh.bid, sh.top = None, 0, 0.0
    if hit is not None:
        cx, cy, cz = hit[3]
        sh.bid = w.get(cx, cy, cz) or 0
        x, z, top = hit[1] + ux * 0.08, hit[2] + uz * 0.08, 0.3
        while top < 3.2 and _at(w, x, y0 + top + 0.1, z):
            top += 0.1
        sh.p, sh.top = (hit[1], y0, hit[2]), top
    shape, mat = (B.SHAPE[sh.bid], B.BLOCKS[sh.bid].get("mat")) if sh.bid else (None, None)
    sh.what = ("up" if dy > 1.25 else "down" if dy < -1.25 else "gap" if not sh.bid else "door" if shape == "door" else "glass" if mat == "glass"
               else "fence" if B.IS_FENCE_LIKE[sh.bid] or shape in ("pane", "gate") else "wall")
    sh.see = P.raycast_visibility(w, (n.pos[0], y0 + 1.6, n.pos[2]), (tp[0], tp[1] + 1.3, tp[2])) > 0.3


# ================================================================== and what about it
def _next(act, n, ctx, sh, tp, d, now):
    tid, b = act.target, act.bout
    sh.did[sh.mode] = sh.did.get(sh.mode, 0) + 1
    sh.last = sh.mode
    better = _better(act, n, ctx, sh, tp, d)
    if better is not None:
        n.held, n.hw, n.wdrawn, n.loan, n.wact = better["k"], better, True, None, None
        act.cool, act.oor, act.oor_n, act.oor_at, act.oor_p = max(act.cool, 0.7), None, 0, None, None
        from . import melee as ML
        ML.words(ctx, n, "more", now, b, sure=0.8)
        return "run"
    h = GP._state(ctx).get(tid)
    if h is not None and h.out and h.gun and (now - max(h.shot, h.hurt) < 9.0 or n.id in h.on) and sh.see:
        # a gun, and nothing to be done about it from here
        letbe(n, tid, tp, now, random.uniform(50.0, 90.0))
        n.gp_want = ("dive", tid)
        return "done"
    if sh.t > sh.left:
        return _leaves(act, n, ctx, sh, tp, now)
    T = lambda *k: GP.lean(n, *k)
    anger = clamp(n.mind.emotions.get("anger", 0.0) * 0.8 + T("aggressive", "rude", "menacing", "impulsive") * 0.6)
    w = {"shout": 1.0 + anger * 0.5, "wait": 0.1 + sh.t * 0.05 + T("calm", "disciplined", "serious") * 0.9 - anger * 0.5}
    if sh.beast:
        w = {"shout": 1.0, "wait": 0.6}
    else:
        if sh.p is not None and sh.top > 0.6:
            soft = sh.what in ("fence", "door", "glass") or B.BLOCKS[sh.bid].get("mat") in ("wood", "metal")
            w["bash"] = (0.35 + anger * 1.7) * (1.0 if soft else 0.35) * (0.5 if sh.what in ("up", "down") else 1.0)
        if d > 1.6 or abs(tp[1] - n.pos[1]) > 1.5:
            w["throw"] = _throws(act, n, ctx, sh, tp, d, T, anger)
        if sh.what != "wall" or sh.t < 8.0:
            w["pace"] = 0.9 if sh.did.get("pace", 0) < 3 else 0.15
    if n.profession in UNIFORM:
        w["wait"] = w.get("wait", 0.0) + 0.5
        w.pop("throw", None)
    for k in w:
        w[k] = max(0.0, w[k]) * (0.25 if k == sh.last else 1.0) / (1.0 + 0.35 * sh.did.get(k, 0))
    r = random.random() * (sum(w.values()) or 1.0)
    mode = "shout"
    for k, x in w.items():
        r -= x
        if r <= 0.0:
            mode = k
            break
    sh.mode, sh.mt = mode, 0.0
    BEGIN[mode](act, n, ctx, sh, tp, d, now)
    return "run"


def _better(act, n, ctx, sh, tp, d):
    """Something else on them that would get there."""
    from . import melee as ML
    b, held = act.bout, ctx._held_inst(n)
    if b.far >= 3 and sh.see and sh.what not in ("glass", "door", "wall"):
        i, inst = WM.best_weapon(n, max(d, 3.0), ctx, kinds=("gun", "energy"))
        if inst is not None and inst is not held and WM.can_fire(n, inst, ctx) and (WM.rounds(inst) > 0 or WM.ammo_for(n, inst) > 0):
            return inst
    k0 = ML.kind_of(held)
    for i, s in WM.weapon_slots(n):
        spec = WG.spec(s)
        if spec is None or s is held or WG.ARCH.get(spec["a"], {}).get("kind") != "melee" or ML.harm_of(s) > max(1, b.far):
            continue
        k = ML.kind_of(s)
        far = ML.measure(k, act.bulk)[1]
        if k != k0 and parts(act, n, ctx, k, far, tp, d, tp[1] - n.pos[1]):
            return s
    return None


def _leaves(act, n, ctx, sh, tp, now):
    """Enough of it."""
    tid = act.target
    _down(n)
    if not sh.beast:
        if not getattr(act, "sure", True):
            from . import melee as ML
            ML.words(ctx, n, "lost", now, act.bout, sure=0.8)
        else:
            HD.say(ctx, n, "r_leave", None, now, also=(sh.what,), force=True, by=tid, loud=random.random() < 0.5)
            if not getattr(n, "wdrawn", False):
                GP.overlay(n, random.choice(("disapprove", "sag", "defy")), random.uniform(1.4, 2.2), 0.0, now)
        try:
            where = {"up": "up where I couldn't get at them", "down": "down where I couldn't get at them", "gap": "where I couldn't get at them"}.get(sh.what, "behind a %s" % sh.what)
            n.mind.remember(now, "grievance", "%s stayed %s until I had had enough" % (ctx.name_of(tid) or "Somebody", where), tid, [round(x) for x in n.pos], -0.25, 0.4,
                            tags=["violence"])
        except Exception:
            n.debug["action_error"] = "outofreach: remember"
    letbe(n, tid, tp, now, random.uniform(70.0, 150.0))
    if n.combat == tid:
        n.combat = None
    return "done"


# ---- each of the things they do: begun, and then a step at a time (True: still at it)
SHOWS = ("shout", "scold", "defy", "laugh", "point")


def _face(act, n, sh, tp, dt, k=8.0):
    dx, dz = tp[0] - n.pos[0], tp[2] - n.pos[2]
    if abs(dx) + abs(dz) > 0.1:
        GP._turn(n, math.atan2(-dx, -dz), min(1.0, dt * k))
    n.look = ("ent", act.target)


def _stand(act, n):
    act.mover = act.search = None
    n.vel[0] = n.vel[2] = 0.0


def _look(act, n, ctx, sh, tp, d, dt, now):
    """In front of it: up at it, along it, at them."""
    _stand(act, n)
    n.anim = "fight_stance" if sh.t < 1.4 else "idle"
    _face(act, n, sh, tp, dt)
    if sh.mt > 0.35 and not sh.did.get("first"):
        sh.did["first"] = 1
        HD.say(ctx, n, "r_beast" if sh.beast else "r_first", None, now, also=(sh.what,), force=True, by=act.target)
    return sh.mt < sh.until


def _shout_on(act, n, ctx, sh, tp, d, now):
    sh.until = random.uniform(1.7, 2.8)
    HD.say(ctx, n, "r_beast" if sh.beast else "r_shout", None, now, also=(sh.what,), force=True, loud=True, by=act.target)
    _shows(act, n, ctx, now, sh.until)


def _shows(act, n, ctx, now, secs):
    """... and with their hands, or with what is in them."""
    inst = ctx._held_inst(n)
    w = WG.spec(inst)
    if w is not None and getattr(n, "wdrawn", False):
        T = HD.TAUNT.get(HD.kind_of(w))
        if T:
            HD.act(ctx, n, random.choice(T), min(secs, 1.7), now)
        return
    GP.overlay(n, random.choice(("shout", "shout", "scold", "defy", "point")), secs, 0.0, now)


def _shout(act, n, ctx, sh, tp, d, dt, now):
    act.mover = act.search = None
    n.anim = "idle"
    _face(act, n, sh, tp, dt)
    # (from right under a wall there is no seeing who is up on it: a step or two back)
    if sh.what == "up" and d < 1.9 and sh.mt < 1.4:
        dx, dz = n.pos[0] - tp[0], n.pos[2] - tp[2]
        k = math.hypot(dx, dz) or 1.0
        GP._slide(ctx, n, dx / k, dz / k, 0.9)
    else:
        n.vel[0] = n.vel[2] = 0.0
    return sh.mt < sh.until


def _wait_on(act, n, ctx, sh, tp, d, now):
    sh.until = random.uniform(3.0, 5.5)
    HD.say(ctx, n, "r_wait", None, now, also=(sh.what,), by=act.target)
    if not getattr(n, "wdrawn", False):
        GP.overlay(n, random.choice(("defy", "scold", "wary")), sh.until, 0.0, now)


def _wait(act, n, ctx, sh, tp, d, dt, now):
    _stand(act, n)
    n.anim = "idle"
    _face(act, n, sh, tp, dt, 5.0)
    if getattr(n, "wdrawn", False) and getattr(n, "wact", None) is None and random.random() < dt * 0.25:
        inst = ctx._held_inst(n)
        T = HD.TAUNT.get(HD.kind_of(WG.spec(inst)))
        if T and WG.spec(inst) is not None:
            HD.act(ctx, n, random.choice(T), None, now)
    return sh.mt < sh.until


# ---- along it, for a way round
def _pace_on(act, n, ctx, sh, tp, d, now):
    sh.until, act.mover, act.search = 0.0, None, None
    dx, dz = (tp[0] - n.pos[0]) / max(d, 0.05), (tp[2] - n.pos[2]) / max(d, 0.05)
    sh.side = -sh.side if sh.did.get("pace", 0) else sh.side
    for s in (sh.side, -sh.side):
        for r in (random.uniform(2.4, 4.2), 1.6):
            x, z, y = n.pos[0] - dz * s * r - dx * 0.3, n.pos[2] + dx * s * r - dz * 0.3, int(math.floor(n.pos[1] + 0.05))
            c = (int(math.floor(x)), y, int(math.floor(z)))
            ok = nav.node_ok(ctx.world, *c)
            if ok is None or abs(ok[0] - n.pos[1]) > 0.6 or not nav.segment_clear(ctx.world, (n.pos[0], n.pos[1] + 0.9, n.pos[2]), (x, n.pos[1] + 0.9, z)):
                continue
            if act.go(n, ctx, c, near=0.4, max_nodes=300):
                sh.side, sh.until = s, 3.6
                if random.random() < 0.5:
                    HD.say(ctx, n, "r_round", None, now)
                return


def _pace(act, n, ctx, sh, tp, d, dt, now):
    if sh.mt >= sh.until or act.mover is None and act.search is None:
        _stand(act, n)
        return False
    act.move(n, ctx, dt)
    n.anim = "walk" if act.mover is not None else "idle"
    n.look = ("ent", act.target)
    return True


# ---- on what is in the way, then
#             how far off the face of it, how high up
BLOW = {"pound": (0.5, 1.45), "fists": (0.62, 1.25), "kick": (0.72, 0.62), "shove": (0.55, 1.25), "butt": (0.72, 1.2), "ram": (0.95, 1.05), "maul": (0.95, 1.35),
        "sword": (1.05, 1.2), "machete": (0.95, 1.2), "axe": (1.1, 1.1), "club": (0.95, 1.2), "mace": (0.95, 1.2), "baton": (0.92, 1.2), "spear": (1.35, 1.15),
        "whip": (2.0, 1.2), "shockstick": (1.15, 1.1), "tool": (0.95, 1.1)}
BUTT = {"gun_long": "butt", "gun_short": "maul", "gun_heavy": "ram"}


def _bash_on(act, n, ctx, sh, tp, d, now):
    from . import melee as ML
    kind = ML.kind_of(ctx._held_inst(n))
    how = BUTT.get(kind)
    if kind == "fists":
        how = random.choice(("pound", "pound", "kick", "shove")) if sh.what != "fence" else random.choice(("kick", "kick", "kick", "shove"))
    elif kind == "knife":
        how = random.choice(("pound", "kick"))
    elif random.random() < 0.3 or kind == "whip" and sh.what == "glass":
        how = "kick"
    sh.how, sh.blows, sh.due, sh.until = how, random.randint(2, 4), 0.0, 9.0
    HD.say(ctx, n, "r_bash", None, now, also=(sh.what,), by=act.target, loud=True)


def _bash(act, n, ctx, sh, tp, d, dt, now):
    from . import melee as ML
    act.mover = act.search = None
    n.anim = "fight_stance"
    if sh.due:
        n.vel[0] = n.vel[2] = 0.0
        if now >= sh.due:
            sh.due, sh.blows = 0.0, sh.blows - 1
            act.cool = random.uniform(0.35, 0.8)
            ctx.hear_noise(tuple(sh.at), 0.5, "bang", n.id)
        return True
    if sh.p is None or sh.blows <= 0 or sh.mt > sh.until:
        return act.cool > 0.0 and sh.p is not None
    inst = ctx._held_inst(n)
    kind = ML.kind_of(inst)
    off, high = BLOW.get(sh.how or kind, BLOW["club"])
    dx, dz = sh.p[0] - n.pos[0], sh.p[2] - n.pos[2]
    q = math.hypot(dx, dz) or 0.01
    _face(act, n, sh, (sh.p[0], tp[1], sh.p[2]), dt, 10.0)
    if abs(q - off) > 0.14 and sh.mt < 1.6:
        k = clamp((q - off) * 4.0, -1.4, 2.0)
        if ML._go(n, ctx, dx / q * k, dz / q * k) or up_to(n, ctx, dx / q, dz / q, k):
            return True
    n.vel[0] = n.vel[2] = 0.0
    if act.cool > 0.0:
        return True
    if q > off + 0.55:
        return False                                     # (no getting near enough to that, either)
    art, spec = ML.art_of(n, kind, inst, ctx), WG.spec(inst) if sh.how is None else None
    secs = round(ML.wind_secs(n, "fists" if sh.how in ("pound", "kick", "shove") else kind, inst, art) + 0.06, 2)
    y = min(high + random.uniform(-0.12, 0.12), sh.top - 0.06)
    sh.at = [round(sh.p[0] + random.uniform(-0.1, 0.1) * dz / q, 2), round(n.pos[1] + y, 2), round(sh.p[2] - random.uniform(-0.1, 0.1) * dx / q, 2)]
    sh.due = now + secs
    live = spec is not None and spec["a"] == "shockstick" and WM.rounds(inst) > 0
    if live:
        inst["ld"] = WM.rounds(inst) - 1
    ctx.s.app.broadcast({"t": "fx", "kind": "bash", "by": n.id, "p": sh.at, "s": secs, "mat": B.BLOCKS[sh.bid].get("mat") if sh.bid else "wood",
                         "w": spec["id"] if spec else None, "a": spec["a"] if spec else None, "dt": "shock" if live else "blunt", "nm": sh.how, "l": 1 if _full(n) else 0})
    return True


# ---- a stone
#          how much of a club's blow; what it is called
STONES = {"stone": (0.5, "a stone"), "clod": (0.09, "a clod of earth"), "ice": (0.32, "a lump of ice"), "brick": (0.8, "a brick"), "bottle": (0.45, "a bottle"),
          "egg": (0.03, "an egg"), "fruit": (0.1, "a piece of fruit")}
PACK = {"rock": "stone", "pebble": "stone", "flint": "stone", "brick": "brick", "glass_bottle": "bottle", "egg": "egg", "apple": "fruit", "potato": "fruit", "tomato": "fruit"}
SOIL = {"grass": ("clod", "clod", "stone"), "dirt": ("clod", "stone"), "gravel": ("stone",), "stone": ("stone",), "sand": ("stone",), "snow": ("ice",)}


def _full(n):
    """Something in their right hand already?"""
    return bool(getattr(n, "wdrawn", False) and n.held)


def _to_hand(ctx, n):
    """What there is to throw: (what it is, which pocket it is in or None: off the ground)."""
    for i, s in enumerate(n.inv.slots):
        if s and s.get("k") in PACK and not s.get("fav") and float((I.get(s["k"]) or {}).get("value", 9.0) or 0.0) <= 4.0:
            return PACK[s["k"]], i
    if ctx.indoors(n):
        return None, None
    bid = ctx.world.get(int(math.floor(n.pos[0])), int(math.floor(n.pos[1] - 0.05)), int(math.floor(n.pos[2])))
    L = SOIL.get(B.BLOCKS[bid].get("mat")) if bid else None
    return (random.choice(L), None) if L else (None, None)


def _throws(act, n, ctx, sh, tp, d, T, anger):
    """How likely somebody is to throw something."""
    from . import melee as ML
    if n.age < 14 or d > 13.0 or not sh.see or ML.kind_of(ctx._held_inst(n)) in ("spear", "axe", "gun_long", "gun_heavy") or sh.did.get("throw", 0) >= 4:
        return 0.0
    k = 0.25 + anger * 1.5 + T("sporty") * 0.3 + (0.35 if n.age < 21 else 0.0) - T("gentle", "refined", "pious", "aristocratic") * 0.7 - (0.4 if n.age > 64 else 0.0)
    if k <= 0.05 or _to_hand(ctx, n)[0] is None or not _free(ctx.world, (n.pos[0], n.pos[1] + 1.75, n.pos[2]), (tp[0], tp[1] + 1.2, tp[2]), arch=d * 0.06):
        return 0.0
    return k * (1.5 if sh.what in ("up", "down", "gap") else 1.0)


def _throw_on(act, n, ctx, sh, tp, d, now):
    what, slot = _to_hand(ctx, n)
    sh.until, sh.stone = 0.0, None
    if what is None:
        return
    if slot is not None:
        n.inv.take_slot(slot, 1)
    # (down for it; or out of a pocket)
    get = 0.35 if slot is not None else 0.95
    sh.stone, sh.due, sh.until = what, now + get, get + 1.6
    if slot is None:
        GP.overlay(n, "scoop", get, 0.0, now, -1 if _full(n) else 1)
    ctx.s.app.broadcast({"t": "fx", "kind": "scoop", "by": n.id, "k": what, "s": round(get * 0.45, 2), "l": 1 if _full(n) else 0})


def _throw(act, n, ctx, sh, tp, d, dt, now):
    _stand(act, n)
    n.anim = "idle"
    _face(act, n, sh, tp, dt, 10.0)
    if sh.stone is not None and now >= sh.due:
        what, sh.stone = sh.stone, None
        hurl(ctx, n, act.target, what, tp, d, now)
        HD.say(ctx, n, "r_stone", None, now, loud=True, by=act.target)
    return sh.mt < sh.until


def hurl(mgr, n, tid, what, tp, d, now, wind=0.42):
    """It is thrown: whether it gets there is settled as it leaves the hand, what it does when it does."""
    from . import melee as ML
    v = mgr.active.get(tid)
    far = math.dist(n.pos, tp)
    still = v is None or math.hypot(v.vel[0], v.vel[2]) < 0.6
    p = 0.62 + n.stats.get("agility", 0.5) * 0.3 + GP.lean(n, "sporty", "martial") * 0.12 - far * 0.045 - (0.0 if still else 0.2) - min(0.3, n.body.bac * 3.0)
    hit = random.random() < clamp(p, 0.08, 0.9)
    part = random.choice(("chest", "abdomen", "l_upper_arm", "r_upper_arm", "l_forearm", "r_forearm", "l_thigh", "r_thigh", "head", "chest", "l_shin", "r_shin"))
    fly = round(max(0.2, far / 12.5), 2)
    dx, dz = (tp[0] - n.pos[0]) / max(d, 0.1), (tp[2] - n.pos[2]) / max(d, 0.1)
    off = 0.0 if hit else random.choice((-1.0, 1.0)) * random.uniform(0.45, 0.9)
    to = [tp[0] - dz * off + dx * (0.0 if hit else 1.4), tp[1] + HIGH.get(part, 1.2) * (1.0 if hit else 0.8), tp[2] + dx * off + dz * (0.0 if hit else 1.4)]
    mgr.s.app.broadcast({"t": "fx", "kind": "thrown", "by": n.id, "tid": tid, "k": what, "s": wind, "fl": fly, "hit": hit, "part": part, "to": [round(x, 2) for x in to],
                         "l": 1 if _full(n) else 0})
    if v is not None and ML._sees(mgr, v, n.id) and GP._can(v) and random.random() < 0.25 + v.stats.get("agility", 0.5) * 0.4:
        mgr.gp_q.append((now + wind * 0.6, v.id, _ducks, {}))
    mgr.gp_q.append((now + wind + fly, n.id, _lands, {"tid": tid, "part": part if hit else None, "at": (tp[0], tp[1], tp[2]), "k": what}))


def _ducks(mgr, n, now):
    GP.overlay(n, "duck", 0.75, 0.4, now)


def _lands(mgr, n, now, tid, part, at, k):
    p = mgr.entity_pos(tid)
    if part is None or p is None or math.dist(p, at) > 0.75 or not mgr.entity_alive(tid):
        mgr.hear_noise(at, 0.25, "knock", n.id)
        v = mgr.active.get(tid)
        if v is not None:
            v.mind.feel("fear" if GP.nerve(v) < 0.5 else "anger", 0.12, n.id, "%s threw something at me" % mgr.name_of(n.id), None, now)
        return
    mgr.attack(n, tid, aim={"part": part, "sure": True, "scale": STONES[k][0], "what": STONES[k][1]}, how="throw")


MODES = {"look": _look, "shout": _shout, "wait": _wait, "pace": _pace, "bash": _bash, "throw": _throw}
BEGIN = {"shout": _shout_on, "wait": _wait_on, "pace": _pace_on, "bash": _bash_on, "throw": _throw_on}


# ================================================================== the other one
def _they(ctx, n, sh, tid, now):
    v = ctx.active.get(tid)
    if v is None or v.age < 6 or v.d.get("species") or not GP._can(v) or not sh.see or GP._aware(v, n.id) < 0.5:
        return
    br = ctx.brains.get(v.id)
    cur = br.current if br is not None else None
    if cur is None or cur.name in ("fight", "brandish", "gunpoint", "aid"):
        return                                           # (busy with it themselves)
    if not sh.told:
        sh.told = True
        try:
            v.mind.remember(now, "event", "%s came at me, and couldn't get at me" % (ctx.name_of(n.id) or "Somebody"), n.id, [round(x) for x in v.pos], -0.5, 0.6, tags=["violence"])
            v.mind.adjust(n.id, like=-0.2, trust=-0.2, fear=0.12 if GP.nerve(v) < 0.55 else 0.03)
        except Exception:
            v.debug["action_error"] = "outofreach: told"
    N = GP.nerve(v)
    mock = N * 0.8 + GP.lean(v, "funny", "rebellious", "rude", "proud", "flashy") * 0.7 - v.mind.emotions.get("fear", 0.0) * 0.8 + random.uniform(-0.15, 0.15) > 0.5
    if v.age < 13:
        mock = False
    HD.say(ctx, v, "r_mock" if mock else "r_plea", None, now, also=(sh.what,), force=True, by=n.id, loud=not mock)
    if v.anim == "idle" and not getattr(v, "wdrawn", False):
        GP.overlay(v, random.choice(("laugh", "defy", "shout")) if mock else random.choice(("ward", "beg", "ward")), random.uniform(1.8, 3.0), 0.1 if mock else 0.6, now)
    if mock and n.mind is not None:
        n.mind.feel("anger", 0.12, tid, "%s is laughing at me" % (ctx.name_of(tid) or "somebody"), None, now)


# ================================================================== what they say  (also: up down fence glass door wall gap)
GL.LINES.update({
    "r_first": {"any": ["Oh no you don't.", "Where do you think you're going?", "You think that'll stop me?", None], "rough": ["Oh, very clever."],
                "up": ["How did you get up there?!", "Get back down here!"], "down": ["What are you doing down there?!"], "glass": ["I can see you, you know."],
                "door": ["Hey! HEY!"], "fence": ["What, you're hiding behind a fence?"], "uniform": ["There is nowhere to go."]},
    "r_shout": {"any": ["Come here!", "Come over here and say that!", "Coward!", "I'm not finished with you!"],
                "rough": ["Get over here before I come and drag you out!", "You're dead! You hear me? Dead!"], "proud": ["Face me!", "Have you no shame?"],
                "calm": ["Let's not make this longer than it has to be."], "old": ["Come out of there this minute!"], "teen": ["That is SO unfair!"],
                "drunk": ["I can see you! Both of you!"], "anxious": ["Just - just come here!"], "uniform": ["Come out where I can see you. Now.", "This only gets worse for you."],
                "up": ["Come down here!", "You can't stay up there for ever!", "What are you, a cat? Get down!", "Get down here and say that!", "Jump! Go on!"],
                "down": ["Come up out of there!", "Climb up here, then!", "Comfortable down there, are you?"],
                "fence": ["Come round here and say that!", "You're lucky there's a fence!", "Come out from behind there!"],
                "glass": ["Come out of there!", "A bit of glass won't save you!", "Look at me when I'm shouting at you!"],
                "door": ["Open this door!", "I know you're in there!", "Open up!"], "wall": ["I know you're there!"], "gap": ["Come over here!", "You can't run for ever!"]},
    "r_beast": {"any": ["Come here, you!", "Get down from there!", "Shoo! Go on!", "Rotten beast.", None]},
    "r_bash": {"any": [None, None, "Out!", "Get - out - here!"], "door": ["Open! Up!", "Open it! OPEN IT!"], "glass": ["Come! Out!"], "rough": ["I'll tear this thing down!"],
               "fence": ["Stupid - fence!"], "wall": ["Argh!"]},
    "r_round": {"any": ["There must be a way round.", "How do you get in there...", None], "rough": ["I'll find a way in."]},
    "r_way": {"any": ["There! Round here!", "Found it!", "Now I've got you!"]},
    "r_wait": {"any": ["I can wait.", "I've got all day.", "Any time you're ready.", None], "up": ["You'll have to come down some time.", "Nice view, is it?"],
               "calm": ["Take your time.", "You'll be hungry before I am."], "uniform": ["I'm paid by the hour.", "I have all night."], "old": ["I've waited for worse than you."],
               "teen": ["This is so boring. Come ON."]},
    "r_stone": {"any": ["Try this, then!", "Catch!", "Here!", None], "rough": ["Have some of this!"], "teen": ["Think fast!"], "proud": ["You asked for it!"]},
    "r_leave": {"any": ["Forget it. You're not worth it.", "This isn't over.", "Stay there, then. See if I care.", "I know where to find you."],
                "rough": ["Next time there won't be anything in the way.", "You got lucky."], "calm": ["Enough. This is beneath both of us."], "old": ["I'm too old for this."],
                "proud": ["I have better things to do."], "teen": ["Whatever. WHATEVER."], "drunk": ["What was I... never mind."], "uniform": ["I know your face.", "We'll be seeing each other."],
                "up": ["Rot up there, then."], "fence": ["Next time there's no fence."], "anxious": ["Just - stay away from me."]},
    "r_there": {"any": ["There you are!", "Got you now!", "Finally!"], "rough": ["Big mistake."], "uniform": ["That's better. Now stand still."]},
    "r_mock": {"any": ["Can't reach me, can you?", "Oh, what now?", "Is that the best you can do?", "Keep going, I'm enjoying this."],
               "up": ["Lovely view from up here!", "What's the weather like down there?", "Bring a ladder!"], "fence": ["Good job there's a fence, hm?", "Never seen a fence before?"],
               "glass": ["Sorry - can't hear you!", "Mind the glass, now."], "door": ["Nobody's home!"], "old": ["You ought to be ashamed of yourself."], "teen": ["Ha! Ha ha! Loser!"],
               "rough": ["Go on. Climb it. I dare you."]},
    "r_plea": {"any": ["Leave me alone!", "Go away! Please, just go away!", "Somebody help me!", "What did I ever do to you?!"], "up": ["I'm not coming down!"],
               "glass": ["I'm not coming out!"], "door": ["I'm not opening it! Go away!"], "kid": ["Go away! GO AWAY!", "I want my mum!"], "fence": ["Stay on that side! Stay there!"]},
})
