"""Can a chore's `when` read the player's dial (dev.p.<dial>)?  The rule as the validator takes it, as the chore index
(fp/wp23's chores.py) asks it, and an exit's rule through the Cantor's own snapshot of the device."""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS
TE.register_standins(); R.install()
row = copy.deepcopy(KS.SPECS["demo"])
rule = [["dev.p.haze", "<", 0.5]]
print("the validator on", rule, "->", KS.check_rule(rule, "demo.when", set(row["st"])) or "no complaint")
row["chores"] = list(row["chores"]) + [{"job": "stoke", "caste": ("keeper",), "when": rule, "w": 0.5, "dur": 4.0, "needs": {}, "fn": "string"}]
KS.SPECS["demo"] = row
CH._SPECS.clear()
H, hive, (dev,) = R.hive_of()
for p in (None, {}, {"haze": 0.7}, {"haze": 0.3}):
    dev.pop("p", None)
    if p is not None: dev["p"] = p
    print("  dev['p'] =", p, "-> open:", CH.refresh(H, hive, dev))
snap = CANTOR._devices_snap(H, hive)
print("of the device the Cantor's own rules (entry, exit) see only:", sorted(next(d for d in snap if d["id"] == dev["id"])))
