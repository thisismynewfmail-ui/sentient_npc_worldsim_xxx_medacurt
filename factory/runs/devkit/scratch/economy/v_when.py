"""Which `when` is right for a restart chore?  A machine with and without `on` in its st: new, stopped, jammed, resumed."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS
import copy
TE.register_standins(); R.install()
RULES = {"st.on is False": [["dev.st.on", "is", False]], "st.on == False": [["dev.st.on", "==", False]],
         "proc.stopped is True": [["dev.proc.stopped", "is", True]], "jam is True": [["dev.jam", "is", True]],
         "st.reed <= .25": [["dev.st.reed", "<=", 0.25]], "st.nokey <= .25": [["dev.st.nokey", "<=", 0.25]],
         "st.nokey == 0": [["dev.st.nokey", "==", 0]], "st.nokey != 0": [["dev.st.nokey", "!=", 0]]}
def row(what, dev):
    ctx = {"dev": dev, "med": {}, "now": 0.0}
    print("  %-34s" % what, {k: KS.test(r, ctx) for k, r in RULES.items()})
H, hive, (dev,) = R.hive_of()
for keep in (True, False):
    d = copy.deepcopy(dev); hive["devices"][d["id"]] = d; ECO.invalidate(hive)
    d["st"].pop("on", None)
    if keep: d["st"]["on"] = True                   # (a kind that publishes its switch; none of the 33 new rows does)
    print("`on` in st:", keep)
    row("new", d)
    ECO.sabotage(H, hive, d, "stop", "p", H.now()); row("after stop", d); print("     st.on", d["st"].get("on"), "proc.stopped", d["proc"].get("stopped"), "running", ECO.running(d))
    ECO.resume(d, "a1", hive=hive); row("after resume", d); print("     st", d["st"], "stopped" in d["proc"])
    ECO.sabotage(H, hive, d, "jam", "p", H.now()); row("after jam", d); print("     st.on", d["st"].get("on"), "proc.stopped", d["proc"].get("stopped"), "jam", d.get("jam"))
    ECO.resume(d, "a1", hive=hive); row("resumed", d)
print("a key that is not there (dev.st.nokey, dev.proc.nokey), every operator of the rule language:")
for path in ("dev.st.nokey", "dev.proc.nokey"):
    out = {}
    for op, v in (("==", 0), ("==", False), ("!=", 0), ("<", 1), ("<=", 1), (">", -1), (">=", -1), ("is", False), ("is", True), ("in", [0, 1]), ("not in", [0, 1])):
        try: out["%s %s" % (op, v)] = KS.test([[path, op, v]], {"dev": dev, "med": {}, "now": 0.0})
        except Exception as e: out["%s %s" % (op, v)] = "%s: %s" % (type(e).__name__, str(e)[:60])
    print(" ", path, out)
