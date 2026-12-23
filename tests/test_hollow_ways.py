"""The Ways (sentient/hollow/ways_path.py, hive2/ways.py, hive2/yard.py): where the factory's transport runs (transport.md 3-6).

    python3 -B tests/test_hollow_ways.py                 the path rule, the vectors, every size x doctrine (15 plans, two
                                                         worker processes)
    python3 -B tests/test_hollow_ways.py --quick         one doctrine a size
    python3 -B tests/test_hollow_ways.py --unit          the path rule and the vectors alone (no plan is built)
    python3 -B tests/test_hollow_ways.py --plans=medium:harvest[,...]      these plans
    python3 -B tests/test_hollow_ways.py --vectors FILE  writes the vectors the browser's port must meet
    python3 -B tests/test_hollow_ways.py --fixture DIR   writes fixture_<size>.json: the plan message as a browser gets it
                                                         (seed 1234, harvest; `ways` in the world) and `local_ways`

For every plan:
  a  the rules of transport.md 3.1 by the placer's own exact proof (hive2.ways.prove, prove_rock, prove_apart): clearance,
     headroom, climb, honest rock, hatches on flat wall, no two ways through each other
  b  the same clearance a second time by a proof that shares no code with it: points of every rack's box, every half metre,
     against the plan's own cells with every device standing in it, the footprints, and the tubes
  c  quiet places, the hushed halls' speed, the racks' number, two methods in sight in the halls
  d  stations: every built device of a served hall that makes or eats something a way carries has one, within reach, out of
     the rock, on a way that carries it
  e  the plan is the plan of before: `ways` changes no cell, device or tube, twice the same, JSON-friendly
  f  the message: rigid (a hive at any quarter turn: every length, every rack's place)
"""
import collections
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

from sentient.hollow import DOCTRINES                          # noqa: E402
from sentient.hollow import ways_path as WP                    # noqa: E402

FAILS = collections.Counter()
EXAMPLES = {}
VECTORS = os.path.join(HERE, "ways_vectors.json")
SIZES = ("small", "medium", "large")
MIN_RACKS = {"small": 250, "medium": 500, "large": 600}      # (800 with the yard)


def check(cond, key, what=""):
    if not cond:
        FAILS[key] += 1
        EXAMPLES.setdefault(key, what)
    return cond


# ------------------------------------------------------------------------------------------------------ the path rule
PATHS = [
    ("circle", True, [[60, -25, 0, 30], [60, -25, 60, 30], [0, -25, 60, 30], [0, -25, 0, 30]]),
    ("hall", True, [[0, 5, 0, 1.6], [12, 5, 0, 1.6], [12, 5, 7, 1.6], [0, 5, 7, 1.6]]),
    ("climb", True, [[0, 5, 0, 1.6], [4, 5, 0, 1.2], [9, 7.5, 0, 1.2], [14, 7.5, 0, 1.6], [14, 7.5, 9, 1.6], [0, 5, 9, 1.6]]),
    ("greedy", True, [[0, 0, 0, 9], [6, 0, 0, 2], [6, 0, 4, 5], [-3, 0, 8, 1]]),
    ("open", False, [[0, 0, 0, 1], [10, 0, 0, 2], [10, 0, 10, 0], [20, 3, 10, 4], [20, 12, 10, 1]]),
    ("straight", False, [[0, 0, 0, 0], [3, 0, 0, 5], [9, 0, 0, 0]]),
]


def vectors():
    """Numbers both languages must meet (tests/ways_vectors.json)."""
    out = {"note": "sentient/hollow/ways_path.py is the rule; at: [s, x, y, z, tx, ty, tz]; a point within 1 mm, len within 1e-6",
           "paths": [], "speed": [], "target": [], "mix32": [], "slot": [], "slots": []}
    for name, loop, pts in PATHS:
        p = WP.fillet(pts, loop)
        ss = [p["len"] * i / 23.0 for i in range(24)] + ([-3.7, p["len"] + 5.1] if loop else [-1.0, p["len"] + 1.0])
        out["paths"].append({"name": name, "loop": loop, "pts": pts, "len": p["len"],
                             "at": [[s] + list(WP.at(p, s)) for s in ss]})
    for v0, v1, dt, tau in ((0, 1.1, 0.5, 2.5), (1.1, 0, 0.4, 0.25), (1.1, 0.44, 3, 1.2), (0.3, 1.2, 86400, 2.5), (0, 0, 9, 1.2)):
        out["speed"].append([12.5, v0, v1, dt, tau, WP.speed(v0, v1, dt, tau), WP.metres(12.5, v0, v1, dt, tau)])
    for k, tq, rh, sl in ((1.0, 1.0, 1.0, False), (0.9, 0.5, 0.0, False), (0.35, 0.3, 1.0, True), (1.0, 0.29, 1.0, False)):
        out["target"].append([k, tq, rh, sl, WP.target(k, tq, rh, sl)])
    for i, k in ((0, 0), (0, 1), (1, 0), (3, 84), (17, 164), (255, 65535)):
        out["mix32"].append([i, k, WP.mix32(i, k)])
    mix = [["haem", 5], ["gel", 2], ["serum", 1]]
    for i in (0, 3, 11):
        for k in range(16):
            for q in (0, 7, 20):
                r = WP.slot(i, k, mix, q, 8)
                out["slot"].append([i, k, q, 8, r["gap"], r["empties"], r["res"], r["u"], r["n"]])
    out["slot_mix"] = mix
    for ln, pitch in ((170.59, 2.0), (3.0, 9.0), (8.0, 2.0)):
        out["slots"].append([ln, pitch] + list(WP.slots(ln, pitch)))
    return out


def unit():
    c = WP.fillet(PATHS[0][2], True)
    check(abs(c["len"] - 60 * math.pi) < 1e-9, "a square with rc = half its side is not a circle", c["len"])
    for i in range(50):
        x, _y, z, tx, _ty, tz = WP.at(c, i * 3.77)
        check(abs(math.hypot(x - 30, z - 30) - 30) < 1e-9 and abs((x - 30) * tx + (z - 30) * tz) < 1e-9, "a circle's points", i)
    for name, loop, pts in PATHS:                       # continuous, unit speed, every arc no wider than its corner asks
        p = WP.fillet(pts, loop)
        n = 4000
        prev = WP.at(p, 0)
        for i in range(1, n + (0 if loop else 1)):
            q = WP.at(p, p["len"] * i / n)
            d = math.dist(prev[:3], q[:3])
            check(d <= p["len"] / n + 1e-9, "a path that jumps", "%s %d %.4f" % (name, i, d))
            check(abs(math.hypot(*q[3:]) - 1) < 1e-9, "a tangent that is no unit", name)
            prev = q
        ends = sum(1 for a, b in zip(p["seg"], p["seg"][1:]) if abs(a["s0"] + a["L"] - b["s0"]) > 1e-9)
        check(not ends, "pieces that do not follow each other", name)
        if loop:
            check(math.dist(WP.at(p, 0)[:3], WP.at(p, p["len"] - 1e-9)[:3]) < 1e-6, "a loop that does not close", name)
    S, v = 0.0, 0.0                                     # the closed form is the integral of its speed
    for i in range(20000):
        S += WP.speed(0.2, 1.3, (i + 0.5) * 0.001, 2.5) * 0.001
    check(abs(S - WP.metres(0.0, 0.2, 1.3, 20.0, 2.5)) < 1e-5, "metres is not the integral of speed", S)
    check(WP.target(1.0, 0.2) == 0.0 and WP.target(1.0, float("nan")) == 0.0 and v == 0.0, "a way that runs without torque", "")
    seen = collections.Counter()
    for k in range(9000):
        r = WP.slot(2, k, [["a", 3], ["b", 1]], 10, 8)
        seen["gap" if r["gap"] else "empties" if r["empties"] else r["res"]] += 1
        seen["n"] += r["n"]
    check(abs(seen["gap"] / 9000 - 1 / 9) < 0.02 and abs(seen["empties"] / 8000 - 1 / 7) < 0.02
          and abs(seen["a"] / max(1, seen["b"]) - 3) < 0.4, "the slots' shares", dict(seen))
    full = seen["n"] / 8 / (seen["a"] + seen["b"])
    check(0.45 < full < 0.7, "half a stock does not fill about half the racks", full)
    try:
        with open(VECTORS, encoding="utf-8") as f:
            have = json.load(f)
    except OSError:
        have = None
    check(have == json.loads(json.dumps(vectors())), "tests/ways_vectors.json is not what ways_path.py says (--vectors)", "")


# ---------------------------------------------------------------------------------------------------------- the plans
def second_proof(G2, W, h, plan, tag):
    """b: points of every rack's box against the whole factory's cells (every built device standing in it)."""
    from sentient.world import blocks as B
    g = G2.materialize(plan, G2.overlay(plan, present=lambda s: True, standins=True, tanks=True))
    boxes = [d["fp"] for d in G2.specs_of(plan) if d.get("fp")]
    tubes = [(a, b, t["r"], t["id"], t["kind"]) for t in plan["tubes"] for a, b in zip(t["pts"], t["pts"][1:])]
    for w in plan["ways"]:
        if w["m"] not in ("rack", "belt", "rope", "post", "lane", "bridge"):
            continue
        env = W.env_of(w)
        p = WP.fillet(w["pts"], w["loop"])
        for i in range(int(p["len"] * 2)):
            s = i * 0.5 + 0.25
            if any(a <= s <= b or a <= s + p["len"] <= b for a, b in w["rock"]):
                continue
            x, y, z, tx, _ty, tz = WP.at(p, s)
            n = math.hypot(tx, tz)
            if n < 0.05:
                continue
            tx, tz = tx / n, tz / n
            for hw, lo, hi in env:
                for a in ((-1, -0.5, 0, 0.5, 1) if hw < 1 else [i / 12.0 for i in range(-12, 13)]):
                    px, pz = x - tz * a * (hw - 0.01), z + tx * a * (hw - 0.01)
                    cx, cz = int(math.floor(px)), int(math.floor(pz))
                    k = max(2, int(math.ceil((hi - lo) / 0.5)) + 1)
                    for j in range(k):
                        py = y + lo + 0.01 + (hi - lo - 0.02) * j / (k - 1)
                        cy = int(math.floor(py))
                        v = g.get(cx, cy, cz)
                        if not check(v in (0, B.HOLLOW_VEIN), "a rack through a block (second proof)",
                                     "%s %s s %.1f %s %s" % (tag, w["id"], s, (cx, cy, cz), v)):
                            break
                        for f in boxes:
                            if f[0] <= cx <= f[3] and f[1] <= cy <= f[4] and f[2] <= cz <= f[5]:
                                check(False, "a rack through a device's footprint (second proof)", "%s %s s %.1f %s" % (tag, w["id"], s, f))
                        for q, r, rad, tid, _k in tubes:
                            if min(q[1], r[1]) - 1 > py or max(q[1], r[1]) + 1 < py:
                                continue
                            d = [r[c] - q[c] for c in range(3)]
                            m = sum(c * c for c in d) or 1.0
                            t = max(0.0, min(1.0, ((px - q[0]) * d[0] + (py - q[1]) * d[1] + (pz - q[2]) * d[2]) / m))
                            e = math.dist((px, py, pz), [q[c] + d[c] * t for c in range(3)])
                            check(e > rad, "a rack through a tube (second proof)", "%s %s s %.1f %s" % (tag, w["id"], s, tid))


def check_ways(G2, W, h, plan, tag):
    sp = h.way_space
    ways = plan["ways"]
    paths = [WP.fillet(w["pts"], w["loop"]) for w in ways]
    check(len({w["id"] for w in ways}) == len(ways), "two ways of one name", tag)
    for w, p in zip(ways, paths):
        for rule, s, what in (W.prove(sp, w, p) + W.prove_rock(sp, w, p))[:200]:
            check(False, "%s: %s" % (rule, w["id"]), "%s s %s %s" % (tag, s, what))
        check(abs(w["len"] - p["len"]) < 1e-9 and abs(w["slots"] * w["pitch"] - w["len"]) < 1e-6 and w["slots"] >= 1,
              "a way's length, pitch or slots", "%s %s" % (tag, w["id"]))
        check(all(0 <= a < b <= w["len"] + 1e-3 for a, b in w["rock"]) or not w["loop"], "a rock stretch over a loop's start",
              "%s %s %s" % (tag, w["id"], w["rock"]))
        if ".ring" in w["id"]:
            check(len(w["wheels"]) == 2 and all(abs(q[3] - 0.55) < 0.01 and abs(math.hypot(q[0] - 30, q[2] - 30) - 28) < 0.05
                                                for q in w["wheels"]), "a ring without its two return wheels", "%s %s" % (tag, w["wheels"]))
        check(w["mix"] and all(r in W.GOODS and isinstance(a, int) and a > 0 for r, a in w["mix"]), "a way's mix",
              "%s %s %s" % (tag, w["id"], w["mix"]))
        rooms = set()
        for i in range(int(p["len"] * 2)):
            x, y, z = WP.at(p, i * 0.5)[:3]
            if not W.in_rock(w, i * 0.5, p["len"]) and not (w["deck"] > 1 and 26 <= math.hypot(x - 30, z - 30) <= 30):
                rooms.add(sp.rix.room_of((int(math.floor(x)), int(math.floor(y - 1)), int(math.floor(z)))))
        quiet = rooms & set(W.QUIET) - ({"choir_crown"} if w.get("silent") else set())
        check(not quiet, "a way in a quiet place", "%s %s %s" % (tag, w["id"], quiet))
        if rooms & set(W.HUSHED):
            check(w["k"] <= W.HUSH_K, "a loud way over sleepers", "%s %s %s" % (tag, w["id"], w["k"]))
    for a in W.prove_apart(ways, paths)[:200]:
        check(False, "two ways through each other: %s, %s" % (a[0], a[2]), "%s %s" % (tag, a))


def check_methods(W, sp, plan, tag):
    """In every hall with a way at least two different methods are in sight: overhead lines by their kind, floor belts, the
    capsules' tubes, the mains.  (Not where the hive keeps it quiet, nor in the two closets a slate tube ends in.)
    And an upright pipe within reach of a hand stands at a wall, never in anybody's way."""
    ix = sp.rix
    seen = collections.defaultdict(set)

    def at(p, m):
        r = ix.room_of((int(math.floor(p[0])), int(math.floor(p[1])), int(math.floor(p[2]))))
        if r:
            seen[r].add(m)
    lined = set()
    for w in plan["ways"]:
        p = WP.fillet(w["pts"], w["loop"])
        for i in range(int(p["len"] * 2) + 1):
            if not W.in_rock(w, i * 0.5, p["len"]):
                q = WP.at(p, i * 0.5)
                at((q[0], q[1] - 0.2, q[2]), w["m"])
        lined |= {r for r, ms in seen.items() if w["m"] in ms}
    for ln in plan["belt_lines"]:
        for c in ln["cells"]:
            at((c[0] + 0.5, c[1] + 1, c[2] + 0.5), "floor belt")
    for t in plan["tubes"]:
        for a, b in zip(t["pts"], t["pts"][1:]):
            for i in range(21):
                at([a[k] + (b[k] - a[k]) * i / 20.0 for k in range(3)], "capsule" if t["kind"] == "trachea" else "main")
        if w["m"] in ("post", "auger"):
            for i in range(int(p["len"] * 4)):
                q = WP.at(p, i * 0.25)
                x, y, z = (int(math.floor(v)) for v in q[:3])
                if abs(q[4]) < 0.7 or W.in_rock(w, i * 0.25, p["len"]) or y > sp.rooms[ix.room_of((x, y, z))]["box"][1] + 2:
                    continue
                check(any(sp.solid(x + a, y, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)), "a pipe in the way", "%s %s %s" % (
                    tag, w["id"], (x, y, z)))
    for r in sorted(lined):
        if plan["rooms"][r]["kind"] != "hall" or r in W.HUSHED + W.QUIET + ("tally_room", "wright_studio"):
            continue
        check(len(seen[r]) >= 2, "a hall with one method alone", "%s %s %s" % (tag, r, sorted(seen[r])))


def check_stations(W, plan, tag):
    devs = {d["id"]: d for d in plan["devices"]}
    served = {}
    for w in plan["ways"]:
        res = {r for r, _ in w["mix"]}
        ids = [t["id"] for t in w["st"]]
        check(len(ids) == len(set(ids)) and [t["s"] for t in w["st"]] == sorted(t["s"] for t in w["st"]), "a way's stations",
              "%s %s" % (tag, w["id"]))
        p = WP.fillet(w["pts"], w["loop"])
        for t in w["st"]:
            check(t["do"] in ("load", "drop", "both") and t["arm"] in ("claw", "hook", "chute", "pump", "hand") and t["res"]
                  and set(t["res"]) <= res, "a station's fields", "%s %s" % (tag, t))
            check(not W.in_rock(w, t["s"], w["len"]), "a station in the rock", "%s %s" % (tag, t["id"]))
            q = WP.at(p, t["s"])
            if t["dev"] is not None:
                check(t["dev"] in devs, "a station of no device", "%s %s" % (tag, t))
                served[t["dev"]] = w["id"]
                check(math.hypot(q[0] - t["p"][0], q[2] - t["p"][2]) <= W.REACH + 0.01, "a station out of its arm's reach",
                      "%s %s" % (tag, t["id"]))
    halls = {devs[d]["hall"] for d in served}
    for d in plan["devices"]:
        mk, eat = W.goods_of(d["kind"])
        if (mk or eat) and d.get("hall") in halls:
            check(d["id"] in served, "a device of a served hall without a station", "%s %s in %s" % (tag, d["id"], d["hall"]))
    return served


def check_same(G2, h, plan, tag, size, doctrine):
    """e: without the ways the same plan, cell for cell."""
    from sentient.hollow.hive2 import ways as W
    keep = W.place
    try:
        W.place = lambda h_: setattr(h_, "ways", [])
        q = G2.build_hive2(1234, doctrine, size)
    finally:
        W.place = keep
    check(q["grid"].ids == plan["grid"].ids and q["grid"].meta == plan["grid"].meta, "the ways changed a block", tag)
    a, b = ({k: v for k, v in p.items() if k not in ("grid", "ways", "stats", "tiles", "columns")} for p in (plan, q))
    check(json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), "the ways changed the plan", tag)
    json.dumps(plan["ways"])


def message(plan, rot=0, at=(2000, 72, 3000)):
    from sentient.hollow.manager import HollowManager
    M = object.__new__(HollowManager)
    hive = {"id": "h1", "gen": 2, "x": at[0], "y": at[1], "z": at[2], "rot": rot, "size": plan["size"], "doctrine": plan["doctrine"],
            "seed": plan["seed"], "eco": {}, "grown": [], "bounds": [at[0] - 60, at[2] - 60, at[0] + 60, at[2] + 60]}
    M.plans = {"h1": plan}
    return M.plan_msg(hive)


def check_message(plan, tag):
    for rot in range(4):
        m = message(plan, rot)
        check(len(m["ways"]) == len(plan["ways"]), "ways missing from the message", tag)
        for a, w in zip(m["ways"], plan["ways"]):
            check(a.get("span") == w.get("span"), "a crane's span missing from the message", "%s %s" % (tag, w["id"]))
            p, q = WP.fillet(a["pts"], a["loop"]), WP.fillet(w["pts"], w["loop"])
            check(abs(p["len"] - w["len"]) < 1e-6, "a way's length changed by the turn of its hive", "%s rot %d %s" % (tag, rot, w["id"]))
            for i in range(9):
                x, y, z = WP.at(q, i * w["len"] / 9)[:3]
                X, Y, Z = WP.at(p, i * w["len"] / 9)[:3]
                u, v = x - 30, z - 30
                for _ in range(rot):
                    u, v = -v, u
                check(math.dist((X, Y, Z), (2000 + u, 72 + y, 3000 + v)) < 1e-3, "a rack's place in the world",
                      "%s rot %d %s %s" % (tag, rot, w["id"], (X, Y, Z)))
        n = len(json.dumps(m["ways"], separators=(",", ":")))
        check(n < 60000, "the ways' message too long", "%s %d" % (tag, n))


def run(args):
    size, doctrine, same = args
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow.hive2 import ways as W
    tag = "%s/%s" % (size, doctrine)
    t0 = time.time()
    h = G2.build(1234, doctrine, size)
    plan = G2._assemble(h, h.reach, True, t0)
    c0 = time.process_time()
    W.place(h)                                          # (again: the same, and how long it takes)
    took = time.process_time() - c0
    check(json.dumps(h.ways) == json.dumps(plan["ways"]), "the ways not the same twice", tag)
    check_ways(G2, W, h, plan, tag)
    second_proof(G2, W, h, plan, tag)
    st = check_stations(W, plan, tag)
    check_methods(W, h.way_space, plan, tag)
    check_message(plan, tag)
    if same:
        check_same(G2, h, plan, tag, size, doctrine)
    racks = sum(w["slots"] for w in plan["ways"] if w["m"] == "rack")
    check(racks >= MIN_RACKS[size], "too few racks", "%s %d" % (tag, racks))
    by = collections.Counter(w["m"] for w in plan["ways"])
    print("%-18s %2d ways %-44s %4d racks  %5.0f m  %3d stations  place %.2f s  (%.0f s)" % (
        tag, len(plan["ways"]), " ".join("%s %d" % e for e in sorted(by.items())), racks, sum(w["len"] for w in plan["ways"]),
        len(st), took, time.time() - t0), flush=True)
    return dict(FAILS), dict(EXAMPLES)


def fixtures(out):
    from sentient.hollow import hive_gen2 as G2
    os.makedirs(out, exist_ok=True)
    for size in SIZES:
        plan = G2.build_hive2(1234, "harvest", size, blocks=False)
        m = message(plan)
        m["local_ways"] = plan["ways"]
        with open(os.path.join(out, "fixture_%s.json" % size), "w", encoding="utf-8") as f:
            json.dump(m, f, separators=(",", ":"))
        print(size, len(m["ways"]), "ways")


def main():
    argv = sys.argv[1:]
    if "--vectors" in argv:
        with open(argv[argv.index("--vectors") + 1], "w", encoding="utf-8") as f:
            json.dump(vectors(), f, indent=0, separators=(",", ":"))
            f.write("\n")
        return 0
    if "--fixture" in argv:
        fixtures(argv[argv.index("--fixture") + 1])
        return 0
    unit()
    if "--unit" not in argv:
        jobs = [(s, d, d == "harvest") for s in SIZES for d in DOCTRINES]
        if "--quick" in argv:
            jobs = [("small", "choir", True), ("medium", "harvest", False), ("large", "transport", False)]
        for a in argv:
            if a.startswith("--plans="):
                jobs = [tuple(j.split(":")) + (True,) for j in a[8:].split(",")]
        if len(jobs) == 1:
            run(jobs[0])
        else:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(2, maxtasksperchild=4) as pool:
                for f, e in pool.imap_unordered(run, jobs):
                    for k, v in f.items():
                        FAILS[k] += v
                        EXAMPLES.setdefault(k, e[k])
    for k, n in sorted(FAILS.items()):
        print("FAIL %s  x%d  e.g. %s" % (k, n, EXAMPLES[k]))
    print("%s: %d kinds of failure" % ("FAILED" if FAILS else "ok", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
