"""Verifier probe: a sabotage verb whose effect is `break` but that declares no needs= (integration 3.9: "empty, or
after a safe release only; the guard checks").  Is the table refused, or the verb withheld while she is held?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM

class Brk(DV.Kind):
    kind = "vk_brk"
    label = "V brk"
    slots = 1
    def st0(self, dev):
        return {"on": True}
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"pain": 0.1}
Brk.controls = P.Controls(verbs=[P.Verb("crack", "sabotage", label="Crack the housing", effect="break")],
                          exposure=("pain",))
try:
    P.compile_controls(Brk, write_spec=False)
    print("compiled: a break effect with no needs= was accepted")
except Exception as e:
    print("refused at compile:", e)
    sys.exit(0)
DV.KINDS["vk_brk"] = Brk()
with TP.no_economy():
    r = TP.Rig(kinds=("vk_brk",))
    H = r.H; dev = r.dev["vk_brk"]; r.near(dev)
    conn = TP.Conn("brk")
    m = TP.open_panel(H, conn, dev, tab="tamper")
    print("occupied:", dev["occ"], " a.crack:", m["vals"].get("a.crack"))
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="crack", rid=1)
    print("act crack ->", out and out["code"], " broken:", dev.get("broken"), " occ after:", dev["occ"],
          " monotone:", P.MONOTONE.get(("vk_brk", "crack"), 0))
