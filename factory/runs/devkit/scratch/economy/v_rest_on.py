"""A kind whose st0 has `on: False` ("nobody works here yet") on the preview since c838d9c: does the hive seat someone, and does
the machine work then?  And a number at st.jam."""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS
TE.register_standins(); R.install()
row = copy.deepcopy(KS.SPECS["demo"]); row["st"] = dict(row["st"], on=False); KS.SPECS["demo"] = row
k = D.KINDS["demo"]; st0 = type(k).st0
type(k).st0 = lambda self, dev: dict(st0(self, dev), on=False)
H, hive, (dev,) = R.hive_of()
dev["st"]["on"] = False; ECO.invalidate(hive)
say = lambda what: print("  %-52s usable %-5s running %-5s jammed %-5s rate %.3f" % (what, ECO.usable(dev), ECO.running(dev), ECO.jammed(dev), ECO.rate(hive, dev)))
say("rests with its tile off, somebody in it")
dev["st"]["on"] = True; say("st.on True (its own work() must write that)")
ECO.sabotage(H, hive, dev, "stop", "p", H.now()); say("stopped by a verb")
dev["proc"].pop("stopped"); say("the mark taken away, st.on still False")
ECO.resume(dev, "a1", hive=hive); say("resumed")
dev["st"]["jam"] = 5; say("st.jam = 5 (a mask of places)")
dev["st"]["jam"] = True; say("st.jam = True")
ECO.resume(dev, "a1", hive=hive); say("resumed: st.jam is %r" % dev["st"]["jam"])
dev["st"]["jam"] = 5; ECO.resume(dev, "a1", hive=hive); say("a number after resume: st.jam is %r" % dev["st"]["jam"])
occ = ECO.occ_of(H, dev)
print("  in it:", dev["occ"], "| occ_of:", {k: len(v) for k, v in occ.items()} if isinstance(occ, dict) else occ, "| torque", ECO.level(hive, "torque", dev), "| reeds", reeds(dev))
for j in (0, 5, True):
    dev["st"]["jam"] = j
    print("  st.jam =", j, "-> workers()", ECO.workers(H, hive, dev, ECO.row("demo"), "silk", occ))
