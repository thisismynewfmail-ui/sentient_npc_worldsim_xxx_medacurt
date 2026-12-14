"""A scratch prototype of the factory economy (economy_minds.md section 9): one hive, hour steps, closed-form rates.

Not the repository harness - a model to tune the numbers the design commits to.  Women are dicts with lasting med
fields and grades; devices are slots; the allocator is the Cantor v2 (need x fit, greedy, hysteresis, mover budget);
lines and stocks are settled every game hour.  Prints a report and writes a CSV of the time series.

    PYTHONDONTWRITEBYTECODE=1 python3 -B eco_model.py [size] [doctrine] [days] [seed]
"""
import csv
import math
import os
import random
import sys

CELL_E = 0.05                # power-unit game hours in one lumen cell
OUT = os.path.dirname(os.path.abspath(__file__))
H = 1.0                      # one step = one game hour


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


# ------------------------------------------------------------------------------------------------ the kinds (econ)
# slots, counts (small, medium, large), tier, draw per occupied slot (pu), idle draw per device
KIND = {
    # existing
    "frame": dict(slots=1, n=(4, 6, 8), draw=0.02, cls="blood"),
    "cocoon": dict(slots=1, n=(2, 3, 4), draw=0.005, cls="body"),
    "loom": dict(slots=1, n=(3, 4, 6), draw=0.005, cls="labour", crowned=True),
    "organ": dict(slots=1, n=(3, 4, 5), draw=0.0, cls="voice"),
    "cradle": dict(slots=1, n=(2, 3, 4), draw=0.005, cls="recovery"),
    "memory": dict(slots=1, n=(1, 1, 1), draw=0.03, cls="mind"),
    "dynamo": dict(slots=3, n=(1, 1, 1), draw=0.0, cls="labour", crowned=True),
    "berth": dict(slots=1, n=(12, 24, 36), draw=0.01, cls="hold"),
    "echo": dict(slots=1, n=(1, 1, 1), draw=0.01, cls="voice"),
    "vine": dict(slots=0, n=(3, 5, 7), draw=0.0, cls="fixture"),
    # tier A
    "throatway": dict(slots=0, n=(4, 6, 8), draw=0.0, idle=0.002, cls="fixture"),
    "vigil": dict(slots=1, n=(6, 10, 14), draw=0.0, cls="watch"),
    "lung": dict(slots=6, n=(1, 1, 1), draw=0.004, cls="calm"),
    "inmost": dict(slots=1, n=(1, 1, 1), draw=0.02, cls="calm"),
    "carousel": dict(slots=6, n=(1, 1, 1), draw=0.01, cls="pass"),
    "tally": dict(slots=0, n=(1, 1, 1), draw=0.0, idle=0.005, cls="fixture"),
    "shelfward": dict(slots=10, n=(2, 4, 6), draw=0.001, cls="hold"),
    "censer": dict(slots=0, n=(1, 2, 2), draw=0.0, idle=0.005, cls="fixture"),
    "ignition": dict(slots=4, n=(1, 1, 1), draw=0.01, cls="calm"),
    "orrery": dict(slots=1, n=(1, 2, 3), draw=0.02, cls="blood"),
    "spinneret": dict(slots=1, n=(1, 2, 2), draw=0.01, cls="blood"),
    "thorn": dict(slots=1, n=(1, 2, 3), draw=0.01, cls="blood"),
    "bellows": dict(slots=1, n=(2, 3, 4), draw=0.005, cls="blood"),
    "bloom": dict(slots=1, n=(1, 1, 2), draw=0.02, cls="blood"),
    "orchard": dict(slots=6, n=(1, 1, 2), draw=0.005, cls="recovery"),
    "arbour": dict(slots=1, n=(1, 1, 2), draw=0.005, cls="recovery"),
    "galvanic": dict(slots=8, n=(1, 1, 2), draw=0.0, cls="labour"),
    "stepmill": dict(slots=6, n=(1, 1, 1), draw=0.005, cls="labour", crowned=True),
    "galley": dict(slots=8, n=(1, 1, 1), draw=0.005, cls="labour", crowned=True),
    "yoke": dict(slots=2, n=(1, 2, 2), draw=0.0, cls="labour"),
    "palate": dict(slots=1, n=(1, 2, 3), draw=0.005, cls="mind"),
    "somnarium": dict(slots=4, n=(2, 3, 5), draw=0.005, cls="recovery"),
    # tier B
    "carillon": dict(slots=0, n=(0, 1, 1), draw=0.0, idle=0.005, cls="fixture"),
    "drover": dict(slots=6, n=(0, 1, 1), draw=0.002, cls="recovery"),
    "lavage": dict(slots=4, n=(0, 1, 2), draw=0.002, cls="pass"),
    "ganglion": dict(slots=1, n=(0, 3, 5), draw=0.01, cls="watch"),
    # tier C
    "murmur": dict(slots=1, n=(1, 1, 2), draw=0.005, cls="voice"),
    "consoler": dict(slots=1, n=(2, 3, 4), draw=0.005, cls="calm"),
    "lattice": dict(slots=6, n=(1, 1, 1), draw=0.005, cls="mind"),
    "mimic": dict(slots=1, n=(1, 1, 2), draw=0.01, cls="mind"),
    "lexicon": dict(slots=1, n=(1, 1, 1), draw=0.01, cls="mind"),
    "mindseye": dict(slots=1, n=(1, 1, 1), draw=0.02, cls="mind"),
    "mirrorhands": dict(slots=1, n=(1, 1, 1), draw=0.01, cls="mind"),
}
DECK = {"frame": 2, "cocoon": 3, "loom": 3, "organ": 2, "cradle": 2, "memory": 1, "dynamo": 3, "berth": 1, "echo": 1, "vine": 3,
        "throatway": 1, "vigil": 1, "lung": 1, "inmost": 2, "carousel": 1, "tally": 1, "shelfward": 1, "censer": 1, "ignition": 1,
        "orrery": 2, "spinneret": 2, "thorn": 2, "bellows": 2, "bloom": 2, "orchard": 2, "arbour": 2, "galvanic": 3,
        "stepmill": 3, "galley": 3, "yoke": 3, "palate": 3, "somnarium": 3, "carillon": 1, "drover": 1, "lavage": 1,
        "ganglion": 2, "murmur": 2, "consoler": 1, "lattice": 2, "mimic": 1, "lexicon": 1, "mindseye": 3, "mirrorhands": 3}
CARE = ("cradle", "orchard", "arbour", "somnarium", "berth")
TIER_A = ("throatway", "vigil", "lung", "inmost", "carousel", "tally", "shelfward", "censer", "ignition", "orrery",
          "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "galvanic", "stepmill", "galley", "yoke", "palate",
          "somnarium")
TIER_B = ("carillon", "drover", "lavage", "ganglion")
TIER_C = ("murmur", "consoler", "lattice", "mimic", "lexicon", "mindseye", "mirrorhands")
NAMES = {"harvest": ("lavage", "consoler", "murmur", "mindseye"), "labor": ("drover", "mirrorhands", "mindseye", "murmur"),
         "archive": ("lattice", "mimic", "lexicon", "mindseye", "mirrorhands"), "transport": ("carillon", "lexicon", "mimic", "consoler"),
         "choir": ("murmur", "ganglion", "consoler", "lattice")}
PLUS = {"harvest": {"orrery": 2, "thorn": 2, "bellows": 2, "spinneret": 1, "bloom": 1, "orchard": 1, "censer": 1, "consoler": 1,
                    "frame": 2, "cocoon": 2},
        "labor": {"galvanic": 1, "stepmill": 1, "yoke": 1, "somnarium": 1, "arbour": 1, "loom": 2, "dynamo": 1},
        "archive": {"vigil": 4, "mimic": 1, "memory": 1},
        "transport": {"throatway": 2, "shelfward": 2, "censer": 1, "thorn": 1},
        "choir": {"ganglion": 2, "consoler": 2, "murmur": 1, "organ": 2}}
OLD = ("frame", "cocoon", "loom", "organ", "cradle", "memory", "dynamo", "berth", "echo", "vine")


def build(size, doctrine):
    si = ("small", "medium", "large").index(size)
    devs = {}
    names = NAMES[doctrine]
    for k, s in KIND.items():
        n = s["n"][si]
        if k in TIER_B and size == "small" and k not in names[:2]:
            n = 0
        if k in TIER_C and not (size == "large" or k in (names[:2] if size == "small" else names)):
            n = 0
        if k in TIER_C and n == 0 and size == "large":
            n = s["n"][si]
        if n and (size != "small" or k not in ("stepmill",)):
            pass
        n += PLUS[doctrine].get(k, 0) if (size != "small" or k in OLD) else 0
        if n:
            devs[k] = n
    return devs


# ------------------------------------------------------------------------------------------------ the women
def woman(rng, t):
    return {"id": "w%d" % rng.randrange(10 ** 9), "t": t, "at": "ward", "dev": None, "since": t,
            "plasma": rng.uniform(0, 0.1), "hb": 0.0, "plt": 0.0, "strain": rng.uniform(0, 0.2), "hoarse": 0.0,
            "energy": rng.uniform(0.6, 1.0), "tone": rng.uniform(0.6, 0.9), "hush": 0.0, "hyg": rng.uniform(0.3, 0.7),
            "titre": 0.0, "dose_n": 0, "dose_t": -1e9, "peak_t": None, "press_t": -1e9, "marrow": 0.0, "mob_t": None,
            "blooms": 0, "bloom_t": -1e9, "inj": 0.0,
            "nerve": rng.random(), "stam": rng.random(), "mind": rng.random(), "voice": rng.random(),
            "skill": rng.random() < 0.3, "calm": rng.random(), "graded": None, "bond": None, "defy": rng.random() < 0.25}


# ------------------------------------------------------------------------------------------------ session effects
# per game hour in the device: med changes; exit test; output
def fit(w, k, now):
    """The Cantor's fit (ledger and grade): 0 = not now."""
    if w["energy"] < 0.45 and k not in ("orchard", "somnarium", "cradle", "drover", "consoler"):
        return 0.0
    rested = w["plasma"] < 0.25 and w["hb"] < 0.1 and w["plt"] < 0.15 and w["strain"] < 0.25 and w["hoarse"] < 0.35
    if k in ("frame",):
        return (0.6 + 0.4 * w["stam"]) if (w["plasma"] < 0.12 and w["hb"] < 0.15) else 0.0
    if k == "orrery":
        return (0.5 + 0.5 * (1 - w["hb"])) if (w["hb"] < 0.06 and w["plasma"] < 0.25) else 0.0
    if k == "spinneret":
        return 0.7 if (w["plt"] < 0.08 and w["plasma"] < 0.25 and w["hb"] < 0.15) else 0.0
    if k == "bellows":
        return 0.6 if (w["plasma"] < 0.1 and w["hb"] < 0.15) else 0.0
    if k == "thorn":
        due = (w["dose_n"] < 3 and now - w["dose_t"] >= 72 and w["peak_t"] is None) or \
              (w["peak_t"] is not None and abs(now - w["peak_t"]) <= 12 and now - w["press_t"] > 72)
        return 0.8 if due and w["plasma"] < 0.2 else 0.0
    if k == "bloom":
        return 0.9 if (w["marrow"] >= 0.8 and w["plasma"] < 0.2 and w["hb"] < 0.15) else 0.0
    if k in ("dynamo", "stepmill", "galley", "loom", "galvanic", "yoke"):
        if not rested or w["energy"] < 0.7:
            return 0.0
        return (0.4 + 0.6 * w["stam"]) * (0.7 + 0.3 * w["tone"])
    if k in ("lung", "inmost", "vigil", "ganglion", "murmur", "consoler", "ignition"):
        return (0.3 + 0.7 * w["nerve"]) if rested and w["energy"] > 0.6 else 0.0
    if k in ("lattice", "mindseye", "mimic", "lexicon", "memory", "palate"):
        return (0.3 + 0.7 * w["mind"]) if rested and w["energy"] > 0.6 else 0.0
    if k in ("mirrorhands",):
        return 0.9 if w["skill"] and rested else 0.0
    if k in ("organ", "echo"):
        return (0.3 + 0.7 * w["voice"]) if rested and w["hoarse"] < 0.2 else 0.0
    if k == "cocoon":
        return 0.5 if rested else 0.0
    return 0.0


# exertion per game hour in each kind: (strain, energy, hoarse)
EXERT = {"dynamo": (0.07, -0.06, 0), "stepmill": (0.07, -0.06, 0), "galley": (0.065, -0.055, 0), "loom": (0.05, -0.04, 0),
         "galvanic": (0.06, -0.03, 0), "yoke": (0.05, -0.05, 0), "lung": (0.0, -0.02, 0), "inmost": (0, -0.01, 0),
         "vigil": (0, -0.05, 0), "ganglion": (0, -0.06, 0), "murmur": (0, -0.02, 0.08), "consoler": (0, -0.01, 0),
         "ignition": (0.02, -0.04, 0), "lattice": (0, -0.08, 0), "mindseye": (0, -0.08, 0), "mimic": (0, -0.04, 0),
         "lexicon": (0, -0.03, 0.08), "memory": (0, -0.05, 0), "palate": (0, -0.01, 0), "mirrorhands": (0.03, -0.04, 0),
         "organ": (0, -0.02, 0.06), "echo": (0, -0.02, 0.05), "cocoon": (0, -0.01, 0)}
SESSION = {"lung": 8, "inmost": 12, "vigil": 8, "ganglion": 8, "murmur": 3, "consoler": 2, "ignition": 4, "lattice": 4,
           "mindseye": 3, "mimic": 2, "lexicon": 3, "memory": 1, "palate": 4, "mirrorhands": 3, "echo": 1, "cocoon": 30,
           "organ": 14}
LABOUR = ("dynamo", "stepmill", "galley", "loom", "galvanic", "yoke")


# ------------------------------------------------------------------------------------------------ the model
class Hive:
    def __init__(self, size, doctrine, seed=1):
        self.rng = random.Random(seed)
        self.size, self.doctrine = size, doctrine
        self.devs = build(size, doctrine)
        self.slots = {k: [None] * (n * KIND[k]["slots"]) for k, n in self.devs.items() if KIND[k]["slots"]}
        cap = sum(len(v) for k, v in self.slots.items() if k not in ("carousel", "lavage", "drover", "orchard",
                                                                     "somnarium", "consoler", "arbour"))
        self.cap = cap
        self.t = 0.0
        self.w = {}
        # lines and stocks
        self.P = {1: 1.0, 2: 1.0, 3: 1.0}
        self.Wu = 30.0
        self.gen_hist, self.need_hist = [], []
        self.gen_now, self.need_now, self.launch_plan = 0.0, 0.3, False
        self.roster, self.shift_n, self.alarm_hi = {}, 0, False
        self.L = {"brine": 0.6, "power": 1.0, "torque": 0.5, "sap": 0.6, "water": 0.6, "pneuma": 0.5, "rhythm": 0.6, "flow": 0.7,
                  "charge": 0.5, "heat": 0.7, "nerve": 1.0, "calm": 0.3}
        self.S = {"lumen": 12.0, "haem": 8.0, "clotsilk": 6.0, "ichor": 400.0, "serum": 6.0, "towndust": 2.0, "bloom": 1.0,
                  "salt": 6.0, "resin": 4.0, "designs": 0.0, "gel": 6.0, "plates": 10.0, "silk": 8.0, "gems": 4.0,
                  "crowns": 8.0, "food": 6.0, "geodes": 2.0}
        self.stat = {k: 0.0 for k in ("haem+", "haem-", "silk+", "silk-", "ichor+", "ichor-", "serum+", "serum-", "bloom+",
                                      "bloom-", "gel+", "gel-", "lumen+", "lumen-", "faults", "repairs", "broken", "grown",
                                      "taken", "floor", "starved_h", "power_low_h", "dark_h", "plates+", "plates-",
                                      "salt+", "salt-", "food+", "food-", "gems+", "gems-", "crowns-", "moves")}
        self.wear = {k: [self.rng.uniform(0, 0.6) for _ in range(n)] for k, n in self.devs.items()}
        self.fault = {k: [False] * n for k, n in self.devs.items()}
        self.next_take = 24.0
        self.series = []
        self.occ_hist = {k: 0.0 for k in self.slots}
        self.missions_t = 0.0
        pre = int(cap * self.rng.uniform(0.38, 0.45))
        for _ in range(pre):
            self._take(graded=True)
        self.stat["taken"] = 0.0

    # --- people
    def _take(self, graded=False):
        w = woman(self.rng, self.t)
        w["graded"] = self.t if graded else None
        self.w[w["id"]] = w
        self.stat["taken"] += 1
        if not graded:
            self.S["towndust"] += 0.2
        return w

    def where(self, k):
        return [nid for nid in self.slots.get(k, ()) if nid]

    def free(self, k):
        return [i for i, nid in enumerate(self.slots.get(k, ())) if nid is None]

    def put(self, w, k):
        fr = self.free(k)
        if not fr:
            return False
        self.leave(w)
        self.slots[k][fr[0]] = w["id"]
        w["at"], w["since"] = k, self.t
        self.stat["moves"] += 1
        return True

    def leave(self, w):
        k = w["at"]
        if k in self.slots:
            for i, nid in enumerate(self.slots[k]):
                if nid == w["id"]:
                    self.slots[k][i] = None
        w["at"] = "ward"

    # --- one game hour
    def step(self):
        rng = self.rng
        t = self.t
        L, S = self.L, self.S
        occ = {k: [self.w[n] for n in v if n] for k, v in self.slots.items()}
        mult = clamp((0.85 + 0.25 * L["rhythm"]) * (0.85 + 0.3 * min(1.0, S["haem"] / max(1.0, self._haem_need()))), 0.6, 1.4)
        pw = 1.0 if L["power"] >= 0.6 else (L["power"] / 0.6 if L["power"] >= 0.15 else 0.0)
        # ---------------------------------------------------------------- labour lines
        def tonef(w):
            return 0.7 + 0.3 * w["tone"]
        walkers = [w for w in occ.get("dynamo", ()) if w["energy"] > 0.08]
        gen = sum(0.35 * tonef(w) for w in walkers)
        for s in range(self.devs.get("galvanic", 0)):
            cells = [self.w[n] for n in self.slots["galvanic"][s * 8:(s + 1) * 8] if n]
            if cells:
                q = min(0.4 + 0.6 * w["stam"] * (1 - clamp((w["strain"] - 0.5) / 0.2)) for w in cells)
                gen += 0.075 * len(cells) * q
        climbers = occ.get("stepmill", ())
        L["torque"] += (clamp(sum(0.15 * tonef(w) for w in climbers)) - L["torque"]) * 0.5
        rowers = occ.get("galley", ())
        sap_use = 0.025 + 0.0004 * len(self.w) + (0.02 if self.alarm_hi else 0.0)
        L["sap"] = clamp(L["sap"] + 0.11 * sum(tonef(w) for w in rowers) * 0.5 - sap_use)
        yk = [self.slots["yoke"][i:i + 2] for i in range(0, len(self.slots.get("yoke", ())), 2)]
        beams = sum(1 for pr in yk if all(pr))
        capw = 40.0 + 20.0 * self.devs.get("yoke", 0)
        self.Wu = min(capw, self.Wu + 8.0 * beams * 0.85 - self._water_use(occ, capw))
        L["water"] = clamp(self.Wu / capw)
        pacers = occ.get("lung", ())
        pn_use = 0.02 + 0.02 * self.devs.get("throatway", 0) * 0.4
        L["pneuma"] = clamp(L["pneuma"] + 0.12 * len(pacers) * 0.35 - pn_use)
        want_r = (sum(0.4 + 0.6 * w["nerve"] for w in pacers) / max(1, len(pacers))) * min(1.0, len(pacers) / 4.0) if pacers else 0.2
        L["rhythm"] += (clamp(want_r) - L["rhythm"]) * 0.5
        heart = occ.get("inmost", ())
        L["flow"] += ((0.4 + 0.6 * heart[0]["nerve"] if heart else 0.25) - L["flow"]) * 0.5
        # heat: waste heat of labour, fevers; delivered by flow
        made_heat = 0.04 * (len(walkers) + len(climbers) + len(rowers) + 2 * beams) + 0.05 * len(occ.get("galvanic", ())) / 8 \
            + 0.05 * len(occ.get("thorn", ()))
        need_heat = 0.3
        L["heat"] += (clamp(made_heat / need_heat * min(1.0, L["flow"] / 0.6)) - L["heat"]) * 0.3
        # ---------------------------------------------------------------- power (per deck; the conduit trunk)
        bl = {"small": 0.05, "medium": 0.08, "large": 0.10}[self.size]
        needd = {1: bl, 2: bl, 3: bl}
        cared = {1: 0.0, 2: 0.0, 3: 0.0}
        for k, v in occ.items():
            d = DECK.get(k, 1)
            x = KIND[k]["draw"] * len(v)
            needd[d] += x
            if k in CARE:
                cared[d] += x
        for k, n in self.devs.items():
            needd[DECK.get(k, 1)] += KIND[k].get("idle", 0.0) * n
        trunk = 0.95 + 0.05 * self.L["brine"]
        supply = gen
        # the battery: lumen discharges into the trunk up to the pile's rate, proportionally to the deficit
        tot = sum(needd.values())
        lack = tot - supply * trunk
        if lack > 0 and S["lumen"] > 0:
            cover = min(lack, 0.1 + 0.05 * self.devs.get("galvanic", 0), S["lumen"] * CELL_E / H)
            S["lumen"] -= cover * H / CELL_E
            self.stat["lumen-"] += cover * H / CELL_E
            supply += cover / trunk
        avail = supply * trunk
        # care first everywhere, then the rest in proportion
        c = sum(cared.values())
        allot = {}
        if avail >= c:
            rest = avail - c
            oth = {d: needd[d] - cared[d] for d in needd}
            ot = sum(oth.values()) or 1.0
            for d in needd:
                allot[d] = cared[d] + min(oth[d], rest * oth[d] / ot)
            spare = avail - sum(allot.values())
        else:
            for d in needd:
                allot[d] = avail * (cared[d] / c if c else 1.0 / 3)
            spare = 0.0
        for d in (1, 2, 3):
            net = allot[d] - needd[d] + spare / 3.0
            self.P[d] = clamp(self.P[d] + net * 50.0 / 300.0)
            if self.P[d] < 0.6:
                self.stat["power_low_h"] += 1.0 / 3
        L["power"] = min(self.P.values())
        self.gen_now, self.need_now = gen, tot
        self.gen_hist.append(gen)
        self.need_hist.append(tot)
        # charge: the Spark Gallery
        sparks = occ.get("ignition", ())
        L["charge"] = clamp(L["charge"] + 0.125 * sum(0.6 + 0.4 * w["nerve"] for w in sparks) * pw * (1 if L["torque"] >= 0.3 else 0))
        # ---------------------------------------------------------------- blood products
        for w in occ.get("orrery", ()):
            u = 0.58 * (0.8 + 0.2 * L["calm"]) * pw * mult
            if S["salt"] >= 0.01:
                S["salt"] -= 0.01
                self.stat["salt-"] += 0.01
            else:
                u *= 0.5
            S["haem"] += u
            self.stat["haem+"] += u
            w["hb"] += 0.069 * u
            w.setdefault("sess", 0.0)
            w["sess"] = w.get("sess", 0.0) + u
        for w in occ.get("spinneret", ()):
            got = 0.667 * pw * mult
            if S["ichor"] < 13.3 * got:
                got = S["ichor"] / 13.3
            S["ichor"] -= 13.3 * got
            self.stat["ichor-"] += 13.3 * got
            S["clotsilk"] += got
            self.stat["silk+"] += got
            w["plt"] += 0.08
        for w in occ.get("bellows", ()):
            ml = 25.0 * pw * mult
            S["ichor"] += ml
            self.stat["ichor+"] += ml
            S["lumen"] += ml / 150.0
            self.stat["lumen+"] += ml / 150.0
            w["plasma"] += 0.024
            w["sess"] = w.get("sess", 0.0) + ml
        for w in occ.get("frame", ()):
            ml = 270.0 * pw
            w["plasma"] += 1.7 * ml / (0.55 * 4200.0)
            g = ml / 250.0
            S["gems"] += g * 0.4                     # (60% go to growth cores, repairs ... tracked as gems; lumen per gem)
            S["lumen"] += g
            self.stat["lumen+"] += g
            self.stat["gems+"] += g * 0.4
        for w in occ.get("thorn", ()):
            if w["peak_t"] is not None and abs(t - w["peak_t"]) <= 12:
                # pressing: 3 gh -> 3 x titre doses
                d = w["titre"] * 1.0 * pw
                S["serum"] += d
                self.stat["serum+"] += d
                w["plasma"] += 0.04
                w["sess"] = w.get("sess", 0.0) + 1
            else:
                w["sess"] = w.get("sess", 0.0) + 1
        for w in occ.get("bloom", ()):
            w["sess"] = w.get("sess", 0.0) + 1
            if w["sess"] >= 4 and S["ichor"] >= 60:
                S["ichor"] -= 60
                self.stat["ichor-"] += 60
                S["bloom"] += 1
                self.stat["bloom+"] += 1
                w["marrow"] = 0.0
                w["blooms"] += 1
                w["bloom_t"] = t
                w["mob_t"] = None
                w["plasma"] += 0.1
        # ---------------------------------------------------------------- the minds' kinds
        S["designs"] += sum(0.15 * (0.5 + w["mind"]) for w in occ.get("mindseye", ())) * pw
        # ---------------------------------------------------------------- the gut and the vines
        vines = self.devs.get("vine", 0) + 2
        refill = vines * 0.35 * (1 + min(1.0, 0.12 * len(pacers))) * (0.6 + 0.4 * L["heat"])
        tasters = occ.get("palate", ())
        dig = min(S["food"], 4.0 * max(1, len(tasters)) * min(1, self.devs.get("palate", 0)))
        S["food"] -= dig
        self.stat["food-"] += dig
        S["gel"] += refill + dig * 0.24
        self.stat["gel+"] += refill + dig * 0.24
        sl = 0.03 * self.devs.get("palate", 0) * (0.5 + 0.5 * min(1.0, len(tasters))) + 0.03 * dig
        S["salt"] += sl
        self.stat["salt+"] += sl
        fedn = sum(1 for w in self.w.values() if w["at"] not in ("orchard", "cradle"))
        use = 0.025 * fedn + 0.05 * len(occ.get("orchard", ()))
        if S["gel"] >= use:
            S["gel"] -= use
            self.stat["gel-"] += use
        else:
            self.stat["starved_h"] += 1
            self.stat["gel-"] += S["gel"]
            S["gel"] = 0.0
        S["gel"] = min(S["gel"], 4.0 * vines + 10)
        # the looms: parts
        for w in occ.get("loom", ()):
            p = 1.0 * (0.8 + 0.2 * w["tone"]) * pw * mult
            S["plates"] += 0.5 * p
            S["silk"] += 0.3 * p
            S["lumen"] += 0.2 * p
            self.stat["plates+"] += 0.35 * p
            self.stat["lumen+"] += 0.2 * p
        # the cocoons: geodes (gems) - a crack every 48 held hours, ~2.5 gems
        for w in occ.get("cocoon", ()):
            S["geodes"] += 2.5 / 48.0 * (0.6 + 0.4 * L["heat"])
        # the cradles: hush resin condensate
        S["resin"] += 0.02 * len(occ.get("cradle", ()))
        # ---------------------------------------------------------------- the aliens' needs
        units = {"small": 12, "medium": 19, "large": 25}[self.size]
        # mending: a unit wounded now and then (0.3 mend-hours an hour across the crew) x 10 ml
        mend = 0.3 * units / 12.0 * 10.0
        S["ichor"] -= min(S["ichor"], mend)
        self.stat["ichor-"] += mend
        # missions: a unit out every ~8 game hours takes a dose; towndust back
        self.missions_t += H
        hour = int(t) % 24
        if hour == 12:
            self.launch_plan = self.rng.random() < 0.6
        if hour == 22 and self.launch_plan:
            if L["charge"] >= 0.6:
                L["charge"] -= 0.6
                self.stat["launches"] = self.stat.get("launches", 0) + 1
            else:
                self.stat["no_launch"] = self.stat.get("no_launch", 0) + 1
            self.launch_plan = False
        if self.missions_t >= {"small": 12.0, "medium": 9.0, "large": 8.0}[self.size]:
            self.missions_t = 0.0
            if S["serum"] >= 1:
                S["serum"] -= 1
                self.stat["serum-"] += 1
            S["towndust"] += 0.5
            fd = {"small": 2.5, "medium": 2.8, "large": 3.3}[self.size]
            S["food"] += fd                         # (carts and pockets: raided food, the vaults' spoilage)
            self.stat["food+"] += fd
            pass
        # perfusion: haem a unit per four flesh devices a game day
        flesh = sum(1 for k in ("frame", "cocoon", "cradle", "organ", "bellows", "bloom", "lung", "inmost") for x in self.slots.get(k, ()) if x) \
            + self.devs.get("vine", 0)
        hn = flesh / 4.0 / 24.0
        S["haem"] -= min(S["haem"], hn)
        self.stat["haem-"] += hn
        # censers: a breath now and then (disquiet) - a quarter charge each
        br = 0.25 * self.devs.get("censer", 0) * 3.0 / 24.0
        S["resin"] -= min(S["resin"], br)
        # brine: salt for the conduits and the troughs
        sb = 0.02 * len(occ.get("galvanic", ())) / 8 + 0.005 + 0.004 * len(occ.get("orchard", ()))
        S["salt"] -= min(S["salt"], sb)
        self.stat["salt-"] += sb
        # ---------------------------------------------------------------- wear, faults, repair, growth
        for k, ws in self.wear.items():
            active = len(occ.get(k, ())) / max(1, len(self.slots.get(k, [1]) or [1])) if KIND[k]["slots"] else 0.5
            for i in range(len(ws)):
                if self.fault[k][i]:
                    continue
                ws[i] += (0.3 + 0.7 * active) * (1.0 + 0.5 * (1 - L["rhythm"])) / (12.0 * 24.0)
                if ws[i] >= 1.0:
                    self.fault[k][i] = True
                    self.stat["faults"] += 1
        wrights = {"small": 2, "medium": 3, "large": 4}[self.size]
        mended = 0
        for k, fs in self.fault.items():
            for i, f in enumerate(fs):
                extra = "gems" if k in ("dynamo", "galvanic", "ignition", "vigil") else "silk" if k in ("ganglion", "lattice", "mindseye", "mirrorhands", "memory") else None
                if f and mended < wrights and S["clotsilk"] >= 1 and S["plates"] >= 1 and (extra is None or S[extra] >= 1):
                    S["clotsilk"] -= 1
                    S["plates"] -= 1
                    if extra:
                        S[extra] -= 1
                    self.stat["silk-"] += 1
                    self.stat["plates-"] += 1
                    self.fault[k][i] = False
                    self.wear[k][i] = 0.0
                    self.stat["repairs"] += 1
                    mended += 1
        if S["bloom"] >= 3 and S["plates"] >= 6 and S["silk"] >= 2 and (S["gems"] >= 1 or S["geodes"] >= 1) and self.stat["grown"] < 6:
            if S["designs"] >= 1:
                S["designs"] -= 1
            if S["geodes"] >= 1:
                S["geodes"] -= 1
                S["gems"] += 1
            S["bloom"] -= 3
            S["plates"] -= 6
            S["silk"] -= 2
            S["gems"] -= 1
            self.stat["bloom-"] += 3
            self.stat["grown"] += 1
            # a new device of the most needed kind (the Cantor's choice from the Lathe's plan)
            k = self._bottleneck()
            if k:
                self.devs[k] = self.devs.get(k, 0) + 1
                if KIND[k]["slots"]:
                    self.slots.setdefault(k, []).extend([None] * KIND[k]["slots"])
                self.wear.setdefault(k, []).append(0.0)
                self.fault.setdefault(k, []).append(False)
        # crowns: worn out after ~10 game days on a head; a Wright grows one from 3 neural silk + 1 lumen cell
        crowned = sum(len(occ.get(k, ())) for k in ("dynamo", "stepmill", "galley", "loom"))
        S["crowns"] -= crowned / 240.0
        if S["crowns"] < crowned + 2 and S["silk"] >= 3 and S["lumen"] >= 1:
            S["silk"] -= 3
            S["lumen"] -= 1
            self.stat["lumen-"] += 1
            S["crowns"] += 1
            self.stat["crowns+"] = self.stat.get("crowns+", 0) + 1
        # lure missions take a valuable as bait (a gem); coil and glass repairs take a gem
        if int(t) % 24 == 18 and S["gems"] >= 1:
            S["gems"] -= 1
            self.stat["gems-"] += 1
        # ---------------------------------------------------------------- bodies
        for w in self.w.values():
            k = w["at"]
            ex = EXERT.get(k)
            if ex:
                w["strain"] = clamp(w["strain"] + ex[0])
                w["energy"] = clamp(w["energy"] + ex[1])
                w["hoarse"] = clamp(w["hoarse"] + ex[2])
            if k == "somnarium":
                w["energy"] = clamp(w["energy"] + 0.3)
                w["strain"] = clamp(w["strain"] - 0.05)
            elif k == "orchard":
                w["plasma"] = clamp(w["plasma"] - 0.75 / 24)
                w["hb"] = clamp(w["hb"] - 0.18 / 24)
                w["plt"] = clamp(w["plt"] - 0.5 / 24)
                w["energy"] = clamp(w["energy"] + 0.06)
                w["strain"] = clamp(w["strain"] - 0.2 / 24)
                if (w["hb"] > 0.15 or w["plasma"] > 0.4) and S["haem"] >= 5 and w.get("tx", 0) < 1:
                    S["haem"] -= 1
                    self.stat["haem-"] += 1
                    w["hb"] = clamp(w["hb"] - 0.07)
                    w["plasma"] = clamp(w["plasma"] - 0.03)
                    w["tx"] = w.get("tx", 0) + 1
            elif k == "cradle":
                w["plasma"] = clamp(w["plasma"] - 0.75 / 24)
                w["strain"] = clamp(w["strain"] - 0.6 / 24)
                w["hoarse"] = clamp(w["hoarse"] - 0.6 / 24)
                w["hb"] = clamp(w["hb"] - 0.12 / 24)
                w["plt"] = clamp(w["plt"] - 0.5 / 24)
                w["energy"] = clamp(w["energy"] + 0.098)
                w["hush"] = clamp(w["hush"] + 0.04)
            elif k == "drover":
                w["tone"] = clamp(w["tone"] + 0.08)
                w["energy"] = clamp(w["energy"] - 0.02)
            elif k in ("ward", "berth", "shelfward"):
                w["plasma"] = clamp(w["plasma"] - 0.25 / 24)
                w["hb"] = clamp(w["hb"] - 0.06 / 24)
                w["plt"] = clamp(w["plt"] - 0.25 / 24)
                w["strain"] = clamp(w["strain"] - 0.2 / 24)
                w["hoarse"] = clamp(w["hoarse"] - 0.2 / 24)
                w["energy"] = clamp(w["energy"] + (0.06 if k != "berth" else 0.0))
                w["hush"] = clamp(w["hush"] - 0.15 / 24)
            if k not in LABOUR and k not in ("drover",):
                w["tone"] = clamp(w["tone"] - 0.1 / 24)
            if k in LABOUR:
                w["tone"] = clamp(w["tone"] - 0.02 / 24)
            # the Root Bloom's tonic: mobilising over two game days wherever she is
            if w["mob_t"] is not None:
                w["marrow"] = clamp((t - w["mob_t"]) / 48.0)
            # the Thorn's course
            if w["dose_n"] and w["peak_t"] is None:
                pk = w["dose_t"] + (120 if w["dose_n"] == 1 else 72)
                w["titre"] = clamp((0.5 if w["dose_n"] == 1 else 0.9) * min(1.0, (t - w["dose_t"]) / (pk - w["dose_t"])))
                if t >= pk:
                    w["peak_t"] = t
            elif w["peak_t"] is not None and t > w["peak_t"] + 12:
                w["titre"] = clamp(w["titre"] - 0.05 / 24)
        # injuries: a fracture or a wound now and then in labour (one per ~150 labour hours)
        lab = sum(len(occ.get(k, ())) for k in LABOUR)
        if rng.random() < lab / 600.0:
            cands = [w for k in LABOUR for w in occ.get(k, ())]
            if cands:
                rng.choice(cands)["inj"] = 1.0
        for w in occ.get("arbour", ()):
            if w["inj"] > 0:
                if w.get("set") is None and S["geodes"] >= 1 and S["clotsilk"] >= 1:
                    S["geodes"] -= 1
                    S["clotsilk"] -= 1
                    w["set"] = True
                w["inj"] = clamp(w["inj"] - (0.133 if w.get("set") else 0.03))
        # hygiene: the wards foul; the Lavage cleans
        for w in self.w.values():
            w["hyg"] = clamp(w["hyg"] - 0.15 / 24 if w["at"] not in ("lavage",) else w["hyg"] + 0.55)
        # ---------------------------------------------------------------- exits (the kinds' own rules)
        for w in list(self.w.values()):
            k = w["at"]
            dur = t - w["since"]
            out = None
            if k in LABOUR and (w["strain"] >= 0.6 or w["energy"] < 0.12):
                out = "somnarium"
            elif k == "frame" and w["plasma"] >= 0.55:
                out = "orchard"
            elif k == "orrery" and (w.get("sess", 0) >= 2.9 or w["hb"] >= 0.25):
                out = "orchard"
            elif k == "spinneret" and w["plt"] >= 0.35:
                out = "orchard"
            elif k == "bellows" and (w.get("sess", 0) >= 300 or w["plasma"] >= 0.45):
                out = "orchard"
            elif k == "thorn":
                if w["peak_t"] is not None and w.get("sess", 0) >= 3:
                    w["press_t"] = t
                    w["peak_t"] = None
                    w["titre"] = clamp(w["titre"] * 0.9)
                    out = "orchard"
                elif w["peak_t"] is None and w.get("sess", 0) >= 6:
                    w["dose_n"] += 1
                    w["dose_t"] = t - 6
                    S["towndust"] -= 0.25
                    out = "ward"
            elif k == "bloom" and w.get("sess", 0) >= 4:
                out = "orchard"
            elif k in SESSION and (dur >= SESSION[k] or w["energy"] < 0.25 or w["hoarse"] >= 0.6):
                out = "somnarium" if w["energy"] < 0.4 else "ward"
            elif k == "orchard" and w["plasma"] < 0.12 and w["hb"] < 0.08 and w["plt"] < 0.1 and w["energy"] > 0.6:
                out = "ward"
            elif k == "orchard" and dur >= 20:
                out = "ward"
            elif k == "somnarium" and w["strain"] < 0.2 and w["energy"] > 0.85:
                out = "ward"
            elif k == "cradle" and w["plasma"] < 0.12 and w["strain"] < 0.2 and w["hoarse"] < 0.3 and w["hush"] >= 0.35:
                out = "ward"
            elif k == "drover" and (w["tone"] >= 0.9 or dur >= 4):
                out = "ward"
            elif k == "arbour" and w["inj"] <= 0.2:
                w["set"] = None
                out = "ward"
            elif k == "lavage" and dur >= 1:
                out = "ward"
            elif k == "carousel" and dur >= 1:
                w["graded"] = t
                out = "ward"
            elif k in LABOUR and w["inj"] > 0:
                out = "arbour"
            if out:
                w["sess"] = 0.0
                w["tx"] = 0
                if out == "ward" or not self.put(w, out):
                    if out != "ward" and self.free("cradle"):
                        self.put(w, "cradle")
                    else:
                        self.leave(w)
        # bloom mobilisation: the Cantor starts tonics when bloom is wanted
        if S["bloom"] + sum(1 for w in self.w.values() if w["mob_t"] is not None) < 3 and self.devs.get("bloom"):
            for w in self.w.values():
                if w["mob_t"] is None and w["blooms"] < 3 and t - w["bloom_t"] >= 480 and w["plasma"] < 0.15 and self.rng.random() < 0.05:
                    w["mob_t"] = t
                    break
        # ---------------------------------------------------------------- the shift clock (the Somnarium): labour by roster
        if int(t) % 8 == 0:
            self._shift_change()
        # ---------------------------------------------------------------- the Cantor: needs -> wants -> fill
        if int(t) % 1 == 0:
            self._allocate(occ)
        # ---------------------------------------------------------------- takings
        if t >= self.next_take and len(self.w) < self.cap:
            for _ in range(self.rng.choice((1, 1, 1, 2))):
                w = self._take()
                # newcomers through the Carousel (graded)
                w["graded"] = t
            short = len(self.w) < 0.6 * self.cap
            self.next_take = t + 24.0 * self.rng.uniform(0.5, 1.2 if short else 2.0)
        # ---------------------------------------------------------------- caps (storage)
        caps = self._caps()
        for k2, c in caps.items():
            if S.get(k2, 0) > c:
                S[k2] = c
        for k2 in S:
            S[k2] = max(0.0, S[k2])
        for k2, v in self.slots.items():
            self.occ_hist[k2] += sum(1 for x in v if x) / max(1, len(v))
        self.series.append(dict(t=t, n=len(self.w), **{"L_" + k: round(v, 3) for k, v in L.items()},
                                **{"S_" + k: round(v, 2) for k, v in S.items()}))
        self.t += H

    def _targets(self):
        """Workers wanted on each labour line this shift (the Cantor, from the lines' needs and their stores)."""
        L, S = self.L, self.S
        hour = int(self.t) % 24
        tgt = {}
        lump = max(0.0, self.need_now * 1.05)
        lowp = min(self.P.values())
        if lowp < 0.6:
            lump *= 1.4                         # (a deck browning out: every walker the wheel takes)
        if S["lumen"] > 30 and lowp > 0.8:
            lump *= 0.75                        # (the battery full: let it carry a little)
        walk = min(3 * self.devs.get("dynamo", 0), int(math.ceil(lump / 0.3)))
        tgt["dynamo"] = walk
        rest = max(0.0, lump - 0.3 * walk)
        tgt["galvanic"] = min(8 * self.devs.get("galvanic", 0), int(math.ceil(rest / 0.065)))
        day = 6 <= hour < 22
        tgt["stepmill"] = min(6 * self.devs.get("stepmill", 0), 4 if day else 0)
        tgt["galley"] = min(8 * self.devs.get("galley", 0), 0 if L["sap"] > 0.75 else int(math.ceil((0.9 - L["sap"]) / 0.11 * 2 / 8.0 * 8)))
        tgt["yoke"] = 2 * min(self.devs.get("yoke", 0), 0 if L["water"] > 0.7 else 1 if L["water"] > 0.4 else 2)
        tgt["loom"] = min(self.devs.get("loom", 0), 1 + (2 if self.doctrine == "labor" else 0)
                          + (2 if min(S["plates"], S["silk"]) < 10 else 0))
        return tgt

    def _shift_change(self):
        """Every eight game hours: the shift at work goes to sleep, the sleepers come off, the off-shift goes to work."""
        tgt = self._targets()
        self.shift_n += 1
        for k, want in tgt.items():
            if not self.slots.get(k):
                continue
            ro = self.roster.setdefault(k, [[], [], []])
            # drop the gone, the injured, the unfit
            for g in ro:
                g[:] = [nid for nid in g if nid in self.w and self.w[nid]["inj"] <= 0]
            work = ro[self.shift_n % 3]
            sleep = ro[(self.shift_n - 1) % 3]
            # the last shift's workers to the Somnarium
            for nid in sleep:
                w = self.w[nid]
                if w["at"] == k:
                    if not self.put(w, "somnarium"):
                        self.leave(w)
            # the off shift to work (filled to the target from the pool, extras let go)
            work[:] = work[:want]
            pool = [w for w in self.w.values() if w["at"] in ("ward", "shelfward", "berth") and not any(w["id"] in g for g in ro)
                    and not self._rostered(w["id"])]
            pool.sort(key=lambda w: -fit(w, k, self.t))
            while len(work) < want and pool and fit(pool[0], k, self.t) > 0:
                work.append(pool.pop(0)["id"])
            for nid in work:
                w = self.w[nid]
                if w["at"] != k and w["energy"] > 0.5 and w["strain"] < 0.35:
                    self.put(w, k)

    def _rostered(self, nid):
        return any(nid in g for ro in self.roster.values() for g in ro)

    def _caps(self):
        d = self.devs
        return {"haem": 6 + 6 * d.get("orrery", 0), "clotsilk": 6 + 8 * d.get("spinneret", 0), "ichor": 300 + 300 * d.get("bellows", 0),
                "serum": 6 + 6 * d.get("thorn", 0), "bloom": 2 + 3 * d.get("bloom", 0), "salt": 10 + 6 * d.get("palate", 0),
                "resin": 6 + 6 * d.get("censer", 0), "lumen": 40 + 20 * d.get("galvanic", 0), "plates": 40, "silk": 40,
                "gems": 30, "towndust": 12, "food": 60, "designs": 3, "geodes": 12}

    def _haem_need(self):
        flesh = sum(self.devs.get(k, 0) for k in ("frame", "cocoon", "cradle", "organ", "vine", "bellows", "bloom", "lung", "inmost"))
        return flesh / 4.0 * 2.0 + 4.0

    def _water_use(self, occ, capw):
        held = len(self.w)
        drink = 0.03 * held
        proc = 0.1 * len(occ.get("orchard", ())) + 0.1 * len(occ.get("galvanic", ())) / 8 + 0.5 * len(occ.get("lavage", ())) / 4 \
            + 0.05 * self.devs.get("vine", 0) + 0.04 * len(occ.get("bellows", ())) + 0.05 * self.devs.get("palate", 0) \
            + 0.05 * len(occ.get("lung", ())) / 6 + 0.02 * len(occ.get("thorn", ()))
        reserve = 0.15 * capw
        room = max(0.0, self.Wu - drink - reserve)
        return drink + min(proc, room)          # processes stop at the reserve; drinking never

    def _bottleneck(self):
        n = self._needs()
        best = max(n.items(), key=lambda kv: kv[1])[0] if n else None
        return {"power": "galvanic", "torque": "stepmill", "sap": "galley", "water": "yoke", "haem": "orrery",
                "clotsilk": "spinneret", "serum": "thorn", "ichor": "bellows", "recovery": "orchard"}.get(best)

    def _needs(self):
        L, S = self.L, self.S
        flesh_need = self._haem_need()
        faults = sum(sum(1 for f in fs if f) for fs in self.fault.values())
        n = {
            "power": max(clamp((0.75 - min(self.P.values())) / 0.75),
                         clamp((self.need_now - self.gen_now) / max(0.05, self.need_now)) * (0.35 + 0.65 * clamp((24 - S["lumen"]) / 24.0))),
            "torque": clamp((0.5 - L["torque"]) / 0.5),
            "sap": clamp((0.5 - L["sap"]) / 0.5),
            "water": clamp((0.45 - L["water"]) / 0.45),
            "pneuma": clamp((0.4 - L["pneuma"]) / 0.4),
            "rhythm": clamp((0.6 - L["rhythm"]) / 0.6),
            "flow": clamp((0.6 - L["flow"]) / 0.6),
            "charge": clamp((0.65 - L["charge"]) / 0.65) * (1.5 if self.launch_plan else 0.4),
            "haem": clamp((flesh_need - S["haem"]) / flesh_need),
            "clotsilk": clamp((2 * faults + 4 - S["clotsilk"]) / (2 * faults + 4)),
            "serum": clamp((8 - S["serum"] - 0.8 * self._primed()) / 8.0),
            "ichor": clamp((350 - S["ichor"]) / 350.0),
            "bloom": clamp((3 - S["bloom"]) / 3.0) * 0.5,
            "lumen": clamp((12 - S["lumen"]) / 12.0) * 0.5,
            "parts": clamp((10 - min(S["plates"], S["silk"])) / 10.0),
            "designs": 0.45 if S["designs"] < 1 else 0.0,
            "light": 0.3,
            "nerve": 0.4,
            "calm": 0.3,
            "reach": 0.4,
            "gel": max(clamp((6 - S["gel"]) / 6.0), 0.25 if self.devs.get("palate") else 0.0),
            "knowledge": 0.25,
            "geodes": clamp((4 - S["geodes"]) / 4.0),
            "ledger": 0.0,
            "hygiene": 0.0,
            "injury": 0.0,
        }
        return n

    def _gen_need_ratio(self):
        return 1.0

    def _below_cap(self, k):
        prod = {"frame": "gems", "orrery": "haem", "spinneret": "clotsilk", "thorn": "serum", "bellows": "ichor", "bloom": "bloom",
                "loom": "plates", "cocoon": "geodes", "palate": "gel"}.get(k)
        return prod is None or self.S.get(prod, 0.0) < 0.9 * self._caps().get(prod, 1e9)

    def _primed(self):
        return sum((0.5 if w["dose_n"] == 1 else 0.9) * 3.0 for w in self.w.values() if w["dose_n"] and w["press_t"] < w["dose_t"])

    def _allocate(self, occ):
        n = self._needs()
        makes = {"dynamo": ("power",), "galvanic": ("power",), "stepmill": ("torque",), "galley": ("sap",), "yoke": ("water",),
                 "lung": ("rhythm", "pneuma"), "inmost": ("flow",), "orrery": ("haem",), "spinneret": ("clotsilk",),
                 "thorn": ("serum",), "bellows": ("ichor",), "bloom": ("bloom",), "frame": ("lumen",), "loom": ("parts",),
                 "ignition": ("charge",), "mindseye": ("designs",), "vigil": ("light",), "ganglion": ("nerve",),
                 "murmur": ("calm",), "consoler": ("calm",), "organ": ("reach",), "palate": ("gel",), "lattice": ("knowledge",),
                 "mimic": ("knowledge",), "lexicon": ("knowledge",), "mirrorhands": ("knowledge",), "memory": ("knowledge",),
                 "cocoon": ("geodes",), "carousel": ("ledger",), "lavage": ("hygiene",), "arbour": ("injury",)}
        dw = {"harvest": ("frame", "orrery", "spinneret", "thorn", "bellows", "bloom"),
              "labor": ("loom", "dynamo", "galvanic", "stepmill", "galley", "yoke"),
              "archive": ("memory", "echo", "lattice", "mimic", "lexicon", "mindseye"),
              "transport": ("berth", "shelfward", "lung", "ignition", "carousel"),
              "choir": ("organ", "lung", "murmur", "consoler", "inmost", "ganglion")}[self.doctrine]
        want = {}
        for k, rs in makes.items():
            if k not in self.slots or not self.free(k) or k in LABOUR:
                continue
            w = max(n.get(r, 0.0) for r in rs)
            if k in dw:
                w = max(w * 1.3, 0.3 if self._below_cap(k) else 0.0)
            # a floor of want for the spine (lines keep running) - the Cantor keeps every line ticking over
            want[k] = w
        movers = {"small": 4, "medium": 6, "large": 9}[self.size]       # moves a game hour (Keepers + capsules + calls)
        for w in list(self.w.values()):
            if movers <= 0:
                break
            if w["at"] in ("ward", "shelfward", "berth"):
                if w["inj"] > 0.2 and self.put(w, "arbour"):
                    movers -= 1
                elif w["hyg"] < 0.35 and self.devs.get("lavage") and self.put(w, "lavage"):
                    movers -= 1
                elif (w["graded"] is None or self.t - w["graded"] >= 72) and self.put(w, "carousel"):
                    movers -= 1
        # appointments first: a primed woman at her peak goes to the press (the Cantor's schedule)
        for w in list(self.w.values()):
            if w["peak_t"] is not None and abs(self.t - w["peak_t"]) <= 12 and self.t - w["press_t"] > 72 \
                    and w["at"] in ("ward", "shelfward", "berth", "orchard", "somnarium") and self.S["serum"] < self._caps()["serum"]:
                if self.put(w, "thorn"):
                    movers -= 1
        pool = [w for w in self.w.values() if w["at"] in ("ward", "berth", "shelfward") and not self._rostered(w["id"])]
        moved = 0
        for k in sorted(want, key=lambda x: -want[x]):
            if want[k] < 0.05:
                continue
            for _ in range(len(self.free(k))):
                if moved >= movers:
                    return
                best = None
                for w in pool:
                    f = fit(w, k, self.t)
                    if f <= 0:
                        continue
                    sc = want[k] * f
                    if best is None or sc > best[0]:
                        best = (sc, w)
                if best is None or best[0] < 0.05:
                    break
                if self.put(best[1], k):
                    pool.remove(best[1])
                    moved += 1
        # holding: the ward pool parked in Shelf Ward niches, else berths (whichever is scarcer: power or gel)
        for w in list(self.w.values()):
            if w["at"] == "ward":
                if self.free("shelfward"):
                    self.put(w, "shelfward")
                elif self.free("berth"):
                    self.put(w, "berth")
        # the drover: low tone women walk the ring
        for w in pool:
            if moved >= movers:
                break
            if w["tone"] < 0.55 and self.free("drover"):
                self.put(w, "drover")
                moved += 1

    def report(self):
        days = self.t / 24.0
        print("== %s %s: %.0f days, women %d (cap %d), devices %d" % (self.size, self.doctrine, days, len(self.w), self.cap,
                                                                       sum(self.devs.values())))
        ls = {k: [r["L_" + k] for r in self.series] for k in self.L}
        for k, v in ls.items():
            tail = v[len(v) // 3:]
            print("  line %-7s mean %.2f min %.2f max %.2f" % (k, sum(tail) / len(tail), min(tail), max(tail)))
        ss = {k: [r["S_" + k] for r in self.series] for k in self.S}
        caps = self._caps()
        for k, v in ss.items():
            tail = v[len(v) // 3:]
            print("  stock %-8s mean %7.1f min %7.1f max %7.1f cap %s" % (k, sum(tail) / len(tail), min(tail), max(tail), caps.get(k)))
        print("  stats:", {k: round(v, 1) for k, v in self.stat.items()})
        g, nd = self.gen_hist[len(self.gen_hist)//3:], self.need_hist[len(self.need_hist)//3:]
        print("  power gen mean %.2f need mean %.2f; decks now %s" % (sum(g)/len(g), sum(nd)/len(nd), {d: round(v, 2) for d, v in self.P.items()}))
        occ = {k: round(v / max(1, len(self.series)), 2) for k, v in self.occ_hist.items()}
        print("  occupancy:", occ)
        hold = sum(1 for w in self.w.values() if w["at"] in ("ward", "shelfward", "berth"))
        print("  moves/gh %.1f; holding now %d of %d (%.0f%%)" % (self.stat["moves"] / max(1, self.t), hold, len(self.w), 100.0 * hold / max(1, len(self.w))))
        where = {}
        for w in self.w.values():
            where[w["at"]] = where.get(w["at"], 0) + 1
        print("  where now:", dict(sorted(where.items())))


def main():
    size = sys.argv[1] if len(sys.argv) > 1 else "large"
    doc = sys.argv[2] if len(sys.argv) > 2 else "labor"
    days = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    h = Hive(size, doc, seed)
    for _ in range(int(days * 24)):
        h.step()
    h.report()
    with open(os.path.join(OUT, "eco_%s_%s.csv" % (size, doc)), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(h.series[0].keys()))
        wr.writeheader()
        wr.writerows(h.series)


if __name__ == "__main__":
    main()
