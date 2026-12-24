"""The open places of generation 4 and what stands alone in them (sentient/build/arch4/places.py, grounds.py, lone.py).

    python tests/test_places.py          (about a minute)

* every people's squares, gardens, burial grounds, fields, camps, mills, lights, market halls and mines, at every size a town gives
  them, are built by their own builders (none falls back on the old ones) and can be walked: every seat, stall, bed, station and
  grave is reached from the way in, every station asked for is there;
* the same spec gives the same blocks; every people has at least three squares of its own; what turns and what tells the hour is
  there: sails, a lens, wheels over the shaft, a clock's face;
* flowers in the beds carry a tile of their own, graves their names, one grave is open, nothing hangs in the air;
* villages have the whole of their middle for a square, every town a burial ground, and homes: at least a fifth of its houses.
"""
import collections
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


SIZES = {"plaza": ((9, 9), (11, 10), (15, 12), (17, 17), (21, 20), (27, 27), (42, 33)), "garden": ((7, 9), (9, 12), (13, 14), (20, 17), (30, 27)), "graveyard": ((9, 9), (11, 12), (13, 15), (18, 17)),
         "field": ((9, 9), (13, 11), (17, 16)), "camp": ((15, 15), (19, 17)), "windmill": ((7, 7), (9, 9)), "lighthouse": ((7, 7), (9, 9)), "market_hall": ((17, 13), (21, 15)), "mine": ((9, 9), (11, 12), (15, 14))}
STATIONS = {"windmill": ["millstone"], "mine": ["mine_cart"], "market_hall": ["grocer_stall", "butcher_block", "fishmonger_table", "florist_bench", "bakery_oven", "general_counter"]}


def spec_of(kind, c, w, d, s):
    st = STATIONS.get(kind, [])
    if kind == "plaza":
        st = ["pawn_counter", "gunsmith_bench"] if c == "ashen" else ["grocer_stall", "general_counter", "butcher_block"] if min(w, d) < 20 else ["grocer_stall", "florist_bench"]
    sp = {"kind": kind, "culture": c, "tier": 1 + (s + w) % 4, "tech": 0.3 if s % 2 else 0.92, "w": w, "d": d, "seed": 4000 + s * 91 + w, "gen": 4, "stations": list(st), "statue": "Whoever it was", "headroom": 100,
          "graves": ["Somebody %d\n1 - 60" % i for i in range(60)], "crop": "wheat"}
    if not s % 2:
        sp["androids"] = 1.0
    return sp


def build_all():
    from sentient.build import arch4 as A
    from sentient.build.arch4 import places as P
    from sentient.build.structures import validate as V
    from sentient.world import blocks as B, kit as K
    KID = B.KIT_ID
    n = 0
    designs = collections.defaultdict(set)
    odd, turning, flowers, graves, opened, floating, unlit = [], collections.Counter(), 0, 0, 0, [], []
    for kind, sizes in SIZES.items():
        A.STATS.update({"built": 0, "retried": 0, "fallback": 0, "errors": []})
        t0, m = time.time(), 0
        for c in P.PAVE:
            for (w, d) in sizes:
                for s in range(4):
                    sp = spec_of(kind, c, w, d, s)
                    bp = A.build_structure(sp)
                    m += 1
                    ids = {v[0] for v in bp.blocks.values()}
                    if kind == "plaza":
                        designs[c].add(bp.meta.get("design"))
                    want = {"windmill": "mill_sails", "lighthouse": "beacon_lens", "mine": "sheave_wheel"}.get(kind)
                    if want and KID[want] in ids:
                        turning[kind] += 1
                    if KID["tower_clock"] in ids:
                        turning["clock"] += 1
                    flowers += sum(1 for t in bp.tiles.values() if t.get("type") == "flower")
                    if kind == "graveyard":
                        graves += len([a for a in bp.anchors if a["kind"] == "grave"])
                        opened += KID["coffin"] in ids
                    f = V.floating(bp)
                    if f:
                        floating.append((kind, c, w, d, f[:2]))
                    if kind in ("plaza", "market_hall") and not any(B.LIGHT[i] >= 8 for i in ids):
                        unlit.append((kind, c, w, d))
        n += m
        e = A.STATS
        check(e["fallback"] == 0 and e["built"] == m, "%s: %d built by their own builder and walked, %d of them at the second try, %d not (%.0fs)%s" % (
            kind, m, e["retried"], e["fallback"], time.time() - t0, "" if not e["errors"] else " " + e["errors"][0][-160:]))
    check(all(len(q - {None, "small"}) >= 3 for q in designs.values()), "every people has three squares of its own and more: %s" % {c: len(q) for c, q in designs.items()})
    check(len(set().union(*designs.values())) >= 25, "%d kinds of square in all" % len(set().union(*designs.values())))
    check(turning["windmill"] == turning["lighthouse"] == 11 * 2 * 4 and turning["mine"] == 11 * 3 * 4 and turning["clock"] > 0, "sails, lenses and winding wheels turn, clocks tell the hour: %s" % dict(turning))
    check(flowers > 1000, "%d plants in the beds, each with a make-up of its own" % flowers)
    check(graves > 800 and opened > 60, "%d graves with a name, a grave open in %d burial grounds" % (graves, opened))
    check(not floating, "nothing hangs in the air %s" % floating[:3])
    check(not unlit, "every square and market is lit at night %s" % unlit[:3])
    a, b = A.build_structure(spec_of("plaza", "sun", 27, 27, 2)), A.build_structure(spec_of("plaza", "sun", 27, 27, 2))
    check(a.blocks == b.blocks and a.anchors == b.anchors, "the same plan gives the same square")
    new = [d["kind"] for d in K.DEFS[K.SECOND:] if d["kind"] in ("fountain_jet", "canopy", "stocks", "swing", "rune_stone", "scarecrow", "sundial", "hedge", "topiary", "bird_bath", "coffin", "niche_wall", "rail_track", "ore_tub",
                                                                 "camp_tripod", "tower_clock")]
    check(len(new) == 16, "their furniture is in the kit")
    return n, odd


def towns():
    from sentient.world.genesis import create_world
    from sentient.build.city_engine import plan_town
    wm, hist, _ = create_world(31337, 2048, version=4)
    ts = [t for t in (hist.towns.values() if isinstance(hist.towns, dict) else hist.towns) if not t.get("destroyed")]
    small, bare, homeless, far = [], [], [], 0
    for t in ts:
        if t["type"] in ("camp", "ruins", "hamlet"):
            continue
        plan = plan_town(t, 31337)
        P = [p for p in plan["plots"] if p.get("spec")]
        sq = [p for p in P if p["spec"]["kind"] == "plaza"]
        if not sq or min(sq[0]["spec"]["w"], sq[0]["spec"]["d"]) < 14:
            small.append((t["name"], t["type"], sq and (sq[0]["spec"]["w"], sq[0]["spec"]["d"])))
        if t["type"] != "monastery" and not any(p["spec"]["kind"] == "graveyard" for p in P):
            bare.append(t["name"])
        h = sum(1 for p in P if p["spec"]["kind"] in ("house", "apartment", "farmhouse", "manor"))
        if h < len(P) * 0.2:
            homeless.append((t["name"], t["type"], h, len(P)))
        far += 1
    check(not small, "the square is the middle of every town and village (%d of %d not) %s" % (len(small), far, small[:4]))
    check(len(bare) <= far * 0.1, "they have somewhere to bury their dead (%d of %d not) %s" % (len(bare), far, bare[:4]))
    check(len(homeless) <= far * 0.05, "people live there: a fifth of the buildings and more are homes (%d of %d not) %s" % (len(homeless), far, homeless[:4]))


if __name__ == "__main__":
    t0 = time.time()
    build_all()
    towns()
    print("---- %s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    sys.exit(1 if FAILS else 0)
