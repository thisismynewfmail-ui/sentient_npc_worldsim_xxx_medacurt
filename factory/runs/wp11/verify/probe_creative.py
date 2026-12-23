"""Verifier probe: creative mode (integration F-6, I-ALARM) through the whole act path - noisy holds (the overload's
whine), a lock's clack after three wrong answers, the override's clatter, a sabotage with an alarm and a found level,
the overload's fuse and its sparks: nothing raised, heard, broadcast or recorded."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM, AL = TP.P, TP.DV, TP.PM, TP.AL
from sentient.hollow import alien_mind as AM
calls = []
AM.on_alarm = lambda H, hive, why, nid, by, pos=None: calls.append(why)
r = TP.Rig(kinds=("orrery", "tk_lab", "tk_census"))
H = r.H
H.s.player.gamemode = "creative"
conn = TP.Conn("cr")
# 1. a lock: three wrong answers (the clack)
dev = r.dev["tk_lab"]; r.near(dev)
TP.open_panel(H, conn, dev, tab="tamper")
pat = P.lock_answer(r.hive, dev, P.compiled("tk_lab").locks["grille"])
for i in range(3):
    TP.open_panel(H, conn, dev, tab="tamper")
    TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="pick", arg=[(pat[0] + 1) % 6, pat[1], pat[2]], rid=i)
# 2. a sabotage with an alarm (now 0.1 + noise; a trap: empty the lab first is not possible - use step1 (found) )
TP.open_panel(H, conn, dev, tab="tamper")
TP.go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step1", rid=10)
# 3. the overload on the empty census: housing, push (the whine), the fuse (the bang and the sparks)
dc = r.dev["tk_census"]; r.near(dc)
TP.open_panel(H, conn, dc, tab="tamper")
for a, hold in (("ov_open", 1.0), ("ov_push", 3.0)):
    TP.go(H, conn, t="hdev_act", pos=list(dc["a"]), a=a, ph="down", rid=20)
    TP.real_advance(H, hold)
    TP.go(H, conn, t="hdev_act", pos=list(dc["a"]), a=a, ph="up", rid=21)
H.s.clock.t += P.FUSE_S + 1
P.tick_fuses(r.D)
# 4. the override on the orrery (its clatter at the down, the alarm at the end)
do = r.dev["orrery"]; r.near(do)
TP.open_panel(H, conn, do, focus=0, tab="held")
TP.go(H, conn, t="hdev_act", pos=list(do["a"]), a="override", slot=0, ph="down", rid=30)
TP.real_advance(H, 3.0)
res = TP.go(H, conn, t="hdev_act", pos=list(do["a"]), a="override", slot=0, ph="up", rid=31)
fx = [m.get("kind") for m in H.s.app.sent if m.get("t") == "fx"]
print("override:", res and res["code"], " broken census:", dc.get("broken"))
print("alarm level:", r.hive["alarm"], " minds told:", calls, " noises heard:", H.s.npcs.noises)
print("fx broadcast:", fx)
print("records:", {d["id"]: d.get("sab") for d in r.dev.values()})
