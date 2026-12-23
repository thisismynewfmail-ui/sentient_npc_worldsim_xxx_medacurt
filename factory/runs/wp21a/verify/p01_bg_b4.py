"""Probe: why does test_hollow_background's B4 move (berth -> cradle) not land on the WP-21a branch?
Run from a worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this> """
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_background as T
from sentient.hollow import background as BG
T.register()
H, hive, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA + (("bx_press", 2),))
devs = hive["devices"]
spare_cr = sorted(d for d in devs if ":cradle:8" in d)
nid = [o for o in sorted(H.devices.devices_of(hive, "berth"), key=lambda d: d["id"])[0]["occ"] if o][0]
old = T.where(H, nid)
t = H.now()
m = BG.move(H, hive, nid, spare_cr[0], why="b4", prio=1, now=t)
print("move:", type(m), (m or {}).get("eta") if isinstance(m, dict) else m, "old", old, "to", spare_cr[0])
sm = H.s.npcs.index[nid]
print("taken before:", sm.get("taken"))
with T.Frozen():
    for i in range(90):
        T.HS.run(H, hive, 1.0, dt=1.0)
        w = T.where(H, nid)
        if i % 10 == 0 or w != old:
            print(round(H.now() - t, 1), w, (H.s.npcs.index[nid].get("taken") or {}))
        if w != old:
            break
print("moves left:", hive.get("moves"))
print("orders:", [o for o in hive.get("orders") or () if o.get("id") == nid])
print("log:", [e for e in (getattr(H, "events", None) or [])][-10:])
