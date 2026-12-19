"""Verifier probe (WP-14): every room key of every size x doctrine (another seed than the suite's) - its display name from
hive2.room_title against the words suite's rules; and PD-1 on that seed: all 33 new kinds placed (devices), counts as the
table, nothing outside EXTENT_BOX.  Light (no world).  Run from the worktree root."""
import os
import sys
import time
import collections

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2026
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow.hive2 import table as T, room_title, ROOM_TITLES
    import test_hollow_words as WS
    rules = [rx for _, rx in WS.RULE_LISTS] + [WS.STRIP, WS.CAUL_WOMB, WS.WET]
    keys = set()
    bad_pd1 = []
    t0 = time.time()
    for size in T.SIZES:
        for doc in T.DOCTRINES:
            p = G2.build_hive2(seed, doc, size, blocks=False)
            keys |= set(p["rooms"])
            built = collections.Counter(d["kind"] for d in p["devices"])
            miss = [k for k in T.NEW_KINDS if built[k] < 1]
            wrong = [k for k in T.NEW_KINDS if built[k] != T.count(k, size, doc)]
            ex = G2.EXTENT_BOX[size]
            ext = p["extent"]
            out = not (ex[0] <= ext[0] and ex[1] <= ext[1] and ext[2] <= ex[2] and ext[3] <= ex[3])
            if miss or wrong or out:
                bad_pd1.append((size, doc, miss, wrong, ext, ex))
            print("%-6s %-9s devices %3d new kinds %2d extent %s box %s" % (size, doc, len(p["devices"]),
                                                                          sum(1 for k in T.NEW_KINDS if built[k]), ext, ex))
    names = {k: room_title(k) for k in sorted(keys)}
    fallback = {k: v for k, v in names.items() if k not in ROOM_TITLES}
    bad = {k: v for k, v in names.items() if any(rx.search(v) for rx in rules)}
    unused = sorted(set(ROOM_TITLES) - keys)
    print("room keys over 15 plans: %d; named by the table %d; fallback %d" % (len(keys), len(keys) - len(fallback), len(fallback)))
    print("fallback names (sample):", sorted(set(fallback.values()))[:60])
    print("titles in ROOM_TITLES no plan uses:", unused)
    print("BAD names (words rules):", bad)
    print("PD-1 problems on seed %d: %s" % (seed, bad_pd1))
    print("%.1f s" % (time.time() - t0))
    return 1 if bad or bad_pd1 else 0


if __name__ == "__main__":
    sys.exit(main())
