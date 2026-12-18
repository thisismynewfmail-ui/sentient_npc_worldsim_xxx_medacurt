import sys, time, collections
sys.path.insert(0, ".")
import check, gen2, walk, table
from grid import B
res = []
t_all = time.time()
for size in ("small", "medium", "large"):
    for d in table.DOCTRINES:
        for seed in (1234, 77):
            check.FAILS.clear(); check.EX.clear()
            t0 = time.time()
            h = check.build(seed, d, size)
            tb = time.time() - t0
            check.h_cols.clear(); check.h_cols.update(h.columns())
            n, bad = check.lining(h)
            R, w = check.walks(h, verbose=False)
            fails = {k: v for k, v in check.FAILS.items() if k != "off-floor"}
            kinds = collections.Counter(dv["kind"] for dv in h.devices)
            new = [k for k in table.TIER_A + table.TIER_B + table.TIER_C if kinds[k] > 0]
            want = [k for k in table.TIER_A + table.TIER_B + table.TIER_C if table.count(k, size, d) > 0]
            miss = sorted(set(want) - set(new)); extra = sorted(set(new) - set(want))
            wrong = {k: (kinds[k], table.count(k, size, d)) for k in table.TIER_A + table.TIER_B + table.TIER_C + ("frame", "cocoon", "loom", "organ", "cradle", "dynamo", "stand", "memory") if kinds[k] != table.count(k, size, d)}
            if wrong:
                fails["count != table"] = 1
                check.EX["count != table"] = wrong
            print("%-6s %-9s %5d build %.2fs walk %5d cells, %d devices, %d new kinds (want %d) miss %s extra %s %s" % (
                size, d, seed, tb, len(R), len(h.devices), len(new), len(want), miss, extra,
                ("FAILS " + "; ".join("%s x%d e.g. %s" % (k, v, check.EX[k]) for k, v in fails.items())) if fails else "ok"))
            sys.stdout.flush()
print("total %.0f s" % (time.time() - t_all))
