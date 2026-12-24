"""What a blow does to whatever someone was doing, and what is left of it (npcs.py: attack and _landed hand every blow to
land(); _update_npc_inner asks burning() and reeling(); _snap_arms sends lasting() and lying()).

  * grit: how well they bear it - will, constitution, nerve, a trade that teaches it; less when they are already in pain or
    afraid of the very thing that did it, very young or old; adrenaline, drink and a sedative dull it.  It decides how long
    a blow has them, whether they keep their feet, and how they show it (web/js/weapons/moves.js: a scream or a groan
    through the teeth).
  * reeling: for a moment the blow has them - as long as a current runs, until the wind is back in them, until a buckled leg
    will carry them - and for that long they can't aim, load, run or strike back.  They are driven the way it went as far
    as there is room: a wall stops them (hard, if they hit it hard), an edge does not.
  * down: off their feet for a few seconds.
  * on fire: clothes that caught.  Most run, blindly, until it hurts too much; someone who keeps their head - or has been
    shouted at to - drops and rolls; water puts it out at once.
  * lasting: a limp, a bad arm, a hand kept on the wound, no breath, a swimming head, a tremor, the cold in their bones -
    read off the body itself (life/body.py), so it mends as the body mends.
"""
import math

from ..ai import nav
from ..ai import melee as ML
from ..ai import weaponmind as WM
from ..core import errors
from ..core.rng import clamp, hash64
from ..hollow import hooks as HOLLOW
from ..life import anatomy as AN
from . import beasts as BEASTS
from . import stains as STAINS

# how long a blow has them (seconds: at the least, and more by how hard), and how far it drives a body back (m, at its hardest)
REEL = {"shock": (0.45, 0.95, 0.1), "neural": (0.5, 1.0, 0.05), "whip": (0.25, 0.45, 0.15), "blunt": (0.2, 0.9, 0.55), "fist": (0.1, 0.6, 0.25),
        "fall": (0.4, 0.9, 0.0), "cut": (0.15, 0.5, 0.18), "chop": (0.3, 0.8, 0.4), "pierce": (0.2, 0.5, 0.12), "bullet_lo": (0.15, 0.6, 0.18),
        "firearm": (0.2, 0.7, 0.25), "bullet_hi": (0.35, 1.0, 0.5), "kinetic": (0.6, 1.2, 0.9), "pellet": (0.35, 1.0, 0.75),
        "plasma": (0.3, 0.7, 0.4), "burn": (0.3, 0.7, 0.05), "cryo": (0.3, 0.4, 0.05), "toxin": (0.3, 0.8, 0.05), "bite": (0.25, 0.6, 0.25)}
# ... by where it lands: (how long, how far)
PLACE = {"head": (1.25, 0.6), "neck": (1.2, 0.5), "chest": (1.0, 1.0), "back": (0.9, 1.0), "abdomen": (1.35, 0.8), "pelvis": (1.25, 0.8),
         "buttocks": (0.6, 0.7), "upper_arm": (0.75, 0.6), "forearm": (0.7, 0.3), "hand": (0.7, 0.2), "thigh": (1.1, 0.45), "shin": (1.1, 0.25),
         "foot": (1.0, 0.1)}
PUSH_TAU = 0.16              # a shove spends itself in about this long (s)
DRIES = 160.0                # what somebody has wet through is dry again after so long (s: some three hours of the day)
TRADE_GRIT = {"soldier": 0.16, "guard": 0.12, "hunter": 0.07, "miner": 0.07, "lumberjack": 0.07, "blacksmith": 0.09, "explorer": 0.07, "armorer": 0.06,
              "sailor": 0.06, "butcher": 0.04, "farmer": 0.04}
# what the browser is told came of it
HIT_EVENTS = ("drop", "knockdown", "cry", "shock", "stagger", "concussion", "fracture", "death", "knockout", "exit", "stunned", "arrhythmia",
              "burn2", "burn3", "bleeding", "winded", "alight", "artery", "choke", "legs", "nosebleed", "organ")


def _part(part):
    return part[2:] if part[:2] in ("l_", "r_") else part


def grit(n, arch=None):
    """0..1: how well this person bears being hurt (by this kind of weapon, if one is given)."""
    st, t, b = n.stats, n.tags, n.body
    g = 0.02 + st.get("willpower", 0.5) * 0.3 + st.get("endurance", 0.5) * 0.2 + st.get("courage", 0.5) * 0.2 + t.get("calm", 0.0) * 0.12 \
        - t.get("anxious", 0.0) * 0.3 + TRADE_GRIT.get(n.profession, 0.0)
    g += b.adrenaline * 0.15 + min(0.2, b.bac * 1.2) + b.sedation * 0.4 - b.pain * 0.25 - n.mind.emotions.get("fear", 0.0) * 0.15
    if n.age < 14:
        g -= 0.25
    elif n.age > 65:
        g -= 0.12
    if arch:
        g -= float((n.d.get("wfear") or {}).get(arch, 0.0)) * 0.3
    return clamp(g, 0.0, 1.0)


# ------------------------------------------------------------------------------------------------- a blow lands
def land(mgr, tid, by, res, now, d=(0.0, 0.0), via=False):
    """A blow has landed on someone (or on the player, or an animal): tell the browser, and do to them what it does - the
    shove, the moment it has them, the hand that flies open, the fall, clothes catching, the cry others hear, the mind's
    side of it (ai/weaponmind.py on_hit) - and whatever they were at is broken off.  res: ai/combat.py's result; d: which
    way it went (x, z); via: it reached them through someone else (a current that jumped)."""
    s = mgr.s
    n = mgr.active.get(tid)
    ev = res.setdefault("events", [])
    dt, sev, part = res.get("dt") or "blunt", float(res.get("sev") or 0.0), res.get("part") or "chest"
    pel = int(res.get("pellets", 1) or 1)
    g = grit(n, res.get("warch")) if n is not None and n.alive else 0.0
    if n is not None and "death" not in ev:
        if dt == "pellet" and pel >= 5 and float(res.get("dmg", 0.0)) > 28.0 and "knockdown" not in ev and mgr.rng.random() < 0.5:
            ev.append("knockdown")                    # (the whole charge of it at once)
        if "knockdown" in ev and "legs" not in ev and not any(e.startswith("fracture") for e in ev) and mgr.rng.random() < g * 0.45:
            ev.remove("knockdown")                    # they keep their feet
        if dt in ("burn", "plasma") and _catches(n, res, sev, mgr.rng):
            ev.append("alight")
    beast = s.creatures.get(tid) if n is None and hasattr(s, "creatures") else None
    if beast is not None and (by in mgr.active or by == s.player.id):
        BEASTS.wound(beast, res)                       # (as much as an animal of that size can take: perhaps the last of it)
    msg = {"t": "hit", "id": tid, "by": None if via else by, "part": part, "r": res.get("react"), "sev": round(sev, 3), "dt": dt,
           "dir": [round(d[0], 3), round(d[1], 3)], "ev": [e for e in ev if e.split(":")[0] in HIT_EVENTS][:14], "n": pel}
    for k, v in (("f", res.get("face")), ("u", res.get("u")), ("v", res.get("v")), ("g", round(g, 2) if n is not None else None),
                 ("a", res.get("warch")), ("pc", res.get("pc"))):
        if v is not None:
            msg[k] = v
    if n is not None and math.hypot(d[0], d[1]) > 0.1:
        n.way = (now, _heading(d[0], d[1]))              # (if they go down, this way)
    s.app.broadcast(msg)
    if getattr(s, "stains", None) is not None:
        _stains(s, tid, n if n is not None else beast if beast is not None else s.player if tid == s.player.id else None, d, res, now)
    v = n if n is not None else s.player if tid == s.player.id else None
    if v is not None:
        old = getattr(v, "struck", None)
        if dt != "fall" or old is None or old[4] is None or now - old[0] > 8.0:
            v.struck = (now, dt, sev, part, by)         # (what anybody who comes to look after them goes by: ai/aftermath.py)
    if n is not None and "cry" in ev:
        mgr.hear_noise(n.pos, 0.8, "scream", tid)       # a scream: heard, and someone may come
    if dt == "shock" and v is not None:
        mgr.hear_noise(v.pos, 0.6, "zap", tid, {"by": by})      # (whoever has had a current through them knows that sound: ai/shocked.py)
    if n is None:
        if beast is not None:
            BEASTS.land(mgr, beast, by, res, now, d)        # (an animal: what has it, what it makes of it)
        return g
    if not n.alive:
        return g
    n.struck_t = now
    if by == s.player.id and HOLLOW.player_hidden(s, n):
        n.combat = True                         # creative mode: one of the Hollow struck by no one it can perceive
    else:
        try:
            WM.on_hit(mgr, n, by, res, now)
        except Exception:
            errors.report("the arsenal: the aftermath of a blow", who=n.id)
        if by:
            n.combat = by
            br = mgr.brains.get(tid)
            if br and (br.current is None or br.current.name not in ("fight", "flee", "shelter")):
                br.interrupt = "attacked"           # (one already running for a door keeps running)
    if "drop" in ev and n.held:
        mgr._drop_held(n, "spasm" if dt == "shock" else "hit")
    if "death" in ev:
        return g
    if "alight" in ev:
        set_alight(n, now, sev, part, by)
    if "knockdown" in ev and not n.body.unconscious:
        down(mgr, n, now, mgr.rng.uniform(2.0, 3.6) * (1.3 if dt == "shock" else 1.0) * (1.2 - 0.45 * g))
    reel(mgr, n, now, dt, part, sev, g, d)
    b = getattr(n, "bout", None)
    if b is not None and b.wind and (dt == "shock" or "knockdown" in ev or "drop" in ev or getattr(n, "reel_until", 0.0) > b.due - 0.05):
        ML.wind_off(mgr, n)                         # (a blow of their own, drawn back: it does not come now)
    return g


def _stains(s, tid, v, d, res, now):
    """What flies when it lands, onto the ground and the wall behind them (sim/stains.py)."""
    if v is None or getattr(v, "fly", False) or getattr(v, "air", False) or (getattr(v, "d", None) or {}).get("species"):
        return
    try:
        c = STAINS.COOLANT if (getattr(v, "d", None) or {}).get("android") else STAINS.RED if getattr(v, "species", None) is None else STAINS.BLOOD.get(v.species, STAINS.RED)
        if c is not STAINS.NONE:
            tall = v.combatant()["height"] if getattr(v, "species", None) is not None else float((getattr(v, "phen", None) or {}).get("height", 1.7))
            s.stains.struck(tid, v, v.pos, tall, d, res, now, c)
    except Exception:
        errors.report("the stains: a blow", who=tid)


def reel(mgr, n, now, dt, part, sev, g, d):
    """The moment a blow has them, and the shove of it."""
    if sev < 0.08 or n.d.get("species"):                  # (the Hollow's own keep their feet: hollow/units.py)
        return
    t0, k, back = REEL.get(dt, REEL["blunt"])
    pt, pd = PLACE.get(_part(part), (1.0, 1.0))
    secs = (t0 + k * sev) * pt * (1.0 - 0.5 * g)
    n.reel_until = max(getattr(n, "reel_until", 0.0), now + secs)
    n.aim_t = 0.0
    if getattr(n, "reload_until", None) is not None and n.reload_until > now:
        n.reload_until += secs                           # (the hands off the magazine, and back to it)
        n.reload_dur = float(getattr(n, "reload_dur", None) or 0.0) + secs
    dl = math.hypot(d[0], d[1])
    if back <= 0.0 or dl < 0.1 or n.sleeping or getattr(n, "clinging", False) or n.body.unconscious:
        return
    if n.sitting:
        if back * sev < 0.25:
            return
        n.sitting = None                                  # (knocked off the chair)
    big = clamp((n.phen or {}).get("height", 1.7) / 1.7, 0.45, 1.25)
    far = back * (0.25 + 0.85 * sev) * pd / (big * big)
    v = far / PUSH_TAU
    p = getattr(n, "push_v", None) or [0.0, 0.0]
    n.push_v = [p[0] + d[0] / dl * v, p[1] + d[1] / dl * v]


def down(mgr, n, now, secs):
    """Off their feet for so long - or for as long as their legs won't carry them (the spine: life/anatomy.py)."""
    secs = max(secs, AN.legs_back(n.body) if n.body.inner else 0.0)
    if n.d.get("kd") is None:
        goes_down(n, now)
        n.down_t = now
    n.d["kd"] = round(max(float(n.d.get("kd") or 0.0), now + secs), 2)
    n.sitting = None
    n.crouch = False


def goes_down(n, now):
    """Off their feet from now, which way (nothing new to someone lying there already)."""
    if getattr(n, "fell_t", None) is not None:
        return
    n.fell = falling(n, now)
    n.fell_t = now


FALL_S, FALL_M = 0.6, 0.5       # going down they end up so far (m, for someone 1.75 m tall) the way they fell, in so long (s)


def settle(mgr, n, dt, now):
    """Going down: the place they are at goes with the body (fall.js throws it that way), as far as there is room."""
    t, a = getattr(n, "fell_t", None), getattr(n, "fell", None)
    if t is None or a is None or not 0.0 <= now - t < FALL_S:
        return
    v = FALL_M / FALL_S * min(1.15, (n.phen or {}).get("height", 1.7) / 1.75)
    p, _, og, _ = nav.move_entity(mgr.s.world, n.pos, [-math.sin(a) * v, n.vel[1], -math.cos(a) * v], dt)
    n.pos = p


def _heading(dx, dz):
    return round(math.atan2(-dx, -dz), 2)


def falling(n, now):
    """Which way they go down (a heading in the world): the way the blow went, the way they were running; else any way at
    all, but the same one each time it is asked."""
    t, a = getattr(n, "way", None) or (-9.0, 0.0)
    if 0.0 <= now - t < 1.5:
        return a
    if math.hypot(n.vel[0], n.vel[2]) > 1.5:
        return _heading(n.vel[0], n.vel[2])
    return round((hash64(n.id, "fall", int(now // 30)) % 628) / 100.0 - 3.14, 2)


def came_round(mgr, n, now):
    """Out cold, and coming to: on the ground still, the head swimming, and up in their own time."""
    if n.sitting or n.sleeping or n.d.get("display") or n.d.get("breeder") or n.d.get("ahold") or n.d.get("beam") or n.d.get("tether"):
        return
    n.body.effects.append(["dazed", 0.7, 12.0])
    down(mgr, n, now, mgr.rng.uniform(2.6, 3.8))


def _moved(mgr, n, dt):
    """The shove carrying them on: how fast it still has them, and whether a wall stopped it."""
    p = getattr(n, "push_v", None)
    n.vel[0], n.vel[2] = (p[0], p[1]) if p else (0.0, 0.0)
    pos, v, og, wall = nav.move_entity(mgr.s.world, n.pos, n.vel, dt, h=nav.DUCK_H if n.crouch else nav.STAND_H)
    n.pos, n.vel, n.on_ground = pos, v, og
    if p:
        sp, f = math.hypot(*p), math.exp(-dt / PUSH_TAU)
        n.push_v = [p[0] * f, p[1] * f] if sp * f > 0.15 and not wall else None
        return sp if wall else 0.0
    return 0.0


def cough(mgr, v):
    """Air and blood where they should not be: a fit of coughing, which others hear and see."""
    b = v.body
    k = AN.breathless(b)
    mgr.s.app.broadcast({"t": "fx", "kind": "cough", "id": v.id, "k": round(max(0.25, k), 2), "b": 1 if min(b.organs["lungs"], b.organs["trachea"]) < 0.85 else 0})
    mgr.hear_noise(v.pos, 0.35, "cough", v.id)
    st = getattr(mgr.s, "stains", None)
    if st is not None and min(b.organs["lungs"], b.organs["trachea"]) < 0.85 and not v.sleeping:
        st.spit(v.id, v.pos, v.yaw, 0.6 + 2.4 * k, mgr.now())


def reeling(mgr, n, dt, now):
    """True while a blow has them: no thinking, no doing - carried by the shove of it, looking wherever it left them."""
    if now >= getattr(n, "reel_until", 0.0) or n.sleeping or n.sitting:
        if getattr(n, "push_v", None):
            n.push_v = None
        return False
    hit = _moved(mgr, n, dt)
    if hit > 2.2:
        # into a wall: it takes the breath out of them
        n.body.effects.append(["winded", round(min(0.7, hit * 0.16), 2), 3.0])
        b = [n.pos[0], n.pos[1] + 1.2, n.pos[2]]
        mgr.hear_noise(b, 0.4, "thud", n.id)
        mgr.s.app.broadcast({"t": "fx", "kind": "slam", "id": n.id, "k": round(min(1.0, hit / 5.0), 2)})
    if n.anim in ("walk", "run", "aim", "reload", "sit"):
        n.anim = "fight_stance" if getattr(n, "wdrawn", False) and n.held else "idle"
    mgr._track_fall(n)
    if n.on_ground and n.fall_start is not None:
        mgr._landed(n)
    return True


# ------------------------------------------------------------------------------------------------- on fire
def _cloth(n):
    """How much there is on them to burn, 0..1."""
    o = n.outfit or {}
    return min(1.0, sum(0.3 for v in o.values() if v) if isinstance(o, dict) else 0.6)


def _catches(n, res, sev, rng):
    if n.d.get("species") or n.d.get("fire") or n.body.wet > 0.4 or sev < 0.3:
        return False
    k = {"burn": 0.55, "plasma": 0.22}[res["dt"]] * sev * (0.3 + 0.7 * _cloth(n))
    return rng.random() < k


def set_alight(n, now, sev, part, by=None):
    n.d["fire"] = {"k": round(0.45 + 0.4 * sev, 2), "t": round(now, 2), "p": part, "by": by}


def put_out(n):
    n.d.pop("fire", None)
    n.fire_go = None


def smoulder(n, dt):
    """What burns on the dead burns out."""
    f = n.d["fire"]
    f["k"] = round(float(f.get("k", 0.5)) - dt * 0.09, 4)
    if f["k"] <= 0.05:
        n.d.pop("fire", None)


def _water_near(world, n, r=9):
    """The nearest water they could throw themselves in, or None."""
    x0, y0, z0 = (int(math.floor(v)) for v in n.pos)
    best = None
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            d = dx * dx + dz * dz
            if d > r * r or (best and d >= best[0]):
                continue
            for y in (y0, y0 - 1, y0 - 2):
                if nav.is_water(world, x0 + dx, y, z0 + dz):
                    best = (d, (x0 + dx + 0.5, z0 + dz + 0.5))
                    break
    return best[1] if best else None


def burning(mgr, n, dt, now):
    """True while they are on fire and it is all there is: running, beating at it, rolling.  It burns them all the while."""
    f = n.d.get("fire")
    if not f:
        return False
    w = mgr.s.world
    if nav.is_water(w, int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.4)), int(math.floor(n.pos[2]))) or n.body.wet > 0.6:
        put_out(n)
        n.body.wet = max(n.body.wet, 0.8)
        mgr.s.app.broadcast({"t": "fx", "kind": "doused", "id": n.id})
        return False
    age = now - float(f.get("t", now))
    # what burns, burns: a second degree here and there, spreading up from where it caught; and it burns out by itself
    f["k"] = round(float(f.get("k", 0.5)) - dt * 0.055, 4)
    if now >= float(f.get("nx", 0.0)):
        f["nx"] = round(now + 0.8, 2)
        parts = {"hand": ("forearm", "upper_arm"), "forearm": ("forearm", "upper_arm"), "foot": ("shin", "thigh"), "shin": ("shin", "thigh"), "thigh": ("thigh", "pelvis")}
        p0 = str(f.get("p", "chest"))
        near = [p0[:2] + q if q not in ("pelvis",) else q for q in parts.get(_part(p0), ())] if p0[:2] in ("l_", "r_") else ["chest", "abdomen", "back"]
        part = mgr.rng.choice(near + ["chest", "back", "l_upper_arm", "r_upper_arm"][: 1 + int(age / 2.0)] or ["chest"])
        ev = n.body.hit(part, 2.2 * float(f["k"]) + 0.6, "burn", f.get("by"), mgr.rng, now=now)
        n.mind.approach("fear", 0.9, 0.35, f.get("by"), "I'm on fire", None, now)
        if "death" in ev or not n.body.alive:
            mgr._death(n, "burned to death", killer=f.get("by"))
            return True
    if f["k"] <= 0.05:
        put_out(n)
        return False
    if n.body.unconscious or n.d.get("kd") is not None:
        f["k"] = round(f["k"] - dt * 0.16, 4)              # (on the ground: rolling on it smothers it)
        return False
    if n.sleeping or n.sitting:
        n.sleeping = False
        n.sitting = None
    # someone who keeps their head drops and rolls; the rest run until they can't
    if "roll" not in f:
        f["roll"] = round(0.6 + 3.2 * (1.0 - grit(n)) * mgr.rng.uniform(0.7, 1.3), 2)
        n.fire_go = _water_near(w, n)
        if not n.speech:
            mgr.say(n, mgr.rng.choice(["I'm burning! I'm BURNING!", "Put it out! Put it OUT!", "Aaah - fire! FIRE!", "Help me! Somebody - aaah!"]))
        mgr.hear_noise(n.pos, 1.0, "scream", n.id)
    if age > f["roll"] and not n.fire_go:
        down(mgr, n, now, 2.6)
        n.roll_t = now
        return True
    go = n.fire_go
    if go:
        a = math.atan2(-(go[0] - n.pos[0]), -(go[1] - n.pos[2]))
    else:
        if now >= getattr(n, "fire_turn", 0.0):
            n.fire_turn = now + mgr.rng.uniform(0.35, 0.9)
            n.fire_yaw = n.yaw + mgr.rng.uniform(-1.3, 1.3)
        a = n.fire_yaw
    n.yaw += math.atan2(math.sin(a - n.yaw), math.cos(a - n.yaw)) * min(1.0, dt * 7.0)
    sp = 4.4 * max(0.35, n.body.mobility())
    n.vel[0], n.vel[2] = -math.sin(n.yaw) * sp, -math.cos(n.yaw) * sp
    pos, v, og, wall = nav.move_entity(w, n.pos, n.vel, dt)
    n.pos, n.vel, n.on_ground = pos, v, og
    if wall:
        n.fire_yaw = n.yaw + mgr.rng.choice((-1.0, 1.0)) * mgr.rng.uniform(1.2, 2.4)
        n.fire_turn = now + 0.6
        if go and age > 4.0:
            n.fire_go = None
    n.anim = "run"
    n.pose = "ablaze"
    n.look = None
    mgr._track_fall(n)
    return True


# ------------------------------------------------------------------------------------------------- what is left of it
def _limb(b, side, parts):
    w = 0.0
    for k in parts:
        p = b.parts[side + k]
        w = max(w, (1.0 - p["hp"] / p["max"]) * 0.7 + (0.55 if p["frac"] else 0.0) + p["pain"] * 0.5)
    return round(min(1.0, w), 2) if w > 0.17 else 0


def _fading(b, name, over):
    """A timed effect as it wears off: at its full strength until the last `over` seconds of it."""
    best = 0.0
    for e in b.effects:
        if e and e[0] == name:
            best = max(best, float(e[1]) * min(1.0, float(e[2]) / over))
    return round(min(1.0, best), 2)


def lasting(n, now):
    """What is left of the blows they have taken, for the browser to show (web/js/weapons/reactions.js bd): l, a - how lame
    each leg, how bad each arm (left, right); w - the wound a hand is kept on [part, face, u, v, kind]; b - no breath; z - a
    swimming head; t - a tremor; n - chilled; x - open arteries [[part, face, u, v, how much], ...]: they spurt; e - the eyes
    that are shut ("l", "r", "lr": swollen, or gone); j - a broken jaw; f - blood out of the nose ("n"), at the mouth ("m");
    h - singed hair; u - wet through, below the belt [how much, how much of it is blood].  None when there is nothing.  (Worked out twice a
    second at most.)"""
    t, bd = getattr(n, "_bd", None) or (-9.0, None)
    if 0.0 <= now - t < 0.45:
        return bd
    b, bd = n.body, {}
    vo, wet = n.d.get("volts"), n.d.get("soiled")
    if n.alive and (b.pain > 0.02 or b.effects or b.adrenaline > 0.05 or b.inner or b.nerves or vo or wet):
        l = [_limb(b, s, ("thigh", "shin", "foot")) for s in ("l_", "r_")]
        a = [_limb(b, s, ("upper_arm", "forearm", "hand")) for s in ("l_", "r_")]
        if any(l):
            bd["l"] = l
        if any(a):
            bd["a"] = a
        for k, name, over in (("b", "winded", 3.0), ("z", "concussion", 40.0), ("t", "tremor", 14.0), ("n", "chill", 10.0)):
            v = _fading(b, name, over)
            if v > 0.05:
                bd[k] = v
        z = _fading(b, "dazed", 3.0)
        if b.inner:
            # what is going on inside (life/anatomy.py)
            o, I = b.organs, b.inner
            z = max(z, round(min(1.0, (0.93 - o["brain"]) * 2.0), 2))
            air = round(max(AN.breathless(b), min(1.0, (0.9 - o["heart"]) * 1.5)), 2)
            if air > max(0.08, bd.get("b", 0.0)):
                bd["b"] = air
            lame = round(min(1.0, (1.0 - o["spine"]) * 1.2), 2)
            if lame > 0.1:
                bd["l"] = [max(q, lame) for q in bd.get("l", (0, 0))]
            if I.get("art"):
                bd["x"] = [[k, *a] for k, a in I["art"].items()]
            shut = "".join(sorted(set(I.get("black", "") + I.get("blind", ""))))
            if shut:
                bd["e"] = shut
            if I.get("jaw"):
                bd["j"] = 1
            f = AN.on_face(b)
            if f:
                bd["f"] = f
        if z > bd.get("z", 0.05):
            bd["z"] = z
        if b.nerves:
            # (hands and feet a current has gone through too often: sim/voltage.py)
            q = b.nerves.get
            k = round(0.55 * max(q("l_hand", 0.0), q("r_hand", 0.0)), 2)
            if k > max(0.08, bd.get("t", 0.0)):
                bd["t"] = k
            f = [round(0.6 * q(s + "foot", 0.0), 2) for s in ("l_", "r_")]
            if max(f) > 0.12:
                bd["l"] = [max(x, y) for x, y in zip(bd.get("l", (0, 0)), f)]
        if isinstance(vo, dict) and vo.get("ok") is True and vo["hair"] > 0.05:
            bd["h"] = round(vo["hair"], 1)
        if wet:
            k = float(wet.get("k", 0.0)) * min(1.0, 1.25 - (now - float(wet.get("t", now))) / DRIES)
            if k > 0.05:
                bd["u"] = [round(k, 1), wet.get("b", 0)]
            elif now > float(wet.get("t", now)):
                n.d.pop("soiled", None)
        # the worst of the open wounds, or the sorest place
        worst, at = 0.3, None
        for k, p in b.parts.items():
            v = (0.0 if p["dressed"] else min(1.2, p["bleed"] * 0.3)) + p["pain"]
            if v > worst:
                worst, at = v, k
        if at:
            mk = None
            for m in b.marks:
                if m.get("p") == at and not m.get("scar") and (mk is None or m.get("t", 0) > mk.get("t", 0)):
                    mk = m
            bd["w"] = [at, int(mk.get("f", 0)), mk.get("u", 0.5), mk.get("v", 0.5), mk.get("k")] if mk else [at, 0, 0.5, 0.45, None]
    bd = bd or None
    n._bd = (now, bd)
    return bd


def wets(mgr, n, now, k, blood=0.0, fresh=True):
    """They can't hold it any more: a fit, a current through them.  k: how much, blood: how much of that is in it.  A dark patch that
    dries in a few hours of the day (n.d["soiled"]).  (Grown people only.)"""
    if n.age < 18 or n.d.get("species") or n.d.get("android"):
        return False
    old = n.d.get("soiled") or {}
    n.d["soiled"] = {"k": round(clamp(max(k, float(old.get("k", 0.0)))), 2), "t": round(now, 1), "b": round(clamp(max(blood, float(old.get("b", 0.0)))), 2)}
    if fresh:
        n.body.bladder = min(n.body.bladder, 0.03)
    return True


def lying(n, now):
    """Down on the ground, for the browser (web/js/weapons/fall.js): [how - 1 knocked down, 2 out cold, 3 dead -, for how
    long already, how long still (-1: nobody knows), which way they went], or None - in a bed, nobody has fallen."""
    if not n.alive:
        c = n.d.get("corpse") or {}
        if c.get("bed"):
            return None
        return [3, round(min(99.0, max(0.0, now - float(c.get("t", now)))), 1), -1, c.get("way", 0.0)]
    kd, t0 = n.d.get("kd"), getattr(n, "fell_t", None)
    long = round(min(99.0, max(0.0, now - t0)), 1) if t0 is not None else 9.0
    if n.body.unconscious:
        return None if n.sleeping else [2, long, -1, getattr(n, "fell", None) or 0.0]
    if kd is not None and now < float(kd):
        return [1, long, round(float(kd) - now, 1), getattr(n, "fell", None) or 0.0]
    return None
