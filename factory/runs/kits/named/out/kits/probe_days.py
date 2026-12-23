"""Where the women of an unwatched hive are over four game days, and why the wheel stands: python3 -B probe_days.py <doctrine> <size> [seed]"""
import collections, os, random, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import alloc as A, cantor as C, economy as ECO, kindspec as K, background as BG
from sentient.hollow.hive_gen2 import build_hive2
GH = K.GAME_HOUR
doc, size, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3
random.seed(seed)
H = HS.stand_h()
hive = HS.v2_hive(H, HS.trim_plan(build_hive2(seed, doc, size)))
HS.fill(H, hive, max(8, int(H.capacity_of(hive) * 0.45)), seed=seed)
print("kinds", dict(collections.Counter(d["kind"] for d in hive["devices"].values())))
print("slots", {k: sum(d["slots"] for d in hive["devices"].values() if d["kind"] == k) for k in sorted({d["kind"] for d in hive["devices"].values()})})
print("captives", len(hive["captives"]), "units", len(hive.get("units") or ()), "capacity", H.capacity_of(hive))
for i in range(24):
    HS.run(H, hive, 4 * GH, dt=20.0)
    now = H.now()
    s = C.snapshot(H, hive, now)
    where = collections.Counter()
    strain = []
    for nid in hive["captives"]:
        sm = H.s.npcs.index.get(nid) or {}
        t = sm.get("taken") or {}
        dv = hive["devices"].get(t.get("dev")) if t.get("dev") else None
        where[dv["kind"] if dv else ("move" if BG.pending(hive, nid) else str(t.get("stage")))] += 1
        strain.append((sm.get("med") or {}).get("strain", 0.0) or 0.0)
    e = hive["eco"]
    bank = [round(x, 2) for x in e["power"]["bank"]]
    line = "h%-3d %-150s bank %s strain<.25: %d of %d" % ((i + 1) * 4, dict(where), bank, sum(1 for x in strain if x < 0.25), len(strain))
    print(line)
    if s is not None:
        plan = A.plan_of(s.get("kinds")) if s.get("kinds") else None
        D = A._Decision(s, now, random.Random(1))
        kd = D.plan.kinds["dynamo"]
        why = collections.Counter()
        for c in s["cands"]:
            ctx = D.ctx(D.by_nid[c["nid"]])
            w = "ok" if A._work_ok(D, kd, D.by_nid[c["nid"]], ctx) else ("strain" if (c["med"].get("strain") or 0) >= 0.25 else "other")
            why[(c.get("st"), w)] += 1
        needs = s.get("needs") or ECO.needs(hive)
        print("     cands", dict(why), "needs", {k: round(v, 2) for k, v in sorted(needs.items(), key=lambda kv: -kv[1])[:7]} if isinstance(needs, dict) else None)
print("stocks", {k: round(v, 2) for k, v in hive["eco"]["stock"].items()}, "deps", hive["eco"].get("stats"))
