"""P6: a woman held in the world whose place was filled without a look (an old save's hold restored; the manager's
activation writes occ itself; hollowstand.hold_in does the same): does her first touch (_update_held) or anything after
it ever write her look?  Her live appearance is right there (no record to load)."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
H = HS.stand_h()
hive = HS.v1_hive(H, hid="q1", doctrine="harvest")
dev = HS.device(H, hive, "frame", i=1, a=[3, 46, 0])
n = HS.woman(H, "q1w", seed=11)
ah = HS.hold_in(H, hive, dev, n, 0)
dev.pop("looks", None)                       # (an old save's record: no looks)
H.s.npcs.index[n.id].pop("hl", None)         # (and no cache: she was taken before framework v2)
for i in range(40):
    H.s.tick_n += 1
    H.s.clock.t += 0.5
    H.devices.update_held(n, 0.5, 0.01, H.now())
print("first touch done:", bool(getattr(n, "ahold_rt", None) and n.ahold_rt.get("first")))
print("dev looks:", dev.get("looks"), " state lk:", H.devices.state(hive, dev)["lk"], " sm.hl:", H.s.npcs.index[n.id].get("hl"))
print("end_t set:", ah.get("end_t"), "(frame has no time cap: None expected)")
print("NO LOOK FOR A LIVE HELD WOMAN:", not any(H.devices.state(hive, dev)["lk"]))
