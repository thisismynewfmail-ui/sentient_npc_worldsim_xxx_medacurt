"""The two ways to write a rate that is a whole beam's (both ends worked), against economy.py and against U-E of fp/wp31r:
 A the row says 8.0 and eco_units gives 1 a full beam;  B the row says 4.0 (a place) and eco_units only says "0 unless both".
Same water either way?  And which of the two passes the per-kind runner's U-E?"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import devices as D
from sentient.hollow.devices import Kind
TE.register_standins(); R.install()
def beam(key, per, whole):
    HS.standin_kind(key, slots=2, holds=True, deck=(3,), makes={"water": per}, eats={}, stores={"water": 20.0}, st={"run": 0.1},
                    verbs={"free": "release"}, pose="yoke", session={"kind": "session", "cap_h": 8.0}, med={}, live=False)
    class Beam(Kind):
        kind = key
        slots = 2; holds = True; capacity = True; pose = "yoke"; verbs = {"free": "release"}
        def st0(self, dev): return {"run": 0.0}
        def tick(self, H, hive, dev, slot, n, ah, dtc, now): return []
        def bg(self, H, hive, dev, slot, nid, sm, dtc, now): pass
        def work(self, H, hive, dev, dtc, now): return False
        def eco_units(self, hive, dev, res, occ):
            both = [o for o in occ if not o["failing"]]
            if len(both) < 2 or not ECO.running(dev): return 0.0
            return 1.0 if whole else None
    D.register(Beam)
beam("beam_a", 8.0, True); beam("beam_b", 4.0, False)
ECO._ROWS.clear(); R.A._PLANS.clear()
for key in ("beam_a", "beam_b"):
    for n in (2, 1):
        H, hive, dev = TE.hive_with([("sx_gen", 3, 0), (key, 3, n)], seed=3)
        hive["eco"]["line"]["water"] = 10.0
        d = [x for x in hive["devices"].values() if x["kind"] == key][0]
        print(key, n, "women: makes %.3f water a gh (rate %.3f)" % (ECO.made(H, hive, d, "water", 1.0), ECO.rate(hive, d)))
assert R.borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx") is not None
T = R.borrowed("test_hollow_kind", "tests/test_hollow_kind.py", "fp/wp31r")
if not hasattr(sys.modules["kinds"], "__path__"): sys.modules["kinds"].__path__ = []
for key in ("beam_a", "beam_b"):
    r = T.run_kind(key, only=("U-E",))
