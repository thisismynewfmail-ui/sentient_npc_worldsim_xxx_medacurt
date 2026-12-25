"""World genesis: terrain map, centuries of history, town sites and roads."""
import math
import time

from .worldmap import WorldMap
from .history import History


def fit_radii(towns):
    """Shrink town radii so the flattened cores of neighbouring towns never overlap."""
    living = [t for t in towns]
    for _ in range(3):
        changed = False
        for i, a in enumerate(living):
            for b in living[i + 1:]:
                d = math.hypot(a["x"] - b["x"], a["z"] - b["z"])
                if d > 420:
                    continue
                s = a["r"] + b["r"]
                if 0.9 * s > d * 0.97:
                    k = (d * 0.97) / (0.9 * s)
                    a["r"] = max(22, int(a["r"] * k))
                    b["r"] = max(22, int(b["r"] * k))
                    changed = True
        if not changed:
            break


# how far a town of generation 4 reaches: its cities are cities
RADIUS4 = {"hamlet": 34, "camp": 32, "village": 56, "monastery": 48, "fortress": 72, "mining": 56, "fishing": 56, "farm": 62, "town": 88, "industrial": 104, "city": 128,
           "metropolis": 184, "ruins": 56}


def fit_radii4(towns):
    """Room for every town of generation 4: where two would meet the lesser gives way, down to what it needs, then the greater.  (A metropolis gives what it can spare before
    a town beside it has to be a village.)"""
    from .worldmap4 import WorldMap4 as W4
    for t in towns:
        t["r"] = RADIUS4.get(t["type"], 56)
    least = {"hamlet": 28, "camp": 28, "metropolis": 138}                 # (worldmap4.make_space has seen to it that they have that)
    for _ in range(6):
        changed = False
        for i, a in enumerate(towns):
            for c in towns[i + 1:]:
                if abs(a["x"] - c["x"]) > 440 or abs(a["z"] - c["z"]) > 440:
                    continue
                d = math.hypot(a["x"] - c["x"], a["z"] - c["z"])
                over = (a["r"] + c["r"]) * 1.13 - d
                if over <= 0.5:
                    continue
                lo, hi = (a, c) if (a["r"], a["id"]) < (c["r"], c["id"]) else (c, a)
                need = over / 1.13
                steps = [(lo, least.get(lo["type"], 42))]
                if hi["type"] == "metropolis":
                    steps = [(lo, W4.WANT if lo["type"] == "metropolis" else W4.SOONER.get(lo["type"], 50.0)), (hi, W4.WANT)] + steps
                for t, floor in steps:
                    give = min(need, max(0.0, t["r"] - floor))
                    t["r"] -= give
                    need -= give
                hi["r"] = max(30.0, hi["r"] - need)
                changed = True
        if not changed:
            break
    for t in towns:
        t["r"] = int(t["r"])


GEN_VERSION = 4       # generation version of newly created worlds (old saves keep the version they were made with)
# 1: the first worlds (frozen: sentient/legacy, terrain.py).  2: worldmap2/history2/terrain2, the gen-2 city and house engines
# (frozen too: tests/golden_v2.py).  3: the world revamp - the same map and history, towns planned by sentient/build/city3.py and
# built from the cultural structure library (sentient/build/structures), and the generation-3 branches of terrain2 (ctx.g3)
# (frozen: tests/golden_v3.py).  4: taller land (worldmap4.py, terrain4.py), towns laid on it as it lies (lie.py, build/city4.py),
# their buildings dressed by build/arch4 (docs/generation4.md).


def _stage(progress, lo, hi):
    """A progress callback for one stage of genesis, mapped into [lo, hi] of the whole."""
    if not progress:
        return None
    return lambda label, f: progress(label, lo + (hi - lo) * min(1.0, max(0.0, f)))


def create_world(seed, size=4096, progress=None, years=520, version=GEN_VERSION, options=None):
    """The world map and its history.  `options` are the world options of the New World screen (sentient/world/options.py;
    generation 2 only): none, or only defaults, make the world exactly as before options existed."""
    t0 = time.time()
    if version >= 2:
        from .worldmap2 import WorldMap2
        from .history2 import History2
        if version >= 4:
            from .worldmap4 import WorldMap4 as WorldMap2          # (taller land, and towns that lie on it: docs/generation4.md)
        wm = WorldMap2(seed, size, opts=options)
        wm.build(progress=_stage(progress, 0.0, 0.4))
        hist = History2(seed, wm, years=years, opts=options)
        hist.run(progress=_stage(progress, 0.4, 0.88))
    else:
        wm = WorldMap(seed, size)
        wm.build(progress=progress)
        hist = History(seed, wm, years=years)
        hist.run(progress=progress)
    if version >= 4:
        wm.make_space(hist.towns)
        fit_radii4(hist.towns)
    else:
        fit_radii(hist.towns)
    if version >= 2:
        for t in hist.towns:
            t["gen"] = version                # towns are planned and built by that generation's engines
            if version >= 4:
                t["rev"] = 3                  # (... as they are now: a town's plan is made again from its record each time, so what its planner learns to do later is for later worlds.
                #                                1: a works where androids end;  2: a metropolis has the great one, where it finds the ground;  3: every one of them has it)
    if version >= 3:
        wm.worldgen = version                 # (map features: the chunk generator's generation-3 branches, terrain2 ctx.g3)
        from .options import android_level
        for t in hist.towns:
            lv = android_level(t, options)    # (sentient/androids: which towns have them, and how many - none in a world made before)
            if lv > 0:
                t["androids"] = lv
    for t in hist.towns:
        wm.set_site_radius(t["site"], t["r"], keep_water=bool(t.get("keep_water")))
    if version >= 4:
        wm.survey(hist.towns, progress=_stage(progress, 0.88, 0.9))
        from ..build.city4 import make_room
        make_room(wm, hist.towns, seed)
    if progress:
        progress("Laying roads", 0.9 if version >= 2 else 0.5)
    # hidden peoples (version 2) have no roads to the rest of the world: nobody knows the way
    wm.make_roads([t for t in hist.towns if not t["destroyed"] and not t.get("hidden")])
    if version >= 4:
        from ..build.city4 import gates_of
        ends = {}
        for rd in wm.roads:
            ends.setdefault(rd["a"], []).append(rd["pts"])
            ends.setdefault(rd["b"], []).append(rd["pts"][::-1])
        for t in hist.towns:
            t["gates"] = gates_of(ends.get(t["id"], ()), t)
    if version >= 2:
        if progress:
            progress("Finding the sites of a lost age", 0.95)
        wm.place_pois(hist.towns)
        if hasattr(hist, "settle_pois"):
            hist.settle_pois(wm.pois)
    if progress:
        progress("World ready", 1.0)
    return wm, hist, time.time() - t0
