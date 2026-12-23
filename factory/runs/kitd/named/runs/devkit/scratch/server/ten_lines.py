import sys; W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"; sys.path[:0] = [W, W + "/tests"]
import hollowstand as HS
from sentient.hollow import devices as D, economy as ECO, kindspec as KS
KEY = sys.argv[1] if len(sys.argv) > 1 else "lung"
D.load_kinds()
H = HS.stand_h()                                             # a stand-in session: clock t 5000 at 1x, nobody near, no world
hive = HS.v2_hive(H, kinds=())                               # a v2 hive with its ledger and no device
sp = {"id": "x0", "kind": KEY, "a": [20, 0, 20], "f": 0, "stand": [20, 0, 18], "room": "hub", "deck": 1, "hall": "hub"}
dev = H.devices.make(hive, sp, lambda x, y, z: (x, y, z), 0) # the real record (HS.device leaves out proc, p, locks, sab, looks, g)
hive["devices"][dev["id"]] = dev; H.devices.index_hive(hive)
n = HS.woman(H, "w0", seed=1, age=30.0); H.s.npcs.active["w0"] = n     # (HS.woman alone leaves her out of the world)
print(KEY, "live", KS.live(KEY), "| put:", H.devices.put(n, dev["id"]), "| occ", dev["occ"], "| end_t - now", (n.d["ahold"].get("end_t") or 0) - H.now())
for i in range(24):                                          # 1.2 real seconds: the first tick comes after 1.0
    H.s.tick_n += 1; H.s.clock.t += 0.05
    H.devices.update_held(n, 0.05, 0.05 / 50.0, H.now())
H.devices.work(hive, 1.2, H.now())
print("st", dev["st"], "| med", {k: v for k, v in n.d["med"].items() if v}, "|", D.GUARDED, "| out:", H.devices.release(n, "freed", by="p"), dev["occ"])
