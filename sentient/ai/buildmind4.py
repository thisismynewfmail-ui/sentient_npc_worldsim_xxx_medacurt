"""BuildMind of generation 4: where a town builds.

Generation 3 taught the builders what to build and how it should look (buildmind.py, buildmind3.py: PlannerNet, StyleNet, ArchitectNet,
the mental blueprints and the crew's vote).  On land that rises and falls, *where* is a question of its own:

  * SiteNet - one small network per town, with two heads.  One weighs the ground of a lane that could be staked (level, dry, near the
    square, with a view, room for houses, wood and water at hand, out of the wind); the other weighs the free lots for a building that
    is wanted (a shop goes where people pass, a hall where it is seen from, a home where it is quiet and level, a smithy down the wind).
    Each starts from what its people hold to (`WANTS`: the frost folk build in the lee, the mountain folk do not mind a stair, the
    elder folk want the view) and learns from what comes of it: a lane that filled up, a house that turned out fine and is lived in.
  * `why` - every choice comes with its reasons in words, the ones that weighed most first; the F10 overlay shows them, and the
    builders say them when they are asked.

The network only corrects the priors (as PlannerNet does), so a town that has built nothing yet still builds sensibly.
"""
import math

from ..core.rng import clamp
from .nn import MLP
from ..build.growth import FEATURES

# what a people looks for in the ground for a lane: growth.FEATURES in order
WANTS = {
    "hearth": (0.9, 0.7, 0.8, 0.25, 0.9, 0.5, 0.35, 0.3), "iron": (1.1, 0.7, 0.9, 0.05, 1.1, 0.2, 0.3, 0.1), "sun": (0.7, 0.6, 0.9, 0.4, 0.9, 0.1, 0.7, 0.2),
    "frost": (0.6, 0.7, 0.8, 0.4, 0.8, 0.5, 0.4, 0.8), "verdant": (0.6, 0.5, 0.7, 0.3, 0.8, 0.7, 0.7, 0.2), "aurelian": (0.9, 0.7, 0.9, 0.6, 0.9, 0.2, 0.4, 0.1),
    "meridian": (1.1, 0.8, 0.7, 0.4, 1.1, 0.1, 0.4, 0.0), "ashen": (0.7, 0.8, 1.0, 0.1, 0.8, 0.2, 0.3, 0.6), "stone": (0.3, 0.7, 0.8, 0.5, 0.8, 0.2, 0.2, 0.4),
    "neo": (0.6, 0.6, 0.9, 0.6, 0.9, 0.3, 0.4, 0.2), "elder": (0.4, 0.6, 0.5, 1.0, 0.7, 0.4, 0.4, 0.4),
}
LOT_FEATURES = ("where people pass", "level ground", "a view", "neighbours of its kind", "room", "quiet", "down the wind", "a corner")
# what each sort of building looks for: LOT_FEATURES in order
LOT_WANTS = {
    "shop": (1.3, 0.2, 0.05, 0.35, 0.3, -0.2, 0.0, 0.5), "workshop": (0.4, 0.35, 0.0, 0.5, 0.5, -0.1, 0.7, 0.1), "civic": (0.9, 0.35, 0.8, 0.1, 0.7, 0.1, 0.0, 0.5),
    "home": (0.15, 0.6, 0.45, 0.5, 0.3, 0.6, -0.4, 0.0), "tavern": (1.2, 0.2, 0.2, 0.5, 0.4, -0.5, 0.0, 0.7), "field": (-0.4, 1.3, 0.0, 0.2, 0.9, 0.4, -0.2, 0.0),
}


def _say(names, weights, f, k=3):
    """The reasons that weighed most, in words: what is better here than ground mostly is."""
    top = sorted(((w * (v - TYPICAL.get(n, 0.45)), n if w > 0 else OTHERWISE.get(n, "not " + n)) for n, w, v in zip(names, weights, f) if w * (v - TYPICAL.get(n, 0.45)) > 0.06), reverse=True)[:k]
    return ", ".join(n for _w, n in top) or "nothing better to be had"


OTHERWISE = {"down the wind": "away from the smoke", "quiet": "lively of an evening", "out of the wind": "the wind clears the air"}
TYPICAL = {"dry ground": 0.98, "level ground": 0.6, "wood at hand": 0.3, "water near by": 0.2, "a view": 0.35, "out of the wind": 0.3, "a corner": 0.2, "down the wind": 0.55}


class SiteNet:
    """Where a town builds: two small networks over the priors of its people."""

    def __init__(self, culture="hearth", seed=0, lanes=None, lots=None, n=0):
        self.culture = culture
        self.lanes = lanes or MLP([len(FEATURES), 8, 1], out="linear", seed=seed & 0xffff, lr=0.02)
        self.lots = lots or MLP([len(LOT_FEATURES) + len(LOT_WANTS), 10, 1], out="linear", seed=(seed >> 3) & 0xffff, lr=0.02)
        self.n = n
        if not (lanes and lots):                                  # (nothing learned yet: no opinion beside the priors)
            for net in (self.lanes, self.lots):
                net.W[-1] = [[v * 0.12 for v in row] for row in net.W[-1]]

    # ---- lanes
    def _lane_prior(self, f):
        w = WANTS.get(self.culture, WANTS["hearth"])
        return sum(a * b for a, b in zip(w, f)) / sum(w)

    def lane(self, f):
        """(points, why) for the ground of a lane."""
        w = WANTS.get(self.culture, WANTS["hearth"])
        return self._lane_prior(f) + 0.35 * clamp(self.lanes.forward(f)[0], -1.0, 1.0), _say(FEATURES, w, f)

    def learn_lane(self, f, reward):
        self.lanes.learn(f, [clamp((reward - self._lane_prior(f)) / 0.35, -1.0, 1.0)])
        self.n += 1

    # ---- lots
    def _lot_in(self, f, use):
        return list(f) + [1.0 if use == k else 0.0 for k in LOT_WANTS]

    def _lot_prior(self, f, use):
        w = LOT_WANTS.get(use, LOT_WANTS["home"])
        return sum(a * b for a, b in zip(w, f)) / sum(abs(v) for v in w)

    def lot(self, f, use):
        w = LOT_WANTS.get(use, LOT_WANTS["home"])
        return self._lot_prior(f, use) + 0.35 * clamp(self.lots.forward(self._lot_in(f, use))[0], -1.0, 1.0), _say(LOT_FEATURES, w, f)

    def learn_lot(self, f, use, reward):
        self.lots.learn(self._lot_in(f, use), [clamp((reward - self._lot_prior(f, use)) / 0.35, -1.0, 1.0)])
        self.n += 1

    def to_json(self):
        return {"culture": self.culture, "lanes": self.lanes.to_json(), "lots": self.lots.to_json(), "n": self.n}

    @classmethod
    def from_json(cls, d):
        return cls(d.get("culture", "hearth"), lanes=MLP.from_json(d["lanes"]), lots=MLP.from_json(d["lots"]), n=int(d.get("n", 0)))


def site_net(reg, t):
    """A town's SiteNet (made the first time it is asked for)."""
    nets = reg.__dict__.setdefault("sites", {})
    v = nets.get(t["id"])
    if v is None:
        from ..core.rng import hash64
        v = nets[t["id"]] = SiteNet(t.get("culture") or "hearth", seed=hash64(reg.s.seed, "sitenet", t["id"]))
    return v


def use_of(kind, store):
    """What sort of site a building wants."""
    if kind == "field":
        return "field"
    if store in ("tavern", "music_hall", "arcade", "eatery", "coffee_shop") or kind in ("tavern", "cafe", "noodle"):
        return "tavern"
    if store in ("smithy", "machine_shop", "masonry", "butchery", "builders_guild", "android_recycler", "android_factory") or kind in ("workshop", "factory", "warehouse"):
        return "workshop"
    if kind in ("civic", "townhall", "temple", "clinic", "school", "library", "museum", "guardhouse", "bank"):
        return "civic"
    return "shop" if store else "home"


def lot_features(reg, t, e, lots, built, use):
    """What there is to be said for a lot, each 0..1 (LOT_FEATURES)."""
    x, z = (e["x0"] + e["x1"]) / 2.0, (e["z0"] + e["z1"]) / 2.0
    r = max(20.0, float(t.get("r", 40)))
    d = math.hypot(x - t["x"], z - t["z"])
    near = [q for q in built if abs((q["x0"] + q["x1"]) / 2.0 - x) + abs((q["z0"] + q["z1"]) / 2.0 - z) < 34]
    shops = sum(1 for q in near if q.get("store"))
    homes = sum(1 for q in near if q.get("residents"))
    smoke = sum(1 for q in near if use_of(q.get("kind"), q.get("store")) == "workshop")
    passing = clamp(1.15 - d / (r * 1.1)) * 0.6 + min(1.0, shops / 3.0) * 0.4
    if e.get("district") in ("commercial", "civic"):
        passing = min(1.0, passing + 0.3)
    fall = e.get("fall")
    if fall is None:
        from ..world.lie import lie_of
        fall = lie_of(t).fall(e["x0"], e["z0"], e["x1"], e["z1"]) if t.get("lie") else 0.0
    ys = [q.get("y") for q in near if q.get("y") is not None]
    view = clamp(0.5 + ((e.get("y") or 64) - (sum(ys) / len(ys) if ys else (e.get("y") or 64))) / 6.0)
    same = {"home": homes, "shop": shops, "tavern": sum(1 for q in near if q.get("store") in ("tavern", "music_hall", "eatery", "coffee_shop", "arcade")), "workshop": smoke}.get(use, 0)
    area = (e["x1"] - e["x0"] + 1) * (e["z1"] - e["z0"] + 1)
    wind = clamp(0.5 + (x - t["x"]) / (2.0 * r))                       # (the wind of the land comes mostly out of the west)
    corner = 1.0 if e.get("lane_i", 99) < 8 else 0.0
    return [clamp(passing), clamp(1.0 - fall / 6.0), view, clamp(same / 3.0), clamp((area - 120.0) / 160.0), clamp(1.0 - (shops + 2.0 * smoke) / 4.0), wind, corner]


def choose_lot(reg, t, lots, kind, store, rng):
    """The lot for a building the town wants: (lot, why, features, use, [(points, key)])."""
    use = use_of(kind, store)
    mind = site_net(reg, t)
    built = [e for e in reg.buildings.get(t["id"], ()) if e.get("status") in ("built", "construction")]
    best, table = None, []
    pool = lots if len(lots) <= 24 else sorted(lots, key=lambda e: math.hypot((e["x0"] + e["x1"]) / 2.0 - t["x"], (e["z0"] + e["z1"]) / 2.0 - t["z"]))[:24]
    for e in pool:
        f = lot_features(reg, t, e, pool, built, use)
        pts, why = mind.lot(f, use)
        pts += rng.uniform(0.0, 0.04)
        table.append((round(pts, 3), e["key"]))
        if best is None or pts > best[0]:
            best = (pts, e, why, f)
    table.sort(reverse=True)
    return best[1], best[2], [round(v, 3) for v in best[3]], use, table[:4]
