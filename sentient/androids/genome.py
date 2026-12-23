"""The factory pattern: the genes an android is cast from.

The same diploid engine people, animals and flowers use (life/genome.py), with loci of its own.  A unit's two strands are the
master pattern of its line and the casting it was struck from: two units of one model share a family likeness and are never
the same.  Patterns can be crossed (`cross`) - a factory that wants something new breeds two units' patterns - and drift by
mutation as people's genes do.

  t_*   the sixteen traits of temperament (genome.TEMPER): additive, round the class's and the model's own leaning.  Most
        castings land close; now and then one goes wide of the pattern (catalog "odd"), trait by trait - the maid who stays
        and fights while the escort runs.
  b_*   build: length, girth, figure, head, eyes ...: how each part differs from the next of its kind
  p_*   paint: hue and lightness against the model's colours
  v_*   variants with dominance: panel pattern, decal, joint, hands and feet, hair, face, trim

`pattern(g)` writes the looks as twelve hex digits; every part a unit was made with carries them (parts.py "g"), and the
browser draws from them (web/js/android/designs.js), so an arm looks the same on whoever wears it.
"""
import math

from ..core.rng import clamp
from ..life import genome as G
from ..life.genome import Genome, TEMPER
from . import catalog as K

BUILD = ("len", "girth", "figure", "head", "eye")
PAINT = ("hue", "light")
VARIANTS = {"panel": "ABCD", "decal": "ABCDEF", "joint": "ABC", "hand": "ABCD", "hair": "ABCDEF", "face": "ABCD", "trim": "ABCDE"}


def _g(sd):
    return lambda r, anc: r.gauss(0.0, sd)


def _v(letters):
    # the first letters are the common ones (and dominant)
    w = [1.0 / (1.0 + k * 0.55) for k in range(len(letters))]
    tot = sum(w)

    def f(r, anc):
        x = r.random() * tot
        for a, k in zip(letters, w):
            x -= k
            if x <= 0:
                return a
        return letters[-1]
    return f


LOCI = [G.L("t_" + t, "additive", 1 + k % 5, _g(0.16)) for k, t in enumerate(TEMPER)]
LOCI += [G.L("b_" + b, "additive", 6 + k % 2, _g(0.5)) for k, b in enumerate(BUILD)]
LOCI += [G.L("p_" + p, "additive", 8, _g(0.5)) for p in PAINT]
LOCI += [G.L("v_" + v, "mendelian", 9 + k % 3, _v(letters), dom=list(letters)) for k, (v, letters) in enumerate(VARIANTS.items())]
LOCI += [G.L("h_" + h, "additive", 12, _g(0.4)) for h in ("cell", "seal", "servo", "luck")]
G.EXTRA_LOCI["android"] = LOCI


# castings that came out as somebody else altogether: the traits that go together
WILD = {
    "fearless": {"risk": 1.3, "neuroticism": -1.3, "aggression": 0.8, "extraversion": 0.4},
    "terrified": {"risk": -1.2, "neuroticism": 1.3, "extraversion": -0.7, "aggression": -0.4},
    "tender": {"empathy": 1.3, "agreeableness": 1.0, "aggression": -0.7, "creativity": 0.5},
    "cold": {"empathy": -1.4, "agreeableness": -1.0, "neuroticism": -0.8},
    "dreamer": {"openness": 1.3, "creativity": 1.3, "musicality": 1.0, "conscientiousness": -0.7},
    "sly": {"greed": 1.2, "humor": 0.9, "agreeableness": -0.6, "intellect": 0.7, "impulsivity": 0.5},
    "devout": {"faith": 1.6, "conscientiousness": 0.7, "impulsivity": -0.6},
    "furious": {"aggression": 1.5, "impulsivity": 1.1, "agreeableness": -0.9, "risk": 0.7},
}


def cast(rng, cls="basic", mdl=0, odd=None):
    """A new unit's pattern.  odd: the chance per trait that it went wide (catalog); None: the class's."""
    g = Genome("android")
    for d in LOCI:
        g.loci[d["name"]] = [d["init"](rng, {}), d["init"](rng, {})]
    p = K.CLASS[cls]["odd"] if odd is None else odd
    if p > 0 and rng.random() < p * 1.6:
        # a whole casting off the pattern: not one trait astray but a different somebody in the same shell
        for t, d in rng.choice(list(WILD.values())).items():
            g.loci["t_" + t] = [d * rng.uniform(1.0, 1.5) + rng.gauss(0, 0.08) for _ in (0, 1)]
    for t in TEMPER:
        if rng.random() < p:
            # far off the pattern, one way or the other - and a unit odd in one thing is seldom odd in one thing only
            swing = rng.choice((-1.0, 1.0)) * rng.uniform(0.9, 1.7)
            g.loci["t_" + t] = [swing + rng.gauss(0, 0.1), swing + rng.gauss(0, 0.1)]
    return g


def _hex(v, lo=-1.0, hi=1.0):
    return "%x" % int(clamp((v - lo) / (hi - lo)) * 15.999)


def pattern(g):
    """The looks as twelve hex digits: len girth figure head eye | hue light | panel decal joint hand | hair*face*trim packed
    in the last (web/js/android/designs.js genes() reads them back)."""
    out = [_hex(g.additive("b_" + b)) for b in BUILD] + [_hex(g.additive("p_" + p)) for p in PAINT]
    for v in ("panel", "decal", "joint", "hand", "hair"):
        letters = VARIANTS[v]
        a, b = (g.loci.get("v_" + v) or ["A", "A"])[:2]
        # the dominant one shows; the hidden one decides which shade of it
        i = letters.index(g.dominant("v_" + v, list(letters)))
        j = letters.index(b if letters.index(a) == i else a) if a in letters and b in letters else 0
        out.append("%x" % ((i * 3 + j % 3) % 16))
    return "".join(out)


def phenotype(g, cls, mdl, design_age=30.0):
    """What the pattern makes, in the terms the rest of the game reads a person in (life/genome.py human_phenotype)."""
    c, m = K.CLASS[cls], K.model(cls, mdl)
    temper = {}
    for t in TEMPER:
        base = c["temper"][t] + m["temper"].get(t, 0.0)
        temper[t] = round(clamp(base + g.additive("t_" + t) * 0.5, 0.0, 1.0), 3)
    b = {k: round(clamp(g.additive("b_" + k), -1.2, 1.2), 3) for k in BUILD}
    health = {k: round(clamp(0.5 + g.additive("h_" + s) * 0.5), 3) for k, s in (("fitness", "servo"), ("immune", "seal"), ("longevity", "cell"),
                                                                               ("fertility", "luck"))}
    h = c["height"] * (1.0 + b["len"] * 0.035)
    return {"sex": c["sex"], "height": round(h, 3), "weight": round(c["mass"] * (1.0 + b["girth"] * 0.06), 1), "body_fat": 0.2, "build": 0.0,
            "skin": "#e8e2d4", "skin_l": 0.8, "eye": "#6fa8ff", "eye_name": "glass", "hair": "#d08848", "hair_name": "moulded",
            "hair_texture": "straight", "hair_thick": 0.5, "bald": 0.0, "face": {k: 0.0 for k in G.FACE}, "temper": temper, "health": health,
            "traits": [], "adult": 1.0, "form": "slim", "frame": 0.0, "shape": "manufactured", "build_genes": b, "odd": oddity(temper, cls, m)}


def oddity(temper, cls, m):
    """The traits that lie far from what the model should be: [(trait, how far)] - what makes this one this one."""
    c = K.CLASS[cls]
    out = []
    for t, v in temper.items():
        d = v - clamp(c["temper"][t] + m["temper"].get(t, 0.0))
        if abs(d) > 0.3:
            out.append([t, round(d, 2)])
    out.sort(key=lambda x: -abs(x[1]))
    return out[:4]


def crossed(rng, a, b, mutation=0.05):
    """A pattern bred from two (Genome.cross without sexes)."""
    return a.cross(b, rng, mutation)


def spread(a, b):
    """How unlike two temperaments are, 0..1."""
    return min(1.0, math.sqrt(sum((a.get(t, .5) - b.get(t, .5)) ** 2 for t in TEMPER) / len(TEMPER)) * 2.2)
