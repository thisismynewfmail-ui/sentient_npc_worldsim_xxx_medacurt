"""v1 frozen (layout.md 16, 21.1): the sha1 of hive_gen.build_hive's output and of stamp.compile_hive's writes, pinned.

    python tests/test_hive_v1_pin.py              (a few seconds)
    python tests/test_hive_v1_pin.py --record     rewrite tests/data/hive_gen_v1.sha1 - never to make this test pass: every
                                                  saved world's v1 hives are re-stamped from build_hive at each load, so any
                                                  change to its output gives them a hybrid of two layouts

Pinned: every block (cell, name, meta), tile, device and anchor - the whole plan - of build_hive(seed, doctrine, size) for
seeds 1234 and 77 x the five doctrines x the three sizes; and every chunk's writes (columns, cells, tiles, blight, box,
display stands) of compile_hive for one hive at each of the four rotations.  New hives grow from generator v2
(hive_gen2.py); a hive saved without "gen" is v1 and keeps this output forever.  Blocks are pinned by their names: what
their ids are is world/blocks.py's (test_hollow_registry.py pins those).
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

DATA = os.path.join(HERE, "data", "hive_gen_v1.sha1")
SEEDS = (1234, 77)


def digest_plan(p):
    from sentient.world.blocks import block_name
    h = hashlib.sha1()
    for (x, y, z), (bid, meta) in sorted(p["blocks"].items()):
        h.update(("%d,%d,%d:%s,%d;" % (x, y, z, block_name(bid), meta)).encode())
    h.update(json.dumps(sorted([list(k), [fill_to, clear_from, block_name(top)]]
                               for k, (fill_to, clear_from, top) in p["columns"].items()), sort_keys=True).encode())
    h.update(json.dumps(sorted([list(k), v] for k, v in p["tiles"].items()), sort_keys=True).encode())
    rest = {k: v for k, v in p.items() if k not in ("blocks", "columns", "tiles")}
    h.update(json.dumps(rest, sort_keys=True).encode())
    return h.hexdigest()


def digest_writes(writes):
    from sentient.world.blocks import block_name
    from sentient.world.chunk import H
    h = hashlib.sha1()

    def at(i):                    # (the index of a cell in its chunk as it was when this was pinned: a world 128 blocks high)
        assert i % H < 128
        return i // H * 128 + i % H
    for key in sorted(writes):
        e = writes[key]
        cols = [[lx, lz, fill_to, clear_from, block_name(top)] for (lx, lz, fill_to, clear_from, top) in e.cols]
        cells = [[at(i), block_name(bid), meta] for (i, bid, meta) in e.cells]
        h.update(json.dumps([list(key), e.hid, cols, cells, [[at(i), t] for i, t in e.tiles], e.blight, list(e.box),
                             e.displays], sort_keys=True).encode())
    return h.hexdigest()


def digests():
    from sentient.hollow import DOCTRINES
    from sentient.hollow import hive_gen as HG
    from sentient.hollow import stamp as ST
    out = {}
    for seed in SEEDS:
        for doctrine in DOCTRINES:
            for size in HG.SIZES:
                out["build:%d/%s/%s" % (seed, doctrine, size)] = digest_plan(HG.build_hive(seed, doctrine, size))
    plan = HG.build_hive(1234, "harvest", "medium")
    for rot in range(4):
        hive = {"id": "h1", "x": 1000, "z": 2000, "y": 64, "rot": rot}
        out["compile:rot%d" % rot] = digest_writes(ST.compile_hive(hive, plan))
    return out


def main():
    got = digests()
    if "--record" in sys.argv:
        os.makedirs(os.path.dirname(DATA), exist_ok=True)
        with open(DATA, "w", encoding="utf-8") as f:
            json.dump(got, f, indent=1, sort_keys=True)
            f.write("\n")
        print("recorded %d digests in %s" % (len(got), DATA))
        return 0
    with open(DATA, "r", encoding="utf-8") as f:
        want = json.load(f)
    bad = [k for k in sorted(set(want) | set(got)) if want.get(k) != got.get(k)]
    for k in bad:
        print("FAIL v1 output changed: %s (pinned %s, now %s)" % (k, want.get(k), got.get(k)))
    if bad:
        print("\nv1 (hive_gen.build_hive / stamp.compile_hive) is frozen: old saves re-stamp their hives from it at every load")
        return 1
    print("ok   v1 frozen: %d pinned digests match (build_hive over 2 seeds x 5 doctrines x 3 sizes, compile_hive at 4 rotations)"
          % len(got))
    return 0


if __name__ == "__main__":
    sys.exit(main())
