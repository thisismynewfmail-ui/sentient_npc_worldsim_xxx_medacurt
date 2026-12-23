import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
H, hive, (dev,) = hive_of()
eco, k = hive["eco"], D.KINDS["demo"]
print("full", made_in(H, hive), made_in(H, hive), made_in(H, hive))
r = ECO.sabotage(H, hive, dev, "stop", "p", H.now())
print("t", H.now(), eco["sab"]["stock:silk"], "stock", ECO.stock_of(hive, "silk"))
go(H, hive, 1.0)
print("t", H.now(), eco["sab"].get("stock:silk"))
print("restart", k.restart(H, hive, dev, "hive"))
for i in range(6):
    go(H, hive, 0.4)
    print("t", H.now(), {w: (t["until"], [e["eff"] for e in t["of"]]) for w, t in eco["sab"].items()}, "silk", silk(hive), "rate", ECO.rate(hive, dev), "tq", eco["line"]["torque"], "halt", dev["proc"], dev["st"])
print("made", made_in(H, hive))
