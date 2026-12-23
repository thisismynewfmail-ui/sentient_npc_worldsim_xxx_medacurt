"""The draft row's `water 8.0 a beam` as the settle reads it: a woman, not a beam."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins()
HS.standin_kind("sx_beam", cls=None, slots=2, holds=True, capacity=True, pose="stand", deck=(3,), needs_power=False, makes={"water": 8.0}, stores={"water": 20.0}, mult=("rhythm",))
ECO._ROWS.clear()
for n in (1, 2):
    H, hive, dv = TE.hive_with([("sx_lung", 1, 4), ("sx_beam", 3, n)], seed=3)
    d = [x for x in hive["devices"].values() if x["kind"] == "sx_beam"][0]
    ECO.settle(H, hive, 1.0, H.now())
    print(n, "women at the beam: made", round(ECO.made(H, hive, d, "water", 1.0, occ=BG.occ_of(H, d)), 3), "units a gh; mx", d.get("mx"))
