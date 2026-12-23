"""Fingerprint of generation-3 world generation, so worlds made before generation 4 keep regenerating exactly the same world.

Saved worlds store only the chunks someone touched; everything else (terrain, towns, every building) is regenerated from
the seed on load, and the town registry and the people's homes, beds and workplaces refer to it.  Generation 3 must
therefore never change once generation 4 exists (docs/generation4.md).  This hashes a generation-3 world's map, history,
the town plans and every building of the first towns, and a set of generated chunks (in towns, at their edges, in the
wild, at the lost age's sites), for several world options - each case in a process of its own:

    python tests/golden_v3.py record      (writes tests/golden_v3.json - done once, before the generation-4 work)
    python tests/golden_v3.py             (checks the current code against it; exit 1 on any difference)

Chunks are hashed layer for layer up to the height worlds had then (128 blocks), and nothing may stand above it.
"""
import hashlib
import json
import multiprocessing
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
GOLDEN = os.path.join(HERE, "golden_v3.json")
OLD_H = 128
CASES = [("default", 4242, 2048, None, 14), ("canyon_future", 777, 2048, {"terrain": "canyonlands", "era": "future"}, 9),
         ("medieval", 1234, 2048, {"era": "medieval"}, 12), ("modern_fjords", 99, 2048, {"terrain": "fjords", "era": "modern"}, 9)]


def _h(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def old_layers(ch):
    """(ids, meta, tiles) of a chunk as it was when worlds were 128 blocks high, whatever the height is now."""
    from sentient.world.chunk import H
    if H == OLD_H:
        return ch.ids.tobytes(), bytes(ch.meta), ch.tiles
    ids, meta = [], []
    for c in range(256):
        base = c * H
        if any(ch.ids[base + OLD_H:base + H]):
            raise AssertionError("a block above the old top of the world in chunk %d,%d" % (ch.cx, ch.cz))
        ids.append(ch.ids[base:base + OLD_H].tobytes())
        meta.append(bytes(ch.meta[base:base + OLD_H]))
    return b"".join(ids), b"".join(meta), {(i // H) * OLD_H + i % H: t for i, t in ch.tiles.items()}


def chunk_hash(ch):
    ids, meta, tiles = old_layers(ch)
    return hashlib.sha1(ids + meta + json.dumps(tiles, sort_keys=True, default=str).encode() +
                        json.dumps(getattr(ch, "spawns", None), sort_keys=True, default=str).encode()).hexdigest()


def fingerprint_case(case):
    name, seed, size, opts, n_towns = case
    from sentient.world.genesis import create_world
    from sentient.build.city_engine import plan_town, plot_blueprint
    from sentient.world import gen as G
    wm, hist, _ = create_world(seed, size, version=3, options=opts)
    feats = wm.to_features()
    out = {"map": _h({k: v for k, v in feats.items()}), "history": _h(hist.to_json()), "towns": {}, "chunks": {}}
    for t in hist.towns[:n_towns]:
        plan = plan_town(t, seed)
        bps = []
        for p in plan["plots"]:
            if not p.get("spec"):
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
    cells += [(i * 7 % n, i * 13 % n) for i in range(26)]
    for p in (getattr(wm, "pois", None) or [])[:4]:
        cells.append((int(p["x"]) >> 4, int(p["z"]) >> 4))
    for (cx, cz) in cells:
        out["chunks"]["%d,%d" % (cx, cz)] = chunk_hash(G.generate(ctx, cx, cz))
    return name, out


def fingerprint():
    with ProcessPoolExecutor(max_workers=min(len(CASES), max(1, (os.cpu_count() or 2)))) as ex:
        return dict(ex.map(fingerprint_case, CASES))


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
        print("FAIL generation-3 world generation changed:")
        for b in bad[:40]:
            print("   ", b)
        if len(bad) > 40:
            print("    ... and %d more" % (len(bad) - 40))
        return 1
    print("ok   generation-3 world generation is unchanged (%s)" % ", ".join(
        "%s: %d towns, %d chunks" % (k, len(v["towns"]), len(v["chunks"])) for k, v in gold.items()))
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
