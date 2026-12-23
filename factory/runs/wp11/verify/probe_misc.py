"""Verifier probe: (1) a cancelled override - is the clatter heard anyway?  (2) the bones widget's torso rule (CONTROLS
2.4: limb bones and the skull only).  (3) an `up` for another verb than its `down` (the hold record's match)."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
# (1)
r = TP.Rig(kinds=("orrery",))
H = r.H; dev = r.dev["orrery"]; r.near(dev)
conn = TP.Conn("o")
TP.open_panel(H, conn, dev, focus=0, tab="held")
TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="down", rid=1)
res = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="cancel", rid=2)
print("(1) override down+cancel ->", res and res["code"], " noises heard:", H.s.npcs.noises, " occ:", dev["occ"])
# (2)
for parts in (["abdomen"], ["back"], ["neck"], ["ribs"], ["spine"], ["chest"], ["l_hip"]):
    class B(DV.Kind):
        kind = "vk_bones"
        label = "V bones"
        slots = 1
        def exposure(self, H, hive, dev, slot, n, sm):
            return {}
    B.controls = P.Controls(tabs={"held": [P.Wd.bones("bn", "Bones", parts, src="'x'")]})
    try:
        P.compile_controls(B, write_spec=False)
        print("(2) bones", parts, "-> accepted")
    except Exception as e:
        print("(2) bones", parts, "-> refused:", str(e)[:90])
# (3)
r = TP.Rig(kinds=("tk_lab",))
H = r.H; dev = r.dev["tk_lab"]; r.near(dev)
H.s.player.inv.add(TP.I.make("hive_sigil", 1))
from sentient.items import items as I
H.s.player.inv.add(I.make("iron_knife", 1) if I.get("iron_knife") else I.make("hive_sigil", 1))
TP.open_panel(H, conn, dev, tab="tamper")
off = TP.offers(H, conn)
holds = sorted((a, p, ao.hold) for (a, p), ao in off.entries.items() if ao.hold > 0)
print("(3) hold verbs offered on the lab's tamper tab:", holds)
