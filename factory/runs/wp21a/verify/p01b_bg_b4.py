"""Probe: B4 of test_hollow_background on the WP-21a branch, step by step (the spare cradle, its reservation, the moves)."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_background as T
from sentient.hollow import background as BG
from sentient.hollow import devices as DV
T.register()
H, hive, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA + (("bx_press", 2),))
devs = hive["devices"]
spare_cr = sorted(d for d in devs if ":cradle:8" in d)
nid = [o for o in sorted(H.devices.devices_of(hive, "berth"), key=lambda d: d["id"])[0]["occ"] if o][0]
t = H.now()
ends = []
for d in devs.values():
    for i, o in enumerate(d.get("occ") or ()):
        if o:
            tk = (H.s.npcs.index.get(o) or {}).get("taken") or {}
            ends.append((d["kind"], o, tk.get("end_t"), DV.session_s(H, hive, d, i)))
print("held:", len(ends), "with end_t:", [(k, e, s) for k, o, e, s in ends if e is not None or s is not None][:12])
m = BG.move(H, hive, nid, spare_cr[0], why="b4", prio=1, now=t)
cr = devs[spare_cr[0]]
print("move eta", m["eta"] - t, "slot", m["slot"], "cradle occ", cr["occ"], "res", cr.get("res"))
real_put = H.devices.put_record
def spy_put(nid_, dev_id, slot=None, by=None, how="keeper", end_t=None):
    print("  put_record", round(H.now() - t, 1), nid_, dev_id, slot, how)
    return real_put(nid_, dev_id, slot, by, how, end_t=end_t)
H.devices.put_record = spy_put
with T.Frozen():
    for i in range(70):
        T.HS.run(H, hive, 1.0, dt=1.0)
        if i in (0, 30, 55, 58, 60, 62, 63, 64, 65, 66):
            print(round(H.now() - t, 1), "cradle", cr["occ"], cr.get("res"), "moves", [(x.get("id"), x.get("to")) for x in hive.get("moves") or ()])
print("she is in", T.where(H, nid))
