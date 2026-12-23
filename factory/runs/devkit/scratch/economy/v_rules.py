"""(g) holds + needs_power with zero draw on a dark deck; (h) WATER_ORDER; (j) plan cache; (l) stay never wanted; (n) hook exceptions; (o) release order; (q) med.draw_t; (d) fn names."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
from sentient.hollow import growth as GR
from sentient.core import errors
TE.register_standins(); install()
print("(g) a dark deck and a kind of draw 0 / idle 0:")
for need in (True, False):
    install(draw=0.0, idle=0.0, needs_power=need)
    H, hive, (dev,) = hive_of()
    hive["lumen"] = 0
    for dv in hive["devices"].values():
        if dv["kind"] == "sx_gen": dv["on"] = False
    hive["eco"]["power"]["bank"][:] = [0.0, 0.0, 0.0]
    print("    needs_power", need, "powered()", ECO.powered(ECO.row("demo")), end=" ")
    go(H, hive, 0.4, dt=1.0)
    print("band", hive["eco"]["power"]["band"], "held", [o for o in dev["occ"] if o], "rate", ECO.rate(hive, dev))
install()
print("(h) water order: unlisted kinds:", [k for k in ("vigil", "shelfward", "demo") if k not in ECO.WATER_ORDER], "order", ECO.WATER_ORDER)
print("(d) regrow fn: kindspec", [c["fn"] for c in K.GENERIC_CHORES if c["job"] == "regrow"] if isinstance(K.GENERIC_CHORES, (list, tuple)) else K.GENERIC_CHORES, "| growth", {j: c.get("fn") for j, c in GR.CHORES.items()} if isinstance(GR.CHORES, dict) else GR.CHORES, "| growth has regrow:", hasattr(GR, "regrow"), "regrow_start:", hasattr(GR, "regrow_start"), "repair:", hasattr(GR, "repair"))
print("(j) plan cache after an in-place edit of a row:")
p1 = A.plan_of(None).kinds["demo"].cap_h
K.SPECS["demo"]["session"] = dict(K.SPECS["demo"]["session"], cap_h=5.0)
print("    cap_h", p1, "-> after editing SPECS in place:", A.plan_of(None).kinds["demo"].cap_h, end=" ")
A._PLANS.clear(); print("-> after alloc._PLANS.clear():", A.plan_of(None).kinds["demo"].cap_h)
install()
print("(l) wantable by session kind:")
for sk in ("session", "pass", "appointment", "stay", "hold", "transit", "shift"):
    install(session={"kind": sk, "cap_h": 8.0})
    kd = A.plan_of(None).kinds["demo"]
    print("    ", sk, "wantable", kd.wantable, "shift_kind", getattr(kd, "shift", None))
install()
print("(n) eco_units raising:")
class Bad(Demo):
    def eco_units(self, hive, dev, res, occ_list):
        raise RuntimeError("a typo")
H, hive, (dev,) = hive_of()
n0 = len(errors._seen)
Bad.kind = "demo"
D.KINDS["demo"].__class__ = Bad
print("    workers with the hook raising:", ECO.workers(H, hive, dev, ECO.row("demo"), "silk", ECO.occ_of(H, dev)[dev["id"]] if False else ECO.occ_of(H, dev)), "errors reported:", len(errors._seen) - n0)
install()
print("(q) kinds stamping med.draw_t:")
import subprocess
print(subprocess.run(["grep", "-rn", "draw_t", TREE + "/sentient/hollow", "--include=*.py"], capture_output=True, text=True).stdout.replace(TREE + "/", "    ")[:3500])
