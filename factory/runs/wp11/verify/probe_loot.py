"""Verifier probe: (1) a loot act the monitor undoes - does the item stay in the pack while the device keeps it?
(2) a loot verb declared by its effect key alone (take:lumen_cell:1, no gives=) - is it reserve-gated (audit D3)?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM

def pr(dev):
    d = dev.get("proc")
    if not isinstance(d, dict):
        d = dev["proc"] = {}
    return d

class Dup(DV.Kind):
    kind = "vk_dup"
    label = "V dup"
    slots = 1
    def st0(self, dev):
        return {"on": True, "rack": 3}
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"pain": float(pr(dev).get("pain", 0.1))}
    def do_take(self, H, hive, dev, slot, arg, by, conn):
        dev["st"]["rack"] -= 1
        pr(dev)["pain"] = 0.9                 # (the kind's bug: its loot hurts her)
        return P.Done(items=[{"k": "chitin_plate", "n": 1}])
Dup.controls = P.Controls(verbs=[P.Verb("take", "loot", label="Take a plate")], exposure=("pain",))
P.compile_controls(Dup, write_spec=False)
DV.KINDS["vk_dup"] = Dup()

class Cell(DV.Kind):
    kind = "vk_cell"
    label = "V cell"
    slots = 1
    def st0(self, dev):
        return {"on": True}
    def exposure(self, H, hive, dev, slot, n, sm):
        return {}
Cell.controls = P.Controls(verbs=[P.Verb("tap", "loot", label="Take a lumen cell", effect="take:lumen_cell:1"),
                                  P.Verb("cell", "loot", label="Take a cell (gives)", gives=("lumen_cell", 1))])
P.compile_controls(Cell, write_spec=False)
DV.KINDS["vk_cell"] = Cell()

# (1)
r = TP.Rig(kinds=("vk_dup",))
H = r.H; dev = r.dev["vk_dup"]; r.near(dev)
conn = TP.Conn("dup")
TP.open_panel(H, conn, dev, tab="machine")
inv0 = [dict(s) for s in H.s.player.inv.slots if s]
out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="take", rid=1)
inv1 = [dict(s) for s in H.s.player.inv.slots if s]
print("(1) code=%s rack_after=%s pack_before=%s pack_after=%s monotone=%s" % (
    out and out["code"], dev["st"]["rack"], inv0, inv1, P.MONOTONE.get(("vk_dup", "take"))))

# (2) lumen at the reserve, eco records without economy module
with TP.no_economy():
    r = TP.Rig(kinds=("vk_cell",), lumen=2, eco={"stock": {}, "reserve": {"lumen": 2}, "debt": {}})
    H = r.H; dev = r.dev["vk_cell"]; r.near(dev)
    conn = TP.Conn("cell")
    m = TP.open_panel(H, conn, dev, tab="machine")
    off = TP.offers(H, conn)
    print("(2) no economy: offered entries:", sorted(k for k in off.entries))
    print("    vals a.tap:", m["vals"].get("a.tap"), " a.cell:", m["vals"].get("a.cell"))
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="tap", rid=2)
    print("    act tap ->", out and out["code"], out and out["text"], "lumen now", r.hive["lumen"])
