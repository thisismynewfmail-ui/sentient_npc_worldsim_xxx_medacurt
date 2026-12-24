"""Fingerprint of version-2 world generation, so worlds made before generation 3 keep regenerating exactly the same world.

Saved worlds store only the chunks someone touched; everything else (terrain, towns, every building) is regenerated
from the seed on load, and the town registry and the people's homes, beds and workplaces refer to it.  Generation
version 2 must therefore never change once generation 3 exists (the world revamp: sentient/build/structures,
sentient/build/city3.py, the generation-3 branches of terrain2).  This script hashes a version-2 world map, its
history, the town plans and every building blueprint of the first towns, plus a set of generated chunks (in towns, at
their edges and in the wild), with and without world options:

    python tests/golden_v2.py record      (writes tests/golden_v2.json - done once, before the generation-3 work)
    python tests/golden_v2.py             (checks the current code against it; exit 1 on any difference)
"""
import hashlib
import json
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from oldworld import old_layers              # noqa: E402

GOLDEN = os.path.join(HERE, "golden_v2.json")
CASES = [("default", 4242, 2048, None), ("canyon_future", 777, 2048, {"terrain": "canyonlands", "era": "future"})]


def _h(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def fingerprint_case(seed, size, opts):
    from sentient.world.genesis import create_world
    from sentient.build.city_engine import plan_town, plot_blueprint
    from sentient.world import gen as G
    wm, hist, _ = create_world(seed, size, version=2, options=opts)
    feats = wm.to_features()
    out = {"map": _h({k: v for k, v in feats.items()}), "towns": {}, "chunks": {}}
    out["history"] = _h(hist.to_json())
    for t in hist.towns[:20]:
        plan = plan_town(t, seed)
        bps = []
        for p in plan["plots"]:
            spec = p.get("spec")
            if not spec:
                bps.append(None)
                continue
            bp = plot_blueprint(p)
            bps.append(_h([sorted((list(k) + list(v)) for k, v in bp.blocks.items()), sorted(bp.anchors, key=str), bp.rooms,
                           sorted(bp.tiles.items(), key=str), {k: v for k, v in bp.meta.items() if k != "wbox"}]))
        out["towns"][t["id"]] = {"plan": _h({"streets": sorted(plan["streets"].items()), "features": plan["features"],
                                             "plots": [{k: v for k, v in p.items() if k != "spec"} for p in plan["plots"]],
                                             "specs": [p.get("spec") for p in plan["plots"]]}),
                                 "bps": _h(bps)}
    ctx = G.make_context(seed, feats, hist.towns)
    cells = []
    for t in hist.towns[:6]:
        cx, cz = int(t["x"]) >> 4, int(t["z"]) >> 4
        cells += [(cx, cz), (cx + 2, cz - 1), (cx - 3, cz + 3), (cx + 5, cz + 4)]
    n = size // 16
    cells += [(i * 7 % n, i * 13 % n) for i in range(28)]
    for p in (getattr(wm, "pois", None) or [])[:4]:
        cells.append((int(p["x"]) >> 4, int(p["z"]) >> 4))
    for (cx, cz) in cells:
        ch = G.generate(ctx, cx, cz)
        ids, meta, tiles = old_layers(ch)
        out["chunks"]["%d,%d" % (cx, cz)] = hashlib.sha1(ids + meta + json.dumps(tiles, sort_keys=True, default=str).encode() +
                                                         json.dumps(getattr(ch, "spawns", None), sort_keys=True, default=str).encode()
                                                         ).hexdigest()
    return out


def fingerprint():
    return {name: fingerprint_case(seed, size, opts) for (name, seed, size, opts) in CASES}


def main():
    fp = fingerprint()
    if len(sys.argv) > 1 and sys.argv[1] == "record":
        with open(GOLDEN, "w") as f:
            json.dump(fp, f, indent=1, sort_keys=True)
        print("recorded", GOLDEN, ", ".join("%s: %d towns, %d chunks" % (k, len(v["towns"]), len(v["chunks"])) for k, v in fp.items()))
        return 0
    with open(GOLDEN) as f:
        gold = json.load(f)
    bad = []
    for case, g in gold.items():
        cur = fp.get(case) or {}
        for k in ("map", "history"):
            if cur.get(k) != g[k]:
                bad.append("%s %s" % (case, k))
        for tid, v in g["towns"].items():
            got = (cur.get("towns") or {}).get(tid)
            if got != v:
                bad.append("%s town %s%s" % (case, tid, "" if not got else (" plan" if got.get("plan") != v["plan"] else " buildings")))
        for key, v in g["chunks"].items():
            if (cur.get("chunks") or {}).get(key) != v:
                bad.append("%s chunk %s" % (case, key))
    if bad:
        print("FAIL version-2 world generation changed:")
        for b in bad[:40]:
            print("   ", b)
        if len(bad) > 40:
            print("    ... and %d more" % (len(bad) - 40))
        return 1
    print("ok   version-2 world generation is unchanged (%s)" % ", ".join(
        "%s: %d towns, %d chunks" % (k, len(v["towns"]), len(v["chunks"])) for k, v in gold.items()))
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
