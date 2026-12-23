"""How steady is a hive's building time as a share of a fixed piece of work, on this machine as busy as it is?"""
import copy, json, os, sys, time
sys.path.insert(0, os.getcwd())
CPU = time.process_time


def fixed():
    t = CPU()
    rows = [{"k": "k%d" % i, "v": float(i), "st": {"a": i, "b": [i, i + 1]}} for i in range(6000)]
    n = 0
    for r in range(4):
        for i, d in enumerate(rows):
            d["v"] = d.get("v", 0.0) * 0.5 + (d["st"]["a"] * 7 + r) % 11
            n += d["v"] > 5.0
        rows.sort(key=lambda d: d["v"])
        n += len(json.dumps(rows[:1500])) + len(copy.deepcopy(rows[:300]))
    return CPU() - t


from sentient.hollow import hive_gen2 as G2
from sentient.hollow import hive_gen as G1
print("load", os.getloadavg()[0], "fixed", ["%.1f ms" % (fixed() * 1000) for _ in range(5)])
for size, doc in (("small", "harvest"), ("medium", "choir"), ("large", "transport"), ("large", "harvest")) * 2:
    a = [fixed(), fixed()]
    ts = []
    for _ in range(2):
        t0 = CPU(); G2.build_hive2(1234, doc, size); ts.append(CPU() - t0)
        a.append(fixed())
    m = sum(a) / len(a)
    print("%-16s best of two %.2f s = %.1f times the fixed work (its mean %.1f ms, its best %.1f ms: %.1f)" % (size + "/" + doc, min(ts), min(ts) / m, m * 1000, min(a) * 1000, min(ts) / min(a)))
for size in ("small", "medium", "large"):
    a = [fixed(), fixed()]
    ts = []
    for _ in range(2):
        t0 = CPU(); G1.build_hive(1234, "harvest", size); ts.append(CPU() - t0)
        a.append(fixed())
    m = sum(a) / len(a)
    print("v1 %-13s best of two %.3f s = %.1f times the fixed work" % (size, min(ts), min(ts) / m))
