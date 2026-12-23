"""Parts: heads, torsos, arms and legs as things.

A part is a small dict - on an android, in a pack, on a heap - always the same one:

    {"c": class, "m": model index, "s": slot, "q": 5..0, "hp": 1..0, "g": pattern digits, "u": the unit it was made for,
     "y": the year it was made, "on": {limb slot: part} (a torso: the limbs still on it), "col": {...} (a repaint),
     "of": whose colours those are (livery.py)}

**Quality** runs from 5 (pristine) to 1 (visibly wrecked, more machine than shell); at 0 it is broken: it holds nobody up, cannot
be put on, and only a factory can bring it back.  A part loses one whenever it is taken off (off the torso for a limb, off the
head for a torso - the head itself loses nothing by it), and as harm uses it up: "hp" is what is left of the quality it has now.
(Garments count the other way, 1 best; an item's "q" is never used for a part, so the two can't be mistaken for each other.)

**Every socket is the same socket.**  Any limb goes on any torso and any torso under any head, of whatever class; what comes of it
- the weight, the reach, the wrong hands - is body.py's to work out and persona.py's to have feelings about.  A left arm is a
left arm, though; and a tracked chassis has no hips to hang a leg from.
"""
from ..core.rng import clamp
from . import SLOTS, LIMBS, SLOT_NAMES, Q_NAMES, HEAD, PART
from . import catalog as K

CLS_CODE = {"basic": "b", "fembot": "f", "nandroid": "n", "labor": "l", "tracked": "t", "errand": "o"}
SLOT_CODE = {"head": "h", "torso": "t", "l_arm": "la", "r_arm": "ra", "l_leg": "ll", "r_leg": "rl"}
QF = {5: 1.0, 4: 0.93, 3: 0.8, 2: 0.6, 1: 0.36, 0: 0.0}           # what a part of each quality still does
# how each slot shares a class's strength and weight
MASS = {"head": 0.09, "torso": 0.41, "l_arm": 0.08, "r_arm": 0.08, "l_leg": 0.17, "r_leg": 0.17}
HP = {"head": 65.0, "torso": 200.0, "l_arm": 70.0, "r_arm": 70.0, "l_leg": 85.0, "r_leg": 85.0}
NO_LEGS = ("tracked", "errand")


def make(cls, mdl, slot, q=5, g=None, unit=None, year=None, hp=1.0, col=None):
    p = {"c": cls, "m": int(mdl), "s": slot, "q": int(clamp(q, 0, 5)), "hp": round(clamp(hp, 0.02, 1.0), 3), "g": g or "777777700000", "u": unit}
    if year is not None:
        p["y"] = int(year)
    if col:
        p["col"] = dict(col)
    if slot == "torso":
        p["on"] = {}
    return p


def ok(p):
    """A part as the game can use it (whatever a save or a message put there)."""
    return isinstance(p, dict) and p.get("c") in K.CLASS and p.get("s") in SLOTS and isinstance(p.get("q"), (int, float))


def is_part(it):
    return bool(it) and it.get("k") in (PART, HEAD) and ok(it.get("ap"))


def has_legs(torso):
    """Has this torso hips to hang legs from (a tracked chassis has not)?"""
    return bool(torso) and torso.get("c") not in NO_LEGS


def goes_on(torso):
    """"roll on tracks", "get about on two iron stilts": how one without legs does it."""
    ch = K.chassis(torso["c"], torso["m"]) if torso else None
    return "get about %s, as a %s does" % (ch[4], K.model(torso["c"], torso["m"])["name"].lower()) if ch else "roll on tracks"


def takes(torso, slot):
    return bool(torso) and (slot in ("l_arm", "r_arm") or (slot in ("l_leg", "r_leg") and has_legs(torso)))


# ------------------------------------------------------------------------------------------------------------ words
def name(p):
    m = K.model(p["c"], p["m"])
    base = "%s %s" % (m["name"], SLOT_NAMES[p["s"]])
    if p["s"] == "torso":
        on = [s for s in LIMBS if (p.get("on") or {}).get(s)]
        if p["c"] in NO_LEGS:
            base = "%s chassis" % m["name"]
        elif len(on) >= 3:
            base = "%s body" % m["name"]
        elif on:
            base = "%s torso (%s)" % (m["name"], ", ".join(SLOT_NAMES[s] for s in on))
    return base


def q_word(p):
    return Q_NAMES.get(int(p.get("q", 0)), "?")


WORDS = {5: ("spotless", "as new", "polished"), 4: ("sound", "well kept", "a little scuffed"), 3: ("worn", "scratched", "loose in the joint"),
         2: ("failing", "cracked", "missing half its plates"), 1: ("a wreck", "bare frame and hanging wire", "held on by its cables"),
         0: ("dead", "broken past use")}


def words(p, pick=0):
    w = WORDS[int(clamp(p.get("q", 0), 0, 5))]
    return w[pick % len(w)]


def look(p):
    """What the browser needs to draw it, as one short string: class.model.slot.quality.genes[.shell-accent] and, for a torso, the
    limbs still on it after a '+' each (web/js/android/designs.js parseLook reads it)."""
    s = "%s.%d.%s.%d.%s" % (CLS_CODE.get(p["c"], "b"), int(p["m"]), SLOT_CODE.get(p["s"], "t"), int(clamp(p.get("q", 0), 0, 5)), p.get("g") or "777777700000")
    col = p.get("col") or {}
    if col:
        s += "." + "-".join("%s%s" % (k, str(v).lstrip("#")) for k, v in sorted(col.items()) if v)
    for sl in LIMBS:
        q = (p.get("on") or {}).get(sl)
        if q:
            s += "+" + look(q)
    return s


# ------------------------------------------------------------------------------------------------------------ what it can do
def factor(p):
    """0..1: how much of its work a part still does."""
    if not p:
        return 0.0
    q = int(clamp(p.get("q", 0), 0, 5))
    lo = QF[max(0, q - 1)] if q > 0 else 0.0
    return QF[q] - (QF[q] - lo) * (1.0 - clamp(p.get("hp", 1.0))) * 0.5


def power(p):
    return K.CLASS[p["c"]]["power"] * factor(p) if p else 0.0


def dex(p):
    return K.CLASS[p["c"]]["dex"] * factor(p) if p else 0.0


def mass(p):
    if not p:
        return 0.0
    m = K.CLASS[p["c"]]["mass"] * (0.75 if p["c"] in NO_LEGS and p["s"] == "torso" else MASS[p["s"]])
    return m + sum(mass(x) for x in (p.get("on") or {}).values())


def hp_max(p):
    return HP[p["s"]] * K.CLASS[p["c"]]["stuff"]["hp"] if p else 1.0


# ------------------------------------------------------------------------------------------------------------ wear
def degrade(p, n=1):
    """A quality lost (it was taken off, or used up).  Returns the new one."""
    p["q"] = int(clamp(int(p.get("q", 0)) - n, 0, 5))
    p["hp"] = 1.0
    return p["q"]


def hurt(p, dmg):
    """Harm on a part, in the body's points.  Returns how many qualities it cost."""
    if p["q"] <= 0:
        return 0
    lost = 0
    # what one quality of it bears: a fifth of the whole, the last ones less
    p["hp"] = p.get("hp", 1.0) - dmg / max(4.0, hp_max(p) * 0.34)
    while p["hp"] <= 0.0 and p["q"] > 0:
        p["q"] -= 1
        lost += 1
        p["hp"] += 1.0
    if p["q"] <= 0:
        p["q"], p["hp"] = 0, 1.0
    p["hp"] = round(clamp(p["hp"], 0.02, 1.0), 4)
    return lost


def value(p):
    """What it is worth on a counter."""
    if not ok(p):
        return 1.0
    v = K.price_of(p["c"], p["m"]) * K.SLOT_SHARE[p["s"]] * {5: 1.0, 4: 0.8, 3: 0.55, 2: 0.32, 1: 0.14, 0: 0.05}[int(clamp(p["q"], 0, 5))]
    return round(v + sum(value(x) for x in (p.get("on") or {}).values()), 1)


def repair_cost(p, to=None):
    """What a factory asks to bring it up to a quality (by default one better)."""
    q = int(clamp(p.get("q", 0), 0, 5))
    to = min(5, q + 1) if to is None else int(clamp(to, 0, 5))
    base = K.price_of(p["c"], p["m"]) * K.SLOT_SHARE[p["s"]]
    # the first steps back from ruin cost most; a part that is only a little worn within its quality is touched up for less
    steps = {0: 0.22, 1: 0.16, 2: 0.13, 3: 0.11, 4: 0.10}
    c = sum(base * steps[k] for k in range(q, to))
    if q >= to and p.get("hp", 1.0) < 0.98:
        c = base * 0.06 * (1.0 - p.get("hp", 1.0))
    return round(max(2.0, c), 1) if (c > 0) else 0.0


def scrap_yield(p):
    """What is left of a part when the press has had it: [(item key, count)]."""
    k = {"head": 0.7, "torso": 2.2}.get(p["s"], 1.0) * {"labor": 2.0, "tracked": 1.8, "basic": 1.1}.get(p["c"], 0.7)
    out = [("scrap_metal", max(1, int(round(2 * k))))]
    if p["q"] >= 1:
        out.append(("wire", max(1, int(round(1.2 * k)))))
    if p["q"] >= 2:
        out.append(("gear", max(1, int(round(0.9 * k)))))
    if p["q"] >= 3 or p["s"] == "head":
        out.append(("servo_core", 1))
    if p["s"] == "head":
        out.append(("persona_lattice", 1))
    for x in (p.get("on") or {}).values():
        out += scrap_yield(x)
    tot = {}
    for a, n in out:
        tot[a] = tot.get(a, 0) + n
    return sorted(tot.items())


# ------------------------------------------------------------------------------------------------------------ as items
def item(p, aid=None, nm=None):
    """The part as something to carry.  aid: whose head it is (the person in it: npcs/<aid>.json)."""
    it = {"k": HEAD if p["s"] == "head" else PART, "n": 1, "ap": p, "name": nm or name(p), "value": value(p), "look": look(p)}
    if aid:
        it["aid"] = aid
    return it


def refresh(it):
    """An item's name and price after its part changed."""
    if is_part(it):
        if not it.get("aid"):
            it["name"] = name(it["ap"])
        it["value"] = value(it["ap"])
        it["look"] = look(it["ap"])
    return it


def detach(torso, slot):
    """A limb off a torso: it loses a quality; the torso does not.  Returns the limb (or None)."""
    p = (torso.get("on") or {}).pop(slot, None)
    if p is None:
        return None
    degrade(p)
    return p


def attach(torso, slot, p):
    """A limb onto a torso.  Returns "" or why it can't be."""
    if not ok(p) or p["s"] != slot:
        return "That is a %s." % SLOT_NAMES.get((p or {}).get("s"), "part of something else")
    if p["q"] <= 0:
        return "It is broken: it needs a factory before it will hold."
    if not takes(torso, slot):
        return "There are no hips on that to hang a leg from." if slot in ("l_leg", "r_leg") else "There is nothing there to fasten it to."
    on = torso.setdefault("on", {})
    if on.get(slot):
        return "There is one there already."
    on[slot] = p
    return ""


def copy_part(p):
    q = dict(p)
    if "on" in p:
        q["on"] = {s: copy_part(x) for s, x in (p.get("on") or {}).items()}
    if "col" in p:
        q["col"] = dict(p["col"])
    return q
