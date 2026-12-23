"""Rules at birth, dials without a turn, a volume alone, a place gate: what holds since fp/kitd (dd46038)."""
import sys, copy
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
from run_demo import *
from sentient.hollow import kindspec as KS, panel as P
TE.register_standins(); R.install()
base = copy.deepcopy(KS.SPECS["demo"])
print("(1) a key of the tile that st0 does not set; the row check and the rule on a machine just made")
for when in ([["dev.st.on", "is", False]], [["dev.st.reed", "is", False]], [["dev.st.reed", "!=", 1]], [["dev.proc.x", "!=", 1]], [["dev.tray.silk", "!=", 5]]):
    row = copy.deepcopy(base); row["chores"] = [dict(row["chores"][0], when=when)]
    try: KS._K(**row); got = "taken"
    except Exception as e: got = "refused: " + str(e)[:80]
    d = {"id": "x", "kind": "demo", "deck": 1, "st": {}, "proc": {}, "tray": {}, "occ": [None, None], "slots": 2}
    print("   %-34s row: %-90s new machine: %s" % (when[0], got, KS.test(when, {"dev": d, "now": 0.0})))
print("(2) dials: what a rule reads of a machine nobody has touched, and what the Cantor's snapshot gives")
row = copy.deepcopy(base); row["chores"] = [dict(row["chores"][0], when=[["dev.p.haze", "<", 0.5]])]
keep = (KS.SPECS["demo"], D.KINDS["demo"])
KS.SPECS["demo"] = KS._K(**row)
Dl = type("DemoDial", (D.KINDS["demo"].__class__,), {"controls": P.Controls(dials=[P.Dial("haze", "Thin the haze", hive=1.0, lim=0.2, step=0.1, dir=-1)])})
D.register(Dl)
read = lambda dev: KS._getter("dev.p.haze")({"dev": dev})
snap = {"id": "x", "kind": "demo", "deck": 1, "slots": 2, "free": 2, "on": True}
print("   untouched: %s; turned to .3: %s; the Cantor's record of that same turned machine (it has no `p`): %s"
      % (read(dict(snap, p={})), read(dict(snap, p={"haze": 0.3})), read(snap)))
KS.SPECS["demo"], D.KINDS["demo"] = keep
print("(3) at registration")
def reg(what, **over):
    row = copy.deepcopy(base); row.update(over)
    old = KS.SPECS["demo"]
    try:
        KS.SPECS["demo"] = KS._K(**row)
        KS.SPECS["demo"]["live"] = True
        cls = type("DemoX", (D.KINDS["demo"].__class__,), {})
        cls.session_s = D.Kind.session_s
        D.register(cls); print("   taken  :", what)
    except Exception as e: print("   refused:", what, "|", str(e)[:190])
    finally: KS.SPECS["demo"] = old
reg("as it is")
reg("a session of 40 ml of plasma and no hours", session={"kind": "session", "cap_vol": {"ichor": 40.0}})
reg("a chore that reads a dial its table has not", chores=[dict(base["chores"][0], when=[["dev.p.haze", "<", 0.5]])])
print("(4) aptitude:")
for fit in ({"apt": [("nerve", 0.5)]}, {"apt": [("courage", 0.5)]}, {"apt": [("beauty", 0.5)]}):
    row = copy.deepcopy(base); row["fit"] = dict(base.get("fit") or {}, **fit)
    try: KS._K(**row); print("   taken  :", fit)
    except Exception as e: print("   refused:", fit, "|", str(e)[:210])
