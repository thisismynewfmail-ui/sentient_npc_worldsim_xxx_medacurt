"""Verifier probe: on a goal session (projected exit before end_t), a kind's act that moves end_t later - only the
monitor's explicit "her session end later" check can see it (held_s runs to the unchanged projected exit)."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
GH = PM.GAME_HOUR

class G(DV.Kind):
    kind = "vk_goal"
    label = "V goal"
    slots = 1
    def st0(self, dev):
        return {"on": True}
    def exit_t(self, H, hive, dev, slot, n, sm):
        return H.now() + 0.5 * GH          # her goal reached in half a game hour, well before end_t
    def exposure(self, H, hive, dev, slot, n, sm):
        return {"strain": 0.1}
    def do_go_wrong(self, H, hive, dev, slot, arg, by, conn):
        H.s.npcs.active[dev["occ"][0]].d["ahold"]["end_t"] += 5 * GH
        return None
G.controls = P.Controls(verbs=[P.Verb("go_wrong", "sabotage", label="Do it")], exposure=("strain",))
P.compile_controls(G, write_spec=False)
DV.KINDS["vk_goal"] = G()
r = TP.Rig(kinds=("vk_goal",))
H = r.H; dev = r.dev["vk_goal"]; r.near(dev)
conn = TP.Conn("g")
TP.open_panel(H, conn, dev, tab="tamper")
e0 = P.exposure(H, r.hive, dev, 0)
out = TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="go_wrong", rid=1)
e1 = P.exposure(H, r.hive, dev, 0)
print("code=%s held_s %s -> %s end_t now %s monotone=%s" % (out and out["code"], e0["held_s"], e1["held_s"],
      H.s.npcs.active[dev["occ"][0]].d["ahold"]["end_t"], P.MONOTONE.get(("vk_goal", "go_wrong"), 0)))
