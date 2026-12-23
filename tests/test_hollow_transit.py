"""The living ways (sentient/hollow/ways.py; transport.md 3.2-3.7) on the stand-in hive and a small plan of four ways laid
here: a ring on deck 1, a hall loop on deck 2 (a Drone's hand station) and on deck 3 (two looms), one hoist.

  W1  the line: length, points, tangents, and the slot rule, by the shared numbers of ways_path.py; the motion's closed form (a day in one step = in a thousand)
  W2  a v1 hive, a hive without ways and junk (plans, saves, arguments): neutral answers, nothing raised or written
  W3  rides: a tray's goods up at the station, home at the gullet, counted once in between; the halt that holds them
  W4  conservation: a random year of jams, halts, cuts, loot, tipped racks, saves, power failures, near and far
  W5  the far course and the near one agree within 5 %; wear and jams the same in one step and in many
  W6  a jam is felt: trays fill, the Cantor's need rises, a Wright's job is open; mended, all falls again
  W7  the player's hand: take, tip, halt, start, alarm; creative mode leaves no trace; a parcel to a hall
  W8  the message: what changed only, never over 1.5 KB, nothing to a far hive, none for v1
  W9  the women: true counts, the halt felt by temper, one word in two hours; every line within the Hollow's rules
  W10 the Works' factors; the hoist beside the capsules; the time it all takes
  W11 the castes' chores at the ways (where chores.py has them)

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_transit.py
"""
import ast
import copy
import importlib
import importlib.util
import json
import math
import os
import random
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
import test_hollow_logistics as TL                          # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402
from sentient.hollow import logistics as L                  # noqa: E402
from sentient.hollow import ways as W                       # noqa: E402
from sentient.items import items as I                       # noqa: E402

FAILS = []
GH, DAY = ECO.GAME_HOUR, W.GAME_DAY
FAR = (4000.5, 61.0, 4000.5)
LOOMS = (16.5, 25.0, -9.5)                  # beside the looms on deck 3 (the hive stands at 0, 60, 0)


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    def run():
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    return run


def st(i, s, do, p, dev=None, res=(), stand=None, arm="claw"):
    return {"id": i, "s": s, "dev": dev, "do": do, "res": list(res), "p": p, "stand": stand, "arm": arm}


WAYS = [
    {"id": "ring1", "m": "rack", "deck": 1, "loop": True, "k": 1.0, "pitch": 2.0,
     "pts": [[10, -6, 10, 20], [50, -6, 10, 20], [50, -6, 50, 20], [10, -6, 50, 20]], "rock": [[30, 40]],
     "mix": [["haem", 4], ["serum", 2], ["hoard", 2], ["silk", 2]],
     "st": [st("a", 5.0, "load", [30, -14, 50], "censer:1", ["resin"], [30, -14, 48]),
            st("home", 60.0, "drop", [10, -14, 30], stand=[12, -14, 30])]},
    {"id": "loop3", "m": "rack", "deck": 3, "loop": True, "k": 0.8, "pitch": 1.6,
     "pts": [[4, -32, -20, 2], [30, -32, -20, 2], [30, -32, -10, 2], [4, -32, -10, 2]],
     "mix": [["silk", 3], ["plates", 3], ["lumen", 1]],
     "st": [st("l1", 9.0, "load", [13, -36, -14], "loom:1", ["plates", "silk", "lumen"], [13, -36, -11]),
            st("l2", 12.0, "load", [16, -36, -14], "loom:2", ["plates", "silk", "lumen"], [16, -36, -11]),
            st("g3", 55.0, "drop", [9, -36, -12])]},
    {"id": "loop2", "m": "belt", "deck": 2, "loop": True, "k": 0.6, "pitch": 1.2,
     "pts": [[4, -21, 60, 2], [24, -21, 60, 2], [24, -21, 76, 2], [4, -21, 76, 2]], "mix": [["clotsilk", 1]],
     "st": [st("arb", 30.0, "load", [10, -25, 72], "arbour:1", ["clotsilk", "medicine"], [11, -25, 71], "hand"),
            st("g2", 60.0, "drop", [6, -25, 62])]},
    {"id": "lift", "m": "hoist", "deck": 0, "decks": [1, 2, 3], "loop": True, "k": 0.5, "pitch": 2.0,
     "pts": [[60, -34, 30, 1], [60, -8, 30, 1], [62, -8, 30, 1], [62, -34, 30, 1]], "mix": [],
     "st": [st("d3", 1.0, "load", [60, -35, 30]), st("d2", 11.0, "load", [60, -24, 30]), st("d1", 27.0, "drop", [61, -13, 30])]},
]
ROOMS = {"west_gallery": {"box": [5, -14, 5, 25, -4, 55], "deck": 1}, "east_gallery": {"box": [35, -14, 5, 55, -4, 55], "deck": 1},
         "loom_gallery": {"box": [2, -36, -22, 34, -28, -6], "deck": 3}}


# numbers of the shared rule (ways1's tests/ways_vectors.json; the whole file is read too where it is in the tree)
PATHS = [
    (True,  [[0, 5, 0, 1.6], [4, 5, 0, 1.2], [9, 7.5, 0, 1.2], [14, 7.5, 0, 1.6], [14, 7.5, 9, 1.6], [0, 5, 9, 1.6]],
     44.04435705816765, [[1.914972046, 3.514972046, 5.0, 0.0, 1.0, 0.0, 0.0], [11.489832276, 12.519921798, 7.5, 0.004500466, 0.997187209, 0.0, 0.074951124],
      [21.064692506, 13.448360342, 7.401492918, 8.616207617, -0.748292697, -0.133623696, 0.649771304],
      [30.639552736, 4.113190499, 5.734498303, 9.0, -0.984427576, -0.175790638, 0.0],
      [40.214412966, 0.0, 5.0, 2.916669969, 0.0, 0.0, -1.0]]),
    (True, [[0, 0, 0, 9], [6, 0, 0, 2], [6, 0, 4, 5], [-3, 0, 8, 1]],
     23.664627408758548, [[1.028896844, 5.488630233, 0.0, 0.348477054, 0.76079942, 0.0, 0.64898709], [6.173381063, 4.241954215, 0.0, 4.734216263, -0.842581563, 0.0, 0.53856876],
      [11.317865282, -0.439664242, 0.0, 6.862072996, -0.913811549, 0.0, 0.406138466],
      [16.462349502, -1.295276021, 0.0, 3.57401357, 0.454830281, 0.0, -0.890578136],
      [21.606833721, 2.518991228, 0.0, 0.320317344, 0.951139716, 0.0, -0.308760813]]),
]
MIX32 = [[0, 0, 3222942338], [0, 1, 360995440], [1, 0, 2161894513], [3, 84, 1323228369], [17, 164, 2075947060], [255, 65535, 1627972692]]
SLOT_MIX = [["haem", 5], ["gel", 2], ["serum", 1]]
SLOTS = [(0, 0, 0, 8, False, False, 'haem', 0.750396728515625, 0),
         (0, 0, 20, 8, False, False, 'haem', 0.750396728515625, 8),
         (0, 1, 0, 8, False, False, 'gel', 0.08404541015625, 2),
         (0, 1, 20, 8, False, False, 'gel', 0.08404541015625, 8),
         (0, 6, 20, 8, False, False, 'haem', 0.14263916015625, 8),
         (0, 12, 7, 8, True, False, None, 0.8462982177734375, 0),
         (3, 0, 20, 8, False, False, 'serum', 0.5511474609375, 8),
         (3, 4, 7, 8, False, False, 'haem', 0.3891754150390625, 4),
         (3, 9, 20, 8, False, True, 'haem', 0.6204376220703125, 0),
         (3, 14, 0, 8, False, False, 'haem', 0.1124267578125, 1),
         (11, 4, 20, 8, False, False, 'gel', 0.0477447509765625, 8),
         (11, 15, 20, 8, True, False, None, 0.524444580078125, 0)]          # way, slot, q, N -> gap, empties, res, u, n


# the fourteen, whose trays the ways here serve, and the Spinneret (its racks give the hive room for more clotsilk)
KINDS = HS.first_kinds() + ("arbour", "censer", "spinneret")


def rig(player=FAR, ways=WAYS, torque=0.6, units=("wright", "drone"), pneuma=0.0):
    """The stand-in hive with the plan's ways, no belts, a set of lines held where they are."""
    H, hive = TL.rig(kinds=KINDS, player=player)
    hive["a"]["belts"], hive["a"]["belt_lines"] = [], []
    plan = HS.load_plan()
    plan["ways"], plan["rooms"] = copy.deepcopy(ways), ROOMS
    H.plans = {hive["id"]: plan}
    H.units_of = lambda h, caste=None: [caste] if caste in units else []
    hive["x"], hive["z"] = plan["w"] // 2, plan["d"] // 2            # (stamp.transform is then the devices' own cells)
    lines(hive, torque=torque, pneuma=pneuma)
    W.forget()
    return H, hive


def lines(hive, **kw):
    hive["eco"]["line"].update(kw)


def dev_of(hive, d):
    return hive["devices"]["%s:%s" % (hive["id"], d)]


def go(H, hive, secs, step=1.0):
    t1 = H.s.clock.t + secs
    while H.s.clock.t < t1 - 1e-9:
        H.s.clock.t = min(t1, H.s.clock.t + step)
        H.logi.beat(hive)


def flat(x):
    if isinstance(x, (dict, list)):
        for v in x.values() if isinstance(x, dict) else x:
            yield from flat(v)
    elif isinstance(x, float):
        yield x


def in_transit(hive, res):
    return L.pipeline(hive).get(res, 0.0)


def total(hive, res):
    return ECO.stock_of(hive, res) + in_transit(hive, res)


@guarded
def w1():
    H, hive = rig()
    net = W.bind(H, hive)
    r = net.ways["ring1"]
    check(abs(r.len - 40 * math.pi) < 1e-6 and r.slots == round(r.len / 2.0) or abs(r.len - 2 * math.pi * 20) < 1e-6,
          "W1 a square with its corners rounded to the middle is a circle: %.3f m, %d slots" % (r.len, r.slots))
    worst = max(abs(math.hypot(r.at(s / 7.0)[0] - 30, r.at(s / 7.0)[2] - 30) - 20) for s in range(int(r.len * 7)))
    check(worst < 1e-6, "W1 every point of the ring is on it (%.1e m off)" % worst)
    bad = 0.0
    for w in net.ways.values():
        for j in range(400):
            s = w.len * j / 400.0
            a, b = w.at(s), w.at(s + 1e-4)
            d = [(b[i] - a[i]) / 1e-4 for i in range(3)]
            bad = max(bad, math.dist(d, a[3:]))
    check(bad < 1e-2, "W1 no step and no kink on any way; the tangent is the line's own (%.1e)" % bad)
    vec = {"paths": [{"loop": a, "pts": b, "len": c, "at": d} for a, b, c, d in PATHS], "mix32": MIX32, "slot": SLOTS, "slot_mix": SLOT_MIX}
    many = [vec]
    f = os.path.join(ROOT, "tests", "ways_vectors.json")
    if os.path.exists(f):
        many.append(json.load(open(f)))
    off = [0.0, 0.0, 0, 0]
    for x in many:
        for p in x["paths"]:
            path = W.Way(0, {"id": "v", "m": "rack", "loop": p["loop"], "pts": p["pts"]})
            off[0] = max(off[0], abs(path.len - p["len"]))
            off[1] = max([off[1]] + [math.dist(path.at(a[0])[:3], a[1:4]) for a in p["at"] if p["loop"] or a[0] < p["len"]])
        off[2] += sum(W.mix32(i, k) != h for i, k, h in x["mix32"])
        for i, k, q, N, gap, empties, res, u, n in x["slot"]:
            rule = W.slot_rule(i, k, [tuple(m) for m in x["slot_mix"]])
            want = None if gap else ("", 0.0) if empties else (res, u)
            off[3] += rule != want or (want is not None and want[0] != "" and W.shown(N, q / 20.0, rule[1]) != n)
    check(off[0] < 1e-6 and off[1] < 1e-3 and off[2:] == [0, 0],
          "W1 the shared numbers (%d sets): lengths within %.1e, points within %.1e m, %d hashes and %d slots wrong" % (len(many), *off))
    gaps = sum(x is None for x in r.rule) / len(r.rule)
    many = [W.slot_rule(3, k, [("haem", 3), ("silk", 1)]) for k in range(20000)]
    g = sum(x is None for x in many) / 20000.0
    e = sum(x is not None and x[0] == "" for x in many) / 20000.0
    h = sum(x is not None and x[0] == "haem" for x in many) / float(sum(x is not None and x[0] != "" for x in many))
    check(abs(g - 1 / 9) < 0.01 and abs(e - 8 / 63) < 0.012 and abs(h - 0.75) < 0.015 and 0 <= gaps < 0.4,
          "W1 the slot rule: %.3f gaps, %.3f empties, %.3f of the weight 3 of 4" % (g, e, h))
    seq = [W.shown(8, q / 20.0, 0.5) for q in range(21)]
    check(seq == sorted(seq) and seq[0] == 0 and seq[-1] == 8 and W.VESSELS["haem"] == 9 and W.VESSELS["lumen"] == 12, "W1 a rack fills with the store: %s" % seq)
    a, b = W._rec(0.0), None
    a.update(v0=0.0, v1=0.9, tau=2.5)
    num, v, dt = 0.0, 0.0, 0.001
    for j in range(20000):
        num += W.speed(a, (j + 0.5) * dt) * dt
    check(abs(num - W.metres(a, 20.0)) < 1e-4, "W1 the metres are the speed's integral (%.5f, %.5f)" % (num, W.metres(a, 20.0)))


@guarded
def w2():
    H = HS.stand_h()
    v1 = HS.v1_hive(H, vault_q=[])
    was = json.dumps(v1, sort_keys=True, default=str)
    H.plans = {v1["id"]: {"ways": WAYS}}
    H.s.tick_n = 1000
    W.tick(H)
    ok = (W.state(v1, "ring1") is None and W.msg(v1) is None and W.need(v1) == 0.0 and W.advance(H, v1) is None
          and not W.halt(H, v1, "ring1", "player") and W.take(H, v1, "ring1", 0, 3, "player") == [] and W.near(H, [0, 60, 0]) == [])
    check(ok and json.dumps(v1, sort_keys=True, default=str) == was, "W2 a v1 hive: neutral answers, not a byte written")
    H, hive = rig()
    H.plans = {}
    W.forget()
    dev = dev_of(hive, "loom:1")
    check(W.advance(H, hive) is None and "ways" not in hive and W.serves(hive, dev) and W.msg(hive) is None,
          "W2 a factory hive without its plan: nothing written, the shaft alone decides")
    rng = random.Random(4)
    junk = [None, True, -1, 1e308, float("nan"), float("inf"), "x", [], {}, [[1]], {"w": 3}, "ring1", "run", 7]

    def spoil(x, p):
        if rng.random() < p:
            return rng.choice(junk)
        if isinstance(x, dict):
            return {k: spoil(v, p) for k, v in x.items()}
        if isinstance(x, list):
            return [spoil(v, p) for v in x]
        return x
    H, hive = rig(player=LOOMS)
    L.put(hive, "silk", 4, dev_of(hive, "loom:1"))
    go(H, hive, 20)
    base = copy.deepcopy(hive["ways"])
    from sentient.core import errors
    seen = []
    keep, errors.report = errors.report, lambda *a, **k: seen.append((a, sys.exc_info()[1]))
    try:
        fine = True
        for j in range(300):
            hive["ways"] = spoil(base, 0.12)
            plan = H.plans[hive["id"]] = dict(H.plans[hive["id"]], ways=spoil(copy.deepcopy(WAYS), 0.04) or [])
            H.s.clock.t += rng.choice((1.0, 60.0, 5000.0, -500.0))
            H.logi.beat(hive)
            H.s.tick_n += 40
            W.tick(H)
            for wid in ("ring1", "lift", 5, None):
                W.state(hive, wid), W.load_of(hive, wid, rng.choice((0, 5, -3))), W.pos(hive, wid, 2)
                W.halt(H, hive, wid, "x", None), W.start(H, hive, wid, None), W.hall_of(hive, wid)
            W.jobs(H, hive, "wright"), W.need(hive), W.msg(hive), W.near(H, H.s.player.pos)
            if W._net(hive) and any(v != v or v in (math.inf, -math.inf) for v in flat(hive["ways"])):
                fine = False
        check(fine and not seen, "W2 300 spoilt saves and plans: nothing raised, the state always plain and finite %s" % seen[:2])
    finally:
        errors.report = keep


@guarded
def w3():
    H, hive = rig(player=LOOMS)
    dev = dev_of(hive, "loom:1")
    go(H, hive, 30)
    s0 = total(hive, "silk")
    L.put(hive, "silk", 3, dev)
    H.logi.beat(hive)
    x = hive["ways"]["ride"][0]
    check(x["n"] == 3 and "goods" not in x and dev["tray"]["silk"] == 3, "W3 booked: the goods are still in the tray till the slot comes")
    seen, aboard, ok = [], None, True
    for j in range(200):
        H.s.clock.t += 1.0
        H.logi.beat(hive)
        ok = ok and abs(total(hive, "silk") - s0 - 3) < 1e-6
        r = [x for x in hive["ways"]["ride"] if x["w"] == "loop3"]
        if r and "goods" in r[0]:
            aboard = aboard or (H.s.clock.t, W.load_of(hive, "loop3", r[0]["k"]))
            net = W._net(hive)
            w = net.ways["loop3"]
            seen.append((r[0]["k"] * w.pitch + W.metres(hive["ways"]["w"]["loop3"], H.s.clock.t)) % w.len)
        if aboard and not r:
            break
    check(ok, "W3 the silk is counted once at every moment, in the tray, on the rail, in the gullet and the store")
    check(aboard and aboard[1]["n"] == 3 and aboard[1]["res"] == "silk" and seen and abs(seen[0] - 9.0) < 1.2 and abs(seen[-1] - 55.0) < 1.2,
          "W3 it was hung as its slot passed the loom (%.1f m) and set down at the gullet (%.1f m)" % (seen[0], seen[-1]))
    L.put(hive, "plates", 2, dev)
    while not any("goods" in x for x in hive["ways"]["ride"]):
        go(H, hive, 1)
    W.halt(H, hive, "loop3", "someone")
    go(H, hive, 40)
    check(len(hive["ways"]["ride"]) == 1 and W.state(hive, "loop3")["v"] < 1e-3, "W3 a halted way holds what hangs on it")
    hive["ways"] = json.loads(json.dumps(hive["ways"]))
    W.forget()
    go(H, hive, 5)
    check(len(hive["ways"]["ride"]) == 1 and in_transit(hive, "plates") >= 2, "W3 so it does over a save")
    before = total(hive, "plates")
    W.cut(H, hive, "loop3", "someone")
    check(all(x["w"] == "lift" for x in hive["ways"]["ride"]) and abs(total(hive, "plates") - before) < 1e-6, "W3 cut, its goods lie in the deck's gullet")
    # a parcel on a way that is cut, and on one the plan no longer has, comes to nobody
    # (deck 1's gullet is the Vault Hall's own: what falls there lies among the things of the hoard)
    for how, wid, hall in (("cut", "loop3", "loom_gallery"), ("gone", "loop3", "loom_gallery"), ("cut", "ring1", "west_gallery")):
        H, hive = rig(player=(48.5, 47.0, 30.5))
        go(H, hive, 5)
        f0, v0 = ECO.stock_of(hive, "food"), len(hive.get("vault_q") or ())
        sent = next(filter(None, (W.send(H, hive, wid, k, [I.make("bread", 5)], hall, H.s.player.id) for k in range(60))), None)
        if how == "cut":
            W.cut(H, hive, wid, H.s.player.id)
        else:
            H.plans[hive["id"]] = dict(H.plans[hive["id"]], ways=[d for d in WAYS if d["id"] != wid])
            W.advance(H, hive)
        lies = L._st(hive)["gullet"][2]["q"] if wid == "loop3" else hive["vault_q"][v0:]
        check(sent and not hive["ways"]["ride"] and not hive["ways"]["sent"] and ECO.stock_of(hive, "food") == f0 and [(it["k"], it["n"]) for it in lies] == [("bread", 5)],
              "W3 a parcel whose way (%s) is %s lies in its deck's gullet and has come to nobody" % (wid, how))
    # the hoist's crate: on its bucket when that has come to the station, no moment sooner
    H, hive = rig(player=LOOMS)
    go(H, hive, 5)
    L.gullet_put(hive, 3, {"n": {"plates": 6.0}, "q": []})
    p0, w = total(hive, "plates"), W._net(hive).ways["lift"]
    early, late, seen, whole = [], [], [], True
    for j in range(400):
        H.s.clock.t += 0.25
        H.logi.beat(hive)
        S = W.metres(hive["ways"]["w"]["lift"], H.now())
        whole = whole and abs(total(hive, "plates") - p0) < 1e-6
        for x in hive["ways"]["ride"]:
            row = next(r for r in W.msg(hive)["ride"] if r[:2] == ["lift", x["k"]])
            ld = W.load_of(hive, "lift", x["k"])
            (early if S < x["S0"] - 1e-6 else late).append((row[4], ld["ride"], len(W.take(H, hive, "lift", x["k"], 1, None)) if S < x["S0"] - 1e-6 else 0))
            if S >= x["S0"] and not seen:
                seen.append(w.at((x["k"] * w.pitch + S) % w.len)[1])
    check(whole and early and late and all(a > 0 and b is None and c == 0 for a, b, c in early) and all(a == 0 and b for a, b, _ in late)
          and abs(seen[0] + 32.0) < 0.3, "W3 a crate is aboard when its bucket stands at the station (y %.2f), not sooner: told %.1f m ahead" % (seen[0], early[0][0]))
    L.gullet_put(hive, 3, {"n": {"plates": 6.0}, "q": []})
    H.logi.beat(hive)
    had = len(hive["ways"]["ride"])
    W.cut(H, hive, "lift", "someone")
    check(had and not hive["ways"]["ride"] and L._st(hive)["gullet"][2]["n"].get("plates") == 6.0, "W3 the hoist cut, its crates lie on the deck they came from")
    # the hand station: a Drone hangs them; without one the rail takes them after an hour
    H, hive = rig(player=(10.5, 36.0, 68.5))
    W._CASTES = True
    arb = dev_of(hive, "arbour:1")
    L.put(hive, "clotsilk", 3, arb)
    go(H, hive, 20)
    j = W.jobs(H, hive, "drone")
    check(not hive["ways"]["ride"] and j and j[0]["job"] == "rack" and j[0]["cell"] == [11, 35, 71], "W3 a hand station waits for a Drone: %s" % j[:1])
    check(W.do_job(H, hive, "rack", "u1", None, **j[0]["kw"]) and hive["ways"]["ride"] and not W.jobs(H, hive, "drone"), "W3 he books them a rack")
    go(H, hive, 150)
    L.put(hive, "clotsilk", 3, arb)
    go(H, hive, 45)
    waits = not hive["ways"]["ride"]
    go(H, hive, 15)
    check(waits and hive["ways"]["ride"], "W3 no Drone in an hour: the rail's own hook takes them")
    W._CASTES = None


CONS = {"silk": "loom:1", "plates": "loom:2", "clotsilk": "arbour:1", "resin": "censer:1", "lumen": "loom:1"}


@guarded
def w4():
    rng = random.Random(11)
    H, hive = rig(pneuma=0.6)
    for r in CONS:
        ECO.put(hive, r, 20.0)
    made = {r: total(hive, r) + hive['eco']['stats'].get('spill', {}).get(r, 0) for r in CONS}
    out = {r: 0.0 for r in CONS}
    inv = {k: r for r, k in ((r, W.ITEM[r][0]) for r in CONS)}
    mine = [d for d in H.plans[hive["id"]]["ways"]]
    n = worst = 0
    places = [FAR, FAR, LOOMS, (10.5, 36.0, 68.5), (30.5, 46.0, 45.5)]
    t_end = H.s.clock.t + 365 * DAY
    counts = {}
    player = H.s.player.id
    while H.s.clock.t < t_end:
        n += 1
        H.s.clock.t += rng.choice((1.0, 3.0, 8.0, 20.0, 60.0, 200.0, 700.0, 2500.0)) * rng.uniform(0.5, 1.5)
        for r, d in CONS.items():
            if rng.random() < 0.5:
                a = rng.uniform(0.2, 3.0)
                L.put(hive, r, a, dev_of(hive, d))
                made[r] += a
            if ECO.stock_of(hive, r) > 60:
                out[r] += ECO.draw(hive, r, 30.0)
        g0 = hive["eco"]["stats"].get("ways", {}).get("greased", 0)
        k = rng.random()
        wid = rng.choice([d["id"] for d in mine])
        if k < 0.10:
            H.s.player.pos = list(rng.choice(places))
        elif k < 0.14:
            lines(hive, torque=rng.choice((0.0, 0.2, 0.5, 0.9)), pneuma=rng.choice((0.0, 0.6)))
        elif k < 0.20:
            hive["ways"] = json.loads(json.dumps(hive.get("ways")))
            hive["eco"] = json.loads(json.dumps(hive["eco"]))
            W.forget()
        elif k < 0.24:
            W.halt(H, hive, wid, rng.choice((player, "u1")))
        elif k < 0.28:
            W.jam(H, hive, wid, rng.uniform(0, 50), player)
        elif k < 0.30:
            W.cut(H, hive, wid, player)
        elif k < 0.34:
            W.clear(H, hive, wid, "hive")
        elif k < 0.44:
            slot = rng.choice([x["k"] for x in hive["ways"]["ride"]] or [3]) if hive.get("ways") else 3
            for it in W.take(H, hive, wid, slot, rng.randint(1, 5), player):
                if it["k"] in inv:
                    out[inv[it["k"]]] += it["n"] * W.ITEM[inv[it["k"]]][1]
        elif k < 0.47:
            was = json.loads(json.dumps(hive["eco"]["stats"].get("tipped", {})))
            W.tip(H, hive, wid, rng.randrange(20), player)
            for r, v in hive["eco"]["stats"].get("tipped", {}).items():
                if r in out:
                    out[r] += v - was.get(r, 0)
        elif k < 0.49:
            H.plans[hive["id"]] = dict(H.plans[hive["id"]], ways=[d for d in mine if rng.random() < 0.8] or mine[:1])
        H.logi.beat(hive)
        out["resin"] += W.GREASE_RESIN * (hive["eco"]["stats"].get("ways", {}).get("greased", 0) - g0)
        spilt = hive['eco']['stats'].get('spill', {})
        e = max(abs(made[r] - out[r] - spilt.get(r, 0) - total(hive, r)) for r in CONS)
        worst = max(worst, e)
    counts = hive["eco"]["stats"]["ways"]
    check(worst < 0.02, "W4 a random year (%d steps): made - used - spilt - taken = there, always within %.4f units; %s" % (n, worst, counts))
    check(counts.get("rode", 0) > 20 and counts.get("mended", 0) > 5 and counts.get("taken", 0) > 5, "W4 and much happened in it")


@guarded
def w5():
    got = {}
    for name, where, step in (("near", LOOMS, 1.0), ("far", FAR, 10.0)):
        H, hive = rig(player=where, units=("wright",))
        go(H, hive, 5)
        b0 = ECO.stock_of(hive, "silk")
        for k in range(300):
            L.put(hive, "silk", 0.35, dev_of(hive, "loom:1"))
            go(H, hive, 10, step)
            if ECO.stock_of(hive, "silk") > 60:
                b0 -= ECO.draw(hive, "silk", 40)
        got[name] = ECO.stock_of(hive, "silk") - b0
    check(abs(got["near"] - got["far"]) <= 0.05 * got["far"], "W5 three thousand seconds of a loom: %.1f home near, %.1f far" % (got["near"], got["far"]))
    res = []
    for step in (30 * DAY, 97.0, 1000.0):
        H, hive = rig(player=FAR)
        H.logi.beat(hive)
        ECO.put(hive, "silk", 40)
        ECO.put(hive, "resin", 0.0)
        ECO.draw(hive, "resin", 1e9)                       # (no grease: they wear and jam)
        t1 = H.s.clock.t + 30 * DAY
        while H.s.clock.t < t1 - 1e-6:
            H.s.clock.t = min(t1, H.s.clock.t + step)
            W.advance(H, hive)
        res.append((hive["ways"]["w"]["loop3"]["S"] and W.metres(hive["ways"]["w"]["loop3"], t1),
                    hive["ways"]["w"]["loop3"]["wear"], hive["eco"]["stats"]["ways"]["jams"]))
    ok = all(abs(r[0] / res[0][0] - 1) < 0.001 and abs(r[1] - res[0][1]) < 0.01 and r[2] == res[0][2] for r in res)
    check(ok and res[0][2] >= 3, "W5 thirty days in one step, in 97 s and in 1000 s steps: the same metres, wear and jams %s" % res)


    # a day it stood through is over: no jam of those days waits for the moment it goes again
    again = jams = most = 0
    for seed in range(60):
        H, hive = rig(player=LOOMS, units=())
        hive["seed"] = seed
        W.forget()
        W.advance(H, hive)
        r = hive["ways"]["w"]["loop3"]
        r["wear"] = 1.3
        if seed % 2:
            W.jam(H, hive, "loop3", 3, "u")
        else:
            lines(hive, torque=0.0)
            W.advance(H, hive)
        H.s.clock.t += 5 * DAY
        W.advance(H, hive)
        lines(hive, torque=0.6)
        days = {}
        for j in range(480):
            if r["st"] == "jam":
                if j:
                    d = int(r["ts"] // DAY)
                    days[d] = days.get(d, 0) + 1
                W.clear(H, hive, "loop3", "hive")
            H.s.clock.t += 5.0
            W.advance(H, hive)
            again += j == 0 and r["st"] == "jam"
        jams += sum(days.values())
        most = max([most] + list(days.values()))
    check(again <= 2 and most == 1 and jams > 20, "W5 five days jammed or without the shaft, then two days worn through: %d of 60 jam at once, %d jams in all, never more than %d a day" % (again, jams, most))


@guarded
def w6():
    H, hive = rig(player=LOOMS)
    go(H, hive, 10)
    n0 = W.need(hive)
    W.jam(H, hive, "loop3", 9.0, "someone")
    trays = []
    for k in range(12):
        L.put(hive, "silk", 0.6, dev_of(hive, "loom:1"))
        L.put(hive, "plates", 0.6, dev_of(hive, "loom:2"))
        go(H, hive, 20)
        trays.append((round(dev_of(hive, "loom:1")["tray"].get("silk", 0), 2), W.need(hive)))
    needs = [t[1] for t in trays]
    check(n0 == 0 and needs == sorted(needs) and needs[-1] > needs[0] and trays[-1][0] >= 4 and
          hive["eco"]["stats"].get("spill", {}).get("silk", 0) > 0, "W6 a jam in sight stays: the trays fill and spill, the need goes %s -> %s" % (needs[0], needs[-1]))
    j = [x for x in W.jobs(H, hive, "wright") if x["job"] == "unjam"]
    check(j and j[0]["kw"]["way"] == "loop3" and j[0]["cell"] == [16, 24, -11], "W6 a Wright's job is open where one can stand: %s" % j[:1])
    from sentient.hollow import cantor as C
    nd = C.needs_of(H, hive, H.now())
    check(nd.get("ways", 0) == needs[-1], "W6 the Cantor reads it: ways %.2f" % nd.get("ways", 0))
    check(not W.clear(H, hive, "loop3", H.s.player.id) and W.state(hive, "loop3")["st"] == "jam", "W6 the player's hand frees no jam")
    hive["units"].append("a9")
    check(W.do_job(H, hive, "unjam", "a9", None, **j[0]["kw"]) and W.state(hive, "loop3")["st"] == "run", "W6 a Wright's does")
    go(H, hive, 120)
    check(W.need(hive) == 0 and dev_of(hive, "loom:1")["tray"].get("silk", 0) < 1 and in_transit(hive, "silk") < 8, "W6 the trays empty and the need is gone")
    H, hive = rig()
    go(H, hive, 10)
    W.jam(H, hive, "loop3", 9.0, "someone")
    go(H, hive, 45, 5)
    st1 = W.state(hive, "loop3")["st"]
    go(H, hive, 10, 5)
    check(st1 == "jam" and W.state(hive, "loop3")["st"] == "run", "W6 out of sight a Wright has it free in a game hour")


@guarded
def w7():
    from sentient.hollow import alarm as AL
    H, hive = rig(player=LOOMS)
    pid = H.s.player.id
    calls = []
    keep, AL.raise_alarm = AL.raise_alarm, lambda H, hive, why, lv, by, **k: calls.append((why, round(lv, 3), by))
    try:
        for mode in ("survival", "creative"):
            H, hive = rig(player=LOOMS)
            calls.clear()
            if mode == "creative":
                hid, AL.hidden = AL.hidden, lambda H, by: True
            ECO.put(hive, "silk", 90)
            go(H, hive, 5)
            slot = next(k for k in range(50) if W.load_of(hive, "loop3", k)["res"] == "silk" and W.load_of(hive, "loop3", k)["n"] >= 4)
            n0, s0 = W.load_of(hive, "loop3", slot)["n"], ECO.stock_of(hive, "silk")
            it = W.take(H, hive, "loop3", slot, 2, pid)
            ok = it and it[0]["k"] == "neural_silk" and it[0]["n"] == 2 and abs(s0 - ECO.stock_of(hive, "silk") - 2) < 1e-6
            check(ok and W.load_of(hive, "loop3", slot)["n"] <= n0 - 2, "W7 %s: two reels off a rack, out of the store, and the rack shows it" % mode)
            W.halt(H, hive, "loop3", pid)
            stood = W.state(hive, "loop3")["st"] == "halt"
            W.start(H, hive, "loop3", pid)
            W.jam(H, hive, "loop3", 9.0, pid)
            W.clear(H, hive, "loop3", "hive")
            whys = [c[0] for c in calls]
            taken = hive["eco"]["stats"]["ways"].get("taken", 0)
            if mode == "survival":
                check(stood and whys == ["loot", "sabotage"] and taken == 2, "W7 survival: the loss is found, the jam when the Wright comes: %s" % calls)
            else:
                AL.hidden = hid
                check(stood and not calls and taken == 0 and hive["ways"]["w"]["loop3"]["by"] is None, "W7 creative: no alarm, no count, no name")
    finally:
        AL.raise_alarm = keep
    H, hive = rig(player=LOOMS)
    go(H, hive, 5)

    def st_of():
        return W.state(hive, "loop3")["st"]
    W.halt(H, hive, "loop3", "unit1")
    check(not W.start(H, hive, "loop3", pid) and not W.slow(H, hive, "loop3", pid) and st_of() == "halt" and W.slow(H, hive, "loop3", "unit1"),
          "W7 what the hive halted the player sets going by no verb; one of the hive may")
    W.halt(H, hive, "loop3", pid)
    ok = st_of() == "halt" and W.start(H, hive, "loop3", pid) and st_of() == "slow" and hive["ways"]["w"]["loop3"]["by"] == "unit1"
    check(ok and not W.start(H, hive, "loop3", pid), "W7 his own halt undone, it goes as slowly as the hive had it")
    W.clear(H, hive, "loop3", "hive")
    W.cut(H, hive, "loop3", pid)
    check(not any(f(H, hive, "loop3", *a) for f, a in ((W.jam, (3, pid)), (W.halt, (pid,)), (W.slow, (pid,)), (W.start, (pid,)))) and st_of() == "cut",
          "W7 a cut way is cut, whatever else is done to it")
    W.clear(H, hive, "loop3", "hive")
    calls, keep = [], AL.raise_alarm
    AL.raise_alarm = lambda H, hive, why, lv, by, **k: calls.append((why, round(lv, 3), by))
    try:
        W.missort(H, hive, "loop3", pid)
        W.halt(H, hive, "loop3", pid), W.start(H, hive, "loop3", pid)
        W.clear(H, hive, "loop3", "hive")
        r = hive["ways"]["w"]["loop3"]
        found = calls[:] == [("sabotage", 0.04, pid)] and r["mis"] is None and r["mby"] is None
        W.missort(H, hive, "loop3", pid)
        go(H, hive, 7 * GH, 25)
        W.halt(H, hive, "loop3", "unit1"), W.clear(H, hive, "loop3", "hive")
        check(found and len(calls) == 1 and (r["mby"], r["mlv"], r["lv"]) == (None, 0.0, 0.0),
              "W7 points set wrong are found though he halted and started it since; once over, nothing is left of it: %s" % calls)
    finally:
        AL.raise_alarm = keep
    ways = copy.deepcopy(WAYS)
    ways[1]["mix"] = [["tools", 1]]
    H, hive = rig(player=LOOMS, ways=ways)
    ECO.put(hive, "tools", 30)
    go(H, hive, 5)
    t0 = ECO.stock_of(hive, "tools")
    k = next(k for k in range(40) if W.load_of(hive, "loop3", k)["n"] >= 5)
    ld, it = W.load_of(hive, "loop3", k), W.take(H, hive, "loop3", k, 2, pid)
    n = W.tip(H, hive, "loop3", k, pid)
    check(ld["free"] == ld["n"] and [(x["k"], x["n"]) for x in it] == [("copper_hammer", 1)] * 2 and n == ld["n"] - 2
          and ECO.stock_of(hive, "tools") == t0 - ld["n"], "W7 tools off a rack, one by one, and the rest of it tipped: %s, %d" % (it, n))
    ECO.draw(hive, "tools", 1e9)
    check(all(W.load_of(hive, "loop3", k)["free"] == 0 for k in range(40)), "W7 a store used up offers nothing to a hand")
    H, hive = rig(player=(48.5, 47.0, 30.5))
    go(H, hive, 5)
    check(set(W.hall_of(hive, "ring1")) == {"west_gallery", "east_gallery"}, "W7 the ring's halls: %s" % W.hall_of(hive, "ring1"))
    sid = None
    for k in range(60):
        sid = W.send(H, hive, "ring1", k, [I.make("bread", 3)], "west_gallery", pid)
        if sid:
            break
    check(sid and W.load_of(hive, "ring1", k)["res"] == "food", "W7 a parcel of bread hangs on slot %d" % k)
    go(H, hive, 200)
    check(not hive["ways"]["ride"] and hive["ways"]["sent"][-1]["hall"] == "west_gallery", "W7 and came to the west gallery")


@guarded
def w8():
    H, hive = rig(player=LOOMS)
    hive["extent"] = [-20, -30, 90, 90]
    sent = []
    H.s.app.broadcast = lambda m: sent.append(m)
    H.logi.beat(hive)

    def ticks(n):
        for _ in range(n):
            H.s.tick_n += 1
            H.s.clock.t += 0.05
            W.tick(H)
    ticks(20)
    m = [x for x in sent if x.get("kind") == "ways"]
    check(m and set(m[0]["w"]) == {"ring1", "loop3", "loop2", "lift"}, "W8 the first tells every way: %s" % json.dumps(m[0])[:150])
    sent.clear()
    ticks(200)
    q = len(sent)
    W.halt(H, hive, "loop2", "someone")
    sent.clear()
    ticks(12)
    check(q <= 1 and len(sent) == 1 and list(sent[0]["w"]) == ["loop2"] and sent[0]["w"]["loop2"][4] == "halt" and sent[0]["w"]["loop2"][2] == 0,
          "W8 nothing while nothing changes; a halt within half a second, alone: %s" % json.dumps(sent[-1]["w"]))
    e = sent[0]["w"]["loop2"]
    ticks(100)
    S = W.metres({"S": e[0], "v0": e[1], "v1": e[2], "tau": e[3], "t0": 0.0}, 5.0)
    check(abs(S - W.state(hive, "loop2")["S"] % W.state(hive, "loop2")["len"]) < 0.05 + 0.02 * 25, "W8 the browser's sum from it stands where the hive's does")
    big = copy.deepcopy(WAYS)
    for j in range(60):
        big.append(dict(copy.deepcopy(WAYS[2]), id="loop_more_%d" % j, st=[]))
    H.plans[hive["id"]] = dict(H.plans[hive["id"]], ways=big)
    for k in range(40):
        W.advance(H, hive)
        W._state(hive)["ride"].append({"id": 1000 + k, "w": "loop3", "k": k, "S0": 0.0, "S1": 1e9, "d": 3, "res": "silk", "n": 2, "dev": None,
                                       "goods": {"n": {"silk": 2.0}, "q": []}})
    sent.clear()
    ticks(400)
    size = max(len(json.dumps(x, separators=(",", ":"))) for x in sent)
    told = set()
    for x in sent:
        told |= set(x["w"])
    check(size <= 1500 and len(told) == len(big), "W8 64 ways and 40 rides: in %d messages, the longest %d bytes" % (len(sent), size))
    H.s.player.pos = [900.0, 60.0, 900.0]
    sent.clear()
    ticks(400)
    check(not sent, "W8 nothing of a hive far away")


@guarded
def w9():
    from sentient.hollow.klines import ways as KW
    import test_hollow_lines as TLN
    flat = []
    for k, v in KW.LINES.items():
        for cat, rows in (v.items() if isinstance(v, dict) else (("", v),)):
            flat += [(k, cat, a, b) for a, b in rows]
    texts = [x for _, _, a, b in flat for x in (a, b) if x] + [x for v in KW.THOUGHTS.values() for x in v]
    words = [w for x in texts for w in TLN.WORD.findall(x.lower())]
    bad = [w for w in words if w in TLN.SEXUAL + TLN.NOT_GIRLS + TLN.MODERN]
    import test_hollow_minds2 as TM2
    src = ast.parse(open(os.path.join(ROOT, "tests", "test_hollow_registry.py"), encoding="utf-8").read())
    heads = next(ast.literal_eval(x.value) for x in ast.walk(src) if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "heads")
    forb = re.compile(r"\b(?:%s)" % "|".join(heads))
    told = [x for v in W.TOLD.values() for x in v] + list(W.WORD.values())
    for scan in (TM2.SEXUAL, TM2.GIRLS, TM2.STRIP, TM2.BIRTH, TM2.WET, TM2.GENERATION, forb):
        bad += [x for x in texts + told if scan.search(x.lower())]
    bad += [x for x in texts if TLN.BIRTH.search(x) or TLN.STRIP.search(x) or TLN.NO_MARK.search(x) or len(x) > 110 or "*" in x]
    plain = [a for _, _, a, _ in flat]
    check(not bad and len(set(plain)) == len(plain) and set(KW.LINES) == set(KW.THOUGHTS),
          "W9 %d lines, %d thoughts, none twice, all within the rules %s" % (len(plain), len(texts) - len(plain), bad[:4]))
    H, hive = rig(player=LOOMS)
    go(H, hive, 5)
    ECO.put(hive, "silk", 60)
    n = HS.woman(H, "n1")
    n.pos = [16.5, 26.0, -10.5]
    cm = {}
    r = [W.notice(H, n, hive, cm, H.now(), "count", 0.0, False)]
    spoke, wrong, counted, again, holes = [], [], 0, 0, 0
    rec = hive["ways"]["w"]["loop3"]
    w = W._net(hive).ways["loop3"]
    nums = {W.number(k): k for k in range(1, 200)}
    s_her = next(e["s"] for e in W.near(H, n.pos, hive=hive) if e["way"] == "loop3")
    # by hand: every rack followed along the line, counted as it goes by her; the gaps kept in their order
    here = [(k * w.pitch + W.metres(rec, H.now())) % w.len for k in range(w.slots)]
    racks, after, mark = 0, None, cm["way"][2]
    for j in range(8000):
        S0 = W.metres(rec, H.now())
        H.s.clock.t += 1.0
        W.advance(H, hive)
        if rec["st"] != "run":
            W.clear(H, hive, "loop3", "hive")
        dS = W.metres(rec, H.now()) - S0
        by = sorted((((s_her - p) % w.len, k) for k, p in enumerate(here) if 0 < (s_her - p) % w.len <= dS))
        for _, k in by:
            if w.rule[k] is None:
                after = racks
            else:
                racks += 1
        here = [(p + dS) % w.len for p in here]
        g = W.notice(H, n, hive, cm, H.now(), "count", 0.0, False)
        if cm["way"][2] != mark:                            # (she begins again, here)
            mark, racks, after, again = cm["way"][2], 0, None, again + 1
        if g and g[2]:
            spoke.append((H.now(), g[2]))
            said = [nums[x] for x in re.findall(r"[a-z]+(?:-[a-z]+)?", g[2].lower()) if x in nums and x != "one"]
            gap = [k for k in range(1, 120) if re.search(r"after the %s\b" % W.ordinal(k), g[2])]
            holes += len(gap)
            if gap and gap[0] != after:
                wrong.append((g[2], after))
            if len(said) >= 2 and said[1] == said[0] + 1:
                counted += 1
                if said[0] != racks:
                    wrong.append((g[2], racks))
    gaps = [b[0] - a[0] for a, b in zip(spoke, spoke[1:])]
    check(r == [None] and len(spoke) > 10 and min(gaps) >= W.SAY_H * GH and not wrong and counted > 8 and again > 2,
          "W9 she speaks of it at most once in two hours; %d counts (%d with a gap) are the racks that went by, gaps left out, begun again %d times %s: %s"
          % (counted, holes, again, wrong[:3], [x[1] for x in spoke[:4]]))
    W.clear(H, hive, "loop3", "hive")
    H.s.clock.t += 2
    W.notice(H, n, hive, cm, H.now(), "endure", 0.0, False)
    W.jam(H, hive, "loop3", 9.0, "someone")
    H.s.clock.t += 2
    a = W.notice(H, n, hive, dict(cm), H.now(), "endure", 0.0, False)
    b = W.notice(H, n, hive, dict(cm), H.now(), "endure", 0.9, False)
    check(a[1] == 0.02 and ("calm", 0.02) == a[0][1][:2] and b[1] == 0 and b[0][1][0] == "anxiety", "W9 the silence: calm and hope, or unease in the conditioned")
    t = W.tell(H, hive, n)
    check("stopped" in t and "silk" in t and "racks" in t, "W9 what she can tell of it:%s" % t)
    m = HS.woman(H, "n2")
    ok = set(W.TOLD) == set(W.KINDS)
    for wid, word in (("loop2", "belt"), ("lift", "chain")):
        m.pos = list(W._net(hive).world(W._net(hive).ways[wid].at(3.0)[:3]))
        t, cm = W.tell(H, hive, m), {}
        W.notice(H, m, hive, cm, H.now(), "count", 0.0, False)
        W.halt(H, hive, wid, "someone")
        H.s.clock.t += 5
        ok = ok and word in t and "rack" not in t and W.notice(H, m, hive, cm, H.now(), "count", 0.0, False) is None
    check(ok, "W9 a belt is told as a belt and a hoist as a hoist, and nobody counts racks on them:%s" % t)
    H, hive = rig(player=LOOMS)
    hive["vault_q"] = [dict(I.make("bread", 1), owner="n1")]
    check(W.number(41) == "forty-one" and W.ordinal(20) == "twentieth" and W.ordinal(33) == "thirty-third", "W9 number words")


@guarded
def w10():
    H, hive = rig()
    a = ECO.cap_of(hive, "plates"), ECO.cap_of(hive, "haem")
    base = dict(next(iter(hive["devices"].values())))
    for i, k in enumerate(("stacks", "stacks", "decanter")):
        hive["devices"]["h1:x%d" % i] = dict(base, id="h1:x%d" % i, kind=k, broken=False, occ=[], tray={})
    if ECO.row("stacks") is None:
        check(abs(W.mult(hive, "cap:plates") - 1.3) < 1e-9 and abs(W.mult(hive, "cap:haem") - 1.2) < 1e-9, "W10 two stacks 1.3, a Decanter 1.2 (kinds not in the game yet)")
    else:
        b = ECO.cap_of(hive, "plates"), ECO.cap_of(hive, "haem")
        hive["devices"]["h1:x0"]["broken"] = True
        check(abs(b[0] / a[0] - 1.3) < 1e-6 and abs(b[1] / a[1] - 1.2) < 1e-6 and abs(ECO.cap_of(hive, "plates") / a[0] - 1.15) < 1e-6, "W10 the caps follow the Works")
    out = {}
    for name, where, pn in (("near", LOOMS, 0.0), ("far", FAR, 0.0), ("both", LOOMS, 0.6)):
        H, hive = rig(player=where, pneuma=pn, units=("wright",))
        go(H, hive, 5)
        s0 = ECO.stock_of(hive, "plates"), ECO.stock_of(hive, "clotsilk")
        L.gullet_put(hive, 3, {"n": {"plates": 30.0, "clotsilk": 4.0}, "q": []})
        go(H, hive, 25)
        flew = sum(c["goods"]["n"].get("plates", 0) for c in L._st(hive)["fly"])
        go(H, hive, 175)
        out[name] = (ECO.stock_of(hive, "plates") - s0[0], ECO.stock_of(hive, "clotsilk") - s0[1], flew)
    check(all(abs(v[0] - 30) < 1e-6 and abs(v[1] - 4) < 1e-6 and v[2] == 0 for v in out.values()),
          "W10 the hoist brings five crates up, seen or not, alone or beside the capsules (which take the care goods): %s" % out)
    H, hive = rig(player=LOOMS)
    go(H, hive, 5)
    t = time.perf_counter()
    for _ in range(500):
        H.s.clock.t += 0.5
        H.s.tick_n += 10
        W.tick(H)
    ms = (time.perf_counter() - t) * 2.0
    check(ms < 2.0, "W10 a turn of a hive's ways: %.3f ms" % ms)


@guarded
def w11():
    if importlib.util.find_spec("sentient.hollow.chores") is None:
        print("     W11 the castes' chores are not in this tree yet")
        return
    CH = importlib.import_module("sentient.hollow.chores")
    if "rack" not in CH.HIVE_JOBS:
        print("     W11 chores.py does not take the ways' work yet (its seam: runs/ways2/chores_seam.patch)")
        return
    H, hive = rig(player=LOOMS)
    ECO.put(hive, "resin", 5)
    hive["units"].append("a9")
    go(H, hive, 5)
    dev = dev_of(hive, "loom:1")
    L.put(hive, "silk", 3, dev)
    waits = CH._tray_waits({"dev": dev, "hive": hive})
    W.jam(H, hive, "loop3", 9.0, "someone")
    check(not waits and CH._tray_waits({"dev": dev, "hive": hive}), "W11 a tray whose way stands waits for a Drone's hands")
    j = [x for x in CH.hive_jobs(H, hive, "wright", H.now()) if x["k"] == "ways" and x["job"] == "unjam"]
    ok = j and not CH.do(H, hive, None, "unjam", H.s.player.id, **j[0]["kw"]) and CH.do(H, hive, None, "unjam", "a9", **j[0]["kw"])
    check(ok and W.state(hive, "loop3")["st"] == "run" and hive["eco"]["stats"]["chores"]["unjam"] == 1, "W11 a Wright's chore frees it, the player's hand never")
    hive["ways"]["w"]["loop2"]["wear"] = 0.6
    r0 = ECO.stock_of(hive, "resin")
    j = [x for x in CH.hive_jobs(H, hive, "wright", H.now()) if x["job"] == "grease"]
    ok = j and CH.do(H, hive, None, "grease", "a9", **j[0]["kw"])
    check(ok and W.state(hive, "loop2")["wear"] == 0 and abs(r0 - ECO.stock_of(hive, "resin") - 0.2) < 1e-6, "W11 greased for 0.2 resin")
    H.s.player.pos = [10.5, 36.0, 68.5]
    L.put(hive, "clotsilk", 3, dev_of(hive, "arbour:1"))
    go(H, hive, 3)
    j = [x for x in CH.hive_jobs(H, hive, "drone", H.now()) if x["job"] == "rack"]
    ok = j and CH.do(H, hive, None, "rack", "a9", **j[0]["kw"])
    check(ok and any(x["res"] == "clotsilk" for x in hive["ways"]["ride"]), "W11 a Drone hangs the arbour's goods")


if __name__ == "__main__":
    t0 = time.time()
    for f in (w1, w2, w3, w4, w5, w6, w7, w8, w9, w10, w11):
        f()
    print("%s in %.1f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    sys.exit(1 if FAILS else 0)
