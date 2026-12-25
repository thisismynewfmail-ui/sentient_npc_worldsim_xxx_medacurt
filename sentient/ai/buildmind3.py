"""BuildMind of generation 3: the architects' mind and the builders' mental blueprints.

Generation-3 towns raise buildings of the cultural structure library (sentient/build/structures).  On top of the
generation-2 guild mind (buildmind.py: the PlannerNet deciding what the town needs, the StyleNet carrying the look of its
streets, the beauty critic), three more parts work together when a town designs something new:

  * ArchitectNet - a two-hidden-layer network per town: from the people (culture), the quarter, the wealth tier, the
    technology, the size of the lot and the kind of building, it predicts which shapes (massings: L, T, courtyard, cross,
    tower, setback ...), which roof forms and how many storeys this town's builders reach for.  It is trained on the
    town's standing buildings when first needed, and it keeps learning from every building finished: the design the crew
    chose is pulled toward (or pushed away from) by how beautiful the critic found it.
  * mental blueprints - every builder remembers the designs they helped to raise (archetype, massing, roof, storeys,
    culture, and how fine it turned out): a repertoire of at most a dozen motifs, the best kept.  A builder who came from
    another people brings their people's motifs along, so styles travel with the builders.
  * consensus - like ants recruiting to a nest site, the town's builders "vote" for the candidate designs that resemble the
    motifs they know (each motif weighted by how fine its building turned out, and by how recently and how often it was
    built); a design many of them know well wins support - emergent, shared taste rather than a rule.

design3 varies an archetype's spec (its shape, storeys, wealth within the purse, neighbourhood accents, and a few other
archetypes that answer the same need) and scores every candidate:
    0.34 beauty (critic) + 0.22 fit with the street (StyleNet) + 0.16 the architect's preference + 0.13 consensus + 0.15 budget
The report (kept with the project) is what the F10 overlay shows: the shape, the roof, every score, who voted.
"""
import math
import random

from ..core.rng import clamp
from .nn import MLP
from . import buildmind as BM

MASSINGS = ["rect", "L", "T", "Tb", "U", "court", "cross", "octagon", "round", "tower", "setback", "podium", "chamfer", "xgable",
            "aisled"]
ROOFS3 = ["gable", "steep", "hip", "eave", "flat", "shed", "dome", "mansard", "cone", "spire"]
ROLES = ["home", "shop", "craft", "civic", "temple", "industry", "tower"]
QUARTERS = ["civic_square", "civic_center", "temple_quarter", "high_street", "market_quarter", "neon_district", "financial",
            "residential", "workers_quarter", "garden_suburb", "villa_quarter", "noble_hill", "slum", "factory_district", "farmland"]
REPERTOIRE = 12


def architect_input(culture, quarter, role, tier, tech, w, d):
    x = [1.0 if c == culture else 0.0 for c in BM.CULTURE_ORDER]
    x += [1.0 if q == quarter else 0.0 for q in QUARTERS]
    x += [1.0 if r == role else 0.0 for r in ROLES]
    x += [tier / 4.0, float(tech), min(1.0, w / 25.0), min(1.0, d / 25.0)]
    return x


def architect_target(massing, roof, floors):
    y = [1.0 if m == massing else 0.0 for m in MASSINGS]
    y += [1.0 if r == roof else 0.0 for r in ROOFS3]
    y.append(clamp(floors / 12.0))
    return y


class ArchitectNet:
    """Which shapes, roofs and heights this town's builders reach for (two hidden layers)."""
    N_IN = len(BM.CULTURE_ORDER) + len(QUARTERS) + len(ROLES) + 4
    N_OUT = len(MASSINGS) + len(ROOFS3) + 1

    def __init__(self, seed=0, net=None):
        self.net = net or MLP([self.N_IN, 18, 12, self.N_OUT], out="sigmoid", seed=(seed * 13 + 5) & 0xffff, lr=0.04)
        self.trained = 0
        self.learned = 0

    def train(self, samples, epochs=25, seed=1):
        if not samples:
            return
        self.net.train_batch([s[0] for s in samples], [s[1] for s in samples], epochs=epochs, batch=8, rng=random.Random(seed))
        self.trained += len(samples)

    def predict(self, x):
        y = self.net.forward(x)
        nm = len(MASSINGS)
        nr = len(ROOFS3)
        return ({m: y[i] for i, m in enumerate(MASSINGS)}, {r: y[nm + i] for i, r in enumerate(ROOFS3)}, y[nm + nr] * 12.0)

    def preference(self, x, massing, roof):
        pm, pr, _ = self.predict(x)
        return clamp(0.65 * pm.get(massing, 0.0) + 0.35 * pr.get(roof, 0.0))

    def learn(self, x, massing, roof, floors, beauty):
        """A finished building: its design becomes a target in proportion to how beautiful it turned out (a plain one
        teaches the guild a little, a fine one a lot); a poor one pushes the guild away from it."""
        y = list(self.net.forward(x))
        t = architect_target(massing, roof, floors)
        k = clamp((beauty - 0.35) * 1.6, -0.6, 1.0)
        for i in range(len(y)):
            if t[i] > 0.5:
                y[i] = clamp(y[i] + (1.0 - y[i]) * k if k > 0 else y[i] * (1.0 + k))
        y[-1] = t[-1]
        self.net.learn(x, y)
        self.learned += 1

    def to_json(self):
        return {"net": self.net.to_json(), "trained": self.trained, "learned": self.learned}

    @classmethod
    def from_json(cls, d):
        a = cls(net=MLP.from_json(d["net"]))
        a.trained = d.get("trained", 0)
        a.learned = d.get("learned", 0)
        return a


# ------------------------------------------------------------------------------------------------------------- repertoires
def motif_of(spec, bp, beauty):
    meta = bp.meta if bp is not None else {}
    return {"arch": spec.get("arch"), "massing": meta.get("massing") or spec.get("massing"), "roof": meta.get("roof"),
            "floors": meta.get("floors", spec.get("floors", 1)), "culture": spec.get("culture"), "beauty": round(float(beauty), 3),
            "n": 1}


def remember(rep, motif):
    """A builder's repertoire takes in a design they helped to raise (the same design again strengthens it)."""
    for m in rep:
        if m.get("arch") == motif.get("arch") and m.get("massing") == motif.get("massing") and m.get("roof") == motif.get("roof"):
            m["n"] = int(m.get("n", 1)) + 1
            m["beauty"] = round(max(m.get("beauty", 0.0), motif.get("beauty", 0.0)) * 0.7 + motif.get("beauty", 0.0) * 0.3, 3)
            return rep
    rep.append(dict(motif))
    rep.sort(key=lambda m: -(m.get("beauty", 0.0) + 0.05 * min(6, m.get("n", 1))))
    del rep[REPERTOIRE:]
    return rep


def vote(repertoires, cand_spec, cand_bp):
    """How much the builders know and like a candidate design: each motif that resembles it votes with its beauty and
    how often it was built.  Returns (support 0..1, voters)."""
    meta = cand_bp.meta if cand_bp is not None else {}
    massing, roof, arch = meta.get("massing"), meta.get("roof"), cand_spec.get("arch")
    tot = 0.0
    voters = 0
    for rep in repertoires:
        best = 0.0
        for m in rep:
            sim = (0.45 if m.get("massing") == massing else 0.0) + (0.3 if m.get("roof") == roof else 0.0) + \
                  (0.25 if m.get("arch") == arch else 0.0)
            if sim <= 0:
                continue
            s = sim * (0.5 + m.get("beauty", 0.4)) * (1.0 + 0.15 * min(6, m.get("n", 1)))
            best = max(best, s)
        if best > 0:
            voters += 1
            tot += best
    if not repertoires:
        return 0.5, 0
    return clamp(tot / (len(repertoires) * 1.4)), voters


# ------------------------------------------------------------------------------------------------------------- design
def design3(*args, **kw):
    """Choose a generation-3 design for `spec` (an archetype spec), at once.  Returns (spec, report).  (design3_steps, to its end)"""
    drafts = design3_steps(*args, **kw)
    while True:
        try:
            next(drafts)
        except StopIteration as e:
            return e.value


def design3_steps(spec, rng, critic=None, style=None, architect=None, district="residential", quarter="residential", afford=1.0,
                  tries=7, alts=(), repertoires=(), tier_max=None, max_floors=None):
    """The same, a draft at a time (each is a whole building drawn, some 25 ms: seven of them in one step of the game were a jolt for everybody in
    the world).  What is to be drawn is settled at the start; whoever goes on with it later gets the same.


    max_floors: the most storeys the crew will raise (a town's own builders put up homes, shops and services of two
    storeys at most - the towers of a town are its plan's)."""
    from ..build.city_engine import plot_blueprint
    from ..build.structures import catalogue as CAT
    best = None
    report = []
    a0 = CAT.get(spec.get("arch"))
    role = a0.role if a0 else "home"
    pred = style.predict(spec.get("culture", "hearth"), district if district in BM.DISTRICTS else "residential",
                         spec.get("tier", 1)) if style else None
    x = architect_input(spec.get("culture", "hearth"), quarter, role, spec.get("tier", 1), spec.get("tech", 0.5), spec.get("w", 9),
                        spec.get("d", 9))
    pm = architect.predict(x)[0] if architect else {}
    ranked = sorted(pm.items(), key=lambda kv: -kv[1]) if pm else []
    cands = []
    for k in range(max(1, tries)):
        cand = dict(spec)
        if k > 0:
            r = rng.random()
            if r < 0.4 and ranked:
                # the shapes the architect reaches for, the likelier the more it favours them
                tot = sum(max(0.02, v) for _, v in ranked[:6])
                pick = rng.random() * tot
                for m, v in ranked[:6]:
                    pick -= max(0.02, v)
                    if pick <= 0:
                        cand["massing"] = m
                        break
            elif r < 0.55 and alts:
                aid = rng.choice(list(alts))
                alt = CAT.get(aid)
                if alt is not None and alt.min_size[0] <= cand["w"] and alt.min_size[1] <= cand["d"]:
                    cand["arch"] = aid
                    cand["kind"] = alt.kind
            elif r < 0.75:
                tmax = 4 if tier_max is None else tier_max
                cand["tier"] = int(clamp(spec.get("tier", 1) + rng.choice((-1, 1)), 0, tmax))
            elif r < 0.9 and a0 is not None:
                lo, hi = a0.floors_for(cand.get("tier", 1), cand.get("tech", 0.5), cand.get("culture"), (1, 2))
                cand["floors"] = rng.randint(lo, max(lo, hi))
            cand["variant"] = rng.randint(0, 999)
            cand["seed"] = rng.randint(0, 10 ** 8)
        if max_floors is not None:
            a1 = CAT.get(cand.get("arch")) or a0
            if a1 is not None:
                lo, hi = a1.floors_for(cand.get("tier", 1), cand.get("tech", 0.5), cand.get("culture"), (1, 2))
                if not cand.get("floors"):
                    cand["floors"] = rng.randint(lo, max(lo, hi))
                cand["floors"] = max(1, min(int(cand["floors"]), int(max_floors)))
        cands.append(cand)
    for k, cand in enumerate(cands):
        if k:
            yield k
        try:
            bp = plot_blueprint({"spec": cand, "rot": 0, "x0": 0, "z0": 0, "x1": cand["w"] - 1, "z1": cand["d"] - 1})
        except Exception:
            continue
        if bp is None or bp.meta.get("unplaced_stations") or not bp.meta.get("arch"):
            continue
        beauty = critic.score(bp) if critic else 0.5
        fit = style.fit(pred, style_target3(cand, bp)) if style else 0.5
        pref = architect.preference(x, bp.meta.get("massing"), bp.meta.get("roof")) if architect else 0.5
        support, voters = vote(repertoires, cand, bp)
        cost = sum(BM.bill(bp).values())
        budget = clamp(1.0 - max(0.0, cost - afford) / max(1.0, afford))
        score = 0.34 * beauty + 0.22 * fit + 0.16 * pref + 0.13 * support + 0.15 * budget
        report.append({"arch": cand.get("arch"), "massing": bp.meta.get("massing"), "roof": bp.meta.get("roof"),
                       "floors": bp.meta.get("floors"), "tier": cand.get("tier"), "beauty": round(beauty, 2), "fit": round(fit, 2),
                       "pref": round(pref, 2), "votes": voters, "support": round(support, 2), "budget": round(budget, 2),
                       "score": round(score, 3)})
        if best is None or score > best[0]:
            best = (score, cand, bp)
    report.sort(key=lambda r: -r["score"])
    if best is None:
        return spec, report[:5]
    chosen = dict(best[1])
    chosen["massing"] = best[2].meta.get("massing")          # (the chunk generator builds exactly the chosen shape)
    return chosen, report[:5]


def style_target3(spec, bp):
    """StyleNet's view of a generation-3 design: tier, storeys, its roof family and window rhythm (from what was built)."""
    roof = (bp.meta.get("roof") if bp is not None else None) or "gable"
    roof = {"mansard": "flat", "cone": "hip", "spire": "steep"}.get(roof, roof)
    win = (bp.meta.get("win") if bp is not None else None) or "pairs"
    win = {"full": "band"}.get(win, win)
    floors = (bp.meta.get("floors", 1) if bp is not None else spec.get("floors", 1)) or 1
    return [spec.get("tier", 1) / 4.0, clamp(floors / 4.0)] + [1.0 if r == roof else 0.0 for r in BM.ROOFS] + \
           [1.0 if w == win else 0.0 for w in BM.WINS]


def train_architect(net, town, plan, seed):
    """Teach a town's ArchitectNet the shapes of its standing buildings (built cheaply from their specs)."""
    from ..build.city_engine import plot_blueprint
    samples = []
    for pl in plan["plots"][:90]:
        sp = pl.get("spec") or {}
        if not sp.get("arch"):
            continue
        try:
            bp = plot_blueprint(pl)
        except Exception:
            continue
        if bp is None or not bp.meta.get("arch"):
            continue
        from ..build.structures import catalogue as CAT
        a = CAT.get(sp["arch"])
        x = architect_input(sp.get("culture", "hearth"), sp.get("quarter") or "residential", a.role if a else "home", sp.get("tier", 1),
                            sp.get("tech", 0.5), sp.get("w", 9), sp.get("d", 9))
        samples.append((x, architect_target(bp.meta.get("massing"), bp.meta.get("roof"), bp.meta.get("floors", 1))))
    net.train(samples, epochs=20, seed=seed)
    return len(samples)
