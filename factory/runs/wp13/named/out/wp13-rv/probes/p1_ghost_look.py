"""P1: is a place's look cleared on every way a place is freed?  (G-1: 'clears it at every release'; integration 3.8:
lk = [look | null per slot].)  Paths: (a) manager._heal at load for a dead/missing occupant (the manager's own code);
(b) a bare occ write as devices._act_kept's fallback does; (c) background.work_one (only on a tree that has WP-17's
background.py: the merged factory tip).  Prints, per path, the look left in dev['looks'] and what state() publishes."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.hollow.manager import HollowManager

def fresh(tag):
    H = HS.stand_h()
    hive = HS.v1_hive(H, hid="g" + tag, doctrine="harvest")
    dev = HS.device(H, hive, "frame", i=1, a=[3, 46, 0])
    n = HS.woman(H, "w" + tag, seed=3)
    why = HS.hold_out(H, hive, dev, n)
    return H, hive, dev, n, why

res = {}
# (a) _heal
H, hive, dev, n, why = fresh("a")
look0 = dev["looks"][0]
H.s.npcs.index[n.id]["alive"] = False
err = None
try:
    HollowManager._heal(H)
except Exception as e:
    err = repr(e)
lk = H.devices.state(hive, dev)["lk"]
res["a_heal"] = dict(put=why, look_before=bool(look0), err=err, occ=dev["occ"], looks=dev["looks"], state_lk=lk,
                     ghost=bool(lk[0]) and dev["occ"][0] is None)
# (a2) _heal for a record that is gone (index entry removed)
H, hive, dev, n, why = fresh("b")
H.s.npcs.index.pop(n.id, None)
try:
    HollowManager._heal(H)
except Exception as e:
    err = repr(e)
lk = H.devices.state(hive, dev)["lk"]
res["a2_heal_gone"] = dict(occ=dev["occ"], looks=dev["looks"], state_lk=lk, ghost=bool(lk[0]) and dev["occ"][0] is None)
# (b) a bare occ write (devices._act_kept's fallback, a restore's own write)
H, hive, dev, n, why = fresh("c")
dev["occ"][0] = None
lk = H.devices.state(hive, dev)["lk"]
res["b_bare_occ_write"] = dict(occ=dev["occ"], looks=dev["looks"], state_lk=lk, ghost=bool(lk[0]) and dev["occ"][0] is None)
# (c) background.work_one, if this tree has it
try:
    from sentient.hollow import background as BG
    has = hasattr(BG, "work_one")
except Exception:
    has = False
if has:
    H, hive, dev, n, why = fresh("d")
    H.s.npcs.index[n.id]["alive"] = False
    dev["wt"] = H.now() - 10.0
    try:
        BG.work_one(H, hive, dev, H.now())
        err = None
    except Exception as e:
        err = repr(e)
    lk = H.devices.state(hive, dev)["lk"]
    res["c_background_work_one"] = dict(err=err, occ=dev["occ"], looks=dev["looks"], state_lk=lk,
                                        ghost=bool(lk[0]) and dev["occ"][0] is None)
else:
    res["c_background_work_one"] = "no background.work_one on this tree"
# (d) Devices.work (devices.py's own path, patched by the builder) for comparison
H, hive, dev, n, why = fresh("e")
H.s.npcs.index[n.id]["alive"] = False
H.devices.work(hive, 1.0, H.now())
lk = H.devices.state(hive, dev)["lk"]
res["d_devices_work"] = dict(occ=dev["occ"], looks=dev["looks"], state_lk=lk, ghost=bool(lk[0]) and dev["occ"][0] is None)
for k, v in res.items():
    print(k, ":", v)
print("GHOSTS:", sorted(k for k, v in res.items() if isinstance(v, dict) and v.get("ghost")))
