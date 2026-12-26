"""The person: an NPC whose body is an android's (life/npc.py NPC, body.py AndroidBody).

Everything they are is in the head part: the record (npcs/<id>.json) is the persona, "android" in it the hardware:

    {"cls", "mdl": the head's class and model (who it was made as), "serial", "maker", "made": year, "gen": its pattern's digits,
     "parts": {"head": part, "torso": part or None (its limbs on it: parts.py)}, "own": whose it is, "gov": the governor's grip 0..1,
     "at": what it is mounted in (machines.py) or None, "carried": who has it in hand or pack, "off": switched off,
     "home": the parts it was made with (serial of the unit), "hist": what has been done to it, newest last, "wired": on a line}

Every one counts as a grown-up of the simulation's age rules (their work, their manner); the years since they were made are
"made".  adult() is False all the same: it is what courtship, intimacy and pregnancy ask, and those are for people - an android's
menu offers no flirting, nobody's attraction ever lands on one and none of theirs on anybody.
"""
from ..core.rng import clamp, hash64
from ..life.npc import NPC
from . import SLOTS, LIMBS
from . import catalog as K
from . import genome as AG
from . import parts as P
from .body import AndroidBody


# how much of its height each kind's parts are: a head, a body (with its neck), a leg - metres, as web/js/android draws them
SIZE = {"basic": (0.39, 0.58, 0.715), "fembot": (0.34, 0.66, 0.75), "nandroid": (0.365, 0.63, 0.71), "labor": (0.36, 0.73, 0.88), "tracked": (0.29, 0.65, 0.0), "errand": (0.31, 0.6, 0.0)}


class AndroidNPC(NPC):
    def __init__(self, d):
        d.setdefault("phen", AG.phenotype(_genome(d), d["android"]["cls"], d["android"]["mdl"]))
        super().__init__(d)
        self.tilt = list((d["android"].get("rest") or [0.0, 0.0]))        # how a head lies: [pitch, roll]
        self.eye_h = 1.55
        if self.ad.get("tune"):
            _tuned(self)
        self.retune()

    @property
    def ad(self):
        return self.d["android"]

    @property
    def sex(self):
        """Neither: they were made, not born.  Whatever asks this to pair people off, breed or take them finds nothing here
        (phen["sex"] is only the cut of the shell: whose clothes hang right on it)."""
        return "n"

    @property
    def thing(self):
        """Is it, for the moment, something people step over and carry about?  (Then it has no brain of its own running: it cannot
        do anything about anything.  manager.py keeps it.)"""
        ad = self.d["android"]
        return bool(ad.get("at") or ad.get("carried") or ad.get("pl")) or self.form() != "whole"

    def _body_kw(self):
        return {"mass": self.phen.get("weight", 60.0), "height": self.phen.get("height", 1.7), "sex": self.phen.get("sex", "f")}

    def _new_body(self):
        return AndroidBody(self.d["android"], **self._body_kw())

    def _load_body(self, saved):
        return AndroidBody.load(saved, self.d["android"], **self._body_kw())

    def refresh_phenotype(self):
        self.phen = AG.phenotype(self.genome, self.ad["cls"], self.ad["mdl"])
        if self.ad.get("tune"):
            _tuned(self)                          # (somebody has been at the screws: dark.py)
        self.body.height, self.body.mass = self.phen["height"], self.phen["weight"]
        self.remeasure()

    # ---- the shape it is in
    def part(self, slot):
        return self.body.part(slot)

    def form(self):
        """What there is of them: "head" (that, alone), "bust" (a torso and no way to move it), "whole" (anything that can) - or "cube":
        all of it, in a shape it did not choose (plant/flow.py)."""
        if self.d["android"].get("cube"):
            return "cube"
        ps = self.body.ad.get("parts")
        t = ps.get("torso") if ps else None
        if t is None:
            return "head"
        # (whole if body.gait() says anything at all - read off the parts themselves: everybody asks this of everybody, hundreds of times a step)
        if t["c"] in P.NO_LEGS:
            return "whole" if t["q"] > 0 else "bust"
        on = t.get("on")
        if on:
            for s in LIMBS:
                p = on.get(s)
                if p and p.get("q", 0) > 0:
                    return "whole"
        return "bust"

    def carryable(self):
        """Can it be picked up and carried like a thing?  A head, or a head and torso with no limb left on it - and not
        a frame that takes a crane."""
        if self.ad.get("cube"):
            return self.ad["cube"]["sz"] <= 0.62
        t = self.part("torso")
        if t is None:
            return True
        return not any((t.get("on") or {}).get(s) for s in LIMBS) and P.has_legs(t)

    def remeasure(self):
        """Its height and the height of its eyes, from what it stands on (sim units: metres)."""
        t = self.part("torso")
        h = self.part("head")
        head_h = SIZE.get((h or {}).get("c"), SIZE["basic"])[0]
        if self.ad.get("cube"):
            self.tall = self.ad["cube"]["sz"]
            self.eye_h = self.tall * 0.62
            return
        if t is None:
            self.eye_h, self.tall = 0.2, head_h
            return
        ch = K.chassis(t["c"], t["m"])
        tors = ch[0] if ch else SIZE[t["c"]][1]
        legs = 0.0
        if P.has_legs(t):
            on = [(t.get("on") or {}).get(s) for s in ("l_leg", "r_leg")]
            legs = max([SIZE[x["c"]][2] for x in on if x] or [0.0])
        self.tall = tors + legs + head_h
        self.eye_h = self.tall - head_h * 0.5 if self.form() == "whole" and self.body.gait() != "crawl" else min(0.8, tors * 0.5 + 0.2) if legs == 0 else 0.45

    def retune(self):
        """After anything about the hardware changed: how strongly the mind feels, how tall it is, what it can do."""
        c = K.CLASS[self.ad["cls"]]
        self.mind.set_persona((self.phen or {}).get("temper"), self.tags, self.values)
        loose = 1.0 + 0.7 * max(0.0, 0.5 - float(self.ad.get("gov", 0.5)))            # (a governor that has let go: more gets through)
        self.mind.react = {k: round(max(0.03, min(1.7, v * c["feel"] * loose)), 3) for k, v in self.mind.react.items()}
        if c["feel"] < 0.3:
            self.mind.baseline = {}
        self.body.ad = self.ad
        self.body._mirror()
        self.stats["strength"] = round(clamp(self.body.strength()), 3)
        self.stats["agility"] = round(clamp(self.body.dexterity() * 0.6 + self.body.mobility() * 0.4), 3)
        self.remeasure()

    # ---- what the rest of the game asks a person
    def adult(self):
        return False

    def walk_speed(self):
        return max(0.12, 1.75 * self.body.mobility())

    def modesty_exposure(self):
        return 0.0                        # a shell is not skin: nobody is undressed who was made so (what they feel about it: persona.py)

    def attraction_view(self):
        v = super().attraction_view()
        v["age"] = 0                      # (persona.attraction: nothing, either way)
        return v

    def style_score(self):
        return super().style_score() if self.outfit else 0.5

    def can_wear(self):
        t = self.part("torso")
        return bool(t) and K.CLASS[t["c"]]["wears"] and P.has_legs(t)

    def label(self):
        return K.model(self.ad["cls"], self.ad["mdl"])["name"]

    def to_json(self, full=True):
        d = super().to_json(full)
        d["android"]["rest"] = [round(v, 3) for v in self.tilt]
        return d

    def appearance(self):
        """What the browser builds the figure from: each part's look (parts.look), and the clothes over them."""
        ps = self.ad.get("parts") or {}
        t = ps.get("torso")
        app = {"android": 1, "cls": self.ad["cls"], "sex": self.phen["sex"], "age": 30, "h": round(self.tall, 3), "seed": hash64(self.id) % 100000,
               "head": P.look(ps["head"]) if ps.get("head") else None, "body": P.look(t) if t else None,
               "outfit": self.outfit if self.can_wear() else self._hat_only(), "dirt": round(1.0 - self.body.hygiene, 1)}
        if self.ad.get("rig") and t is None:
            app["rig"] = self.ad["rig"]
        if self.ad.get("cube"):
            app["cube"] = self.ad["cube"]
        if self.ad.get("blind"):
            app["blind"] = 1
        # (enough of a person's fields that anything which only knows people still has somebody to draw)
        p = self.phen
        app.update({"w": p["weight"], "fat": p["body_fat"], "build": p["build"], "skin": p["skin"], "eye": p["eye"], "hair": p["hair"], "hairtex": p["hair_texture"],
                    "hairstyle": {"style": "bob" if p["sex"] == "f" else "bald", "length": "short", "facial": "none"}, "face": p["face"], "traits": [], "form": p.get("form")})
        return app

    def _hat_only(self):
        """A head keeps what is on the head."""
        return {k: v for k, v in (self.outfit or {}).items() if k in ("hat", "face")}


def _tuned(n):
    from .dark import tuned
    tuned(n)


def _genome(d):
    from ..life.genome import Genome
    g = Genome.from_json(d.get("genome"))
    if g is None or g.species != "android":
        import random
        g = AG.cast(random.Random(hash64(str(d.get("id") or ""), "pattern")), d["android"]["cls"], d["android"]["mdl"])
        d["genome"] = g.to_json()
    return g


def missing(n):
    """The limb slots this one ought to have something on and hasn't."""
    t = n.part("torso")
    if t is None or not P.has_legs(t):
        return []
    return [s for s in LIMBS if not (t.get("on") or {}).get(s)]


def foreign(n):
    """[(slot, part)] that were not made for this unit."""
    me = n.ad.get("serial")
    return [(s, n.part(s)) for s in SLOTS if s != "head" and n.part(s) and n.part(s).get("u") != me]
