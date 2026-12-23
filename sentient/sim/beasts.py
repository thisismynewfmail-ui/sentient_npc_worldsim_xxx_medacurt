"""An animal struck.  sim/struck.py land hands every blow on an animal to land() here; sim/wildlife.py asks held() before the
animal does anything of its own, and pace() is how fast it still goes; sim/creatures.py snapshots sends shown().

  * the moment a blow has it, by its weight: what throws a fox off its feet a cow shakes off.  A current locks every muscle for
    as long as it runs: a rat or a fox goes over on its side and kicks, a hound stands rigid and then leaps away, a cow jolts
    and walks on, faster - which is what a prod was made for.
  * what it makes of it: it loses heart with every blow (a current, fire and heat most of all, a lash, the bang of a gun; a fist
    hardly), and finds it again within the minute.  Cattle, sheep, horses - whatever is kept or does no harm - move off from
    whoever did it, driven, and those beside them shy; prodded once too often, what has horns turns round.  What hunts people
    breaks off when it has had enough, and for some minutes keeps well clear of that person as long as they have something in
    their hand - and comes on again if they put it away, or turn their back.  The dead feel nothing and come on.
  * how much of it an animal can take goes by its size, by where it is struck and with what (wound): one good shot has a deer, a
    pistol wants several for a boar, a club four or five for a hound, bare hands get nowhere - and what is hit badly enough runs, and
    bleeds, and drops further on.  A skeleton is stabbed for nothing and comes apart under a club; the risen are best struck on the head.
  * what lasts: lame in the leg that was hurt, slower the worse it is hurt, and the marks where it was struck.
  * between two bites it does not stand in the middle of whoever it bites: back a pace, round them, and in again.

Nothing here draws from the world's own random streams.
"""
import math
import random

from ..core.rng import clamp
from ..life import wounds as WD
from ..world import fauna as FA

# how long a blow has an animal of a hound's weight (s: at the least, and more by how hard), how far it drives it back (m)
REEL = {"shock": (0.6, 1.0, 0.3), "neural": (0.6, 1.0, 0.05), "whip": (0.15, 0.3, 0.35), "blunt": (0.25, 0.8, 0.8), "fist": (0.15, 0.5, 0.7),
        "cut": (0.2, 0.4, 0.3), "chop": (0.35, 0.7, 0.5), "pierce": (0.25, 0.5, 0.4), "bullet_lo": (0.2, 0.5, 0.3), "firearm": (0.25, 0.6, 0.4),
        "bullet_hi": (0.4, 0.9, 0.7), "kinetic": (0.6, 1.1, 1.1), "pellet": (0.45, 0.9, 1.1), "plasma": (0.35, 0.7, 0.5), "burn": (0.3, 0.6, 0.2),
        "cryo": (0.4, 0.5, 0.1), "toxin": (0.3, 0.5, 0.1), "bite": (0.2, 0.3, 0.2)}
# how much heart it takes out of it
DAUNT = {"shock": 1.0, "neural": 0.8, "burn": 0.9, "plasma": 0.9, "whip": 0.6, "bullet_lo": 0.4, "firearm": 0.5, "bullet_hi": 0.65, "pellet": 0.7,
         "kinetic": 0.8, "blunt": 0.35, "fist": 0.15, "chop": 0.45, "cut": 0.35, "pierce": 0.4, "cryo": 0.5, "toxin": 0.5}
# ... and how much of it each kind has
HEART = {"never": 0.0, "defend": 1.0, "territorial": 1.5, "predator": 1.2, "hostile": 1.7}
HEART_TAU = 30.0             # it finds it again in about this long (s)
# what a weapon's harm counts for, by where it lands and by what it is; what a body stands of it, by the measure hunting animals have
# for each other (world/fauna.py kill_wounds), so many times over; from how much of that on it bleeds to death
VITAL = {"head": 1.5, "neck": 1.4, "chest": 1.25, "back": 1.05, "abdomen": 1.0, "pelvis": 0.8, "buttocks": 0.6, "upper_arm": 0.6, "thigh": 0.55,
         "shin": 0.4, "forearm": 0.35, "hand": 0.25, "foot": 0.25}
WOUND = {"shock": 0.3, "neural": 0.4, "fist": 0.5, "whip": 0.4, "blunt": 0.7, "cryo": 0.8, "toxin": 0.8}
DEAD_WOUND = {"shock": 0.2, "neural": 0.0, "fist": 0.4, "whip": 0.3, "blunt": 0.8, "pierce": 0.45, "bullet_lo": 0.5, "firearm": 0.5, "bullet_hi": 0.7,
              "burn": 1.4, "plasma": 1.2, "toxin": 0.0, "cryo": 0.6}
BONES = {"blunt": 1.4, "chop": 1.1, "cut": 0.6, "pierce": 0.2, "bullet_lo": 0.3, "firearm": 0.3, "bullet_hi": 0.5, "burn": 0.4, "plasma": 0.7}
STANDS, MORTAL = 1.55, 0.7
PUSH_TAU = 0.14
LEGS = (("l_upper_arm", "l_forearm", "l_hand"), ("r_upper_arm", "r_forearm", "r_hand"), ("l_thigh", "l_shin", "l_foot"), ("r_thigh", "r_shin", "r_foot"))
FELLED = ("shock", "blunt", "chop", "bullet_hi", "kinetic", "pellet", "plasma")       # (what can take the legs from under it)
STOCK = ("cow", "sheep", "pig", "goat", "horse", "yak", "camel", "chicken", "mountain_goat")          # used to being driven


def light(c):
    """How easily it is thrown about: 1 a hound, .4 a cow, over 2 a rat."""
    return clamp((max(0.1, c.spec["mass"] * c.size) / 45.0) ** -0.38, 0.35, 2.4)


def dead_thing(c):
    return c.temper == "undead"


def feels(c):
    """Whether anything can be made of its hurts at all: an insect's, a fish's are nobody's guess."""
    return not dead_thing(c) and c.model not in ("fish",)


def limit(c):
    """How much of people's weapons it can take."""
    return FA.kill_wounds(c.species, c.size) * STANDS


def vigour(c):
    """0..1: how well it still is: its body, and what weapons have done to it."""
    b = c.body.health()
    return b if c.harm <= 0.0 or not c.body.alive else min(b, max(0.02, 1.0 - 0.95 * c.harm / limit(c)))


def wound(c, res):
    """A blow of somebody's: what it has done to it.  What it cannot take any more is the end of it (a "death" among the events)."""
    ev, dt, part = res.setdefault("events", []), res.get("dt") or "blunt", res.get("part") or "chest"
    if not c.body.alive or "death" in ev:
        return
    k = WOUND.get(dt, 1.0)
    if dead_thing(c):
        k = (BONES if c.species == "skeleton" else DEAD_WOUND).get(dt, k)
    k *= VITAL.get(part[2:] if part[:2] in ("l_", "r_") else part, 1.0) * (1.35 if dead_thing(c) and part in ("head", "neck") else 1.0)
    c.harm += float(res.get("dmg") or 0.0) * k
    if c.harm + c.wounds >= limit(c):
        ev.append("death")


def ebbs(c, dt):
    """Every second or so (dt: how long it has been): it mends, once it has stopped bleeding - or it is past mending.  -> gone."""
    if c.harm <= 0.0:
        return False
    lim, bleeds = limit(c), c.body.total_bleed()
    if c.harm > lim * MORTAL and bleeds > 0.05 and not dead_thing(c):
        c.harm += lim * 0.011 * dt                           # (it got away with it, and lies down for good behind the next hedge)
        return c.harm >= lim
    if bleeds < 0.1:
        c.harm = max(0.0, c.harm - lim * 0.03 * (dt / 50.0) * (0.5 + c.body.immune))
    return False


# ------------------------------------------------------------------------------------------------- a blow lands
def land(mgr, c, by, res, now, d=(0.0, 0.0)):
    """mgr: the NPC manager; c: the animal; res: ai/combat.py's result; d: which way the blow went (x, z)."""
    ev = res.get("events") or []
    if not c.alive or "death" in ev:
        c.push = None
        return
    mind = mgr.s.creatures.mind
    dt, sev, part = res.get("dt") or "blunt", float(res.get("sev") or 0.0), res.get("part") or "chest"
    if sev < 0.04:
        return
    L = light(c)
    t0, k, back = REEL.get(dt, REEL["blunt"])
    secs = (t0 + k * sev) * min(L, 1.7) * (1.25 if part in ("head", "neck") else 1.0)
    if dead_thing(c):
        secs *= 0.7 if dt in ("shock", "neural") else 0.4
    c.reel_until = max(c.reel_until, now + min(secs, 2.6))
    c.reel_dt = dt
    dl = math.hypot(d[0], d[1])
    if back > 0.0 and dl > 0.1:
        v = min(1.9, back * (0.25 + 0.85 * sev) * L) / PUSH_TAU
        p = c.push or (0.0, 0.0)
        c.push = (p[0] + d[0] / dl * v, p[1] + d[1] / dl * v)
    if c.air and (sev * L > 0.45 or dt in ("shock", "neural")):
        c.air = c.landing = False                          # (out of the sky)
        c.down_until = max(c.down_until, now + random.uniform(1.5, 3.0))
    felled = "knockdown" in ev or "knockout" in ev or (dt in FELLED and sev * L * (1.25 if dt == "shock" else 0.8) > random.uniform(0.72, 1.5))
    if felled and L > 0.55 and not (dead_thing(c) and random.random() < 0.5):
        c.down_until = max(c.down_until, now + random.uniform(1.1, 2.1) * min(L, 1.5))
    c.pace = pace(c, now, chill=dt == "cryo")
    c.cool = max(c.cool, 0.35 + secs * 0.5)                # (no biting back in the same breath)
    if by is None or not feels(c):
        return
    # ---- what it makes of it
    t, v = c.daunt
    v = v * math.exp(-max(0.0, now - t) / HEART_TAU) + DAUNT.get(dt, 0.3) * (0.35 + sev) * math.sqrt(L)
    c.daunt = (now, v)
    person = by == mgr.s.player.id or by in mgr.active
    if not person:
        return
    fight = c.spec["fight"]
    kept = c.owner is not None and c.temper != "pet"
    if fight == "never" or kept or c.species in STOCK:
        # off, away from it - and the ones beside it shy.  (Prodded once too often, it is whoever holds the prod that runs.)
        if v > 3.2 and fight == "defend" and L < 0.8 and vigour(c) > 0.5 and not kept:
            c.daunt = (now, 1.0)
            c.off = None
            c.state, c.target = "charge", by
            c.charge_until = mind.m.rt + 5.0
            return
        c.state, c.target = "idle", None
        c.off = (by, now + random.uniform(2.6, 4.5) + min(v, 2.0), 1.0 if fight == "never" or sev > 0.45 else 0.7)
        at = mgr.entity_pos(by)
        if at is not None:
            for o in mind.m.near(c.pos, 6.0):
                if o is not c and o.alive and o.off is None and o.species == c.species and o.state != "sleep" and math.dist(o.pos, at) < 9.0:
                    o.off = (by, now + random.uniform(1.2, 2.6), 0.55)
    elif v > HEART.get(fight, 1.0) * (0.7 + 0.5 * vigour(c)):
        breaks(mgr, c, by, now)


def missed(mgr, c, by, now):
    """Somebody struck at it, and did not touch it.  What is used to being driven shies from the arm that went up, and does not
    turn on it."""
    if c is None or not c.alive or dead_thing(c) or not feels(c) or not (by == mgr.s.player.id or by in mgr.active):
        return
    if c.spec["fight"] == "never" or c.species in STOCK or (c.owner is not None and c.temper != "pet"):
        c.state, c.target = "idle", None
        c.charge_until = 0.0
        if c.off is None:
            c.off = (by, now + random.uniform(1.0, 2.2), 0.6)


def foiled(mgr, c, tid, why, now):
    """It snapped at somebody, and got a stick between its teeth - or nothing at all."""
    if c is None or not c.alive:
        return
    v = mgr.active.get(tid)
    if why == "parried":
        c.reel_until = max(c.reel_until, now + 0.3 * min(1.5, light(c)))
        tp = mgr.entity_pos(tid)
        dx, dz = (c.pos[0] - tp[0], c.pos[2] - tp[2]) if tp else (0.0, 0.0)
        d = math.hypot(dx, dz)
        if d > 0.05:
            q = 0.3 * light(c) / PUSH_TAU
            c.push = (dx / d * q, dz / d * q)
    c.cool = max(c.cool, 0.9)
    b = getattr(v, "bout", None) if v is not None else None
    if b is not None:
        b.open, b.wait = now + 0.7, 0.0                    # (and there it is, wide open)


def breaks(mgr, c, by, now):
    """It has had enough of that: away - and that person is given a wide berth for a while."""
    c.off = (by, now + random.uniform(4.0, 7.0), 1.0)
    c.wary = {k: t for k, t in c.wary.items() if t > now}
    c.wary[by] = now + random.uniform(100.0, 220.0)
    c.daunt = (now, c.daunt[1] * 0.4)
    if c.state in ("hunt", "charge", "warn"):
        c.state, c.target = "idle", None
    m = mgr.s.creatures
    h = m.eco.groups.get(c.herd) if c.herd else None
    if h is None:
        if c.temper in ("hostile", "undead", "predator"):
            c.given_up[by] = mgr.s.clock.t + random.uniform(25.0, 60.0)
        return
    mates = [o for o in (m.items.get(q) for q in h.members) if o is not None and o.alive]
    if h.quarry == by and sum(1 for o in mates if by in o.wary) * 2 >= len(mates):
        # (most of the pack: it is over)
        h.mode, h.quarry, h.phase = "forage", None, None
        h.hunt_cd = max(h.hunt_cd, m.rt + random.uniform(40.0, 90.0))
        for o in mates:
            if o.state in ("hunt", "charge"):
                o.state, o.target = "idle", None
            if o.off is None:
                o.off = (by, now + random.uniform(3.0, 5.0), 0.8)


def pace(c, now, chill=False):
    """How much of its speed is left to it: a leg it does not put down, what it has bled, the cold in it."""
    if chill:
        c.chill_until = now + 7.0
    k = 1.0 - 0.24 * sum(lame(c))
    if now < c.chill_until:
        k *= 0.6
    if not dead_thing(c):
        k *= 0.62 + 0.38 * min(1.0, vigour(c) / 0.75)
    return round(clamp(k, 0.3, 1.0), 3)


def lame(c):
    """How lame it is in each leg, 0..1: front left, front right, hind left, hind right."""
    b, out = c.body, []
    for parts in LEGS:
        w = 0.0
        for p in parts:
            q = b.parts.get(p)
            if q is not None:
                w = max(w, (1.0 if q.get("frac") else 0.0), (0.0 if dead_thing(c) else float(q.get("pain") or 0.0) * 0.9), 1.0 - float(q["hp"]) / max(1.0, float(q["max"])) * 1.15)
        out.append(round(clamp((w - 0.18) * 1.25), 2))
    return out


# ------------------------------------------------------------------------------------------------- every tick
def held(mind, c, dt):
    """A blow has it, or it is getting away from one: what it does then, instead of anything of its own.  True while it does."""
    if c.reel_until <= 0.0 and c.off is None and not c.wary and not c.body.unconscious:
        return False                                         # (nearly always)
    s = mind.s
    now = s.clock.t
    if c.body.unconscious or now < c.down_until:
        # on its side
        _slides(c, dt)
        c.anim = "down"
        c.air = c.landing = False
        if c.state in ("hunt", "charge", "warn", "stalk"):
            c.state = "idle"
        c.reel_until = max(c.reel_until, now + 0.1)
        return True
    if now < c.reel_until:
        _slides(c, dt)
        c.anim = "reel"
        return True
    c.reel_until = c.down_until = 0.0
    c.push = None
    if c.off is not None:
        by, till, k = c.off
        tp = _where(s, by)
        if now >= till or tp is None or math.dist(tp, c.pos) > 26.0:
            c.off = None
        else:
            return _away(mind, c, tp, k)
    if c.wary and _keeps_clear(mind, c, now, dt):
        return True
    return False


def _slides(c, dt):
    p = c.push
    if p is None:
        c.vel[0] *= 0.6
        c.vel[2] *= 0.6
        return
    c.vel[0], c.vel[2] = p
    f = math.exp(-dt / PUSH_TAU)
    c.push = (p[0] * f, p[1] * f) if math.hypot(*p) * f > 0.2 else None


def _where(s, eid):
    return s.npcs.entity_pos(eid) if hasattr(s, "npcs") else (s.player.pos if eid == s.player.id else None)


def _away(mind, c, tp, k):
    if c.air:
        return False
    dx, dz = c.pos[0] - tp[0], c.pos[2] - tp[2]
    speed = c.spec["speed"] if c.spec["wild"] else c.base_speed * c.phen.get("speed", 1.0)
    speed = max(c.spec["walk"] * 1.3, speed * k)
    if not mind._go(c, dx, dz, speed):
        # (its back to a wall: out along it)
        mind._go(c, -dz, dx, speed) or mind._go(c, dz, -dx, speed)
    c.state = "idle"
    c.anim = "run" if speed > c.spec["walk"] * 1.6 else "walk"
    return True


def in_hand(s, eid):
    """Whether somebody has something in their hand that an animal would keep clear of."""
    p = s.player
    if eid == p.id:
        return bool(getattr(p, "weapon_drawn", False)) and p.held() is not None
    n = s.npcs.active.get(eid) if hasattr(s, "npcs") else None
    return n is not None and n.alive and bool(getattr(n, "wdrawn", False)) and bool(n.held)


def _keeps_clear(mind, c, now, dt):
    """It has met this one before.  True while it holds off: round them, out of reach, showing its teeth."""
    s, m = mind.s, mind.m
    h = m.eco.groups.get(c.herd) if c.herd else None
    after = c.target if c.state in ("hunt", "charge", "warn") else h.quarry if h is not None and h.mode == "hunt" else None
    if after is None or after not in c.wary:
        return False
    if now >= c.wary[after]:
        c.wary.pop(after, None)
        return False
    tp = _where(s, after)
    if tp is None:
        return False
    dx, dz = tp[0] - c.pos[0], tp[2] - c.pos[2]
    d = math.hypot(dx, dz) or 0.01
    if d > 16.0:
        return False
    yaw = _yaw(s, after)
    back = yaw is not None and (math.sin(yaw) * dx + math.cos(yaw) * dz) / d < -0.35       # (they look the other way)
    if not in_hand(s, after) or back:
        # nothing in their hand, or their back turned: its heart comes back
        c.wary[after] -= dt * (40.0 if back else 25.0)
    keep = 5.2 + 1.6 * math.sin(now * 0.4 + c.slot)
    if d < 3.4:
        c.off = (after, now + random.uniform(1.2, 2.4), 0.9)
        return _away(mind, c, tp, 0.9)
    side = 1.0 if (c.slot + int(now / 7.0)) % 2 else -1.0
    r = clamp((d - keep) * 0.8, -1.0, 1.0)
    walk = c.spec["walk"]
    if abs(r) < 0.25 and math.sin(now * 0.9 + c.slot * 1.7) > 0.2:
        mind._stop(c)
        c.anim = "warn"
    else:
        mind._go(c, dx / d * r - dz / d * side * 0.8, dz / d * r + dx / d * side * 0.8, walk * 1.1)
        c.anim = "walk" if abs(r) > 0.6 else "stalk"
    c.yaw = math.atan2(-dx, -dz)
    c.target = after
    return True


def _yaw(s, eid):
    if eid == s.player.id:
        return s.player.yaw
    n = s.npcs.active.get(eid)
    return n.yaw if n is not None else None


def bitten(s, c, tid):
    """It has just gone for somebody: how much longer than usual until it does again - somebody with something in their hand is
    looked over first."""
    if in_hand(s, tid) and not dead_thing(c):
        c.cool += random.uniform(0.2, 1.1)


def between_bites(mind, c, tp, reach):
    """Its jaws have just shut: back a pace, round whoever it is, and in again when it is ready."""
    dx, dz = tp[0] - c.pos[0], tp[2] - c.pos[2]
    d = math.hypot(dx, dz) or 0.01
    big = light(c) < 0.65
    ready = c.cool < 0.32
    goal = reach - 0.25 if ready or big else reach + 0.55
    near = c.w * c.size + 0.35 + 0.18
    r = clamp((d - max(goal, near)) * 2.4, -1.0, 1.0)
    if big and abs(r) < 0.35:
        mind._stop(c)
    else:
        side = (1.0 if c.slot % 2 else -1.0) * (0.0 if ready or big else 0.55)
        speed = max(c.spec["walk"] * 1.35, 1.6)
        if abs(r) < 0.1 and not side:
            mind._stop(c)
        elif not mind._go(c, dx / d * r - dz / d * side, dz / d * r + dx / d * side, speed):
            mind._stop(c)
    c.yaw = math.atan2(-dx, -dz)
    if c.cool < 0.75 and c.anim == "attack" or c.anim not in ("attack",):
        c.anim = "walk" if abs(c.vel[0]) + abs(c.vel[2]) > 0.3 else "alert"


# ------------------------------------------------------------------------------------------------- for the browser
def shown(c, now, tick, e):
    """What of it the browser draws (web/js/weapons/beasts.js): lm - how lame each leg; mk, mkv - its marks, as for people
    (life/wounds.py client_marks); kn - knocked out; dl - how much longer it will be on the ground."""
    b = c.body
    if c.pace < 1.0 or b.pain > 0.05:
        l = lame(c)
        if any(l):
            e["lm"] = l
    if c.alive:
        if b.unconscious:
            e["kn"] = 1
        elif now < c.down_until:
            e["dl"] = round(c.down_until - now, 2)
    if b.marks:
        mv = int(getattr(b, "mark_v", 0) or 0)
        e["mkv"] = mv
        if c.mk_sent != mv or tick - c.mk_t >= 20:
            c.mk_sent, c.mk_t = mv, tick
            e["mk"] = WD.client_marks(b, now)
