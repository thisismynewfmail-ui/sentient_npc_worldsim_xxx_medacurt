"""Verifier probe: a release the monitor flags (freeing one woman raises the other's load: a pair kind's bug) - she
stays free (right), but what does the player get told?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
class Pair(DV.Kind):
    kind = "vk_pair"
    label = "V pair"
    slots = 2
    def exposure(self, H, hive, dev, slot, n, sm):
        held = sum(1 for o in dev.get("occ") or () if o)
        return {"strain": 0.2 if held == 2 else 0.4}       # (the kind's bug: alone, she bears the whole load)
Pair.controls = P.Controls(exposure=("strain",))
P.compile_controls(Pair, write_spec=False)
DV.KINDS["vk_pair"] = Pair()
r = TP.Rig(kinds=("vk_pair",))
H = r.H; dev = r.dev["vk_pair"]; r.near(dev)
conn = TP.Conn("p")
TP.open_panel(H, conn, dev, focus=0, tab="held")
res = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="free", slot=0, rid=1)
print("free place 0 ->", res and (res["code"], res["text"]), " occ:", dev["occ"], " freed:", H.freed,
      " monotone:", P.MONOTONE.get(("vk_pair", "free")))
