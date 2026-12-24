"""What goes through a plant.

A piece of cargo is a small dict; the plant keeps them all by id (flow.py):

    {"id", "k": kind, "at": where, "t": since when it has been in here, "nm": what it is called, ...}

      kind    what it is                                           besides
      unit    an android: somebody, in whatever shape they are     "aid"
      part    a body, an arm, a leg (parts.py)                     "part"; "gut": 1 when what was in it has been pulled out
      cube    what the compactor makes of either                   "aid" if there is somebody in it, "parts" [...], "sz" its edge, metres
      flat    what the jaw makes                                   "yield" {item: n}, "looks"
      shred   what the teeth make                                  "yield", "kg"
      metal   what the magnet lets go by, loose                    "yield"
      goods   what they had on them                                "items" [...]
      rags    what of that nobody would want                       "items"
      ingot   cast                                                 "item"
    and of what the great works make of them (stations2.py):
      face    a face, in one piece                                 "of" [its look], "who"
      shell   the plate off a chest                                "of"
      vox     what somebody spoke with                             "of", "who", "note"
      cord    what an arm was pulled by, wound                     "n" how many
      plate   somebody, rolled                                     "looks", "pin" how they lie, "fired"
      ware    what was made of it                                  "it" which (stations2.py WARES), "of", "who", "says"
      crate   the same, nailed up
    at        ["e", edge, metres along it] | ["s", station, n-th in it] | ["b", station, bay]

An android in here is in exactly one place, as everywhere (manager.py): its head says so too, android["pl"] = [the plant's key, the cargo's
id].  `Who` is one of them however near the player is: the person themselves when they are in the world, their record when not.
"""
from ...core.rng import clamp
from .. import LIMBS, SLOTS
from .. import catalog as K
from .. import parts as P
from .. import persona as AP

GRADES = "ABCDE"


class Who:
    """One of the androids in here: in the world, or only in the books."""

    def __init__(self, m, aid):
        self.m, self.id = m, aid
        self.n = m.person(aid)
        self.d = self.n.d if self.n is not None else m.mgr.load_record(aid)

    def __bool__(self):
        return bool(self.d) and bool((self.m.mgr.index.get(self.id) or {}).get("alive"))

    @property
    def ad(self):
        return self.d["android"]

    @property
    def first(self):
        return self.d.get("first") or "somebody"

    @property
    def torso(self):
        return (self.ad.get("parts") or {}).get("torso")

    @property
    def head(self):
        return (self.ad.get("parts") or {}).get("head")

    def awake(self):
        if self.n is not None:
            return not self.n.body.unconscious
        return bool((self.d.get("body") or {}).get("charge", 0.5) > 0.01 and not self.ad.get("off") and (self.head or {}).get("q", 0) > 0)

    def nerve(self):
        s = (self.n.stats if self.n is not None else self.d.get("stats")) or {}
        return float(s.get("courage", 0.5))

    # ---- what is done to them
    def off(self, slot, rough=0):
        """A part off them: the part, or None."""
        t = self.torso
        if t is None:
            return None
        if self.n is not None:
            q = self.m.take_off(self.n, slot, None, False, quiet=True)
        elif slot == "torso":
            P.degrade(t)
            self.ad["parts"]["torso"] = None
            q = t
        else:
            q = P.detach(t, slot)
        if q is None:
            return None
        if not rough:                                  # (a machine that is made for it loses nothing by it)
            q["q"] = min(5, q["q"] + 1)
        AP.hist(self.n if self.n is not None else _Bare(self.d), self.m.now(), "%s taken off by a machine" % {"torso": "body"}.get(slot, slot.replace("l_", "left ").replace("r_", "right ")))
        self.save()
        return q

    def hist(self, text):
        AP.hist(self.n if self.n is not None else _Bare(self.d), self.m.now(), text)

    def feel(self, emo, k, why, by=None):
        if self.n is not None and not self.n.body.unconscious:
            self.n.mind.feel(emo, k, by, why, None, self.m.now())

    def remember(self, kind, text, v=-0.8, imp=0.9, who=None):
        if self.n is not None and not self.n.body.unconscious:
            self.n.mind.remember(self.m.now(), kind, text, who, None, v, imp, tags=["android", "body", "violation"] if v < 0 else ["android"])

    def say(self, key, chance=1.0, force=True, **kw):
        if self.n is not None:
            return AP.say(self.m.mgr, self.n, key, chance, force=force, **kw)
        return ""

    def body(self, **kw):
        """Something about its insides: charge, coolant, glitch."""
        if self.n is not None:
            for k, v in kw.items():
                setattr(self.n.body, k, v)
        else:
            self.d.setdefault("body", {}).update(kw)

    def save(self, looks=True):
        """Everybody hears what it looks like now; and the books."""
        m = self.m
        if self.n is not None:
            self.n.retune()
            self.n._form = self.n.form()
            if looks:
                m.look_changed(self.n)
            m._sync(self.n)
        else:
            m.mgr._write(self.d)
            sm = m.mgr.index.get(self.id)
            if sm is not None:
                sm["thing"] = True

    def app(self):
        """What the browser builds it from, when it is not in this browser's world as a person."""
        ps = self.ad.get("parts") or {}
        t = ps.get("torso")
        return {"head": P.look(ps["head"]) if ps.get("head") else None, "body": P.look(t) if t else None, "outfit": (self.d.get("outfit") or {}) if t else {k: v for k, v in (self.d.get("outfit") or {}).items() if k in ("hat", "face")}}


class _Bare:
    """Enough of a person for persona.hist when there is only the record."""

    def __init__(self, d):
        self.ad = d["android"]


# ---------------------------------------------------------------------------------------------------------------- what a thing is worth
def tally(*parts):
    """{item: how many} of what is left when all of it has been through the teeth."""
    out = {}
    for q in parts:
        for k, n in P.scrap_yield(q) if q else ():
            out[k] = out.get(k, 0) + n
    return out


def kilos(c, w=None):
    if c["k"] == "unit" and w:
        return round(sum(P.mass(x) for x in (w.head, w.torso) if x), 1)
    if c["k"] == "part":
        return round(P.mass(c["part"]), 1)
    if c["k"] == "cube":
        return round(sum(P.mass(x) for x in c.get("parts") or ()), 1)
    return float(c.get("kg") or 1.0)


def edge_of(parts):
    """How long the side of the cube is that they make: a head is a loaf, a labourer a crate."""
    kg = sum(P.mass(q) for q in parts if q)
    return round(clamp(0.235 * max(2.0, kg) ** (1.0 / 3.0), 0.34, 0.94), 3)


def grade(w):
    """What the ring says: a letter, and a number for each part - (letter, {slot: q}, why)."""
    q = {}
    t = w.torso
    if w.head:
        q["head"] = int(w.head["q"])
    if t:
        q["torso"] = int(t["q"])
        for s in LIMBS:
            x = (t.get("on") or {}).get(s)
            if x:
                q[s] = int(x["q"])
    if t is None:
        v = q.get("head", 0)
        return GRADES[int(clamp(5 - v, 0, 4))], q, "a head"
    body = [v for k, v in q.items() if k != "head"]
    miss = sum(1 for s in LIMBS if P.takes(t, s) and s not in q)
    v = sum(body) / max(1, len(body)) - 0.35 * miss
    g = "A" if v >= 4.4 else "B" if v >= 3.3 else "C" if v >= 2.3 else "D" if v >= 1.2 else "E"
    return g, q, "%d of six sound" % sum(1 for x in q.values() if x >= 3)


def of_part(q):
    """A letter for a loose part."""
    return GRADES[int(clamp(5 - int(q["q"]), 0, 4))]


def looks_of(c, w=None):
    """The looks a piece of cargo is drawn from (parts.look): what is in it."""
    if c["k"] in ("cube", "flat", "plate"):
        return list(c.get("looks") or ())
    if c["k"] == "part":
        return [P.look(c["part"])]
    if c["k"] in ("face", "shell", "vox", "cord", "ware", "crate"):
        return [q for q in c.get("of") or () if q]
    return []


def show(c, m):
    """What the browser is told of it (web/js/android/plant/cargo.js)."""
    out = {"id": c["id"], "k": c["k"], "nm": c.get("nm")}
    for k in ("sz", "gut", "strap", "hung", "grade", "tag", "n", "blind", "bare", "it", "lid", "from", "to", "bay", "pin", "lie", "fired", "note", "cell"):
        if c.get(k):
            out[k] = c[k]
    if c.get("aid"):
        out["aid"] = c["aid"]
        w = Who(m, c["aid"])
        if w:
            a = w.app()
            out.update({k: v for k, v in a.items() if v})
            out["cls"] = w.ad["cls"]
            out["on"] = 1 if w.awake() else 0
            out["nerve"] = round(w.nerve(), 2)
            out["sex"] = (w.d.get("phen") or {}).get("sex", "f")
    lk = looks_of(c)
    if lk:
        out["of"] = lk
    if c["k"] in ("goods", "rags"):
        out["it"] = [i.get("k") for i in c.get("items") or ()][:6]
    elif c["k"] == "ingot":
        out["it"] = c["item"]
    return out


__all__ = ["Who", "tally", "kilos", "edge_of", "grade", "of_part", "show", "GRADES", "SLOTS", "K"]
