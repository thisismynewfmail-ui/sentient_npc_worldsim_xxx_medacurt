"""A kind whose row has no `on` in `st`: stopped by a sabotage, then the record is loaded again."""
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins()
HS.standin_kind("sx_plain", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(2,), makes={"silk": 1.0}, st={"run": 0.1})
HS.standin_kind("sx_switch", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(2,), makes={"silk": 1.0}, st={"on": 0, "run": 0.1})
ECO._ROWS.clear()
H, hive, dv = TE.hive_with([("sx_plain", 2, 1), ("sx_switch", 2, 1)], seed=3)
for d in list(hive["devices"].values()):
    d.setdefault("st", {})
    ECO.sabotage(H, hive, d, "stop", "p", H.now())
    print(d["kind"], "stopped: st", d["st"], "proc", d.get("proc"), "running", ECO.running(d))
fn = [getattr(D, n) for n in dir(D) if n.startswith("migrate")]
print("migrations:", [f.__name__ for f in fn])
h2 = json.loads(json.dumps(hive))
for d in h2["devices"].values():
    for f in fn:
        try:
            f(d)
        except TypeError as e:
            print("  sig", f.__name__, e)
    print(d["kind"], "after a reload: st", d["st"], "proc", d.get("proc"), "running", ECO.running(d))
