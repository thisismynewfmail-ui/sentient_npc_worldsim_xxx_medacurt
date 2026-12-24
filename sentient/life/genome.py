"""Genome engine shared by people, animals and plants.

Diploid loci grouped into linkage groups (chromosomes).  Meiosis picks one
homologue per group with crossovers between neighbouring loci, so linked
traits tend to travel together.  Allele kinds:
  * additive   : float effects summed over several loci (polygenic traits such
                 as height, skin melanin, face shape, temperament)
  * mendelian  : symbolic alleles with a dominance order (eye colour, red hair,
                 dimples, freckles...)
  * blend      : incomplete dominance; phenotype is the mean (flower colours)
Humans carry X/Y sex chromosomes; X-linked recessive traits (colour
blindness) express in males with one copy.  Every generation a small chance
of mutation nudges additive alleles or swaps symbolic ones, so children
always look slightly different from their parents.
"""
import math
import random

from ..core.rng import clamp, hash64


def L(name, kind, group, init, **kw):
    d = {"name": name, "kind": kind, "group": group, "init": init}
    d.update(kw)
    return d


# ---------------------------------------------------------------------------
# human loci.  init: callable(rng, ancestry) -> allele
def _add(sd=0.5):
    return lambda r, anc: r.gauss(0.0, sd)


def _anc_add(key, sd=0.35):
    return lambda r, anc: r.gauss(anc.get(key, 0.0), sd)


def _pick(table_key, default):
    def f(r, anc):
        tab = anc.get(table_key) or default
        tot = sum(w for _, w in tab)
        x = r.random() * tot
        for a, w in tab:
            x -= w
            if x <= 0:
                return a
        return tab[-1][0]
    return f


EYE_DOM = ["B", "G", "b"]          # brown > green > blue
HAIR_DOM = ["D", "L", "r"]         # dark > light > red (MC1R recessive)
HUMAN_LOCI = []
for i in range(6):
    HUMAN_LOCI.append(L("height%d" % i, "additive", 1 + i % 3, _anc_add("height", 0.45)))
for i in range(4):
    HUMAN_LOCI.append(L("build%d" % i, "additive", 4 + i % 2, _anc_add("build", 0.45)))
for i in range(3):
    HUMAN_LOCI.append(L("fat%d" % i, "additive", 5, _anc_add("fat", 0.45)))
for i in range(2):
    HUMAN_LOCI.append(L("frame%d" % i, "additive", 4 + i, _anc_add("frame", 0.45)))     # body form: classic, slim, skinny, sturdy
for i in range(6):
    HUMAN_LOCI.append(L("mel%d" % i, "additive", 6 + i % 3, _anc_add("melanin", 0.3)))
HUMAN_LOCI += [
    L("eye1", "mendelian", 9, _pick("eyes", [("B", 0.55), ("G", 0.15), ("b", 0.3)]), dom=EYE_DOM),
    L("eye2", "mendelian", 9, _pick("eyes", [("B", 0.55), ("G", 0.15), ("b", 0.3)]), dom=EYE_DOM),
    L("hair1", "mendelian", 10, _pick("hair", [("D", 0.6), ("L", 0.3), ("r", 0.1)]), dom=HAIR_DOM),
    L("hair2", "mendelian", 10, _pick("hair", [("D", 0.6), ("L", 0.3), ("r", 0.1)]), dom=HAIR_DOM),
    L("curl", "additive", 10, _anc_add("curl", 0.4)),
    L("hairthick", "additive", 11, _anc_add("hairthick", 0.4)),
    L("bald", "additive", 11, _add(0.5)),
    L("freckle", "mendelian", 12, lambda r, a: "F" if r.random() < 0.2 + a.get("freckles", 0.0) else "f", dom=["F", "f"]),
    L("dimple", "mendelian", 12, lambda r, a: "D" if r.random() < 0.25 else "d", dom=["D", "d"]),
    L("cleft", "mendelian", 13, lambda r, a: "C" if r.random() < 0.12 else "c", dom=["C", "c"]),
    L("myopia", "additive", 13, _add(0.5)),
]
FACE = ["face_w", "jaw", "chin", "cheek", "nose_len", "nose_w", "eye_size", "eye_gap", "eye_tilt", "brow", "lips", "ears",
        "forehead", "shoulders", "hips", "bust", "leg_ratio", "neck", "waist", "thighs"]
for k, f in enumerate(FACE):
    HUMAN_LOCI.append(L("f_" + f, "additive", 14 + k % 4, _anc_add("f_" + f, 0.45)))
TEMPER = ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism", "impulsivity", "aggression",
          "risk", "intellect", "creativity", "musicality", "empathy", "romance", "faith", "greed", "humor"]
for k, t in enumerate(TEMPER):
    HUMAN_LOCI.append(L("t_" + t, "additive", 18 + k % 5, _add(0.5)))
for k, h in enumerate(["fitness", "immune", "longevity", "fertility"]):
    HUMAN_LOCI.append(L("h_" + h, "additive", 23 + k % 2, _add(0.4)))
# Loci that came later: the thin-skinned form's own (fine), and what makes an eye round, lashes long, a brow arched, a mouth wide.  They are
# drawn, crossed and mutated by dice of their own, seeded by the rest of the genome (Genome.late): everybody and everything else in a
# world comes out as it always did, and whoever was born before there were any has had them all along.
LATE_LOCI = [L("fine%d" % i, "additive", 30, _anc_add("fine", 0.45)) for i in range(2)] + \
    [L("f_" + k, "additive", 31, _anc_add("f_" + k, 0.45)) for k in ("eye_round", "lash", "arch", "mouth")]
# X-linked
X_LOCI = [L("cb", "mendelian", "X", lambda r, a: "c" if r.random() < 0.08 else "C", dom=["C", "c"])]

ANCESTRY = {
    # culture -> ancestral allele means (gives each people a recognisable look; individuals vary widely).  height, melanin, curl, eyes and hair as
    # ever; then what the peoples are told apart by: f_* the features of face and figure, frame (fine bones +, thick -), fine (the
    # thin-skinned form), build, fat, hairthick.  Children of two peoples are something in between (docs/people.md)
    # round-cheeked, soft and freckled, thick fair or brown hair
    "hearth": {"height": 0.0, "melanin": -0.6, "eyes": [("B", 0.4), ("G", 0.2), ("b", 0.4)], "hair": [("D", 0.45), ("L", 0.4), ("r", 0.15)],
               "freckles": 0.12, "curl": -0.2, "f_cheek": 0.3, "f_face_w": 0.2, "f_eye_round": 0.25, "f_hips": 0.2, "fat": 0.12, "hairthick": 0.2, "fine": 0.05},
    # pale from the halls, a hard jaw and a heavy brow, a narrow watchful eye
    "iron": {"height": 0.15, "melanin": -0.4, "eyes": [("B", 0.5), ("G", 0.15), ("b", 0.35)], "hair": [("D", 0.65), ("L", 0.3), ("r", 0.05)], "curl": -0.3,
             "f_jaw": 0.25, "f_brow": 0.3, "f_eye_round": -0.25, "f_shoulders": 0.2, "f_arch": -0.15, "build": 0.15},
    # long eyes that rise at the corner, dark lashes, a full mouth, long legs
    "sun": {"height": -0.05, "melanin": 0.9, "eyes": [("B", 0.85), ("G", 0.1), ("b", 0.05)], "hair": [("D", 0.95), ("L", 0.05), ("r", 0.0)], "curl": 0.6,
            "f_eye_tilt": 0.35, "f_lash": 0.45, "f_lips": 0.3, "f_nose_len": 0.2, "f_leg_ratio": 0.2, "f_arch": 0.25, "fine": 0.1},
    # tall, broad in the shoulder, high cheeks, eyes like the ice
    "frost": {"height": 0.45, "melanin": -1.1, "eyes": [("B", 0.15), ("G", 0.2), ("b", 0.65)], "hair": [("D", 0.2), ("L", 0.65), ("r", 0.15)],
              "freckles": 0.15, "curl": -0.5, "f_shoulders": 0.25, "f_cheek": 0.2, "f_jaw": 0.15, "f_eye_size": -0.1, "build": 0.12, "frame": -0.06, "hairthick": 0.3},
    # small and lithe, wide round eyes, strong legs
    "verdant": {"height": -0.2, "melanin": 0.5, "eyes": [("B", 0.6), ("G", 0.35), ("b", 0.05)], "hair": [("D", 0.85), ("L", 0.1), ("r", 0.05)], "curl": 0.8,
                "f_eye_round": 0.35, "f_eye_size": 0.25, "f_thighs": 0.25, "f_nose_w": 0.2, "f_mouth": 0.15, "fat": -0.1, "fine": 0.18, "hairthick": 0.25},
    # drawn with a fine pen: a long neck, an arched brow, a straight nose
    "aurelian": {"height": 0.0, "melanin": -0.1, "eyes": [("B", 0.6), ("G", 0.2), ("b", 0.2)], "hair": [("D", 0.75), ("L", 0.2), ("r", 0.05)], "curl": 0.2,
                 "f_neck": 0.35, "f_arch": 0.45, "f_nose_len": 0.2, "f_lash": 0.2, "f_waist": 0.25, "f_face_w": -0.15, "frame": 0.06, "fine": 0.08},
    # everybody from everywhere, and the thin-skinned form commoner than anywhere
    "meridian": {"height": 0.05, "melanin": 0.0, "eyes": [("B", 0.55), ("G", 0.15), ("b", 0.3)], "hair": [("D", 0.6), ("L", 0.3), ("r", 0.1)], "curl": 0.0,
                 "f_eye_size": 0.1, "f_lash": 0.1, "fine": 0.22},
    # lean, hollow-cheeked, the eyes deep under the brow
    "ashen": {"height": -0.1, "melanin": 0.2, "eyes": [("B", 0.5), ("G", 0.2), ("b", 0.3)], "hair": [("D", 0.6), ("L", 0.25), ("r", 0.15)], "curl": 0.0,
              "f_cheek": -0.35, "f_brow": 0.2, "f_jaw": 0.1, "f_eye_tilt": 0.15, "f_mouth": 0.1, "fat": -0.28, "frame": 0.16, "hairthick": -0.1},
    # short, wide, immovable
    "stone": {"height": -0.55, "melanin": -0.3, "eyes": [("B", 0.55), ("G", 0.25), ("b", 0.2)], "hair": [("D", 0.5), ("L", 0.3), ("r", 0.2)],
              "curl": 0.4, "f_shoulders": 0.6, "f_jaw": 0.4, "f_nose_w": 0.3, "f_face_w": 0.25, "f_leg_ratio": -0.25, "build": 0.3, "frame": -0.3, "hairthick": 0.35, "fine": -0.2},
    # straight black hair, large clear eyes, a small mouth, narrow
    "neo": {"height": -0.1, "melanin": -0.15, "eyes": [("B", 0.92), ("G", 0.04), ("b", 0.04)], "hair": [("D", 0.97), ("L", 0.02), ("r", 0.01)],
            "curl": -0.6, "f_eye_size": 0.2, "f_eye_round": 0.1, "f_mouth": -0.25, "f_nose_len": -0.2, "f_face_w": -0.1, "frame": 0.12, "fine": 0.12, "hairthick": 0.2},
    # long everywhere, long-eared, eyes aslant, as if there were another shape under it
    "elder": {"height": 0.35, "melanin": 0.25, "eyes": [("B", 0.3), ("G", 0.5), ("b", 0.2)], "hair": [("D", 0.4), ("L", 0.45), ("r", 0.15)],
              "curl": 0.1, "f_jaw": -0.2, "f_ears": 0.6, "f_eye_tilt": 0.4, "f_leg_ratio": 0.35, "f_neck": 0.4, "f_eye_gap": 0.2, "f_chin": 0.15, "frame": 0.18, "fat": -0.1, "fine": 0.05},
}


EXTRA_LOCI = {}        # species -> loci, registered by the module that knows them


class Genome:
    __slots__ = ("species", "loci", "sex_chr")

    def __init__(self, species="human", loci=None, sex_chr=None):
        self.species = species
        self.loci = loci or {}      # name -> [allele_from_mother, allele_from_father]
        self.sex_chr = sex_chr      # "XX" / "XY" for humans and mammals

    # ------------------------------------------------------------------
    @classmethod
    def random_human(cls, rng, culture="hearth", sex=None):
        anc = ANCESTRY.get(culture, ANCESTRY["hearth"])
        g = cls("human")
        for d in HUMAN_LOCI:
            g.loci[d["name"]] = [d["init"](rng, anc), d["init"](rng, anc)]
        sex = sex or rng.choice("mf")
        g.sex_chr = "XX" if sex == "f" else "XY"
        for d in X_LOCI:
            g.loci[d["name"]] = [d["init"](rng, anc), d["init"](rng, anc) if sex == "f" else None]
        return g.late(anc)

    def _own_dice(self, what):
        a = [v for k, v in self.loci.items() if k[:6] in ("height", "hairth", "myopia") for v in v if isinstance(v, float)]
        return random.Random(hash64("late", what, self.sex_chr or "", *[int(v * 1e4) for v in a]))

    def late(self, anc=None):
        """The loci that came later, for somebody who has none yet."""
        if self.species == "human" and self.loci and "fine0" not in self.loci:
            r = self._own_dice("born")
            for d in LATE_LOCI:
                self.loci[d["name"]] = [round(d["init"](r, anc or {}), 4), round(d["init"](r, anc or {}), 4)]
        return self

    @property
    def sex(self):
        return "f" if self.sex_chr == "XX" else "m"

    def _defs(self):
        if self.species == "human":
            return HUMAN_LOCI + X_LOCI
        if self.species == "flower":
            return FLOWER_LOCI
        if self.species == "tree":
            return TREE_LOCI
        if self.species in EXTRA_LOCI:
            return EXTRA_LOCI[self.species]       # (species of other modules: the androids' factory patterns, androids/genome.py)
        return ANIMAL_LOCI

    def cross(self, other, rng, mutation=0.02):
        """Meiosis in both parents and fertilisation.  self is the mother for sexed species."""
        child = Genome(self.species)
        defs = self._defs()
        groups = {}
        for d in defs:
            groups.setdefault(d["group"], []).append(d)
        if self.sex_chr:
            mother, father = (self, other) if self.sex_chr == "XX" else (other, self)
            child.sex_chr = "XX" if rng.random() < 0.5 else "XY"
        else:
            mother, father = self, other
        for gname, ds in groups.items():
            for parent, slot in ((mother, 0), (father, 1)):
                if gname == "X":
                    if parent is father:
                        # fathers give X to daughters, Y (no X alleles) to sons
                        for d in ds:
                            al = child.loci.setdefault(d["name"], [None, None])
                            al[1] = parent.loci.get(d["name"], [None, None])[0] if child.sex_chr == "XX" else None
                        continue
                    strand = rng.randint(0, 1)
                    for d in ds:
                        al = child.loci.setdefault(d["name"], [None, None])
                        pa = parent.loci.get(d["name"], [None, None])
                        pick = pa[strand] if pa[strand] is not None else pa[0]
                        al[0] = pick
                    continue
                strand = rng.randint(0, 1)
                for d in ds:
                    if rng.random() < 0.15:  # crossover between neighbouring loci
                        strand = 1 - strand
                    pa = parent.loci.get(d["name"])
                    if pa is None:
                        continue
                    al = child.loci.setdefault(d["name"], [None, None])
                    al[slot] = pa[strand]
        child.mutate(rng, mutation)
        if self.species == "human":                          # (the late loci: the same meiosis, by their own dice)
            r = child._own_dice("crossed")
            for gname in (30, 31):
                for parent, slot in ((mother, 0), (father, 1)):
                    strand = r.randint(0, 1)
                    for d in LATE_LOCI:
                        if d["group"] != gname:
                            continue
                        if r.random() < 0.15:
                            strand = 1 - strand
                        pa = parent.late().loci.get(d["name"]) or [0.0, 0.0]
                        v = pa[strand] + (r.gauss(0.0, 0.25) if r.random() < mutation else 0.0)
                        child.loci.setdefault(d["name"], [None, None])[slot] = v
        return child

    def mutate(self, rng, rate=0.02):
        defs = {d["name"]: d for d in self._defs()}
        for name, al in self.loci.items():
            d = defs.get(name)
            if not d:
                continue
            for i in (0, 1):
                if al[i] is None or rng.random() > rate:
                    continue
                if d["kind"] in ("additive", "blend"):
                    al[i] = al[i] + rng.gauss(0.0, 0.25 if d["kind"] == "additive" else 0.08)
                    if d["kind"] == "blend":
                        al[i] = clamp(al[i])
                elif d.get("dom"):
                    al[i] = rng.choice(d["dom"])
        return self

    # ------------------------------------------------------------------
    def _sum(self, prefix):
        s = 0.0
        n = 0
        for name, al in self.loci.items():
            if name.startswith(prefix):
                for a in al:
                    if a is not None:
                        s += a
                        n += 1
        return s, n

    def additive(self, prefix):
        s, n = self._sum(prefix)
        return s / max(1, n) * math.sqrt(max(1, n)) / 2.0  # ~N(0,0.5) spread regardless of locus count

    def dominant(self, name, order):
        al = [a for a in self.loci.get(name, []) if a is not None]
        if not al:
            return order[-1]
        return min(al, key=lambda a: order.index(a) if a in order else 99)

    def to_json(self):
        return {"species": self.species, "sex": self.sex_chr, "loci": {k: [round(a, 4) if isinstance(a, float) else a for a in v]
                                                                      for k, v in self.loci.items()}}

    @classmethod
    def from_json(cls, d):
        if d is None:
            return None
        return cls(d.get("species", "human"), {k: list(v) for k, v in d.get("loci", {}).items()}, d.get("sex")).late()


# ---------------------------------------------------------------------------
EYE_COLORS = {"B": [("dark brown", "#3b2416"), ("brown", "#5a3a22"), ("hazel", "#7a5a2a")],
              "G": [("green", "#4a7a3a"), ("grey-green", "#6a7a6a"), ("hazel-green", "#6a6a30")],
              "b": [("blue", "#3a6ab0"), ("grey-blue", "#6a8aa8"), ("pale blue", "#8ab4d8")]}


def human_phenotype(g, age=30.0, diet=0.6, wealth=0.5, activity=0.5):
    """Visible and latent traits of a person from genome + environment."""
    sex = g.sex
    adult = clamp(age / 18.0)
    # stature (cm) with growth curve
    h_gen = g.additive("height")
    adult_h = (176.0 if sex == "m" else 163.0) + h_gen * 13.0 + (diet - 0.6) * 6.0
    if age < 18:
        child = 0.42 + 0.58 * (age / 18.0) ** 0.85 if age > 0.5 else 0.42
        height = adult_h * child
    else:
        height = adult_h - max(0.0, age - 60) * 0.08
    build = g.additive("build")
    fat_gen = g.additive("fat")
    body_fat = clamp((0.18 if sex == "m" else 0.26) + fat_gen * 0.09 + (diet - 0.6) * 0.12 - activity * 0.06 + max(0, age - 35) * 0.0015,
                     0.06, 0.55)
    bmi = 21.5 + build * 2.0 + (body_fat - 0.22) * 22.0
    weight = bmi * (height / 100.0) ** 2
    mel = g.additive("mel")
    skin_l = clamp(0.5 - mel * 0.42, 0.06, 0.95)
    # skin tone ramp limited to white through tan (art direction of this world); melanin still
    # varies within the range and keeps shading eyes and hair as before
    tones = [(196, 146, 108), (212, 164, 124), (226, 184, 150), (238, 202, 172), (246, 216, 192), (250, 226, 206)]
    t = skin_l * (len(tones) - 1)
    i0 = int(t)
    i1 = min(len(tones) - 1, i0 + 1)
    f = t - i0
    skin = tuple(int(tones[i0][k] * (1 - f) + tones[i1][k] * f) for k in range(3))
    # eyes: two loci (brown dominant over green over blue), shade from melanin
    e1 = g.dominant("eye1", EYE_DOM)
    e2 = g.dominant("eye2", EYE_DOM)
    eye_key = min(e1, e2, key=lambda a: EYE_DOM.index(a))
    shades = EYE_COLORS[eye_key]
    eye_name, eye_hex = shades[min(2, max(0, int((skin_l) * 3)))]
    # hair: MC1R red recessive, dark dominant; lightness modulated by melanin
    h1 = g.dominant("hair1", HAIR_DOM)
    h2 = g.dominant("hair2", HAIR_DOM)
    hk = min(h1, h2, key=lambda a: HAIR_DOM.index(a))
    if hk == "r" and "r" in g.loci.get("hair1", []) and "r" in g.loci.get("hair2", []):
        hair_name, hair = ("auburn", (122, 46, 24)) if mel > 0 else ("copper red", (176, 80, 40))
    elif hk == "D":
        hair_name, hair = ("black", (22, 18, 16)) if mel > 0.2 else ("dark brown", (52, 34, 22)) if mel > -0.4 else ("brown", (98, 64, 40))
    elif hk == "L":
        hair_name, hair = ("light brown", (140, 100, 62)) if mel > -0.2 else ("blonde", (214, 178, 110)) if mel > -0.9 else ("platinum", (232, 220, 190))
    else:
        hair_name, hair = "strawberry blonde", (206, 140, 90)
    if age > 45:
        grey = clamp((age - 45) / 30.0)
        hair = tuple(int(c * (1 - grey) + 196 * grey) for c in hair)
        if grey > 0.6:
            hair_name = "grey" if grey < 0.9 else "white"
    curl = g.additive("curl")
    texture = "straight" if curl < -0.25 else "wavy" if curl < 0.25 else "curly" if curl < 0.7 else "coily"
    bald = 0.0
    if sex == "m" and age > 22:
        bald = clamp((g.additive("bald") + 0.3) * (age - 22) / 40.0)
    form, frame = body_form(g, sex, body_fat, build)
    face = {k: round(clamp(g.additive("f_" + k), -1.5, 1.5), 3) for k in FACE}
    if sex == "f":
        face["hips"] = round(face["hips"] + 0.5, 3)
        face["shoulders"] = round(face["shoulders"] - 0.4, 3)
        face["jaw"] = round(face["jaw"] - 0.4, 3)
        face["bust"] = round((face["bust"] + 0.6) * adult, 3)  # torso profile only; the base body is a neutral mannequin
        face["waist"] = round(face["waist"] + 0.45, 3)          # a narrower waist (more defined with adulthood)
        face["thighs"] = round(face["thighs"] + 0.3, 3)
    else:
        face["bust"] = 0.0
        face["jaw"] = round(face["jaw"] + 0.3, 3)
        face["shoulders"] = round(face["shoulders"] + 0.35, 3)
        face["waist"] = round(face["waist"] - 0.2, 3)
    # (the late ones: how round the eye, how long the lashes, how the brow is drawn, how wide the mouth)
    for k, q in (("eye_round", "eye_round"), ("lash", "lash"), ("brow_arch", "arch"), ("mouth_w", "mouth")):
        face[k] = round(clamp(g.additive("f_" + q) + ((0.45 if k == "lash" else 0.2 if k != "mouth_w" else -0.1) if sex == "f" else 0.0), -1.5, 1.5), 3)
    shape = body_shape(sex, adult, face, body_fat, build)
    temper = {k: round(clamp(0.5 + g.additive("t_" + k) * 0.5), 3) for k in TEMPER}
    health = {k: round(clamp(0.5 + g.additive("h_" + k) * 0.5), 3) for k in ("fitness", "immune", "longevity", "fertility")}
    traits = []
    if g.dominant("freckle", ["F", "f"]) == "F":
        traits.append("freckles")
    if g.dominant("dimple", ["D", "d"]) == "D":
        traits.append("dimples")
    if g.dominant("cleft", ["C", "c"]) == "C":
        traits.append("cleft_chin")
    cb = [a for a in g.loci.get("cb", []) if a is not None]
    if cb and all(a == "c" for a in cb):
        traits.append("colour_blind")
    if g.additive("myopia") > 0.45:
        traits.append("near_sighted")
    return {"sex": sex, "height": round(height / 100.0, 3), "weight": round(weight, 1), "body_fat": round(body_fat, 3),
            "build": round(build, 3), "skin": "#%02x%02x%02x" % skin, "skin_l": round(skin_l, 3), "eye": eye_hex, "eye_name": eye_name,
            "hair": "#%02x%02x%02x" % hair, "hair_name": hair_name, "hair_texture": texture,
            "hair_thick": round(clamp(0.5 + g.additive("hairthick") * 0.5), 3), "bald": round(bald, 3), "face": face,
            "temper": temper, "health": health, "traits": traits, "adult": round(adult, 3), "form": form, "frame": round(frame, 3),
            "shape": shape}


def body_form(g, sex, fat, build):
    """The frame a body is built on, like the forms of the skin models: classic (broad arms), slim (narrow arms), skinny (fine-boned),
    thin_skin (narrow arms and ribs, a small waist, full hips over legs that taper), sturdy (thickset).  Most women are slim, most men
    classic; heavier bodies lean classic.  Inherited: the frame loci say how fine the bones are, the fine loci whether the form is the
    thin-skinned one, the build how thickset.  -> (form, frame)"""
    frame, fine = g.additive("frame"), g.additive("fine")
    if sex == "f":
        form = "classic" if frame < -0.15 or fat > 0.38 else "skinny" if frame > 0.19 and fat < 0.3 else "slim"
        if form != "classic" and fine > 0.1 and fat < 0.37:
            form = "thin_skin"
        elif form == "classic" and (build > 0.16 or frame < -0.42):
            form = "sturdy"
    else:
        form = "skinny" if frame > 0.37 and fat < 0.22 else "slim" if frame > 0.12 and fat < 0.3 else "classic"
        if form == "slim" and fine > 0.3:
            form = "thin_skin"
        elif form == "classic" and (build > 0.2 or frame < -0.4):
            form = "sturdy"
    return form, frame


def body_shape(sex, adult, face, fat, build):
    """A plain-words name for someone's figure (shown in the inspector; the model uses the numbers)."""
    if adult < 0.5:
        return "child"
    bust, hips, waist, sh = face.get("bust", 0), face.get("hips", 0), face.get("waist", 0), face.get("shoulders", 0)
    if sex == "f":
        if fat > 0.34:
            return "curvy"
        if waist > 0.55 and hips > 0.55 and bust > 0.55:
            return "hourglass"
        if hips - bust > 0.45:
            return "pear"
        if sh > 0.15 or build > 0.5:
            return "athletic"
        if bust - hips > 0.35:
            return "full-figured"
        return "slender" if waist > 0.3 else "straight"
    if fat > 0.32:
        return "stocky"
    if sh > 0.7 or build > 0.6:
        return "broad"
    if build < -0.4 and fat < 0.15:
        return "wiry"
    return "average"


# ---------------------------------------------------------------------------
# animals
ANIMAL_LOCI = [L("size%d" % i, "additive", 1, _add(0.4)) for i in range(3)] + \
              [L("coat_r", "blend", 2, lambda r, a: r.random()), L("coat_g", "blend", 2, lambda r, a: r.random()),
               L("coat_b", "blend", 2, lambda r, a: r.random()), L("spots", "mendelian", 3, lambda r, a: "S" if r.random() < 0.3 else "s",
                                                                   dom=["S", "s"]),
               L("temper", "additive", 4, _add(0.5)), L("speed", "additive", 4, _add(0.4)), L("yield", "additive", 5, _add(0.4)),
               L("horns", "mendelian", 5, lambda r, a: "H" if r.random() < 0.5 else "h", dom=["H", "h"])]


def animal_phenotype(g, base_color=(120, 100, 80)):
    r = sum(g.loci["coat_r"]) / 2.0
    gg = sum(g.loci["coat_g"]) / 2.0
    b = sum(g.loci["coat_b"]) / 2.0
    col = tuple(int(clamp(base_color[i] / 255.0 * 0.7 + v * 0.3) * 255) for i, v in enumerate((r, gg, b)))
    return {"size": round(1.0 + g.additive("size") * 0.25, 3), "coat": "#%02x%02x%02x" % col,
            "spots": g.dominant("spots", ["S", "s"]) == "S", "temper": round(clamp(0.5 + g.additive("temper") * 0.5), 3),
            "speed": round(1.0 + g.additive("speed") * 0.2, 3), "yield": round(1.0 + g.additive("yield") * 0.3, 3),
            "horns": g.dominant("horns", ["H", "h"]) == "H"}


# ---------------------------------------------------------------------------
# flowers: incomplete dominance per colour channel -> crossing two flowers blends their colours
FLOWER_LOCI = [L("pr", "blend", 1, lambda r, a: r.random()), L("pg", "blend", 1, lambda r, a: r.random()),
               L("pb", "blend", 2, lambda r, a: r.random()), L("white", "mendelian", 3, lambda r, a: "W" if r.random() < 0.92 else "w",
                                                                  dom=["W", "w"]),
               L("pattern", "mendelian", 4, lambda r, a: r.choice(["S", "T", "p"]), dom=["S", "T", "p"]),
               L("petal", "additive", 5, _add(0.4)), L("height", "additive", 5, _add(0.4)), L("scent", "additive", 6, _add(0.5))]
TREE_LOCI = [L("height", "additive", 1, _add(0.4)), L("girth", "additive", 1, _add(0.4)), L("leaf_r", "blend", 2, lambda r, a: r.random()),
             L("leaf_g", "blend", 2, lambda r, a: 0.5 + r.random() * 0.5), L("leaf_b", "blend", 2, lambda r, a: r.random() * 0.5),
             L("fruit", "additive", 3, _add(0.5)), L("blossom", "mendelian", 4, lambda r, a: "B" if r.random() < 0.2 else "b", dom=["B", "b"])]


def random_flower(rng, hue_hint=None):
    g = Genome("flower")
    for d in FLOWER_LOCI:
        g.loci[d["name"]] = [d["init"](rng, {}), d["init"](rng, {})]
    if hue_hint is not None:
        import colorsys
        r, gg, b = colorsys.hsv_to_rgb((hue_hint % 64) / 64.0, 0.75, 0.95)
        g.loci["pr"] = [r, min(1.0, max(0.0, r + rng.uniform(-0.1, 0.1)))]
        g.loci["pg"] = [gg, min(1.0, max(0.0, gg + rng.uniform(-0.1, 0.1)))]
        g.loci["pb"] = [b, min(1.0, max(0.0, b + rng.uniform(-0.1, 0.1)))]
    return g


def flower_phenotype(g):
    if g.dominant("white", ["W", "w"]) == "w":
        col = (245, 245, 240)
    else:
        col = tuple(int(clamp(sum(g.loci[c]) / 2.0) * 255) for c in ("pr", "pg", "pb"))
    pat = {"S": "spotted", "T": "striped", "p": "plain"}[g.dominant("pattern", ["S", "T", "p"])]
    return {"color": "#%02x%02x%02x" % col, "pattern": pat, "petal": round(1.0 + g.additive("petal") * 0.3, 3),
            "height": round(1.0 + g.additive("height") * 0.3, 3), "scent": round(clamp(0.5 + g.additive("scent") * 0.5), 3)}


def tree_phenotype(g):
    col = tuple(int(clamp(sum(g.loci[c]) / 2.0) * 255) for c in ("leaf_r", "leaf_g", "leaf_b"))
    return {"height": round(1.0 + g.additive("height") * 0.3, 3), "girth": round(1.0 + g.additive("girth") * 0.2, 3),
            "leaf": "#%02x%02x%02x" % col, "fruit": round(clamp(0.5 + g.additive("fruit") * 0.5), 3),
            "blossom": g.dominant("blossom", ["B", "b"]) == "B"}


def random_tree(rng):
    g = Genome("tree")
    for d in TREE_LOCI:
        g.loci[d["name"]] = [d["init"](rng, {}), d["init"](rng, {})]
    return g


def random_animal(rng, sex=None):
    g = Genome("animal")
    for d in ANIMAL_LOCI:
        g.loci[d["name"]] = [d["init"](rng, {}), d["init"](rng, {})]
    g.sex_chr = "XX" if (sex or rng.choice("mf")) == "f" else "XY"
    return g
