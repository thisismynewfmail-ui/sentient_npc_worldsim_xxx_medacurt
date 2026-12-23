"""An exit by a dial: the player turns it, the Cantor goes on reading the hive's setting (its record of a machine has no `p`)."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
import run_demo as R
from sentient.hollow import panel as P, kindspec as KS
TE.register_standins()
def moved(rule, p, dials=True):
    install(entry=[["med.strain", "<", 0.99]])                 # (then the row with the rule and a class that has the dial)
    row = dict(R.ROW, exit=[(rule, ("berth",), "test")], entry=[["med.strain", "<", 0.99]])
    KS.SPECS["demo"] = KS._K(**row)
    D.register(type("DemoDial", (D.KINDS["demo"].__class__,), {"controls": P.Controls(
        dials=[P.Dial("haze", "Thin the haze", hive=1.0, lim=0.2, step=0.1, dir=-1)])}))
    ECO._ROWS.clear(); A._PLANS.clear()
    H, hive, devs = TE.hive_with(AROUND + [("demo", 2, 1), ("berth", 1, 0), ("berth", 1, 0)], seed=4, lumen=30)
    dev = [d for d in hive["devices"].values() if d["kind"] == "demo"][0]
    dev["p"] = dict(p)
    hive["cantor"] = unit(H, hive, "uC", "cantor") or "uC"
    nid = dev["occ"][0]
    for i in range(int(4 * GH / 20)):
        H.s.clock.t += 20.0
        beat2.run(H, hive, 20.0, H.now())
        if nid not in dev["occ"] or any(o.get("id") == nid for o in (hive.get("orders") or []) + (hive.get("moves") or []) if isinstance(o, dict)):
            return "moved after %.1f gh" % ((i + 1) * 0.4)
    return "never in 4 gh"
print("exit dev.p.haze < .5,  the player turned it to .3 :", moved([["dev.p.haze", "<", 0.5]], {"haze": 0.3}))
print("exit dev.p.haze > .9,  the player turned it to .3 :", moved([["dev.p.haze", ">", 0.9]], {"haze": 0.3}))
print("exit med.strain >= 0 (the rule is heard at all)   :", moved([["med.strain", ">=", 0.0]], {}))
print("exit dev.st.on is False (nothing written)         :", moved([["dev.st.on", "is", False]], {}))
