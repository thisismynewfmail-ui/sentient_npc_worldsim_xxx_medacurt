"""What lies under the skin: where a bullet, a point, an edge or a hard blow goes in, what it meets in there, and what comes of it.

A part of the body is taken as the box the browser draws: x -1 (their left) .. +1 (their right), y 0 (the top of the part) .. 1
(the bottom), z -1 (the front) .. +1 (the back).  INSIDE says where in that box the brain, the heart, the great vessels and the
rest of it lie (on a limb: as on the right one, -x the inner side; the left one is its mirror).  A hit has a place - face, u, v:
where the crosshair was, where the mark is on the skin - and a depth in centimetres, by what it was and how hard.  through()
follows it in and hurts what it meets; struck() is a hard thing, which goes in nowhere, but is felt further down.

  brain      out at once; most of it gone: dead on the spot; less: it swells, and they die in a minute or two without a doctor,
             or come round after a while, and are slow and groggy for hours
  heart      a few steps, a hand to the chest, down within ten seconds, dead within half a minute; a rifle's round: at once
  vessels    (the aorta and the great veins) unconscious in half a minute, dead in a minute
  lungs      air where it should not be: the breath gets shorter for as long as the hole is open; coughing blood.  Bound up, it
             stops, and gets better by itself
  windpipe   no voice, choking
  carotid    the head goes light at once; a minute or two
  spine      the legs are gone (from the neck: the arms as well): on the ground, wide awake.  Some of it comes back in hours, the
             limp stays for days
  liver, spleen, kidneys   bleeding nobody sees: they go pale and faint minutes later.  A bandage doesn't stop it, a doctor does
  gut, stomach, bladder    pain, being sick, and a fever the day after
  an artery in a limb      it spurts with the heartbeat until somebody binds it
  eyes, nose, jaw          half blind; a nosebleed; no word to be understood

It all happens in the world's time (an hour is fifty seconds), like the rest of the body (life/body.py).  Only for people, and
only for harm done in the world (Body.hit with a time): animals have their own (sim/beasts.py), and so has the Hollow.
What is going on in there is Body.inner: bleed (ml a second nobody sees), lung / air (the part with the hole in it), art
({part: [face, u, v, how much]}: an open artery), blind (the eyes that are gone: "l", "r"), nose (it bleeds, for so long),
cared (a doctor has seen to it).
"""
import math
import random

# how thick each part is, front to back (cm), and how many times as wide
THICK = {"head": (19.0, 0.85), "neck": (12.0, 1.0), "chest": (24.0, 1.5), "abdomen": (22.0, 1.5), "pelvis": (22.0, 1.6),
         "buttocks": (22.0, 1.6), "upper_arm": (10.0, 1.0), "forearm": (8.0, 1.0), "hand": (4.0, 2.0), "thigh": (16.0, 1.0),
         "shin": (11.0, 1.0), "foot": (8.0, 1.2)}
#          what, x0, x1, y0, y1, z0, z1
_TRUNK = [("cord", -0.05, 0.05, 0.0, 1.0, 0.55, 0.9)]
INSIDE = {
    # (the eyes sit low in the browser's heads, and the forehead is high: skin.js, face.js)
    "head": [("brain", -0.74, 0.74, 0.03, 0.64, -0.74, 0.82), ("stem", -0.36, 0.36, 0.64, 0.86, 0.05, 0.8),
             ("eye_r", 0.14, 0.74, 0.5, 0.73, -1.0, -0.62), ("eye_l", -0.74, -0.14, 0.5, 0.73, -1.0, -0.62),
             ("nose", -0.13, 0.13, 0.6, 0.8, -1.05, -0.7), ("jaw", -0.7, 0.7, 0.78, 1.0, -1.0, 0.2)],
    "neck": [("trachea", -0.2, 0.2, 0.0, 1.0, -0.92, -0.35), ("carotid", 0.2, 0.62, 0.0, 1.0, -0.6, 0.12),
             ("carotid", -0.62, -0.2, 0.0, 1.0, -0.6, 0.12), ("cord", -0.14, 0.14, 0.0, 1.0, 0.3, 0.75)],
    "chest": _TRUNK + [("heart", -0.3, 0.05, 0.43, 0.7, -0.62, 0.02), ("vessels", -0.08, 0.08, 0.13, 0.41, -0.35, 0.4),
                       ("vessels", -0.1, -0.03, 0.42, 1.0, 0.2, 0.45), ("lung", 0.13, 0.9, 0.05, 0.92, -0.84, 0.84),
                       ("lung", -0.9, -0.15, 0.05, 0.9, -0.84, 0.84)],
    "abdomen": _TRUNK + [("liver", 0.05, 0.92, 0.0, 0.46, -0.75, 0.5), ("stomach", -0.6, 0.02, 0.05, 0.45, -0.74, 0.05),
                         ("spleen", -0.93, -0.6, 0.02, 0.4, -0.1, 0.7), ("kidney", 0.26, 0.6, 0.3, 0.78, 0.35, 0.8),
                         ("kidney", -0.6, -0.26, 0.25, 0.73, 0.35, 0.8), ("gut", -0.78, 0.78, 0.44, 1.0, -0.74, 0.25),
                         ("vessels", -0.08, 0.08, 0.0, 0.9, 0.28, 0.5)],
    "pelvis": [("bladder", -0.28, 0.28, 0.15, 0.6, -0.74, -0.05), ("gut", -0.32, 0.32, 0.0, 0.7, 0.05, 0.6),
               ("artery", 0.44, 0.58, 0.15, 1.0, -0.6, 0.0), ("artery", -0.58, -0.44, 0.15, 1.0, -0.6, 0.0),
               ("cord", -0.06, 0.06, 0.0, 0.4, 0.55, 0.9)],
    "upper_arm": [("artery", -0.75, -0.42, 0.0, 1.0, -0.3, 0.45)],
    "forearm": [("artery", 0.36, 0.56, 0.5, 1.0, -0.85, -0.4), ("artery", -0.58, -0.42, 0.5, 1.0, -0.8, -0.3)],
    "thigh": [("artery", -0.58, -0.28, 0.0, 0.7, -0.66, 0.0)],
    "shin": [("artery", -0.2, 0.2, 0.0, 0.28, 0.25, 0.75)],
}
# the artery of each part: how much comes out of it (ml a second), at the least and at the most
ARTERY = {"pelvis": (9.0, 22.0), "thigh": (8.0, 20.0), "upper_arm": (4.0, 10.0), "forearm": (2.0, 5.0), "shin": (4.0, 9.0)}
ORGAN = {"brain": "brain", "stem": "brain", "eye_r": "eyes", "eye_l": "eyes", "trachea": "trachea", "carotid": "carotid", "cord": "spine",
         "heart": "heart", "lung": "lungs", "liver": "liver", "stomach": "stomach", "kidney": "kidneys", "gut": "intestines", "bladder": "bladder"}
PAIRED = ("brain", "lung", "carotid", "kidney")          # (from the side it may go through both halves of it)
TORN = 5.0                  # ml a second: over this much, bleeding inside goes on until a doctor stops it
LEGS = 0.45                 # under this much of the spine the legs are gone
MENDS = 0.0016              # ... and comes back at (a second)

#        depth (cm: at the least, for each point of damage), radius (of half the width), harm (at the least, points for all of it)
TRACK = {"bullet_lo": (12.0, 1.1, 0.03, 0.3, 55.0), "bullet_hi": (60.0, 1.0, 0.16, 0.75, 70.0), "kinetic": (200.0, 1.0, 0.24, 3.0, 50.0),
         "firearm": (14.0, 1.1, 0.04, 0.3, 52.0), "pellet": (6.0, 1.2, 0.03, 0.06, 50.0), "pierce": (3.5, 0.62, 0.03, 0.15, 42.0),
         "plasma": (1.5, 0.35, 0.1, 0.2, 70.0), "cut": (0.0, 0.29, 0.03, 0.1, 60.0), "chop": (0.0, 0.35, 0.06, 0.15, 45.0),
         "bite": (0.5, 0.2, 0.05, 0.05, 60.0)}
HARD = ("blunt", "fist", "fall")
SHUTS = {"pierce": 0.55, "bullet_lo": 0.35, "firearm": 0.35, "pellet": 0.75, "plasma": 0.8, "cut": 0.3, "bite": 0.8}


def part_of(part):
    return part[2:] if part[1:2] == "_" else part


def where(part, face, u, v):
    """(the region INSIDE knows, x, y, z, the way in: dx, dz) of a place on the skin."""
    k = part_of(part)
    face = 1 if part in ("back", "buttocks") else int(face or 0)
    if k == "back":                                         # (the back is the chest's and the belly's: person.js partAt)
        k, v = ("chest", v / 0.6) if v < 0.6 else ("abdomen", (v - 0.6) / 0.4)
    elif k == "buttocks":
        k = "pelvis"
    x, z, dx, dz = {0: (1.0 - 2.0 * u, -1.0, 0.0, 1.0), 1: (2.0 * u - 1.0, 1.0, 0.0, -1.0), 2: (-1.0, 2.0 * u - 1.0, 1.0, 0.0),
                    3: (1.0, 1.0 - 2.0 * u, -1.0, 0.0)}[face if face in (0, 1, 2, 3) else 0]
    if part[:2] == "l_":
        x, dx = -x, -dx
    return k, x, v, z, dx, dz


def depth_of(dt, dmg):
    """How far in (cm)."""
    a, b = TRACK[dt][:2]
    return a + b * dmg


def _bone(k, dt, dmg, x, z, rng):
    """What the bone in the way takes of the depth (cm; 99: it goes no further), and whether it gets into the skull."""
    if k == "head":
        if dt in ("bullet_hi", "kinetic"):
            return 0.0, True
        graze = abs(x) > 0.8 and abs(z) > 0.8
        p = {"bullet_lo": 0.93, "firearm": 0.95, "pellet": 0.55, "plasma": 0.35, "pierce": min(0.8, (dmg - 5.0) / 24.0),
             "cut": max(0.0, (dmg - 13.0) / 28.0), "chop": max(0.0, (dmg - 9.0) / 19.0), "bite": 0.02}.get(dt, 0.0)
        return (0.0, True) if rng.random() < p * (0.45 if graze else 1.0) else (99.0, False)
    if k == "chest":
        # (a blade meets a rib as often as the gap between two; nothing but a bullet goes through the breastbone)
        if dt in ("cut", "chop"):
            return (99.0, False) if rng.random() < (0.85 if dt == "cut" else 0.45) else (1.5, False)
        if dt in ("pierce", "bite") and (rng.random() < 0.34 or (abs(x) < 0.09 and z < -0.9)):
            return 7.0, False
        return (0.0, False) if dt not in ("pellet",) else (1.5, False)
    return 0.0, False


def _along(k, x, y, z, dx, dz, cm, radius, rng):
    """What a straight way in through the part meets: {what: how squarely 0..1}."""
    thick, wide = THICK.get(k, (15.0, 1.0))
    n = max(1, int(cm / 1.2))
    sx, sy, sz = rng.uniform(-0.05, 0.05), rng.uniform(-0.04, 0.04), rng.uniform(-0.05, 0.05)
    a, b = 2.4 / (thick * wide), 2.4 / thick                 # (1.2 cm on: so much of half the width, of half the thickness)
    met = {}
    boxes = INSIDE.get(k, ())
    for _ in range(min(n, 60) if cm > 0.0 else 0):
        x += dx * a + (0.0 if dx else sx * 0.5)
        z += dz * b + (0.0 if dz else sz * 0.5)
        y += sy * 0.25
        if abs(x) > 1.05 or abs(z) > 1.05:
            break
        for what, x0, x1, y0, y1, z0, z1 in boxes:
            if x0 - radius < x < x1 + radius and y0 - radius < y < y1 + radius and z0 - radius < z < z1 + radius:
                w = (what, x > 0 if what in PAIRED else False)
                met[w] = met.get(w, 0) + 1
    return {w: min(1.0, 0.45 + 0.2 * c) for w, c in met.items()}


def through(body, part, dmg, dt, face, u, v, rng, ang=None):
    """Something that goes in, there, that hard (dmg: what clothes and armour let through).  Hurts what it meets, and returns
    what that was, as events."""
    if dt not in TRACK or dmg <= 0.5:
        return []
    k, x, y, z, dx, dz = where(part, face, u, v)
    if k not in INSIDE:
        return []
    _, _, radius, base, per = TRACK[dt]
    less, skull = _bone(k, dt, dmg, x, z, rng)
    cm = depth_of(dt, dmg) - (0.0 if k == "head" else less)
    met, ev = {}, []
    # (an edge goes in all along its stroke)
    a = ang if ang is not None else rng.uniform(0.0, 3.14)
    for s in (0.0, -0.25, 0.25, -0.5, 0.5)[:{"cut": 5, "chop": 3}.get(dt, 1)]:
        ox, oy = math.cos(a) * s, math.sin(a) * s * 0.6
        for w, f in _along(k, x + (ox if dz else 0.0), y + oy, z + (ox if dx else 0.0), dx, dz, cm, radius, rng).items():
            met[w] = max(met.get(w, 0.0), f * (0.8 if s else 1.0))
    for (what, _), f in met.items():
        if what in ("brain", "stem") and not skull:
            continue                                        # (it stopped at the bone, or went round it)
        if (what == "cord" and rng.random() > 0.6) or (what == "artery" and dt == "plasma"):
            continue                                        # (beside it; it burns shut)
        _hurt(body, part, k, what, (base + dmg / per) * f * rng.uniform(0.65, 1.25), dt, face, u, v, ev)
        if what == "lung" and rng.random() < SHUTS.get(dt, 0.0):
            body.inner.pop("lung", None)                    # (a narrow wound: the muscle closes over it, and the air stays out)
    if k == "head" and skull and any(w[0] in ("brain", "stem") for w in met):
        p = body.parts[part]
        if not p["frac"]:
            p["frac"] = True
            ev.append("fracture:skull")
    return ev


def _lose(body, organ, loss):
    if organ in ("brain", "heart", "spine", "lungs"):
        loss *= body.luck
    body.organs[organ] = max(0.55 if body.immortal else 0.0, body.organs[organ] - loss)
    if "organ" not in body.inner:
        body.inner["organ"] = 1


def _bleeds_in(body, ml):
    body.inner["bleed"] = round(min(60.0, float(body.inner.get("bleed", 0.0)) + ml * (0.5 + 0.5 * body.luck)), 2)


def _hurt(body, part, k, what, loss, dt, face, u, v, ev):
    """One of the things in there, hit."""
    p, I = body.parts[part], body.inner
    burnt = dt == "plasma"
    o = ORGAN.get(what)
    if what in ("brain", "stem"):
        _lose(body, "brain", loss * (1.7 if what == "stem" else 1.15))
    elif what in ("eye_r", "eye_l"):
        s = "r" if what == "eye_r" else "l"
        _lose(body, "eyes", min(0.5, loss * 0.9))
        if loss > 0.42 and s not in I.get("blind", ""):
            I["blind"] = I.get("blind", "") + s
    elif what == "trachea":
        _lose(body, "trachea", loss * 0.8)
        I["air"] = part
        body.spo2 -= 4.0
        ev.append("choke")
    elif what == "carotid":
        _lose(body, "carotid", loss)
        p["bleed"] += (0.3 if burnt else 1.0) * (12.0 + 20.0 * min(1.0, loss))
        I.setdefault("art", {})[part] = [int(face), round(u, 2), round(v, 2), 1.0]
        body.effects.append(["dazed", 0.7, 12.0])
        ev.append("artery")
    elif what == "cord":
        _lose(body, "spine", max(0.35, loss) if k != "pelvis" else loss * 0.5)
        if body.organs["spine"] < LEGS:
            ev.append("legs")
            if "knockdown" not in ev:
                ev.append("knockdown")
        if k == "neck":
            I["neck"] = 1
            body.effects.append(["paralysis", 0.95, 40.0])
            ev.append("drop")
    elif what == "heart":
        _lose(body, "heart", loss)
        _bleeds_in(body, 6.0 + 14.0 * min(1.0, loss))
    elif what == "vessels":
        ml = (35.0 + 45.0 * min(1.0, loss)) * (0.35 if burnt else 1.0)
        p["bleed"] += ml * 0.4 * (0.5 + 0.5 * body.luck)
        _bleeds_in(body, ml * 0.6)
        ev.append("organ:vessels")
    elif what == "lung":
        _lose(body, "lungs", min(0.42, loss * 0.6))
        I["lung"] = part
        body.spo2 -= 5.0
        _bleeds_in(body, 0.6 + 1.6 * min(1.0, loss))
    elif what == "liver":
        _lose(body, o, loss * 0.8)
        _bleeds_in(body, (2.5 + 7.5 * min(1.0, loss)) * (0.3 if burnt else 1.0))
    elif what == "spleen":
        _bleeds_in(body, (3.0 + 6.0 * min(1.0, loss)) * (0.3 if burnt else 1.0))
        ev.append("organ:spleen")
    elif what == "kidney":
        _lose(body, o, min(0.5, loss * 0.6))
        _bleeds_in(body, 1.0 + 3.0 * min(1.0, loss))
    elif what in ("stomach", "gut", "bladder"):
        _lose(body, o, loss * 0.7)
        _bleeds_in(body, 0.3 + 1.2 * min(1.0, loss))
        p["infect"] = min(0.45, p["infect"] + 0.08 + 0.2 * min(1.0, loss))
        if what != "bladder":
            body.nausea = min(1.0, body.nausea + 0.25 + 0.3 * min(1.0, loss))
    elif what == "artery":
        a, b = ARTERY.get(k, (3.0, 7.0))
        p["bleed"] += a + (b - a) * min(1.0, loss)
        I.setdefault("art", {})[part] = [int(face), round(u, 2), round(v, 2), round(min(1.0, 0.35 + b / 30.0), 2)]
        ev.append("artery")
    elif what == "nose":
        nosebleed(body, ev, 0.8)
    elif what == "jaw":
        if not p["frac"]:
            p["frac"] = True
        I["jaw"] = 1
        ev.append("fracture:jaw")
    if o and "organ:" + o not in ev:
        ev.append("organ:" + o)


def nosebleed(body, ev, k):
    p = body.parts["head"]
    p["bleed"] += 0.35 + 0.5 * k
    p["dressed"] = False
    body.inner["nose"] = round(60.0 + 90.0 * k)
    if "nosebleed" not in ev:
        ev.append("nosebleed")


# ------------------------------------------------------------------------------------------------- a hard thing
def knocked(dmg, dt, face, u, v, rng):
    """A blow to the head: does it put them out?  The temple and the point of the chin sooner than the forehead."""
    x = abs(1.0 - 2.0 * (0.5 if u is None else u))
    v = 0.4 if v is None else v
    place = (1.25 if v < 0.75 else 1.1) if face in (2, 3) else 1.05 if face == 1 else 1.25 if v > 0.78 and x < 0.6 else 0.8 if v < 0.45 else 1.0
    if dt == "fist":
        p = min(0.35, (dmg - 1.9) / 11.0)
    elif dt in ("cut", "chop"):
        p = min(0.85, (dmg - 6.0) / (30.0 if dt == "cut" else 19.0))
    elif dt in ("blunt", "fall"):
        p = min(0.88, (dmg - 4.0) / 20.0)
    else:
        return False
    return rng.random() < p * place


def struck(body, part, dmg, dt, face, u, v, rng, ev):
    """A board, a club, a boot, the ground: what is felt under the place where it lands."""
    k, x, y, z, dx, dz = where(part, face, u, v)
    p, I = body.parts[part], body.inner
    front = dz > 0
    if k == "head":
        if front and 0.45 < y < 0.86 and abs(x) < 0.5 and rng.random() < min(0.85, 0.12 + dmg / 9.0):
            nosebleed(body, ev, min(1.0, dmg / 14.0))
        if front and 0.45 < y < 0.75 and 0.1 < abs(x) < 0.8 and dmg > 1.0:
            I["black"] = "".join(sorted(set(I.get("black", "") + ("r" if x > 0 else "l"))))      # (a black eye: it swells shut)
            _lose(body, "eyes", min(0.2, 0.03 + dmg * 0.012))
        if y > 0.76 and dmg > 7.0 and rng.random() < dmg / 40.0:
            p["frac"], I["jaw"] = True, 1
            ev.append("fracture:jaw")
        if dmg > 13.0 and (p["frac"] or rng.random() < (dmg - 13.0) / 30.0):
            # the skull gives, and what is under it is bruised: it goes on bleeding in there
            if not p["frac"]:
                p["frac"] = True
                ev.append("fracture:skull")
            _lose(body, "brain", min(0.75, (dmg - 9.0) / 38.0 * rng.uniform(0.4, 1.7)))
            ev.append("organ:brain")
        return
    if k == "neck":
        if front and abs(x) < 0.4 and dmg > 2.5:
            body.effects.append(["winded", round(min(1.0, 0.4 + dmg / 14.0), 2), 3.0 + dmg * 0.5])
            ev.append("choke")
            if dmg > 9.0 and rng.random() < (dmg - 7.0) / 22.0:
                _lose(body, "trachea", min(0.6, dmg / 40.0 * rng.uniform(0.6, 1.4)))
                I["air"] = part
                ev.append("organ:trachea")
        elif not front and dmg > 11.0 and rng.random() < (dmg - 9.0) / 60.0:
            _lose(body, "spine", rng.uniform(0.3, 0.7))
            I["neck"] = 1
            ev += ["organ:spine"] + (["legs", "knockdown"] if body.organs["spine"] < LEGS else [])
        return
    if k == "chest":
        if dz != 0.0 and abs(x) < 0.12 and not front and dmg > 13.0 and rng.random() < (dmg - 11.0) / 60.0:
            _lose(body, "spine", rng.uniform(0.25, 0.6))
            ev += ["organ:spine"] + (["legs", "knockdown"] if body.organs["spine"] < LEGS else [])
        elif p["frac"] and dmg > 9.0 and rng.random() < 0.35:
            # a broken rib's end in the lung
            _lose(body, "lungs", rng.uniform(0.08, 0.24))
            I["lung"] = part
            _bleeds_in(body, 0.6)
            ev.append("organ:lungs")
        elif front and -0.35 < x < 0.1 and 0.35 < y < 0.75 and dmg > 9.0 and rng.random() < 0.03:
            # right over the heart, at the wrong moment of its beat
            _lose(body, "heart", 0.3)
            body.hr = 210.0
            ev.append("arrhythmia")
        return
    if k == "abdomen" and dmg > 9.0:
        what = "spleen" if x < -0.45 and y < 0.5 else "liver" if x > 0.05 and y < 0.5 else "kidney" if not front and y < 0.8 else "gut"
        if rng.random() < (dmg - 7.0) / (30.0 if what in ("liver", "spleen") else 45.0):
            _hurt(body, part, k, what, rng.uniform(0.1, 0.35), dt, face, u, v, ev)


def splash(body, part, dmg, dt, face, u, v, ev):
    """Corrosion, fire, cold: what the eyes get of it."""
    if part == "head" and int(face or 0) == 0 and u is not None and v is not None and 0.4 < v < 0.8 and dmg > 1.5:
        _lose(body, "eyes", min(0.3, dmg * (0.03 if dt == "toxin" else 0.015)))
        if "organ:eyes" not in ev:
            ev.append("organ:eyes")


# ------------------------------------------------------------------------------------------------- what goes on in there
def tick(body, dt):
    """The bleeding nobody sees, a lung going down, a brain swelling, a heart giving out - and what mends.  Returns what shows
    of it: "cough"."""
    o, I, ev = body.organs, body.inner, []
    parts, luck, cared = body.parts, body.luck, I.get("cared", 0)
    if body.immortal:                                       # (it hurts, and gets better)
        for k in ("bleed", "lung", "air"):
            I.pop(k, None)
        cared = max(cared, 1.0)
    x = I.get("bleed")
    if x:
        body.blood = max(0.0, body.blood - x * dt)
        # (what is torn right open does not close by itself; a small one does, in a while)
        open_ = x > TORN and not cared
        x = x * max(0.0, 1.0 - (0.05 if cared else 0.0012 if open_ else 0.004) * dt) - (0.003 if open_ else 0.012) * dt
        if x > 0.05:
            I["bleed"] = x
        else:
            I.pop("bleed")
    h = o["heart"]
    if h < 0.8:
        o["heart"] = max(0.0, h - (0.012 + 0.05 * (0.8 - h)) * dt * luck) if not cared or h < 0.4 and not body.immortal else h + 0.002 * dt
    elif h < 1.0:
        o["heart"] = min(1.0, h + 0.0004 * dt)
    b = o["brain"]
    if b < 0.56 and not (cared and (b > 0.25 or body.immortal)):
        o["brain"] = max(0.0, b - (0.0012 + 0.028 * (0.56 - b)) * dt * luck * (0.6 if parts["head"]["dressed"] else 1.0))
    elif b < 1.0:
        o["brain"] = min(1.0, b + (0.0022 if b < 0.76 else 0.0003) * dt)
    g = o["lungs"]
    if g < 1.0:
        hole = I.get("lung")
        if hole is not None and not cared and not parts[hole]["dressed"]:
            o["lungs"] = max(0.1, g - 0.0032 * dt)
        else:
            I.pop("lung", None)
            o["lungs"] = min(1.0, g + (0.0014 if g < 0.8 else 0.0003) * dt)
    t = o["trachea"]
    if t < 1.0:
        hole = I.get("air")
        if hole is not None and not cared and not parts[hole]["dressed"] and t < 0.75:
            o["trachea"] = max(0.0, t - 0.0035 * dt)
        else:
            I.pop("air", None)
            o["trachea"] = min(1.0, t + (0.0014 if t < 0.8 else 0.0003) * dt)
    s = o["spine"]
    if s < 1.0:
        o["spine"] = min(1.0, s + (MENDS if s < LEGS + 0.05 else 0.0002) * dt)
        if s >= LEGS:
            I.pop("neck", None)
    e, top = o["eyes"], 1.0 - 0.5 * len(I.get("blind", ""))
    if e < top:
        o["eyes"] = min(top, e + 0.0006 * dt)
    elif I.get("black"):
        I.pop("black")
    for k in ("carotid", "liver", "stomach", "intestines", "kidneys", "bladder"):
        if o[k] < 1.0:
            o[k] = min(1.0, o[k] + 0.0003 * dt)
    art = I.get("art")
    if art:
        for k in [k for k in art if parts[k]["dressed"] or parts[k]["bleed"] < 1.2]:
            art.pop(k)
        if not art:
            I.pop("art")
    if I.get("jaw") and not parts["head"]["frac"]:
        I.pop("jaw")
    if "nose" in I:
        I["nose"] -= dt
        if I["nose"] <= 0.0 or parts["head"]["dressed"]:
            I.pop("nose")
    if (g < 0.86 or t < 0.8) and random.random() < dt * (0.05 + 0.22 * (1.0 - min(g, t))):
        ev.append("cough")
    if cared and "cared" in I:
        I["cared"] = cared = cared - dt
        if cared <= 0.0:
            I.pop("cared")
    if not any(k in I for k in ("bleed", "art", "lung", "air", "jaw", "nose", "cared")) and all(q >= (top if k == "eyes" else 1.0) - 1e-6 for k, q in o.items()):
        blind = I.get("blind")
        I.clear()                                           # (as good as new, but for an eye that is gone)
        if blind:
            I["blind"] = blind
    return ev


def fog(body):
    """How much of the mind is gone with it, 0..1 and more (Body.tick: consciousness)."""
    o = body.organs
    f = max(0.0, 0.93 - o["brain"]) * 2.3 + max(0.0, 0.75 - o["heart"]) * 1.9
    if "neck" in (body.inner.get("art") or ()):
        f += 0.22
    return f


def air(body):
    """How much less oxygen gets into the blood (points of saturation), over what the lungs' state alone comes to."""
    o = body.organs
    return max(0.0, 0.5 - o["lungs"]) * 80.0 + (1.0 - o["trachea"]) * 45.0 + (22.0 if body.inner.get("neck") and o["spine"] < 0.3 else 0.0)


def gait(body):
    """What it leaves of their pace: 0 with the legs gone."""
    o = body.organs
    s = o["spine"]
    if s < LEGS:
        return 0.0
    return min(1.0, 0.4 + 0.6 * (s - LEGS) / (1.0 - LEGS)) * (0.35 + 0.65 * min(1.0, max(0.0, o["lungs"] - 0.25) / 0.6)) \
        * (0.45 + 0.55 * min(1.0, o["trachea"] * 1.3)) * (0.4 + 0.6 * min(1.0, o["heart"] * 1.2))


def legs_back(body):
    """How long until they can get up again (s); 0: they can."""
    s = body.organs["spine"]
    return 0.0 if s >= LEGS else (LEGS + 0.01 - s) / MENDS


def breathless(body):
    """0..1, for the browser: how hard it is to get air."""
    o = body.organs
    return min(1.0, max(0.0, (0.95 - o["lungs"]) * 1.7, (0.95 - o["trachea"]) * 1.4))


def on_face(body):
    """Blood to be seen on their face: "n" out of the nose, "m" at the mouth - coughed up, or a jaw that is broken."""
    I, o = body.inner, body.organs
    f = "n" if "nose" in I else ""
    if not I.get("cared") and (o["lungs"] < 0.8 or o["trachea"] < 0.75 or o["stomach"] < 0.6 or I.get("jaw") and body.parts["head"]["bleed"] > 0.05):
        f += "m"
    return f


def cared(body, secs=900.0):
    """A doctor has been at it: the bleeding inside is tied off, the chest drained, the airway kept open."""
    I = body.inner
    if not I:
        return False
    I["cared"] = max(float(I.get("cared", 0.0)), secs)
    if "bleed" in I:
        I["bleed"] *= 0.35
    o = body.organs
    for k in ("lungs", "trachea"):
        if o[k] < 0.7:
            o[k] = min(0.7, o[k] + 0.2)
    return True


def eased(body, amount):
    """A healing draught (points, as for the wounds): it reaches in there as well."""
    I = body.inner
    if I.get("bleed"):
        I["bleed"] *= max(0.0, 1.0 - amount / 40.0)
    for k, v in body.organs.items():
        if v < 1.0 and I:
            body.organs[k] = min(1.0, v + amount / 110.0)


def grave(body):
    """0..1: how badly off they are with what is going on in there (what a doctor sees at once, and others when they go white)."""
    I, o = body.inner, body.organs
    if not I:
        return 0.0
    return min(1.0, max(breathless(body), float(I.get("bleed", 0.0)) / 6.0, (0.9 - o["heart"]) * 1.5, (0.75 - o["brain"]) * 1.8, (0.6 - o["spine"]) * 1.5,
                        0.4 if I.get("art") else 0.0, 0.32 if I.get("jaw") or o["stomach"] < 0.8 or o["intestines"] < 0.8 else 0.0))


def worst(body):
    """What of it a doctor would name first, or None."""
    I, o = body.inner, body.organs
    if not I:
        return None
    k = {"heart": 1.0 - o["heart"], "brain" if o["brain"] < 0.6 else "knock": (1.0 - o["brain"]) * 0.95, "jaw": 0.3 if I.get("jaw") else 0.0, "lungs": (1.0 - o["lungs"]) * 0.9, "throat": (1.0 - o["trachea"]) * 0.9,
         "spine": (1.0 - o["spine"]) * 0.85, "liver": (1.0 - o["liver"]) * 0.6, "gut": (2.0 - o["intestines"] - o["stomach"]) * 0.5,
         "bleeding": min(0.8, float(I.get("bleed", 0.0)) / 8.0), "eyes": (1.0 - o["eyes"]) * 0.5}
    w = max(k, key=k.get)
    return w if k[w] > 0.12 else None


def signs(body):
    """What somebody feels of it, and can see for themselves: [[key, words, 1 if it is urgent], ...], the worst first (the
    player's own body: the chips over the tray)."""
    I, o, out = body.inner, body.organs, []
    if I.get("art"):
        out.append(["artery", "An artery is open", 1])
    if o["heart"] < 0.8:
        out.append(["heart", "Your heart is failing", 1])
    if o["trachea"] < 0.75:
        out.append(["throat", "You can't get any air", 1])
    if float(I.get("bleed", 0.0)) > 0.4:
        out.append(["inside", "Bleeding inside", 1 if I["bleed"] > 2.0 else 0])
    if o["spine"] < LEGS:
        out.append(["legs", "You can't feel your legs", 1])
    elif o["spine"] < 0.9:
        out.append(["legs", "Weak in the legs", 0])
    if o["brain"] < 0.56:
        out.append(["head", "Your head is swimming", 1])
    elif o["brain"] < 0.92:
        out.append(["head", "Your head is swimming", 0])
    if I.get("lung"):
        out.append(["lung", "A hole in your lung", 1])
    elif o["lungs"] < 0.85:
        out.append(["lung", "Short of breath", 0])
    n = len(I.get("blind", ""))
    if n:
        out.append(["eyes", "Blind" if n > 1 else "Blind in one eye", 0])
    elif I.get("black"):
        out.append(["eyes", "An eye swollen shut", 0])
    if I.get("jaw"):
        out.append(["jaw", "Your jaw is broken", 0])
    return out[:5]


# ------------------------------------------------------------------------------------------------- the voice
RASP = ("Hhh...", "Khh- hhh...", "...", "Hhh- k- hhh...", "Kkh...")
JAW = (("p", "f"), ("b", "v"), ("m", "n"), ("t", "d"), ("s", "sh"), ("k", "g"))


def voiced(body, text):
    """What comes out of somebody's mouth, hurt like that: only air through a cut windpipe; with a lung gone a few words to a
    breath; nothing clear with a broken jaw."""
    if not text or not body.inner:
        return text
    o = body.organs
    if o["trachea"] < 0.62:
        return RASP[len(text) % len(RASP)]
    if body.inner.get("jaw"):
        t = text
        for a, b in JAW:
            t = t.replace(a, b).replace(a.upper(), b.capitalize())
        text = t.replace("shsh", "sh")
    k = breathless(body)
    if k > 0.4:
        n, out, run = (2 if k > 0.7 else 3), [], 0
        for w in text.split():
            run += 1
            if w[-1:] in ".,!?":
                run = 0
            elif run >= n:
                w, run = w + "...", 0
            out.append(w)
        text = " ".join(out)
        if text.endswith("..."):
            text = text[:-3] + "."
    return text


# ------------------------------------------------------------------------------------------------- in words
#          what a bystander sees in the log; what they themselves remember of it
WORDS = {"organ:brain": ("It goes through the skull.", "it went into my head"), "organ:heart": ("It is in the heart.", "it went into my heart"),
         "organ:vessels": ("One of the great vessels is open.", "the blood wouldn't stop"), "organ:carotid": ("The artery in the neck is open.", "the blood came out of my neck in spurts"),
         "legs": ("The legs go from under them.", "I couldn't feel my legs"), "organ:trachea": ("The windpipe is hit.", "I couldn't get any air"),
         "organ:lungs": ("The lung is hit.", "it went into my lung"), "organ:spine": ("The spine is hit.", "it got my spine"),
         "artery": ("It spurts with every heartbeat.", "the blood came in spurts"), "organ:liver": ("The liver is hit.", "I was bleeding inside"),
         "organ:spleen": ("The spleen is torn.", "I was bleeding inside"), "organ:kidneys": ("A kidney is hit.", "there was blood in my water for days"),
         "organ:intestines": ("The bowels are hit.", "it went into my guts"), "organ:stomach": ("The stomach is hit.", "it went into my stomach"),
         "organ:bladder": ("The bladder is hit.", "it went in low down"), "organ:eyes": ("The eye is hit.", "I couldn't see out of that eye"),
         "fracture:jaw": ("The jaw is broken.", "it broke my jaw"), "fracture:skull": ("The skull cracks.", "it cracked my skull"),
         "choke": ("They can't get any air.", "I couldn't breathe"), "nosebleed": ("Blood runs from the nose.", "my nose wouldn't stop bleeding")}


def tells(ev, own=False):
    """The worst of what was hit in there, in words (own: as they would tell it), or None."""
    return next((w[1 if own else 0] for k, w in WORDS.items() if k in ev), None)
