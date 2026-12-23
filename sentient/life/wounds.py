"""Wounds: what each kind of harm does to a body, where it shows, and how it heals.

Damage types (dt) are physical mechanisms, each with its own pathology:

  blunt     a hard object - a board, a stick, a bat, a pipe, a club: contusion (a bruise that ages red -> purple -> green ->
            yellow), fractures of the bone beneath, concussion to the head, winding to the chest and belly
  fist      the same, lighter: bruises, a split lip, a black eye
  cut/chop  a slash or a hacking blow: a laceration that bleeds freely, then scabs and scars
  pierce    a stab: a small wound that runs deep - organs, internal bleeding
  bullet_lo a handgun round: a small entry wound, deep tissue damage along the track, bleeding; it often stays in
  bullet_hi a rifle round: high velocity - a temporary cavity tears the tissue round the track, bones shatter, it usually
            exits (a larger, ragged exit wound on the far side)
  pellet    buckshot: many small wounds, peppering, each shallow
  kinetic   a railgun's slug: like bullet_hi, more so
  plasma    a bolt of ionised gas: a deep burn that cauterises (little bleeding), searing pain
  burn      fire: first, second or third degree by how much - redness, blisters, eschar; scars
  shock     electricity through the body (a shock stick, a stun baton, an arc): an intense, unbearable pain out of all
            proportion to the harm, the muscles at the contact seizing (tetany: the hand flies open and drops what it held,
            a leg buckles), a whole-body flinch and a cry, a tremor afterwards; a contact burn at each electrode (a prod's
            two points), and at high power a branching red flare of the skin round them (it fades in a day) and a stumble
            of the heart
  whip      a lash: the skin's nerves take it - pain far beyond the damage - and a raised welt along the stroke, which
            splits and bleeds if struck again
  cryo      cold: numbness, frostnip, stiff slowed limbs
  toxin     corrosive: a chemical burn and poison through the skin
  neural    the Hollow's lash: the nerves themselves - a seizure of pain and the senses gone for a while

Every hit can leave a mark on the body ({"p": part, "k": kind, "s": severity 0..1, "t": when, "f": face 0 front 1 back 2 left
3 right, "u", "v": where on that face 0..1, "a": angle of a line (a welt, a cut), "by": who, "n": hits merged}), which ages
by its own medicine (heal_stage) and is drawn on the skin by the browser (web/js/weapons/marks.js) - covered by clothes as
skin is.  Fresh wounds bleed through the clothes over them.  Scars stay.

The mind's side of it - pain, fear, memory, trauma, the flinch at the sight of the weapon - is ai/weaponmind.py.
"""
import math
import random

from . import anatomy as AN

GAME_DAY = 1200.0

DT = {
    #             base: the classic kind Body.hit knows; tissue: hp multiplier; bleed: bleeding per damage; frac: fracture
    #             likelihood; organ: organ-hit likelihood; pain: pain per damage; arm: how much armour stops it (1 fully);
    #             mark: the mark it leaves; stag: how hard it rocks the body (0..1 per 10 damage)
    "blunt": dict(base="blunt", tissue=1.0, bleed=0.0, frac=1.0, organ=0.6, pain=1.0, arm=1.0, mark="bruise", stag=0.55),
    "fist": dict(base="blunt", tissue=0.8, bleed=0.0, frac=0.35, organ=0.35, pain=0.9, arm=1.0, mark="bruise", stag=0.45),
    "fall": dict(base="fall", tissue=1.0, bleed=0.0, frac=1.0, organ=0.5, pain=1.0, arm=0.6, mark="bruise", stag=0.3),
    "cut": dict(base="cut", tissue=1.0, bleed=1.3, frac=0.15, organ=0.7, pain=1.1, arm=0.85, mark="cut", stag=0.25),
    "chop": dict(base="cut", tissue=1.15, bleed=1.2, frac=0.65, organ=0.8, pain=1.2, arm=0.8, mark="cut", stag=0.45),
    "pierce": dict(base="pierce", tissue=1.1, bleed=1.0, frac=0.1, organ=1.6, pain=1.0, arm=0.7, mark="stab", stag=0.2),
    "firearm": dict(base="firearm", tissue=1.35, bleed=1.6, frac=0.9, organ=1.6, pain=1.0, arm=0.5, mark="gsw", stag=0.5, exit=0.5),
    "bullet_lo": dict(base="firearm", tissue=1.15, bleed=1.35, frac=0.6, organ=1.5, pain=1.0, arm=0.5, mark="gsw", stag=0.45, exit=0.35),
    "bullet_hi": dict(base="firearm", tissue=1.42, bleed=1.65, frac=1.35, organ=1.8, pain=1.15, arm=0.33, mark="gsw", stag=0.65,
                      exit=0.85, cavity=True),
    "pellet": dict(base="firearm", tissue=1.0, bleed=1.15, frac=0.2, organ=1.1, pain=0.9, arm=0.85, mark="pellet", stag=0.25),
    "kinetic": dict(base="firearm", tissue=1.6, bleed=1.5, frac=1.6, organ=2.0, pain=1.2, arm=0.15, mark="gsw", stag=0.85, exit=0.95,
                    cavity=True),
    "plasma": dict(base="burn", tissue=1.3, bleed=0.55, frac=0.05, organ=1.7, pain=1.5, arm=0.55, mark="burn", stag=0.45, burn=0.8),
    "burn": dict(base="burn", tissue=0.8, bleed=0.0, frac=0.0, organ=0.3, pain=1.45, arm=0.7, mark="burn", stag=0.2, burn=1.0),
    "shock": dict(base="shock", tissue=0.35, bleed=0.0, frac=0.0, organ=0.15, pain=2.4, arm=0.3, mark="shock", stag=0.9),
    "whip": dict(base="whip", tissue=0.55, bleed=0.35, frac=0.0, organ=0.0, pain=2.0, arm=0.92, mark="welt", stag=0.35),
    "cryo": dict(base="cryo", tissue=0.7, bleed=0.0, frac=0.1, organ=0.2, pain=0.9, arm=0.6, mark="frost", stag=0.2),
    "toxin": dict(base="toxin", tissue=0.6, bleed=0.1, frac=0.0, organ=0.4, pain=1.2, arm=0.5, mark="chem", stag=0.1),
    "neural": dict(base="neural", tissue=0.3, bleed=0.0, frac=0.0, organ=0.0, pain=1.7, arm=0.2, mark=None, stag=0.8),
    "bite": dict(base="bite", tissue=1.0, bleed=0.9, frac=0.3, organ=0.7, pain=1.0, arm=0.7, mark="bite", stag=0.3),
}
# what comes out of a wound by itself (the great vessels, an artery in a limb have their own: anatomy.py), as part of what "bleed" says
FLESH = 0.42
# the passing effects a blow leaves (body.effects): they are gone when the body is made whole again (Body.full_heal)
BLOWS = ("out", "dazed", "concussion", "winded", "chill", "tremor", "paralysis")
# what armour of a given penetration lets through: effective armour = armour * (arm factor) * (1 - pen)
FACES = ("front", "back", "left", "right")
MAX_MARKS = 28
MAX_SCARS = 10

# how a mark ages: (fresh, ..., gone) in game days at severity 1 (lighter marks heal faster); scar: does it leave one
HEAL = {
    #          days to gone (sev 1)   scar above this severity
    "bruise": (9.0, None), "welt": (2.5, 0.85), "cut": (6.0, 0.35), "stab": (7.0, 0.3), "gsw": (10.0, 0.0), "pellet": (6.0, 0.6),
    "burn": (8.0, 0.4), "shock": (4.0, 0.7), "flare": (0.9, None), "frost": (3.0, 0.8), "chem": (5.0, 0.5), "bite": (6.0, 0.4),
    "exit": (11.0, 0.0),
}
SCAR_KINDS = {"cut": "scar_line", "welt": "scar_line", "stab": "scar_dot", "gsw": "scar_round", "exit": "scar_round",
              "pellet": "scar_dot", "burn": "scar_burn", "shock": "scar_dot", "frost": "scar_burn", "chem": "scar_burn",
              "bite": "scar_line"}


def info(dt):
    return DT.get(dt) or DT["blunt"]


def base_of(dt):
    return info(dt)["base"]


def effective_armor(armor, dt, pen=0.0):
    """Armour against this kind of harm with this much penetration."""
    return max(0.0, min(0.95, armor * info(dt)["arm"] * (1.0 - max(0.0, min(0.95, pen)))))


# ------------------------------------------------------------------------------------------------- marks
def _f(v, d=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def marks_of(body):
    m = getattr(body, "marks", None)
    if not isinstance(m, list):
        m = []
        body.marks = m
    return m


def add_mark(body, part, kind, sev, now, face=0, u=None, v=None, ang=None, by=None, rng=None, merge=0.12):
    """A mark on the body (merged into one of the same kind close by on the same face: repeated blows to one spot deepen
    one bruise, a prod held to the same place burns one pair of marks deeper).  Returns the mark."""
    if not kind:
        return None
    rng = rng or random
    ms = marks_of(body)
    u = max(0.05, min(0.95, _f(u, rng.uniform(0.2, 0.8))))
    v = max(0.05, min(0.95, _f(v, rng.uniform(0.2, 0.8))))
    sev = max(0.02, min(1.0, _f(sev, 0.3)))
    now = _f(now, 0.0)
    for mk in ms:
        if mk.get("k") == kind and mk.get("p") == part and mk.get("f") == face and not mk.get("scar") and \
                abs(_f(mk.get("u")) - u) < merge and abs(_f(mk.get("v")) - v) < merge:
            mk["s"] = round(min(1.0, 1.0 - (1.0 - _f(mk.get("s"))) * (1.0 - sev * 0.8)), 3)
            mk["t"] = round(now, 1)            # (fresh again: a new blow on an old bruise)
            mk["n"] = int(mk.get("n", 1)) + 1
            if by:
                mk["by"] = by
            body.mark_v = int(getattr(body, "mark_v", 0) or 0) + 1
            return mk
    mk = {"p": part, "k": kind, "s": round(sev, 3), "t": round(now, 1), "f": int(face), "u": round(u, 3), "v": round(v, 3), "n": 1}
    if ang is not None:
        mk["a"] = round(_f(ang) % math.pi, 3)
    if by:
        mk["by"] = by
    ms.append(mk)
    if len(ms) > MAX_MARKS:
        # the faintest wounds go first (never a scar unless there are too many of those as well)
        ms.sort(key=lambda m: (1 if m.get("scar") else 0, -_heal_left(m, now)))
        drop = [m for m in ms if not m.get("scar")][:len(ms) - MAX_MARKS] or ms[:len(ms) - MAX_MARKS]
        for m in drop:
            ms.remove(m)
    body.mark_v = int(getattr(body, "mark_v", 0) or 0) + 1
    return mk


def _heal_left(mk, now):
    days = HEAL.get(mk.get("k"), (5.0, None))[0] * (0.35 + 0.65 * _f(mk.get("s"), 0.5))
    return days - (now - _f(mk.get("t"), now)) / GAME_DAY


def age_days(mk, now):
    return max(0.0, (now - _f(mk.get("t"), now)) / GAME_DAY)


def heal_stage(mk, now):
    """0 fresh .. 1 healed (gone, or scarred over)."""
    if mk.get("scar"):
        return 1.0
    full = HEAL.get(mk.get("k"), (5.0, None))[0] * (0.35 + 0.65 * _f(mk.get("s"), 0.5))
    return max(0.0, min(1.0, age_days(mk, now) / max(0.05, full)))


def tick(body, now, healing=1.0):
    """Age the marks: gone when healed, or turned to scars.  Returns True when what shows changed in a way the browser
    should redraw (a mark appeared, went, scarred, or crossed into its next quarter of healing)."""
    ms = marks_of(body)
    if not ms:
        return False
    changed = False
    keep = []
    for mk in ms:
        if mk.get("scar"):
            keep.append(mk)
            continue
        st = heal_stage(mk, now)
        q = int(st * 4)
        if q != mk.get("q"):
            mk["q"] = q
            changed = True
        if st >= 1.0:
            th = HEAL.get(mk.get("k"), (5.0, None))[1]
            if th is not None and _f(mk.get("s")) > th:
                # it leaves a scar: a pale line, a round pit, a shiny patch
                mk["scar"] = SCAR_KINDS.get(mk.get("k"), "scar_dot")
                mk["s"] = round(min(1.0, _f(mk.get("s")) * 0.8), 3)
                keep.append(mk)
            changed = True
            continue
        keep.append(mk)
    scars = [m for m in keep if m.get("scar")]
    if len(scars) > MAX_SCARS:
        scars.sort(key=lambda m: _f(m.get("s")))
        for m in scars[:len(scars) - MAX_SCARS]:
            keep.remove(m)
        changed = True
    body.marks = keep
    if changed:
        body.mark_v = int(getattr(body, "mark_v", 0) or 0) + 1
    return changed


PART_IDX = ["head", "neck", "chest", "abdomen", "pelvis", "back", "l_upper_arm", "r_upper_arm", "l_forearm", "r_forearm", "l_hand",
            "r_hand", "l_thigh", "r_thigh", "l_shin", "r_shin", "l_foot", "r_foot", "buttocks"]
KIND_IDX = ["bruise", "welt", "cut", "stab", "gsw", "exit", "pellet", "burn", "shock", "flare", "frost", "chem", "bite"]
SCAR_IDX = ["scar_line", "scar_dot", "scar_round", "scar_burn"]


def client_marks(body, now):
    """[[part, kind, sev, face, u, v, angle, stage (0..1 in quarters), bleeding (0/1), dressed (0/1)], ...] for the skin
    painter: compact, and only changing when the drawing would."""
    out = []
    for mk in marks_of(body):
        p = mk.get("p")
        if p not in PART_IDX:
            continue
        part = body.parts.get(p) or {}
        if mk.get("scar"):
            kind = 100 + SCAR_IDX.index(mk["scar"]) if mk["scar"] in SCAR_IDX else 101
            stage = 1.0
        else:
            if mk.get("k") not in KIND_IDX:
                continue
            kind = KIND_IDX.index(mk["k"])
            stage = round(int(heal_stage(mk, now) * 8) / 8.0, 3)
        bleeding = 1 if (part.get("bleed", 0) > 0.15 and mk.get("k") in ("cut", "stab", "gsw", "exit", "pellet", "bite", "welt")
                         and stage < 0.25) else 0
        dressed = 1 if part.get("dressed") and mk.get("k") in ("cut", "stab", "gsw", "exit", "pellet", "burn", "bite") and stage < 0.6 else 0
        out.append([PART_IDX.index(p), kind, round(_f(mk.get("s")), 2), int(mk.get("f", 0)), round(_f(mk.get("u"), 0.5), 2),
                    round(_f(mk.get("v"), 0.5), 2), round(_f(mk.get("a"), 0.0), 2), stage, bleeding, dressed])
    return out


def visible_wounds(body, now, regions=None):
    """Fresh marks (not scars) a person would notice on someone - [(part, kind, sev)] - limited to uncovered regions if a
    set of covered body regions is given."""
    out = []
    for mk in marks_of(body):
        if mk.get("scar") or heal_stage(mk, now) > 0.7:
            continue
        out.append((mk.get("p"), mk.get("k"), _f(mk.get("s"))))
    return out


# ------------------------------------------------------------------------------------------------- the face struck
def face_from(target_pos, target_yaw, from_pos):
    """Which face of the target the blow lands on, from where it came: 0 front, 1 back, 2 left, 3 right (the target's
    own left and right).  A model faces -z at yaw 0 (web/js/person.js)."""
    if not from_pos or not target_pos:
        return 0
    dx, dz = from_pos[0] - target_pos[0], from_pos[2] - target_pos[2]
    if abs(dx) + abs(dz) < 1e-6:
        return 0
    fx, fz = -math.sin(target_yaw), -math.cos(target_yaw)      # forward
    rx, rz = math.cos(target_yaw), -math.sin(target_yaw)       # the target's right
    f = (dx * fx + dz * fz)
    r = (dx * rx + dz * rz)
    if abs(f) >= abs(r):
        return 0 if f > 0 else 1
    return 3 if r > 0 else 2


# ------------------------------------------------------------------------------------------------- the hit
def apply(body, part, dmg, dt, source=None, rng=None, armor=0.0, now=None, face=0, u=None, v=None, ang=None, shk=None,
          bleed_k=1.0, stun=0.0, pen=0.0):
    """The new kinds of harm on a body (Body.hit hands them here): damage, bleeding, fractures, organs, pain and their
    effects, and the mark.  Returns (events, reaction) - reaction: {"r": what the body does, "sev": 0..1, "dt": dt}."""
    rng = rng or random
    D = info(dt)
    p = body.parts[part]
    person = body.person(now)
    if person and u is None:
        u, v = round(rng.uniform(0.25, 0.75), 3), round(rng.uniform(0.2, 0.8), 3)              # (the mark on the skin and the way in: one place)
    ev = []
    arm = effective_armor(armor, dt, pen)
    raw = max(0.0, dmg)
    dmg = raw * D["tissue"] * (1.0 - arm)
    if D.get("cavity") and part in ("chest", "abdomen", "l_thigh", "r_thigh", "pelvis", "neck", "head"):
        dmg *= 1.1                                       # the temporary cavity tears what the track itself missed
    p["hp"] = max(0.0, p["hp"] - dmg)
    nerve = _nerves(part)
    sev = min(1.0, dmg / max(1.0, p["max"] * 0.6))
    # ---- bleeding
    if D["bleed"] > 0 and dmg > 0.2:
        b = dmg * _bleed_factor(part) * D["bleed"] * 0.9 * max(0.2, bleed_k) * (FLESH if person else 1.0)
        if dt == "whip":
            b *= 0.4 if _f(p.get("welts"), 0) < 2 else 1.4   # the first lash raises a welt; the welt split by the next bleeds
        p["bleed"] += b
        p["dressed"] = False
        ev.append("bleeding")
    if dt == "whip":
        p["welts"] = _f(p.get("welts"), 0) + 1
    # ---- bone
    bone = body.bone_density()
    hard = 1.8 if person and part == "neck" else 1.0          # (small, but it takes more than a slap to break it)
    if D["frac"] > 0 and _bone(part) and dmg > p["max"] * 0.33 * hard * bone / max(0.3, D["frac"]) and rng.random() < min(0.95, 0.55 * D["frac"] / bone):
        if not p["frac"]:
            p["frac"] = True
            ev.append("fracture:" + _bone(part))
    # ---- what is under it: where it went in, how deep (anatomy.py); an animal's: by chance
    organs = _organs(part)
    if person:
        ev += within(body, part, dmg, dt, face, u, v, ang, rng, ev)
    elif organs and D["organ"] > 0 and rng.random() < _vital(part) * min(1.0, dmg / 15.0) * D["organ"]:
        o = rng.choice(organs)
        body.organs[o] = max(0.0, body.organs[o] - min(1.0, dmg / 40.0))
        ev.append("organ:" + o)
        if o == "carotid":
            p["bleed"] += 25.0
        if o == "lungs":
            body.spo2 -= 6 if dt not in ("bullet_hi", "kinetic") else 10
    # ---- burns
    if D.get("burn"):
        p["burn"] = min(1.0, p.get("burn", 0.0) + dmg / p["max"] * D["burn"] * 1.4)
        if p["burn"] > 0.35:
            ev.append("burn%d" % (3 if p["burn"] > 0.7 else 2))
    # ---- pain: the nerves of the place, the kind of harm, the dose
    pain_in = min(1.0, (dmg / max(6.0, p["max"] * 0.45)) * D["pain"] + (0.3 if p["frac"] else 0.0))
    react = "flinch"
    if dt == "shock":
        # electricity: the pain is the current, not the damage - a prod's few joules are agony out of all proportion
        power = max(0.05, _f(shk, 0.5))
        pain_in = min(1.0, 0.45 + power * 0.65 * (0.6 + 0.4 * nerve)) * (1.0 - arm * 0.6)
        tet = power * (1.0 - arm * 0.5)
        body.effects.append(["tremor", round(min(1.0, 0.3 + power * 0.6), 2), 12.0 + power * 30.0])
        body.adrenaline = min(1.0, body.adrenaline + 0.45 * power + 0.1)
        body.hr = min(200.0, body.hr + 25 + power * 40)
        body.stamina = max(0.0, body.stamina - 0.15 - power * 0.25)
        if part in ("l_hand", "r_hand", "l_forearm", "r_forearm", "l_upper_arm", "r_upper_arm"):
            react = "spasm_arm"
            if tet > 0.25:
                ev.append("drop")                        # the hand flies open
        elif part in ("l_thigh", "r_thigh", "l_shin", "r_shin", "l_foot", "r_foot"):
            react = "buckle"
            if tet > 0.45 and rng.random() < 0.35 + tet * 0.4:
                ev.append("knockdown")
        else:
            react = "convulse"
            body.stamina = max(0.0, body.stamina - 0.2 * power)      # the diaphragm locks: winded
            if tet > 0.55 and rng.random() < tet * 0.55:
                ev.append("knockdown")
            if part == "chest" and power > 0.85 and rng.random() < (power - 0.85) * 0.6:
                ev.append("arrhythmia")                   # the heart stumbles
                body.hr = min(220.0, body.hr + 50)
                body.organs["heart"] = max(0.05, body.organs["heart"] - 0.08)
        if tet > 0.55:
            body.effects.append(["paralysis", round(min(0.85, tet * 0.9), 2), 1.2 + tet * 2.2])
        ev.append("cry")
        ev.append("shock")
    elif dt == "whip":
        pain_in = min(1.0, 0.4 + dmg / 7.0 * (0.7 + 0.3 * nerve)) * (1.0 - arm * 0.8)
        react = "recoil"
        ev.append("cry")
    elif dt == "neural":
        pain_in = min(1.0, 0.6 + dmg / 10.0)
        body.effects.append(["paralysis", 0.7, 2.5])
        react = "convulse"
        ev.append("cry")
    elif dt == "cryo":
        body.effects.append(["chill", round(min(0.8, 0.2 + dmg / 20.0), 2), 20.0])
        body.temp = max(30.0, body.temp - dmg * 0.03)
        react = "flinch"
    elif dt == "toxin":
        body.toxin += dmg * 0.01
        body.toxin_kind = body.toxin_kind or "chemical burns"
        react = "flinch"
    elif dt in ("burn", "plasma"):
        react = "recoil"
        if pain_in > 0.5:
            ev.append("cry")
    else:
        react = by_force(body, part, dmg, dt, ev, rng, person)
    if stun > 0 and rng.random() < stun:
        body.effects.append(["sedation", 0.9, 18.0 + stun * 40.0, "blow"])
        ev.append("stunned")
    p["pain"] = min(1.0, p["pain"] + pain_in * 0.9)
    body.adrenaline = min(1.0, body.adrenaline + 0.25)
    body.sense(part, "pain", pain_in, source, {"dtype": dt})
    if part == "head" and not person and D["base"] in ("blunt", "firearm", "fall") and dmg > 12 and rng.random() < 0.45 and not body.immortal and "knockout" not in ev:
        out_cold(body, dmg)
        ev.append("knockout")
    # ---- the mark
    now = _f(now, 0.0)
    kind = D["mark"]
    if kind and (dmg > 0.3 or dt in ("shock", "whip")):
        msev = sev
        if dt == "shock":
            msev = min(1.0, 0.25 + _f(shk, 0.5) * 0.55)
        elif dt == "whip":
            msev = min(1.0, 0.3 + dmg / 8.0)
        elif dt in ("blunt", "fist", "fall"):
            msev = min(1.0, 0.2 + dmg / 18.0)
        mk = add_mark(body, part, kind, msev, now, face, u, v, ang, source, rng)
        if dt == "shock" and _f(shk, 0.5) > 0.75 and mk is not None:
            # the branching flare round the contact (gone within a day)
            add_mark(body, part, "flare", min(1.0, (_f(shk) - 0.6) * 2.2), now, face, mk["u"], mk["v"], rng.uniform(0, math.pi), source, rng,
                     merge=0.2)
        if D.get("exit") and rng.random() < D["exit"] and part not in ("l_hand", "r_hand", "l_foot", "r_foot"):
            # through and through: the exit on the far side, larger and ragged
            far = {0: 1, 1: 0, 2: 3, 3: 2}[int(face)]
            add_mark(body, part, "exit", min(1.0, msev * 1.2), now, far, 1.0 - _f(u, 0.5) if far in (2, 3) else _f(u, 0.5),
                     _f(v, 0.5) + rng.uniform(-0.08, 0.08), None, source, rng)
            ev.append("exit")
    body._check_death()
    if body.immortal:
        body._immortal_floor()
    if not body.alive:
        ev.append("death")
    return ev, {"r": react, "sev": round(max(sev, min(1.0, pain_in)), 3), "dt": dt, "dmg": round(dmg, 2), "arm": round(arm, 2)}


def within(body, part, dmg, dt, face, u, v, ang, rng, so_far):
    """What it does under the skin (anatomy.py) - and, to the head, whether it puts them out.  Returns the events of it."""
    ev = []
    if dt in AN.HARD:
        AN.struck(body, part, dmg, dt, face, u, v, rng, ev)
    elif dt in AN.TRACK:
        ev = AN.through(body, part, dmg, dt, face, u, v, rng, ang)
    if dt in ("burn", "toxin", "cryo", "plasma"):
        AN.splash(body, part, dmg, dt, face, u, v, ev)
    if part == "head" and not body.immortal and "knockout" not in so_far and (
            ("organ:brain" in ev and body.organs["brain"] < 0.9) or AN.knocked(dmg, dt, int(face or 0), u, v, rng)):
        out_cold(body, dmg)
        ev.append("knockout")
    return [e for e in ev if e not in so_far]


def out_cold(body, dmg):
    """A blow to the head puts them out - for as long as it was hard (and the fog clears slowly after)."""
    if body.immortal or body.god:
        return
    body.consciousness = min(body.consciousness, 0.12)
    body.unconscious = True
    body.effects.append(["out", 0.95, round(4.0 + min(26.0, max(0.0, dmg - 6.0) * 1.3), 1)])


def by_force(body, part, dmg, dt, ev, rng, person=False):
    """What a blow, a blade or a bullet makes the body do, by where it lands and how hard (a current, a lash, cold, fire and
    corrosion have their own ways: apply): the hand that opens, the leg that goes, the breath knocked out of them, the head
    left swimming, the staggering back.  Adds to ev what came of it; returns the reaction's name."""
    D = info(dt)
    p = body.parts[part]
    stag = D["stag"] * min(1.5, dmg / 10.0)
    hard = D["base"] in ("blunt", "fall")
    react = "flinch"
    if part == "head":
        react = "head_snap"
        if hard and dmg > 2.5:
            body.effects.append(["dazed", round(min(0.9, 0.25 + dmg / 18.0), 2), 2.0 + dmg * 0.5])
        if hard and dmg > 6 and rng.random() < min(0.8, dmg / 30.0):
            body.effects.append(["concussion", round(min(1.0, dmg / 25.0), 2), 60.0 + dmg * 6])
            ev.append("concussion")
        if hard and not person and dt != "fist" and dmg > 5.0 and "knockout" not in ev and not body.immortal and rng.random() < min(0.6, (dmg - 5.0) / 24.0):
            out_cold(body, dmg)
            ev.append("knockout")
    elif part in ("abdomen", "pelvis"):
        react = "double"
        if hard:
            body.stamina = max(0.0, body.stamina - min(0.6, dmg / 25.0))       # the wind knocked out of them
            if part == "abdomen" and dmg > 2.5:
                body.effects.append(["winded", round(min(1.0, 0.3 + dmg / 16.0), 2), 2.5 + dmg * 0.35])
                ev.append("winded")
    elif part in ("chest", "back"):
        react = "stagger" if stag > 0.5 else "flinch"
        if hard and dmg > 7:
            body.effects.append(["winded", round(min(0.8, dmg / 22.0), 2), 2.0 + dmg * 0.2])
            ev.append("winded")
    elif part.endswith("arm") or part.endswith("hand"):
        react = "arm_hit"
        if (dmg > p["max"] * 0.3 or p["frac"]) and rng.random() < 0.65:
            ev.append("drop")
    elif part.endswith("thigh") or part.endswith("shin") or part.endswith("foot"):
        react = "leg_hit"
        if (p["frac"] or dmg > p["max"] * 0.45) and rng.random() < 0.7:
            ev.append("knockdown")
    if stag > 0.9 and react in ("stagger", "flinch", "double"):
        ev.append("stagger")
    # (sheer force: a mace, a heavy round, a railgun's slug take them off their feet)
    if stag > 0.75 and react in ("stagger", "double", "head_snap") and "knockdown" not in ev and rng.random() < (stag - 0.6) * 0.5:
        ev.append("knockdown")
    if D["base"] == "firearm" and dmg > 8:
        ev.append("cry" if rng.random() < 0.7 else "gasp")
    return react


def mark_for_classic(body, part, dmg, dtype, source, now, rng, face=0, u=None, v=None, ang=None):
    """The classic kinds Body.hit handles itself (blunt, cut, pierce, firearm, fall, burn, bite) leave their marks too."""
    D = info(dtype)
    if D.get("mark") and dmg > 0.5:
        sev = min(1.0, 0.15 + dmg / 20.0)
        add_mark(body, part, D["mark"], sev, now, face, u, v, ang, source, rng)


# ------------------------------------------------------------------------------------------------- anatomy lookups
def _nerves(part):
    from .body import PARTS
    return PARTS.get(part, (0, 0, 0, 0.5))[3]


def _bleed_factor(part):
    from .body import PARTS
    return PARTS.get(part, (0, 1.0))[1]


def _vital(part):
    from .body import PARTS
    return PARTS.get(part, (0, 0, 0.0))[2]


def _organs(part):
    from .body import ORGANS
    return ORGANS.get(part, [])


def _bone(part):
    from .body import BONES
    return BONES.get(part)


# ------------------------------------------------------------------------------------------------- describing it
WOUND_WORD = {"bruise": "a bruise", "welt": "a raised welt", "cut": "a cut", "stab": "a stab wound", "gsw": "a gunshot wound",
              "exit": "an exit wound", "pellet": "buckshot wounds", "burn": "a burn", "shock": "two small burns", "flare": "a red flare",
              "frost": "frostbite", "chem": "a chemical burn", "bite": "a bite"}
PART_WORD = {"head": "head", "neck": "neck", "chest": "chest", "abdomen": "belly", "pelvis": "hip", "back": "back",
             "l_upper_arm": "left arm", "r_upper_arm": "right arm", "l_forearm": "left forearm", "r_forearm": "right forearm",
             "l_hand": "left hand", "r_hand": "right hand", "l_thigh": "left thigh", "r_thigh": "right thigh", "l_shin": "left leg",
             "r_shin": "right leg", "l_foot": "left foot", "r_foot": "right foot", "buttocks": "backside"}


def wound_line(mk):
    return "%s on the %s" % (WOUND_WORD.get(mk.get("k"), "a wound"), PART_WORD.get(mk.get("p"), "body"))
