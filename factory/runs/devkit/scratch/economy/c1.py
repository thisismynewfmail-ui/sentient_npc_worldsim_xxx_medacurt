import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from test_hollow_cantor2 import _unit
TE.register_standins(); install()
H, hive, devs = TE.hive_with(AROUND + [("demo", 2, 0), ("berth", 1, 1), ("berth", 1, 1), ("berth", 1, 1), ("cradle", 2, 0), ("cradle", 2, 0)], seed=4, lumen=30)
dev = devs[len(AROUND)]
_unit(H, hive, "uC", "cantor"); hive["cantor"] = "uC"
H.inside = lambda hv, pos, pad=0.0: True
hive["eco"]["stock"].update({"silk": 0.0, "salt": 20.0})
for i in range(12):
    H.s.clock.t += 20.0
    beat2.run(H, hive, 20.0, H.now())
    if i in (0, 3, 6, 11):
        nd = ECO.needs(H, hive)
        print(i, {k: round(v, 3) for k, v in nd.items() if v > 0.001}, "orders", hive.get("orders"), "moves", hive.get("moves") or (hive.get("eco") or {}).get("moves"))
        print("   places", [(d["kind"], [o for o in d["occ"] if o]) for d in hive["devices"].values()])
print("cantor rec", {k: (v if not isinstance(v, (dict, list)) or len(str(v)) < 300 else str(v)[:300]) for k, v in (hive["eco"].get("cantor") or {}).items()})
for o in hive["captives"]:
    sm = H.s.npcs.index[o]
    print(o, sm.get("taken"), {k: round(v, 3) for k, v in sm["med"].items() if isinstance(v, float)})
