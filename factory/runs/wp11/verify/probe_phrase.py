"""Verifier probe: CONTROLS 2.14 - each phrase or tap verb: 60 clock s cooldown per device, at most 6 a game hour.
A phrase verb declared without cd=/cap_gh=: does the framework hold it to 2.14?  And per device or per place?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM

class Con(DV.Kind):
    kind = "vk_con"
    label = "V consoler"
    slots = 2
    def st0(self, dev):
        return {"on": True}
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"fear": 0.2}
Con.controls = P.Controls(verbs=[P.Verb("speak", "care", on="slot", label="Speak to her", fx="phrase",
                                        arg=P.ArgSpec.keys("help", "hold", "name"))], exposure=("fear",))
P.compile_controls(Con, write_spec=False)
DV.KINDS["vk_con"] = Con()
r = TP.Rig(kinds=("vk_con",))
H = r.H; dev = r.dev["vk_con"]; r.near(dev)
conn = TP.Conn("c")
codes = []
for i in range(20):
    TP.open_panel(H, conn, dev, focus=0, tab="held")
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="speak", slot=0, arg="help", rid=i)
    codes.append(out and out["code"])
    H.s.clock.t += 1.0
print("no cd/cap declared, 20 phrases 1 clock s apart to place 0:", codes.count("ok"), "ok")
# the lab kind of the suite declares cd=60 per verb: is it per device or per place?
r = TP.Rig(kinds=("tk_lab",))
H = r.H; dev = r.dev["tk_lab"]; r.near(dev)
res = []
for slot in (0, 1, 2):
    TP.open_panel(H, conn, dev, focus=slot, tab="held")
    out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="speak", slot=slot, arg="help", rid=100 + slot)
    res.append(out and out["code"])
print("tk_lab speak (cd 60) to places 0,1,2 within the same second:", res)
