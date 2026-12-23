"""(r) the numbers of rhythm/flow/temper/nerve; (p) power_of and sat; (w) double production; (v) frame halt; (u) watched/unwatched nerve and rhythm."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
print("(r) formula lines: the row's number is not read")
for val in (1.0, 10.0):
    HS.standin_kind("sx_lungb", cls=None, slots=4, holds=True, capacity=True, pose="stand", deck=(1,), shed=2, draw=0.01, needs_power=True, makes={"pneuma": 0.042, "rhythm": val}, eats={}, session={"kind": "session", "cap_h": 6.0})
    HS.standin_kind("sx_nerveb", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(1,), shed=2, draw=0.01, needs_power=True, makes={"nerve": val}, eats={}, session={"kind": "session", "cap_h": 6.0})
    HS.standin_kind("sx_heartb", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(2,), shed=5, draw=0.01, needs_power=True, makes={"flow": val, "temper": val}, eats={}, session={"kind": "session", "cap_h": 6.0})
    ECO._ROWS.clear()
    H, hive, devs = TE.hive_with([("sx_gen", 3, 0), ("sx_lungb", 1, 4), ("sx_nerveb", 1, 1), ("sx_heartb", 2, 1)], seed=2, lumen=40)
    with TB.Frozen():
        HS.run(H, hive, 6 * GH, dt=20.0)
    L = hive["eco"]["line"]
    print("    numbers x", val, "-> rhythm", L["rhythm"], "nerve", L["nerve"], "flow", L["flow"], "temper", L["temper"])
    for k in ("sx_lungb", "sx_nerveb", "sx_heartb"):
        HS.forget_kind(k)
    ECO._ROWS.clear()
print("(p) a power maker whose stock is empty (sat 0):")
HS.standin_kind("sx_burner", cls=None, slots=0, holds=False, capacity=False, pose=None, deck=(3,), shed=None, draw=0.0, needs_power=False, makes={"power": 0.4}, eats={"salt": 0.2})
ECO._ROWS.clear()
H, hive, devs = TE.hive_with([("sx_burner", 3, 0), ("demo", 2, 2)], seed=2, lumen=40)
hive["eco"]["stock"]["salt"] = 0.0
with TB.Frozen():
    HS.run(H, hive, 2 * GH, dt=20.0)
dv = devs[0]
sp = ECO.row("sx_burner")
print("    sat", dv.get("sat"), "ECO.rate", ECO.rate(hive, dv), "power_of", ECO.power_of(H, hive, dv, sp, ECO.occ_of(H, dv)) if ECO.power_of.__code__.co_argcount == 5 else ECO.power_of.__code__.co_varnames[:ECO.power_of.__code__.co_argcount], "pw gen", {k: v for k, v in hive["eco"]["power"].items() if k in ("gen", "supply", "need", "bank")})
HS.forget_kind("sx_burner"); ECO._ROWS.clear()
print("(w) a kind that also puts the stored line it makes:")
class Twice(Demo):
    kind = "demo"
    def work(self, H, hive, dev, dtc, now):
        q = ECO.made(H, hive, dev, "pneuma", dtc / GH, occ=BG.occ_of(H, dev))
        ECO.put(hive, "pneuma", q, dev)
        return Demo.work(self, H, hive, dev, dtc, now)
for cls in (Demo, Twice):
    install()
    if cls is Twice:
        D.register(from_spec(Twice))
    H, hive, (dev,) = hive_of(around=[a for a in AROUND if a[0] != "sx_lung"])
    hive["eco"]["line"]["pneuma"] = 0.3
    go(H, hive, 2.0)
    print("   ", cls.__name__, "pneuma +%.4f a gh" % ((hive["eco"]["line"]["pneuma"] - 0.3) / 2.0), "(row x units %.4f less the leak .02)" % (0.03 * 1.88))
install()
print("(v) a frame stopped by the economy's effect:")
import sentient.hollow.dev_frame as DF
from test_hollow_cantor2 import _unit
for how in ("ECO.sabotage stop", "the kind's own halt"):
    H, hive, devs = TE.hive_with([("sx_gen", 3, 0), ("frame", 2, 1)], seed=5, lumen=40)
    _unit(H, hive, "uW", "wright"); H.inside = lambda hv, pos, pad=0.0: True
    fr = devs[1]
    if how.startswith("ECO"):
        ECO.sabotage(H, hive, fr, "stop", "p", H.now())
    else:
        fr["st"]["on"] = False; fr.setdefault("proc", {})["halt_t"] = H.now()
    st0 = dict(fr["st"])
    with TB.Frozen():
        HS.run(H, hive, 48 * GH, dt=20.0)
    print("   ", how, "-> after 48 gh on:", fr["st"].get("on"), "running", ECO.running(fr), "proc", {k: v for k, v in fr["proc"].items() if k in ("halt_t", "stopped")}, "HALT_WAIT", DF.HALT_WAIT / GH, "gh", "occ", [o for o in fr["occ"] if o])
