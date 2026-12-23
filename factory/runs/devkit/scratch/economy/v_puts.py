"""(c) ECO.put of an instantaneous line; (w) a kind that also puts a stored line it makes; (f) a knowledge or hive counter through LG.put; (r) the numbers of rhythm/flow/temper/nerve; (p) power_of and sat; unknown keys."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
H, hive, (dev,) = hive_of()
eco = hive["eco"]
print("(c) instantaneous lines through ECO.put:")
for line in ("torque", "calm", "heat", "rhythm", "power", "light", "water"):
    b = (dict(eco["line"]).get(line), eco["stock"].get(line), eco.get("water_u"))
    r = ECO.put(hive, line, 0.5, dev)
    print("   ", line, "returned", r, "line", b[0], "->", eco["line"].get(line), "| stock key", b[1], "->", eco["stock"].get(line), "| water_u", b[2], "->", eco.get("water_u"))
print("    stock keys now:", [k for k in eco["stock"] if k not in K.STOCKS])
print("    after a settle:", end=" ")
go(H, hive, 0.4)
print([k for k in eco["stock"] if k not in K.STOCKS], "ECO.stock_of torque", ECO.stock_of(hive, "torque"))
print("    unknown key:", ECO.put(hive, "nonsense", 1.0, dev), "| knowledge reflex:", ECO.put(hive, "reflex", 0.01, dev), eco.get("study") or eco.get("know"))
print("(f) LG.put of a knowledge / counter / line key with a tray:")
for r in ("designs", "faces", "reach", "money", "hands", "serum", "haem", "sap", "gel"):
    ok = r in LG.RIDES
    print("   ", r, "rides" if ok else "never a tray", end=";")
print()
print("(r) rhythm: row number x10 changes nothing:")
for val in (1.0, 10.0):
    HS.standin_kind("sx_lung2", cls=None, slots=4, holds=True, capacity=True, pose="stand", deck=(1,), shed=2, draw=0.01, needs_power=True, makes={"pneuma": 0.042, "rhythm": val}, eats={}, session={"kind": "session", "cap_h": 6.0})
    ECO._ROWS.clear()
    H, hive, devs = TE.hive_with([("sx_gen", 3, 0), ("sx_lung2", 1, 4)], seed=2, lumen=40)
    with TB.Frozen():
        HS.run(H, hive, 6 * GH, dt=20.0)
    print("    makes rhythm", val, "->", hive["eco"]["line"]["rhythm"])
    HS.forget_kind("sx_lung2")
