import os, sys
sys.path.insert(0, os.getcwd()); sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import test_hollow_ground as G
from sentient.hollow import panel as P, devices as D
V, L = P.Verb, P.Lock
def turn(self, H, hive, dev, slot, arg, by, conn): pass
table = P.Controls(verbs=[V("bolt", "sabotage", label="Draw the bolt", do="do_turn")], locks=[L("bolt", "order", verb="bolt")])
H, hive, dev, conn, TP = G.panel_rig(table, women=(0, 1), do_turn=turn, name="tk_dbg")
m = TP.open_panel(H, conn, dev, focus=0, tab="tamper")
print("open", {k: v for k, v in m["vals"].items() if k.startswith("lk")}, H.devices.panels.keys())
print("rekey", P.rekey(H, hive, dev, "bolt"), dev["st"].get("clue"), dev.get("locks"))
H.s.sent.clear()
print("live", P.tick_live(H.devices, force=True), H.s.sent)
print("alive", P._alive(H.s.player), P._near(H.s.player, dev["a"], P.PANEL_R), H.s.player.pos, dev["a"], H.devices.panels.keys())
c = P.Ctx
hv, d2 = P._at(H.devices, tuple(dev["a"]))
print("at", d2 is dev)
