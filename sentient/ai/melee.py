"""Fighting at arm's length: what people do with a blade, a club, a prod, a whip, a gun they can't work, their fists.

  the distance      somebody with a knife has to get in close; a spear is kept long; a whip wants room, and is no use to
                    anybody once the other is on top of them.  Each kind has where it is struck from, how far out a blow
                    still gets there with the step behind it, and how near is too near.  They come in to it, stand off out of
                    it while they are not ready, and go round one another in between
  the blow          it is drawn back first, for as long as such a thing takes them - the browser shows it (npc_wind), and so does
                    whoever it is meant for - then it lands, or does not, just when it said it would (sim/npcs.py attack).
                    Where: the head by the furious, the arms and the legs by those who only want it over, the hand that
                    holds something by those who know how.  Now and then a drawn-back blow that never comes: a feint
  the other end     whoever sees it coming does something about it, if they are quick enough: catches it on what is in their own
                    hands, steps out of it, gets an arm up in front of their face (it is the forearm that takes it then), folds
                    up and covers their head - or lets it come and strikes all the same.  Nobody does any of that about a blow
                    from behind, lying down, or with another one still ringing in them
  how far they go   a quarrel is settled with fists.  Whoever has a weapon keeps it where it is until the other one has something
                    in their hand, or it is their life, or the one in front of them has killed somebody - or until they
                    have lost their temper altogether; and then it comes out, in the middle of it
  afterwards        one caught or gone by leaves its owner open, and the other knows it.  Current runs down a steel blade into
                    the hand that holds it.  Somebody down is let be, or stood over, or is not let be: it depends on who it is

ai/actions.py Fight asks step() what to do; sim/npcs.py attack asks guard() how ready the other is and tells after() what
came of it; ai/combat.py takes guard()'s answer into the blow.  The Hollow's own kinds fight in their own way
(hollow/alien_actions.py) and animals in theirs (sim/wildlife.py).
"""
import math
import random

from ..items import items as I
from ..items import weapongen as WG
from . import gunpoint as GP
from . import nav
from . import weaponmind as WM

# how far off (centre to centre, metres) each kind of thing is used: where a blow is best struck from; how far out it still gets
# there, with the step that goes with it; and nearer than this it is in their own way.  (What web/js/weapons/strikes.js reaches.)
MEASURE = {
    "knife": (1.0, 1.45, 0.62), "sword": (1.4, 1.62, 0.95), "machete": (1.25, 1.5, 0.9), "axe": (1.3, 1.5, 0.95), "club": (1.2, 1.5, 0.8),
    "mace": (1.2, 1.48, 0.8), "baton": (1.15, 1.5, 0.75), "spear": (1.75, 2.15, 1.05), "whip": (2.6, 3.3, 1.7), "shockstick": (1.6, 2.15, 0.85),
    "fists": (0.95, 1.25, 0.6), "tool": (1.2, 1.5, 0.8), "gun_short": (1.2, 1.45, 0.75), "gun_long": (1.45, 1.66, 1.0), "gun_heavy": (1.2, 1.55, 0.7)}
# how long it is drawn back for (s), by somebody ordinary
WIND = {"knife": 0.27, "sword": 0.35, "machete": 0.35, "axe": 0.47, "club": 0.37, "mace": 0.43, "baton": 0.29, "spear": 0.34, "whip": 0.43,
        "shockstick": 0.3, "fists": 0.24, "tool": 0.4, "gun_short": 0.32, "gun_long": 0.45, "gun_heavy": 0.52}
# how good each is to catch a blow on ... and how much of that is left against each kind of blow
CATCH = {"knife": 0.35, "sword": 1.0, "machete": 0.8, "axe": 0.75, "club": 0.8, "mace": 0.75, "baton": 0.85, "spear": 1.0, "whip": 0.05,
         "shockstick": 0.75, "fists": 0.0, "tool": 0.65, "gun_short": 0.22, "gun_long": 0.8, "gun_heavy": 0.45}
CAUGHT = {"knife": 0.75, "spear": 0.8, "shockstick": 0.8, "whip": 0.12, "axe": 0.8, "mace": 0.85, "fists": 0.45, "gun_heavy": 0.7}
METAL = {"knife", "sword", "machete", "mace", "gun_short", "gun_long", "gun_heavy"}         # (what current runs along - and rings)
CLOSE_GUARD = {"fists", "gun_short", "knife", "whip"}                                        # (an arm goes up rather than the weapon)

# where a blow is meant to land, before who strikes it and at whom come into it
AIM = {"head": 1.1, "neck": 0.3, "chest": 2.2, "abdomen": 1.6, "l_upper_arm": 0.8, "r_upper_arm": 0.95, "l_forearm": 0.55, "r_forearm": 0.75,
       "l_hand": 0.12, "r_hand": 0.28, "pelvis": 0.35, "l_thigh": 0.9, "r_thigh": 0.9, "l_shin": 0.45, "r_shin": 0.45}
BESIDE = {"head": ("neck", "head", "l_upper_arm", "r_upper_arm"), "neck": ("head", "chest"), "chest": ("l_upper_arm", "r_upper_arm", "abdomen", "neck"),
          "abdomen": ("chest", "l_forearm", "r_forearm", "pelvis"), "l_upper_arm": ("chest", "l_forearm"), "r_upper_arm": ("chest", "r_forearm"),
          "l_forearm": ("l_upper_arm", "abdomen", "l_hand"), "r_forearm": ("r_upper_arm", "abdomen", "r_hand"), "l_hand": ("l_forearm", "l_thigh"),
          "r_hand": ("r_forearm", "r_thigh"), "pelvis": ("abdomen", "l_thigh", "r_thigh"), "l_thigh": ("pelvis", "l_shin", "r_thigh"),
          "r_thigh": ("pelvis", "r_shin", "l_thigh"), "l_shin": ("l_thigh", "l_foot"), "r_shin": ("r_thigh", "r_foot"),
          "l_foot": ("l_shin",), "r_foot": ("r_shin",), "back": ("l_upper_arm", "r_upper_arm", "buttocks"),
          "buttocks": ("back", "l_thigh", "r_thigh")}


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


# ================================================================== what they have in their hands, and how well they use it
def kind_of(inst):
    """What somebody has in their hand, as far as hitting anybody with it goes."""
    w = WG.spec(inst)
    if w is not None:
        A = WG.ARCH.get(w.get("a"), {})
        if A.get("kind") == "melee":
            return w["a"] if w["a"] in MEASURE else "club"
        return {"pistol": "gun_short", "pistol2": "gun_short", "heavy": "gun_heavy"}.get(A.get("hand"), "gun_long")
    if not inst:
        return "fists"
    d = I.get(inst.get("k"))
    return "tool" if d and (d.get("weapon") or d.get("cat") in ("tool", "weapon")) else "fists"


def measure(kind, bulk=0.0):
    a, b, c = MEASURE.get(kind, MEASURE["club"])
    return a + bulk, b + bulk, c + bulk


def bulk_of(ctx, tid):
    """How much further off something as big as a horse is struck from than a person."""
    cr = getattr(getattr(ctx, "s", None), "creatures", None)
    c = cr.get(tid) if cr is not None and tid else None
    if c is None or not hasattr(c, "species"):
        return 0.0
    h = float(getattr(c, "h", 0.6) or 0.6) * float(getattr(c, "size", 1.0) or 1.0)
    return clamp((h - 0.7) * 0.55, 0.0, 1.1)


def art_of(n, kind, inst=None, ctx=None):
    """0..1: how much of a fighter they are with it: practice, trade, build, and the state they are in."""
    sk = n.skills or {}
    s = max(sk.get("unarmed", 0.1), sk.get("melee", 0.1) * 0.6) if kind == "fists" else max(sk.get("melee", 0.1), sk.get("knife", 0.0) if kind == "knife" else 0.0)
    a = 0.06 + s * 0.6 + n.stats.get("agility", 0.5) * 0.16 + GP.lean(n, "martial", "disciplined") * 0.12
    if n.profession in GP.UNIFORM:
        a += 0.16
    if inst is not None and WG.spec(inst) is not None and kind[:3] != "gun":
        a *= 0.6 + 0.4 * WM.competence(n, inst, ctx=ctx)
    b = n.body
    a *= 1.0 - 0.35 * b.pain - 0.3 * b._effect("winded") - 0.35 * b._effect("concussion") - min(0.4, b.bac * 1.8)
    if n.age < 14:
        a *= 0.5
    elif n.age > 64:
        a *= 0.75
    return clamp(a, 0.02, 1.0)


# ================================================================== one fight, from their side of it
class Bout:
    __slots__ = ("press", "wait", "side", "side_t", "wind", "due", "secs", "part", "feint", "kind", "direct", "direct_t", "open", "lost", "still", "mercy", "words",
                 "near_t", "slip", "n", "how", "last", "gone", "far", "far_t", "known", "blood", "only",
                 "run", "ran", "keep", "look_t", "eyes", "soft", "soft_k", "stride", "will", "took", "gave")

    def __init__(self, n, now):
        T = lambda *k: GP.lean(n, *k)
        em = n.mind.emotions
        self.press = clamp(0.44 + T("aggressive", "rough", "menacing") * 0.28 + T("impulsive") * 0.14 + em.get("anger", 0.0) * 0.28
                           - T("cautious", "anxious", "shy", "gentle") * 0.24 - em.get("fear", 0.0) * 0.3 + random.uniform(-0.12, 0.12), 0.05, 1.0)
        self.wait = random.uniform(0.0, 0.5) * (1.1 - self.press)       # what is left of making up their mind
        self.side, self.side_t = random.choice((-1.0, 1.0)), random.uniform(0.7, 2.2)
        self.wind, self.due, self.secs, self.part, self.feint, self.kind, self.how = False, 0.0, 0.0, None, 0.0, "fists", None
        self.direct, self.direct_t = False, 0.0                          # nothing between them but air?
        self.open = 0.0                                                   # (until when the other has left themselves open)
        self.lost, self.still, self.near_t, self.gone = 0.0, 0.0, 0.0, 0.0
        self.mercy = None                                                 # what they do about somebody who is down
        self.words, self.last = now + random.uniform(1.5, 5.0), None
        self.slip = None                                                  # stepping out of a blow: (from, until, x, z)
        self.n = 0
        self.only = None                                                  # over a fence, up at a ledge: all that they can get at of them (outofreach.py)
        self.run, self.ran, self.keep = 0.0, 0.0, None                    # after somebody who runs: how long, how long altogether, how long they keep at it (chase.py)
        self.look_t, self.eyes, self.soft, self.soft_k, self.stride = 0.0, False, None, None, 0.0
        self.will, self.took, self.gave = None, 0.0, 0.0                  # a brawl: how much of it they are good for; what they have had, and handed out
        self.far, self.far_t, self.known, self.blood = 3, now + 1.0, None, random.uniform(-0.12, 0.12)       # how far they go with this one (how_far)


def bout_of(n):
    return getattr(n, "bout", None)


# ================================================================== how far they go
def harm_of(inst):
    """What using this on somebody comes to: 0 nothing in the hand, 1 bruises and burns, 2 it cuts, 3 it is a gun."""
    w = WG.spec(inst)
    if w is not None:
        if WG.ARCH.get(w.get("a"), {}).get("kind") != "melee":
            return 3
        return 2 if w["a"] in ("knife", "sword", "machete", "axe", "spear") else 1
    if not inst:
        return 0
    wd = (I.get(inst.get("k")) or {}).get("weapon") or {}
    if wd.get("type") in ("firearm", "bullet", "energy", "plasma") or wd.get("ammo") or wd.get("skill") in ("bow", "firearms", "guns"):
        return 3
    return 2 if wd.get("type") in ("cut", "pierce", "stab", "slash", "chop") else 1


def _known(n, tid):
    """What they know this one to have done (3 killed somebody, 2 robbed or carried somebody off, 1 hurt somebody of theirs)."""
    worst = 0
    for m in n.mind.mem.items:
        if m.get("who") != tid:
            continue
        tags = m.get("tags") or ()
        if "murder" in tags:
            return 3
        if "kidnapping" in tags or "robbery" in tags:
            worst = 2
        elif "assault" in tags and worst < 1 and m.get("about"):
            r = n.mind.rel.get(m["about"]) or {}
            if r.get("kin") or r.get("like", 0.0) > 0.5:
                worst = 1
    return worst


def how_far(mgr, n, tid, b=None):
    """How far somebody goes with somebody else: 0 their fists, 1 a club or a prod, 2 a blade, 3 whatever they have.  One step
    further than what the other has in their hand; all the way for their life, or with a killer; and further than that when
    their temper is what it is, or gone.  (Guards have their own rules, ai/law.py; nobody holds back with a wolf.)"""
    v = mgr.active.get(tid)
    if n.d.get("species") or n.profession in GP.UNIFORM or (v is None and tid != mgr.s.player.id) or (v is not None and v.d.get("species")):
        return 3
    T = lambda *k: GP.lean(n, *k)
    em, body = n.mind.emotions, n.body
    mild = T("kind", "gentle", "empathetic")
    known = b.known if b is not None else None
    if known is None:
        known = _known(n, tid)
        if b is not None:
            b.known = known
    h = GP._state(mgr).get(tid)
    has = harm_of(h.inst) if h is not None and h.out else 0
    far = known if known >= 2 else 0
    if has:
        far = max(far, has + (0 if mild > 0.6 and em.get("fear", 0.0) < 0.5 else 1))
    hp = body.health()
    if hp < (0.55 if mild > 0.6 else 0.68) and mgr.now() - getattr(n, "struck_t", -1e9) < 25.0:
        far = 3                                                   # (it is their life now)
    hot = (T("aggressive", "menacing", "rough") * 0.5 + (n.values.get("violence", 0.2) - 0.2) * 0.9 + T("impulsive") * 0.2 - mild * 0.35
           - T("lawful", "disciplined", "calm") * 0.25 - (n.stats.get("self_control", 0.5) - 0.5) * 0.4 + em.get("anger", 0.0) * 0.6
           + min(0.5, body.bac * 2.0) + (0.2 if known == 1 else 0.0) + (b.blood if b is not None else 0.0))
    return min(3, far + (hot > 0.38) + (hot > 0.68) + (hot > 1.0))


def takes_out(mgr, n, tid, dist, far):
    """What they would fight this one with, going that far: (slot, instance), or (None, None) for bare hands."""
    i, inst = WM.best_weapon(n, dist, mgr, upto=far)
    if inst is None and 0 < far < 3:
        h = GP._state(mgr).get(tid)
        if h is not None and h.out and harm_of(h.inst):
            return WM.best_weapon(n, dist, mgr)                    # (nothing of the kind on them, and the other one is armed: what there is)
    return i, inst


def goes_further(act, n, ctx, now, d):
    """In the middle of it: is it still what it was a moment ago?  It has gone further, and out comes what they had left where it was."""
    b = act.bout
    if now < b.far_t or b.wind or getattr(n, "wdrawn", False) and harm_of(ctx._held_inst(n)) >= 3:
        return False
    b.far_t = now + random.uniform(0.5, 0.9)
    far = how_far(ctx, n, act.target, b)
    if far <= b.far:
        return False
    b.far = far
    i, inst = takes_out(ctx, n, act.target, d, far)
    if inst is None or harm_of(inst) <= harm_of(ctx._held_inst(n)):
        return False
    ctx.draw_weapon(n, d, upto=far, foe=act.target)
    act.cool, b.wait = max(act.cool, 0.7), max(b.wait, 0.2)
    words(ctx, n, "more", now, b, sure=0.9)
    return True


def _face(n, dx, dz, k=1.0):
    GP._turn(n, math.atan2(-dx, -dz), k)


def _go(n, ctx, vx, vz, climb=False):
    """A step that way without turning round: not off an edge, not into a wall; up a block only when they mean to get at somebody.
    (The moving itself is sim/npcs.py's, which halves what it is given first.)"""
    sp = math.hypot(vx, vz)
    if sp < 0.06:
        n.vel[0] = n.vel[2] = 0.0
        return False
    ux, uz = vx / sp, vz / sp
    x, z, y = n.pos[0] + ux * 0.6, n.pos[2] + uz * 0.6, int(math.floor(n.pos[1] + 0.05))
    cx, cz = int(math.floor(x)), int(math.floor(z))
    for dy in (0, -1, 1):
        ok = nav.node_ok(ctx.world, cx, y + dy, cz)
        if not ok or ok[1] < nav.DUCK_H:
            continue
        rise = ok[0] - n.pos[1]
        if -1.05 < rise < 0.62 or (climb and -3.0 < rise < 1.05):
            if rise >= 0.62 and n.on_ground:
                n.vel[1] = nav.hop_v(1.05)
            n.vel[0], n.vel[2] = vx * 2.0, vz * 2.0
            return True
    n.vel[0] = n.vel[2] = 0.0
    return False


def _in(n, ctx, b, ux, uz, k):
    """In with a blow: right up to the fence they are striking over, if that is how it is."""
    if not _go(n, ctx, ux * k, uz * k, climb=True) and b.only:
        from . import outofreach as OOR
        OOR.up_to(n, ctx, ux, uz, k)


def _reeling(ctx, tid, now):
    """In no state to do anything about it: reeling from the last one, on the ground, out cold."""
    v = ctx.active.get(tid) if hasattr(ctx, "active") else None
    if v is None:
        c = _beast(ctx, tid)
        return c is not None and (now < getattr(c, "reel_until", 0.0) or c.body.unconscious)
    return now < getattr(v, "reel_until", 0.0) or v.d.get("kd") is not None or v.body.unconscious


def _beast(ctx, tid):
    """The animal of this id, if it is one."""
    cr = getattr(getattr(ctx, "s", None), "creatures", None)
    c = cr.get(tid) if cr is not None and isinstance(tid, str) else None
    return c if c is not None and hasattr(c, "species") else None


def is_down(ctx, tid):
    """0 on their feet, 1 knocked down, 2 out cold."""
    if tid == ctx.s.player.id:
        return 2 if ctx.s.player.body.unconscious else 0
    v = ctx.active.get(tid)
    if v is None:
        return 0
    return 2 if v.body.unconscious else 1 if v.d.get("kd") is not None else 0


def _mercy(n, ctx, tid, b, helpless=False):
    """Somebody they are fighting is on the ground: do they let them be ('spare'), stand over them ('over'), or go on ('on')?
    A kick at somebody who is down is a matter of what sort of person this is.  A blade, a bullet, or anything at all for
    somebody who lies there senseless (helpless) is a killing: that takes hatred or fury besides, and most never do it."""
    k = 1 if helpless else 0
    if b.mercy is None:
        b.mercy = [None, None]
    if b.mercy[k] is None:
        T = lambda *q: GP.lean(n, *q)
        hate, anger = max(0.0, -(n.mind.rel.get(tid) or {}).get("like", 0.0)), n.mind.emotions.get("anger", 0.0)
        soft = T("kind", "gentle", "empathetic") * 0.5 + T("disciplined", "calm") * 0.2 + n.mind.emotions.get("fear", 0.0) * 0.1 + random.uniform(-0.2, 0.2) \
            + (0.4 if n.profession in GP.UNIFORM else 0.0)
        hard = T("aggressive") * 0.45 + T("menacing") * 0.5 + anger * 0.35 + hate * 0.45 - soft
        on = hard > 0.85 if not helpless else T("aggressive") * 0.3 + T("menacing") * 0.35 + anger * 0.5 + hate * 0.6 - soft > 1.25
        if tid not in getattr(ctx, "active", {}) and tid != ctx.s.player.id:
            on = True                                        # (an animal that came at them)
        b.mercy[k] = "on" if on else "over" if hard > 0.12 else "spare"
    return b.mercy[k]


def downed(act, n, ctx, dt, now, d, ux, uz, goal, gun=False):
    """The one they are fighting is on the ground.  None: it makes no difference to them; "run": stood over, or covered from
    where they are; "done": that is enough."""
    b = act.bout
    fallen = is_down(ctx, act.target)
    if not fallen:
        b.still = 0.0
        return None
    m = _mercy(n, ctx, act.target, b, fallen == 2 or gun or harm_of(ctx._held_inst(n)) >= 2)
    if m == "on":
        return None
    b.still += dt
    if (fallen == 2 and b.still > (1.6 if gun else 0.5)) or (m == "spare" and b.still > (2.4 if gun else 1.2)):
        finished(ctx, n, act.target, fallen)
        return "done"
    if b.still > 0.5:
        words(ctx, n, "over", now, b, sure=0.6)
    act.mover = act.search = None
    n.anim = "aim" if gun else "fight_stance"
    _face(n, ux, uz, dt * 9)
    k = clamp((d - goal) * 2.5, -1.2, 1.0 if gun else 1.4)
    _go(n, ctx, ux * k, uz * k) if abs(d - goal) > 0.15 else _go(n, ctx, 0.0, 0.0)
    return "run"


def crowded(mgr, tid, by, now):
    """Two others already drawing back at the same one: they would only be in each other's way."""
    L = (getattr(mgr, "winds", None) or {}).get(tid)
    return L is not None and sum(1 for a, due in L.items() if a != by and due > now - 0.15) >= 2


def _apart(n, ctx, tid, tp):
    """Which way round to go, with others of their own side at the same one: away from whoever stands nearest beside them."""
    a0, best = math.atan2(n.pos[2] - tp[2], n.pos[0] - tp[0]), None
    for oid, br in ctx.brains.items():
        c = br.current
        if oid == n.id or c is None or c.name != "fight" or getattr(c, "target", None) != tid:
            continue
        o = ctx.active.get(oid)
        if o is None or math.dist(o.pos, tp) > 5.0:
            continue
        d = (math.atan2(o.pos[2] - tp[2], o.pos[0] - tp[0]) - a0 + math.pi) % math.tau - math.pi
        if best is None or abs(d) < abs(best):
            best = d
    return None if best is None or abs(best) > 1.7 else (-1.0 if best > 0 else 1.0)


def _way(act, n, ctx, tp, dt, b):
    """(how far, how much higher, the way there, how fast the other is going from them), and whether only air lies between."""
    dx, dz = tp[0] - n.pos[0], tp[2] - n.pos[2]
    d, dy = math.hypot(dx, dz), tp[1] - n.pos[1]
    ux, uz = (dx / d, dz / d) if d > 1e-3 else (-math.sin(n.yaw), -math.cos(n.yaw))
    b.direct_t -= dt
    if b.direct_t <= 0.0:
        b.direct_t = 0.3
        b.direct = d < 5.0 and abs(dy) < 1.25 and (d < 0.9 or nav.segment_clear(ctx.world, (n.pos[0], n.pos[1] + 1.05, n.pos[2]), (tp[0], tp[1] + 1.05, tp[2])))
    # (somebody running has to be run down)
    v = ctx.active.get(act.target)
    vel = v.vel if v is not None else ctx.s.player.vel if act.target == ctx.s.player.id else getattr(_beast(ctx, act.target), "vel", None)
    away = clamp(vel[0] * ux + vel[2] * uz, -1.0, 5.0) if vel is not None else 0.0
    return d, dy, ux, uz, away, v


def _busy(act, n, ctx, b, dt, now, d, ux, uz, away, v, best):
    """Stepping out of the way of a blow, or in behind one of their own: True while they are."""
    if b.slip is not None:
        if now < b.slip[1]:
            n.anim = "fight_stance"
            _face(n, ux, uz, dt * 10)
            if now >= b.slip[0]:
                _go(n, ctx, b.slip[2], b.slip[3])
            else:
                n.vel[0] = n.vel[2] = 0.0
            act.mover = act.search = None
            return True
        b.slip = None
    if not b.wind:
        return False
    # a blow on its way: the step in behind it, the last of it where it is going
    left = b.due - now
    act.mover = act.search = None
    n.anim = "fight_stance"
    if getattr(n, "struck_t", -1e9) > b.due - b.secs and now < getattr(n, "reel_until", 0.0) + 0.1:
        wind_off(ctx, n)
        return True
    _face(n, ux, uz, dt * (11.0 if left > 0.14 else 4.0))
    if b.feint and left < b.feint:
        # it was never coming; the one after it is
        wind_off(ctx, n)
        act.cool, b.wait = 0.0, random.uniform(0.02, 0.16)
        if v is not None and getattr(v, "brace", None) and v.brace["by"] == n.id:
            v.brace = None                                # (what they did about it, they did for nothing)
        return True
    k = clamp((d - best) / max(left, 0.1) + max(0.0, away), -1.4, max(3.3, min(n.walk_speed() * 2.3, away + 3.0)))
    if abs(d - best) > 0.06:
        _in(n, ctx, b, ux, uz, k)
    else:
        n.vel[0] = n.vel[2] = 0.0
    if left <= 0.0:
        b.wind, b.n = False, b.n + 1
        if away > 1.6:
            b.stride = now + random.uniform(0.55, 0.95)                # (struck out in the middle of running: that costs them a stride or two)
        act.cool = max(0.12, ctx.attack(n, act.target, aim={"part": b.part, "near": True, "only": b.only} if b.part else None, how=b.how) - b.secs)
        b.wait = _hesitate(b)
    return True


def _strike(act, n, ctx, b, kind, inst, how, secs, now, d, ux, uz, best, art):
    """Drawn back for it, the step in begun."""
    b.kind, b.how, b.secs = kind, how, secs
    b.part = aim_for(n, ctx, act.target, how or kind, art, b)
    b.due, b.wind = now + b.secs, True
    wind_up(ctx, n, act.target, kind, inst, b, art, now)
    k = clamp((d - best) / b.secs, -1.2, 3.2)
    _in(n, ctx, b, ux, uz, k)


def step(act, n, ctx, dt, tp, now, reloading=False):
    """What somebody with nothing to shoot does this moment about somebody else.  "run": this; "path": they are further off, or round
    a corner - get there first; "done": it is over."""
    b = act.bout
    inst = ctx._held_inst(n)
    kind = kind_of(inst)
    best, far, close = measure(kind, act.bulk)
    d, dy, ux, uz, away, v = _way(act, n, ctx, tp, dt, b)
    quick = n.walk_speed() * 2.3
    if _busy(act, n, ctx, b, dt, now, d, ux, uz, away, v, best):
        return "run"
    # ---- this is where they were; they are not here any more
    if not getattr(act, "sure", True) and act.oor is None and (d < 1.3 or d < 3.0 and act.mover is None and act.search is None or b.gone > 0.0):
        r = looks_round(act, n, ctx, dt, now)
        return r
    b.only = None
    if d > far + 1.4 or not b.direct or not getattr(act, "sure", True):
        if getattr(act, "sure", True) and d <= far + 1.4 and (d <= far + 0.6 or act.oor_n or act.mover is None and act.search is None):
            from . import outofreach as OOR
            b.only, q = OOR.within(act, n, ctx, kind, best, far, tp, d, dy, now)
        if not b.only:
            b.near_t = 0.0
            return "path"
        best, far, close = q, max(0.6, q + 0.16), min(close, q - 0.1)          # (from there, and nowhere else)
    act.mover = act.search = None
    b.near_t += dt
    b.gone = 0.0
    n.anim = "fight_stance"
    _face(n, ux, uz, dt * 9)
    # ---- somebody down
    r = downed(act, n, ctx, dt, now, d, ux, uz, far + 0.15)
    if r is not None:
        return r
    fallen = is_down(ctx, act.target)
    # ---- is this the moment?
    opening = now < b.open or _reeling(ctx, act.target, now)
    if act.cool <= 0.0:
        b.wait -= dt * (6.0 if opening else 1.0)
    br = getattr(n, "brace", None)
    busy = br is not None and now < br["till"] - 0.12          # (their hands full of the blow that is coming at them)
    ready = act.cool <= 0.0 and not reloading and b.wait <= 0.0 and not busy and not crowded(ctx, act.target, n.id, now)
    if ready and kind == "shockstick" and WM.rounds(inst) <= 0 and WM.ammo_for(n, inst) > 0:
        act.cool = ctx.attack(n, act.target)                 # (its battery is flat: that first)
        return "run"
    # (how fast the other gets away from them: somebody they are keeping up with does not get away at all)
    gain = max(0.0, away - max(0.0, n.vel[0] * ux + n.vel[2] * uz)) if away > 0.0 else away
    if ready and d <= far + 0.12 + clamp(gain * -0.3, -0.5, 0.3) and (abs(dy) < 1.25 or b.only):
        art, how = art_of(n, kind, inst, ctx), None
        # (too near for the thing: the other off them first - with a boot)
        if d < close and kind in ("spear", "axe", "sword", "gun_long", "whip") and n.age >= 13 and not b.only and random.random() < 0.7:
            how = "kick"
        secs = wind_secs(n, kind if how is None else "fists", inst, art) * (0.85 if opening else 1.0)
        b.feint = secs * 0.42 if not opening and how is None and not fallen and b.last != "feint" and random.random() < (art - 0.35) * 0.45 else 0.0
        b.last = "feint" if b.feint else "blow"
        _strike(act, n, ctx, b, kind, inst, how, secs, now, d, ux, uz, best, art)
        return "run"
    # ---- not yet: the distance kept, and round one another
    b.side_t -= dt
    if b.side_t <= 0.0:
        b.side_t = random.uniform(0.8, 2.6)
        b.side = _apart(n, ctx, act.target, tp) or (b.side if random.random() < 0.45 else -b.side)
    armed_foe = _reach_of(ctx, act.target)
    if ready or (act.cool <= 0.0 and b.press > 0.7):
        goal = best + 0.12                                    # in
    else:
        goal = max(far, min(armed_foe, 2.3)) + 0.22 + (1.0 - b.press) * 0.45 + (0.9 if reloading else 0.0)       # out of the other's reach, or near it
        if b.only:
            goal = min(goal, far + 0.5 + (0.9 if reloading else 0.0))
        elif kind == "whip":
            goal = max(goal, best + 0.2)
    r = clamp((d - goal) * 3.2 + max(0.0, away), -1.9 if d < goal - 0.5 else -1.1, max(2.2, min(quick, away + 1.6)))
    if abs(d - goal) < 0.12 and away < 0.4:
        r = 0.0
    if now < b.stride:
        r = min(r, quick * 0.45)
    if away > 1.4 and r > 2.2:
        n.anim = "run"
    b.side = b.side or random.choice((-1.0, 1.0))
    s = b.side * (0.35 + 0.35 * b.press) * (0.35 if ready else 1.0) * (0.0 if away > 1.5 else 0.25 if b.only else 1.0)
    if b.only and r > 0.0 and not _go(n, ctx, ux * r, uz * r):
        from . import outofreach as OOR
        OOR.up_to(n, ctx, ux, uz, r)
    elif not _go(n, ctx, ux * r - uz * s, uz * r + ux * s, climb=ready):
        b.side = -b.side
        if (ready or r < 0) and not _go(n, ctx, ux * r - uz * s * -1.0, uz * r + ux * s * -1.0) and r < 0:
            q = b.side * max(1.2, -r)                         # (a wall at their back: out along it, one way or the other)
            _go(n, ctx, -uz * q, ux * q) or _go(n, ctx, uz * q, -ux * q)
    # (up on something, behind something: they cannot get at them from here)
    if ready and d > far + 0.12 and abs(n.vel[0]) + abs(n.vel[2]) < 0.1:
        b.lost += dt
        if b.lost > (0.5 if b.only else 1.5):
            b.lost = 0.0
            if b.only:
                from . import outofreach as OOR
                OOR.too_far(act, now)
            return "path"
    if now >= b.words and random.random() < dt * 0.35:
        words(ctx, n, "wait", now, b)
    elif act.cool > 1.0 and d > far + 0.3 and not reloading and hasattr(ctx, "hd_pause"):
        from . import handling as HD
        HD.taunts(ctx, n, now, min(1.6, act.cool))
    return "run"


def looks_round(act, n, ctx, dt, now):
    """They are where the other was last seen, and nobody is here: this way, that way - and then it is over."""
    b = act.bout
    act.mover = act.search = None
    n.vel[0] = n.vel[2] = 0.0
    n.anim, n.look = "fight_stance", None
    if b.gone == 0.0:
        b.wait = n.yaw                                            # (which way they came in)
    b.gone += dt
    GP._turn(n, b.wait + b.side * (1.2 if b.gone < 1.3 else -1.3), dt * 4.0)
    if b.gone > 2.8:
        words(ctx, n, "lost", now, b, sure=0.7)
        return "done"
    return "run"


# ================================================================== somebody with a gun, and the other one too close to it
def at_the_muzzle(act, n, ctx, dt, tp, now, reloading, visible):
    """The other is right on top of a gun: a boot, a shove, the stock in the face - and room again.  Or it is empty, and they get
    behind something to load it.  True while that is what they are doing."""
    b = act.bout
    d, dy, ux, uz, away, v = _way(act, n, ctx, tp, dt, b)
    if _busy(act, n, ctx, b, dt, now, d, ux, uz, away, v, 0.95 + act.bulk):
        act.aim = 0.0
        return True
    inst = ctx._held_inst(n)
    kind = kind_of(inst)
    if kind[:3] != "gun":
        return False
    if d < 1.35 + act.bulk and b.direct and abs(dy) < 1.1 and n.age >= 13 and not is_down(ctx, act.target):
        art = art_of(n, "fists", None, ctx)
        act.cool = max(act.cool, -0.2)
        if act.cool <= 0.12 and random.random() < dt * (2.2 + 3.0 * art + 1.5 * b.press):
            r = random.random()
            if reloading or r < 0.3:
                how = "kick" if random.random() < 0.6 or kind == "gun_heavy" else "shove"
            else:
                how = {"gun_long": "butt", "gun_heavy": "ram"}.get(kind, "maul" if r < 0.75 else "shove")
            act.mover = act.search = None
            b.feint = 0.0
            _strike(act, n, ctx, b, kind, inst, how, wind_secs(n, "fists" if how in ("kick", "shove") else kind, None, art), now, d, ux, uz, 0.95 + act.bulk, art)
            act.aim = 0.0
            return True
    # ---- empty, and out in the open
    cov = getattr(act, "cov", None)
    if not reloading:
        act.cov = None
        return False
    if cov is None:
        act.cov = cov = ("no", None)
        left = float(getattr(n, "reload_until", now)) - now
        if left > 1.1 and visible and d > 3.0 and n.age >= 14 and random.random() < 0.25 + art_of(n, "gun_long", None, ctx) * 0.7 + n.mind.emotions.get("fear", 0.0) * 0.5:
            c, hid = GP.cover_from(ctx, n, tp, 2.0, 6.5)
            if c is not None and hid and act.go(n, ctx, c, near=0.5, run=True, max_nodes=500):
                act.cov = cov = ("go", c)
                if random.random() < 0.35:
                    words(ctx, n, "load", now, b, sure=0.8)
    if cov[0] == "go":
        r = act.move(n, ctx, dt)
        n.anim = "reload"
        n.look = ("ent", act.target)
        if r in ("arrived", "stuck") or act.mover is None and act.search is None:
            act.cov = ("there", cov[1])
            n.vel[0] = n.vel[2] = 0.0
        return True
    if cov[0] == "there":
        # behind it, down, until it is done
        n.crouch, n.anim = True, "reload"
        n.vel[0] = n.vel[2] = 0.0
        _face(n, ux, uz, dt * 6)
        act.mover = act.search = None
        return True
    return False


def gun_feet(act, n, ctx, dt, tp, d, now, reloading):
    """What their feet do while they shoot: back from somebody coming at them with a blade; a pace to one side and another now and
    then, for those who know not to stand still; down on one knee for a long shot."""
    b = act.bout
    dx, dz = (tp[0] - n.pos[0]) / max(d, 1e-3), (tp[2] - n.pos[2]) / max(d, 1e-3)
    foe = _reach_of(ctx, act.target)                          # (0: a gun, no telling)
    art = getattr(act, "gun_art", None)
    if art is None:
        inst = ctx._held_inst(n)
        art = act.gun_art = clamp(0.55 * WM.competence(n, inst, ctx=ctx) + GP.lean(n, "martial", "disciplined") * 0.25 + (0.25 if n.profession in GP.UNIFORM else 0.0))
    knee = False
    if foe > 0.0 and d < 4.6 and (art > 0.25 or n.mind.emotions.get("fear", 0.0) > 0.35):
        v = 1.5 if reloading or act.cool > 0.5 else 0.75
        if not _go(n, ctx, -dx * v, -dz * v):
            _go(n, ctx, -dz * b.side * v, dx * b.side * v)
    else:
        b.side_t -= dt
        if b.side_t <= 0.0:
            b.side_t = random.uniform(1.0, 2.6)
            b.side = random.choice((-1.0, 1.0)) if random.random() < 0.15 + art * 0.65 else 0.0
        if d > 13.0 and art > 0.5 and kind_of(ctx._held_inst(n)) == "gun_long" and not reloading:
            knee = getattr(act, "aim", 0.0) > 0.15
        elif b.side and d > 2.5:
            v = 0.7
            if not _go(n, ctx, -dz * b.side * v, dx * b.side * v):
                b.side = -b.side
    n.crouch = knee


def _hesitate(b):
    """How long before they go in again, once they could."""
    r = random.random()
    return r * r * (1.5 - 1.25 * b.press) + (0.0 if random.random() < b.press * 0.6 else random.uniform(0.05, 0.35))


def _reach_of(ctx, tid):
    """How far out whoever they are fighting can hurt them from, blade to skin (a gun: no telling - they keep what distance suits
    their own weapon)."""
    if tid == ctx.s.player.id:
        k = kind_of(ctx.s.player.held()) if getattr(ctx.s.player, "weapon_drawn", False) else "fists"
        return 0.0 if k[:3] == "gun" else MEASURE[k][1] + 0.35
    v = ctx.active.get(tid)
    if v is None:
        return 1.2
    k = kind_of(ctx._held_inst(v)) if getattr(v, "wdrawn", False) or not v.held else "fists"
    return 0.0 if k[:3] == "gun" else MEASURE[k][1]


def wind_secs(n, kind, inst, art):
    """How long they draw back for it: the weapon's weight, their practice, the state of them."""
    s = WIND.get(kind, 0.36) * (1.3 - 0.45 * art)
    st = WG.stats(inst) or {}
    w = WG.spec(inst)
    if w is not None and st.get("spd"):
        a, z = WG.ARCH[w["a"]].get("spd", (1.0, 1.0))
        s *= clamp((a + z) * 0.5 / float(st["spd"]), 0.78, 1.3)
    b = n.body
    s *= 1.0 + 0.3 * b.pain + 0.35 * b._effect("winded") + min(0.4, b.bac * 2.0)
    return clamp(s * random.uniform(0.9, 1.14), 0.18, 0.8)


def aim_for(n, ctx, tid, kind, art, b):
    """Where on them it is meant for: who strikes it, what with, how they stand, what they hold."""
    v = ctx.active.get(tid)
    p = ctx.s.player if tid == ctx.s.player.id else None
    if v is None and p is None:
        return None                                           # (an animal: wherever it can be got at)
    if kind == "kick":
        return random.choice(("abdomen", "abdomen", "pelvis", "l_thigh", "r_thigh", "l_shin", "r_shin"))
    if kind == "shove":
        return "chest"
    T = lambda *k: GP.lean(n, *k)
    w = dict(AIM)
    fury = clamp(n.mind.emotions.get("anger", 0.0) * 0.8 + T("aggressive", "menacing") * 0.5)
    mild = clamp(T("kind", "gentle", "empathetic") * 0.6 + (0.5 if n.profession in GP.UNIFORM else 0.0) - fury * 0.5)
    w["head"] *= 0.7 + fury * 1.5
    w["neck"] *= 0.3 + fury * 1.4 + (0.6 if kind in ("knife", "machete") else 0.0)
    if mild > 0.0:
        w["head"] *= 1.0 - 0.75 * mild
        w["neck"] *= 1.0 - 0.9 * mild
        for k in ("l_thigh", "r_thigh", "l_shin", "r_shin", "l_upper_arm", "r_upper_arm", "r_forearm"):
            w[k] *= 1.0 + 0.8 * mild
    if kind == "fists":
        w["head"] *= 2.6
        for k in ("l_thigh", "r_thigh", "l_shin", "r_shin", "l_forearm", "r_forearm", "l_hand", "r_hand"):
            w[k] *= 0.12
    elif kind == "knife":
        w["abdomen"] *= 1.8
        w["l_shin"] = w["r_shin"] = 0.05
    elif kind == "whip":
        for k in ("l_thigh", "r_thigh", "l_shin", "r_shin", "l_upper_arm", "r_upper_arm"):
            w[k] *= 1.3
    elif kind == "shockstick":
        w["head"] *= 0.35
        for k in ("l_upper_arm", "r_upper_arm", "l_thigh", "r_thigh", "neck"):
            w[k] *= 1.5
    # the hand that holds something: worth more than any other place, to somebody who can hit it
    if v is not None and v.held and getattr(v, "wdrawn", False):
        w["r_forearm"] *= 1.0 + 2.2 * art
        w["r_hand"] *= 1.0 + 3.0 * art
    if v is not None and (v.d.get("kd") is not None or v.body.unconscious):
        for k in ("l_shin", "r_shin", "l_hand", "r_hand"):
            w[k] *= 0.5
    h0 = float((n.phen or {}).get("height", 1.7))
    h1 = float((v.phen or {}).get("height", 1.7)) if v is not None else 1.78
    if h0 < h1 * 0.72:
        for k in ("head", "neck", "chest", "l_upper_arm", "r_upper_arm"):
            w[k] = 0.0                                       # (as high as they can reach)
    if b is not None and b.only:
        w = {k: x for k, x in w.items() if k in b.only and x > 0.0} or {k: 1.0 for k in b.only}          # (what shows)
    r = random.random() * sum(w.values())
    part = "chest"
    for k, x in w.items():
        r -= x
        if r <= 0.0:
            part = k
            break
    # from behind
    pos, yaw = (v.pos, v.yaw) if v is not None else (p.pos, p.yaw)
    dx, dz = n.pos[0] - pos[0], n.pos[2] - pos[2]
    if -math.sin(yaw) * dx - math.cos(yaw) * dz < -0.35 * math.hypot(dx, dz):
        part = {"chest": "back", "abdomen": "back", "pelvis": "buttocks"}.get(part, part)
    return part


# ================================================================== drawn back; and whoever it is meant for
def wind_up(mgr, n, tid, kind, inst, b, art, now):
    """It is drawn back: seen by whoever is looking, and by the one it is for."""
    w = WG.spec(inst)
    n.wact = None                                             # (whatever else they were doing with it)
    st = getattr(mgr, "winds", None)
    if st is None:
        st = mgr.winds = {}
    st.setdefault(tid, {})[n.id] = b.due
    if len(st) > 60:
        for k in [k for k, L in st.items() if all(x < now - 2.0 for x in L.values())]:
            del st[k]
    v = mgr.active.get(tid)
    br = brace(mgr, v, n.id, b.kind if b.how is None else "fists", b.secs, now, art) if v is not None else None
    m = {"t": "fx", "kind": "npc_wind", "by": n.id, "tid": tid, "w": w["id"] if w else None, "a": w["a"] if w else None,
         "dt": (WG.stats(inst) or {}).get("dt") if w else None, "part": b.part, "s": round(b.secs, 3)}
    if b.how:
        m["nm"] = b.how
    elif kind == "tool":
        m["nm"] = "swing"
    if br:
        m["df"] = br
    if w is not None and w["a"] == "shockstick" and WM.rounds(inst) <= 0:
        m["flat"] = True
    mgr.s.app.broadcast(m)


def wind_off(mgr, n):
    """Drawn back, and it does not come after all."""
    b = bout_of(n)
    if b is None or not b.wind:
        return
    b.wind = False
    for L in (getattr(mgr, "winds", None) or {}).values():
        L.pop(n.id, None)
    mgr.s.app.broadcast({"t": "fx", "kind": "npc_wind", "by": n.id, "s": 0})


def _sees(mgr, v, by):
    """Do they know where it is coming from, and is it in front of them?"""
    p = mgr.entity_pos(by)
    if p is None:
        return False
    dx, dz = p[0] - v.pos[0], p[2] - v.pos[2]
    d = math.hypot(dx, dz)
    if d > 0.3 and (-math.sin(v.yaw) * dx - math.cos(v.yaw) * dz) / d < -0.1:
        return False
    return v.combat == by or GP._aware(v, by) >= 0.35 or any(pc.get("id") == by for pc in (v.percepts or ()))


def brace(mgr, v, by, kind, secs, now, art=0.4):
    """A blow coming at somebody, in so many seconds: what they do about it - 'catch', 'slip', 'arms', 'cower', or None."""
    v.brace = None
    if not GP._can(v) or v.age < 5 or v.sitting or now < getattr(v, "reel_until", 0.0):
        return None
    if not _sees(mgr, v, by):
        return None
    agi, fear = v.stats.get("agility", 0.5), v.mind.emotions.get("fear", 0.0)
    b = v.body
    slow = 0.16 + 0.17 * (1.0 - agi) + 0.08 * fear + 0.14 * b.pain + 0.25 * b._effect("concussion") + min(0.4, b.bac * 2.0) + (0.08 if v.age > 64 else 0.0)
    if random.random() > clamp((secs - slow) / 0.16 + 0.55, 0.04, 0.97):
        return None                                            # too quick for them
    inst = mgr._held_inst(v) if getattr(v, "wdrawn", False) else None
    hk = kind_of(inst)
    mine = art_of(v, hk, inst, mgr)
    vb = bout_of(v)
    if vb is not None and vb.wind and random.random() < 0.3 + 0.45 * vb.press:
        return None                                            # (their own is on its way: let it come)
    reloading = getattr(v, "reload_until", None) is not None and now < v.reload_until
    c = CATCH.get(hk, 0.0) * CAUGHT.get(kind, 1.0) * (0.0 if reloading else 1.0)
    W = {"catch": (0.12 + 1.25 * (0.25 + 0.75 * mine)) * c if c > 0.03 else 0.0,
         "slip": (0.12 + 0.6 * agi + 0.25 * mine) * (1.0 if vb is not None else 0.35) * (0.6 if hk in ("gun_heavy", "axe") else 1.0),
         "arms": (0.55 + 0.35 * fear) * (1.0 if hk in CLOSE_GUARD else 0.12),
         "cower": max(0.0, fear - 0.5) * 2.2 * (1.0 if hk == "fists" else 0.35) * (1.3 if v.age < 14 else 1.0),
         "none": 0.2 + 0.3 * (1.0 - agi)}
    r = random.random() * sum(W.values())
    how = "none"
    for k, x in W.items():
        r -= x
        if r <= 0.0:
            how = k
            break
    if how == "none":
        return None
    if vb is not None and vb.wind:
        wind_off(mgr, v)                                       # (their own can wait)
    edge = 0.24 * (mine - art)
    p = {"catch": clamp(0.5 + 0.38 * mine + edge, 0.15, 0.88) * min(1.0, c + 0.12), "slip": clamp(0.3 + 0.42 * agi + 0.2 * mine + edge, 0.12, 0.8),
         "arms": clamp(0.6 + 0.25 * agi, 0.4, 0.9), "cower": 0.85}[how]
    if how == "slip" and vb is not None:
        _slip(mgr, v, vb, by, secs, now)
    v.brace = {"m": how, "by": by, "t": now, "till": now + secs + 0.3, "p": p, "hk": hk}
    return how


def _slip(mgr, v, vb, by, secs, now):
    """Back and to one side, just before it gets there."""
    p = mgr.entity_pos(by)
    dx, dz = v.pos[0] - p[0], v.pos[2] - p[2]
    d = math.hypot(dx, dz) or 1.0
    ux, uz, s = dx / d, dz / d, vb.side or random.choice((-1.0, 1.0))
    sp = 2.3 + 1.5 * v.stats.get("agility", 0.5)
    a, c = (0.8, 0.6) if random.random() < 0.65 else (0.3, 0.95)
    vb.slip = (now + max(0.0, secs * 0.55 - 0.02), now + secs + 0.14, (ux * a - uz * s * c) * sp, (uz * a + ux * s * c) * sp)


def guard(mgr, tid, by, kind, now, art=0.4):
    """How ready somebody is for a blow that is about to land (for ai/combat.py): {"catch" | "slip" | "arms": how good a chance it
    has, "blind": they never saw it}.  One that came without being drawn back - the player's, one of the Hollow's - they have what
    is left of its swing to do something about."""
    v = mgr.active.get(tid)
    if v is None or v.d.get("species") or not v.alive or v.body.unconscious or v.sleeping:
        return None
    g = getattr(v, "brace", None)
    if g is None or g["by"] != by or now > g["till"]:
        brace(mgr, v, by, kind, 0.24, now, art)
        g = getattr(v, "brace", None)
        if g is None:
            return {"blind": True} if not _sees(mgr, v, by) else None
    v.brace = None
    if g["m"] == "cower":
        return {"arms": g["p"], "low": True}
    w = getattr(v, "wp", None)
    return {g["m"]: g["p"] * (0.35 if w is not None and w[0] == "takeup" else 1.0)}             # (bent down after something: that is what it costs)


def stands_up_to(mgr, tid, beast):
    """Somebody who is fighting this very animal (and not running from it, or asleep): they see its jaws coming."""
    v = mgr.active.get(tid)
    if v is None or v.d.get("species"):
        return False
    c = _act(mgr, v)
    return c is not None and getattr(c, "target", None) == beast


def warded(rng, low=False):
    """What takes it instead, with the arms up: a forearm, a hand - of somebody folded up, the back of an arm, a shoulder."""
    side = rng.choice(("l_", "r_"))
    return side + (rng.choice(("forearm", "forearm", "upper_arm")) if low else rng.choice(("forearm", "forearm", "forearm", "hand", "upper_arm")))


def beside(part, rng):
    """It was meant for there, and went a little wide of it."""
    return rng.choice(BESIDE.get(part, ("chest", "abdomen")))


def gone(mgr, n, tid, kind, tp):
    """A blow of somebody's is there: is the one it was meant for?  ('short': out of its reach by now; 'wide': round to one side)"""
    dx, dz = tp[0] - n.pos[0], tp[2] - n.pos[2]
    d = math.hypot(dx, dz)
    far = {"kick": 1.3, "shove": 1.2, "butt": 1.35, "ram": 1.6, "maul": 1.4}.get(kind) or MEASURE.get(kind, MEASURE["club"])[1]
    b = bout_of(n)
    if d > far + bulk_of(mgr, tid) + 0.36 or abs(tp[1] - n.pos[1]) > 1.6 and not (b is not None and b.only):
        return "short"
    if d > 0.5 and (-math.sin(n.yaw) * dx - math.cos(n.yaw) * dz) / d < 0.72:
        return "wide"
    return None


def ring(mgr, tid, kind):
    """What it sounds like, caught on what the other holds: 'steel' or 'wood'."""
    v = mgr.active.get(tid)
    hk = kind_of(mgr._held_inst(v)) if v is not None else "club"
    return "steel" if hk in METAL and kind in METAL | {"axe", "spear"} or kind in METAL and hk == "axe" else "wood"


# ================================================================== what came of it
def after(mgr, aid, tid, kind, inst, res, now, art=0.4):
    """A blow landed, was caught, or went by: what it leaves the two of them.  Returns how much longer its owner needs before the
    next."""
    n, v = mgr.active.get(aid), mgr.active.get(tid)
    if n is not None and n.d.get("species"):
        n = None
    nb, vb = bout_of(n) if n is not None else None, bout_of(v) if v is not None else None
    why = res.get("why")
    more = 0.0
    if why == "parried" and v is not None:
        more = 0.3 + 0.2 * (1.0 - art)
        hi = mgr._held_inst(v)
        hk = kind_of(hi)
        if hi is not None and hi.get("d") is not None and WG.spec(hi) is not None:
            hi["d"] = max(1, int(hi["d"]) - 1)
        if vb is not None:
            vb.open, vb.wait = now + 0.7, 0.0
            cur = _act(mgr, v)
            if cur is not None:
                cur.cool = min(cur.cool, 0.06)
            words(mgr, v, "caught", now, vb)
        # a bare fist caught on an edge
        if kind == "fists" and hk in ("knife", "sword", "machete", "axe"):
            res["edge"] = True
        # a live prod against steel: down the blade and into the hand
        if kind == "shockstick" and WM.rounds(inst) > 0 and hk in METAL:
            res["thru"] = True
            inst["ld"] = WM.rounds(inst) - 1
    elif why in ("dodged", "missed", "wide", "short"):
        more = 0.1 + (0.3 if why == "dodged" else 0.2) * (1.0 - art)
        if vb is not None:
            vb.open = now + (0.75 if why == "dodged" else 0.5)
            vb.wait = min(vb.wait, 0.1)
            words(mgr, v, "slipped", now, vb)
        if nb is not None and why != "dodged":
            words(mgr, n, "whiff", now, nb, sure=0.12)
    elif res.get("hit"):
        if n is not None and inst is not None and WG.spec(inst) is not None and kind != "shockstick" and kind[:3] != "gun":
            WM.learn(n, inst, 0.5)
        if nb is not None:
            words(mgr, n, "hit", now, nb)
            nb.gave += 1.0
        if vb is not None:
            vb.took += 1.0 + 2.5 * float(res.get("sev", 0.0) or 0.0)
        if vb is not None:
            vb.press = clamp(vb.press + (0.05 if v.mind.emotions.get("anger", 0.0) > v.mind.emotions.get("fear", 0.0) else -0.06), 0.05, 1.0)
    return more


def _act(mgr, n):
    br = mgr.brains.get(n.id)
    c = br.current if br is not None else None
    return c if c is not None and c.name == "fight" else None


def finished(mgr, n, tid, fallen):
    """The other is down, and that is enough for them."""
    if getattr(n, "speech", None) is None or random.random() < 0.6:
        words(mgr, n, "out" if fallen == 2 else "spare", mgr.now(), bout_of(n), sure=0.85)
    n.combat = None if n.combat == tid else n.combat
    if GP.lean(n, "kind", "gentle", "empathetic") > 0.5 and hasattr(n.mind, "feel"):
        try:
            n.mind.feel("guilt", 0.25, tid, "I put %s on the ground" % (mgr.name_of(tid) or "somebody"), None, mgr.now())
        except Exception:
            pass


# ================================================================== what they say while they are at it
LINES = {
    "start": {"hot": ["You'll regret this!", "That's it!", "Come here!", "Enough!", "Right - you asked for it!", "Let's go, then!"],
              "cold": ["Have it your way.", "So be it.", "You were warned.", "Enough.", "This ends now."],
              "scared": ["Stay away from me!", "Get back! I'll hurt you, I swear!", "Don't make me do this!", "Leave me alone!"]},
    "more": {"hot": ["You asked for it!", "Right. No more playing!", "Now you've done it!", "Let's see how you like this!", "I've had enough of you!"],
             "cold": ["Enough of this.", "Look at it. Think about it.", "I didn't want to do this.", "Last chance."],
             "scared": ["I'll use it! I swear I'll use it!", "Get off me! Get OFF!", "Stay back! Look! Look what I've got!"]},
    "load": {"hot": ["Loading!", "Give me a second!", "Don't go anywhere!"], "cold": ["Loading.", "Moving - loading!"], "scared": ["I'm empty - I'm empty!", "Come on, come on..."]},
    "hit": {"hot": ["How's that?!", "Had enough?!", "There's more where that came from!", "Feel that?!", "That's for starters!"],
            "cold": ["Stop this. Now.", "I warned you.", "Again?", "Stay back."],
            "scared": ["Oh god - stay back!", "I don't want to do this!", "Just leave me alone!", "Why won't you stop?!"]},
    "whiff": {"hot": ["Stand still!", "Hold still, damn you!", "Get here!"], "cold": ["Quick, aren't you.", "Hm."], "scared": ["Get away!", "Get back!", "No, no -"]},
    "slipped": {"hot": ["Missed!", "Is that all?!", "Too slow!"], "cold": ["Too slow.", "Wide.", "Put it down before you hurt yourself."],
                "scared": ["Stop it!", "Are you insane?!", "You nearly -!"]},
    "caught": {"hot": ["Ha! Not today!", "You'll have to do better!", "Nice try!"], "cold": ["No.", "I saw that one.", "Predictable."], "scared": ["Ah -!", "Stop! Stop!", "Leave me be!"]},
    "wait": {"hot": ["Come on, then!", "What are you waiting for?!", "Come here!", "Try me!"], "cold": ["Walk away.", "Last chance. Walk away.", "You don't want this.", "Think about it."],
             "scared": ["Stay back! I mean it!", "Don't come any closer!", "Please, just go!", "Somebody help!"]},
    "lost": {"hot": ["Where are you?!", "Come out here!", "Coward!"], "cold": ["Gone.", "Where did they go..."], "scared": ["Where are they? Where did they go?", "Are they gone?"]},
    "over": {"hot": ["Stay down!", "Get up! Get up, I dare you!", "Not so tough now, are you?"], "cold": ["Stay down.", "Stay there. Don't get up.", "It's over. Stay down."],
             "scared": ["Stay down! Please, just stay down!", "Don't get up. Don't get up."]},
    "spare": {"hot": ["That's what you get.", "Next time I won't stop."], "cold": ["We're done here.", "That's enough."], "scared": ["Oh god. Are you - I'm sorry -", "You made me do that!"]},
    "out": {"hot": ["Sleep it off.", "Told you.", "Anyone else?"], "cold": ["Out cold. Good.", "They'll live. Probably.", "Somebody fetch a doctor."],
            "scared": ["Oh no. Are they breathing?", "Somebody help them!", "I didn't mean - oh god."]},
}


# ... and to an animal: nobody asks a hound why it won't stop
BEAST = {
    "start": {"hot": ["Come on then, you ugly thing!", "Get out of it! Go on!", "Not here, you don't!", "Right, you!"],
              "cold": ["Steady. Let it come.", "Easy... easy...", "Stay behind me, all of you.", "I've got it."],
              "scared": ["Get away! Get away from me!", "Go! Go on, get!", "Oh no. No, no, no.", "Somebody - there's a beast here!"]},
    "more": {"hot": ["Now you'll get it!", "Try this, then!"], "cold": ["As you like.", "This will be quicker."], "scared": ["Get back! I've got - look, get BACK!", "Get off me!"]},
    "load": {"hot": ["Loading!", "Keep it off me!"], "cold": ["Loading.", "Keep an eye on it."], "scared": ["Come on, come on...", "It's empty - it's empty!"]},
    "hit": {"hot": ["Get back!", "And stay back!", "Ha! Had enough?", "There!"], "cold": ["That's one.", "Down, you brute.", "Again."],
            "scared": ["Get off! Get off!", "Go away! Why won't it go away?!", "Get back! Please!", "Leave me alone!"]},
    "whiff": {"hot": ["Damn, it's quick!", "Hold still, you brute!", "Come here!"], "cold": ["Quick thing.", "Missed it."], "scared": ["No, no -", "Get back!", "Where - there!"]},
    "slipped": {"hot": ["Not me, you don't!", "Too slow!"], "cold": ["Close.", "Not this time."], "scared": ["It nearly had me!", "Keep it away from me!"]},
    "caught": {"hot": ["Off!", "Not today!"], "cold": ["No you don't.", "Off."], "scared": ["Get it off! Get it off!", "Ah - no!"]},
    "wait": {"hot": ["Come on! Come on, then!", "Well? Come here!", "Hah! HAH!"], "cold": ["Don't turn your back on it.", "It's working up to it.", "Slowly. Nobody run."],
             "scared": ["Stay. Stay there. Good...", "Don't come any closer!", "Somebody help!", "Shoo! Go on! Shoo!"]},
    "lost": {"hot": ["Where's it gone?!", "Come out of there!"], "cold": ["Gone.", "Keep your eyes open."], "scared": ["Where is it? Where did it go?", "Is it gone?"]},
    "over": {"hot": ["Stay down!"], "cold": ["It's not getting up."], "scared": ["Is it dead? Is it?"]},
    "spare": {"hot": ["And don't come back!"], "cold": ["That's enough. Let it go."], "scared": ["Go on. Just go.", "Is it going? It's going."]},
    "out": {"hot": ["Anything else?!", "That's that."], "cold": ["Done.", "Poor brute."], "scared": ["Is it dead?", "I got it. Oh god, I got it."]},
}


def words(mgr, n, what, now, b=None, sure=None, at=None):
    """Something said in the middle of it, by the state they are in - now and then, not at every blow.  at: to whom, if it is not
    whom they are fighting already."""
    if n is None or n.age < 6 or now < (b.words if b is not None else getattr(n, "gp_spoke", -1e9) + 4.0) and sure is None:
        return
    if now - getattr(n, "gp_spoke", -1e9) < 2.5 or random.random() > (sure if sure is not None else 0.4):
        return
    em = n.mind.emotions
    how = "scared" if em.get("fear", 0.0) > 0.5 else "cold" if n.profession in GP.UNIFORM or GP.lean(n, "calm", "disciplined", "serious") > 0.55 else "hot"
    if b is not None:
        b.words = now + random.uniform(5.0, 11.0)
    n.gp_spoke = now
    br = mgr.brains.get(n.id)
    tid = at if at is not None else getattr(br.current, "target", None) if br is not None and br.current is not None and br.current.name == "fight" else n.combat
    mgr.shout(n, random.choice((BEAST if isinstance(tid, str) and mgr.is_creature(tid) else LINES)[what][how]), "shout")
