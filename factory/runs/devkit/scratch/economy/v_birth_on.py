"""["dev.st.on", "is", False] as a restart chore's rule, in a row without `on`: is it open on a machine just made?"""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS
TE.register_standins(); R.install()
row = copy.deepcopy(KS.SPECS["demo"])
row["chores"] = [dict(row["chores"][0], when=[["dev.st.on", "is", False]])]
KS.SPECS["demo"] = KS._K(**row); CH._SPECS.clear()
H, hive, (dev,) = R.hive_of()
print("st of a new bench:", dev["st"], "| the rule reads", KS.test([["dev.st.on", "is", False]], KS.context(dev=dev, hive=hive, now=H.now())), "| open:", CH.refresh(H, hive, dev))
ECO.sabotage(H, hive, dev, "stop", "p", H.now()); print("stopped            :", dev["st"], "| open:", CH.refresh(H, hive, dev))
ECO.resume(dev, "a1", hive=hive); print("restarted          :", dev["st"], "| open:", CH.refresh(H, hive, dev))
