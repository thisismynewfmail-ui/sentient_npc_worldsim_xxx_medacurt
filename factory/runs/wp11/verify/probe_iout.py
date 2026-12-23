"""Verifier probe: the static I-OUT check (a way out for every occupied place) - a release sequence ending in free whose
first step needs the device empty (never ready while she is in), free with a precondition, no override."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
class Dead(DV.Kind):
    kind = "vk_dead"
    label = "V dead"
    slots = 1
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"pressure": 0.3}
    def do_unbolt(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["bolt"] = 0
        return None
Dead.controls = P.Controls(
    verbs=[P.Verb("unbolt", "release", on="slot", label="Draw the bolt", needs="empty"),
           P.Verb("free", "release", on="slot", label="Open the cage", fx="free",
                  when=lambda c: None if not c.v["bolt"] else "Draw the bolt first.")],
    seqs=[P.Seq("out", "release", on="slot", label="Let her out", steps=[
        P.Step("unbolt", done=lambda v: not v["bolt"]), P.Step("free", done=lambda v: v["occ"] is None)])],
    exposure=("pressure",))
try:
    P.compile_controls(Dead, write_spec=False)
    print("compiled: no way out while she is held, accepted by the static I-OUT check")
except Exception as e:
    print("refused:", e)
    sys.exit(0)
DV.KINDS["vk_dead"] = Dead()
r = TP.Rig(kinds=("vk_dead",))
H = r.H; dev = r.dev["vk_dead"]; dev["st"]["bolt"] = 1; r.near(dev)
conn = TP.Conn("d")
m = TP.open_panel(H, conn, dev, focus=0, tab="held")
print("seq.out:", m["vals"].get("seq.out"), " offers:", sorted(TP.offers(H, conn).entries))
