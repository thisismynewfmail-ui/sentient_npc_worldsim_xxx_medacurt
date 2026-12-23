"""What an exit rule can read of the device and of her hold: three rules that ought to hold, run through a decision."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins()
def moved(rule, set_=None, world=False):
    install(exit=[(rule, ("berth",), "test")], entry=[["med.strain", "<", 0.99]])
    H, hive, devs = TE.hive_with(AROUND + [("demo", 2, 1), ("berth", 1, 0), ("berth", 1, 0)], seed=4, lumen=30)
    dev = [d for d in hive["devices"].values() if d["kind"] == "demo"][0]
    hive["cantor"] = unit(H, hive, "uC", "cantor") or "uC"
    nid = dev["occ"][0]
    if set_:
        set_(H, hive, dev, nid)
    if world:
        n = HS.npc_of(H, nid); n.d["med"].update(H.s.npcs.index[nid]["med"])
        ah = HS.hold_in(H, hive, dev, n, 0); ah["hits"] = 9.0
        ah["end_t"] = H.now() + 1e6
    for i in range(int(4 * GH / 20)):
        H.s.clock.t += 20.0
        if set_:
            set_(H, hive, dev, nid)
        beat2.run(H, hive, 20.0, H.now())
        if nid not in dev["occ"] or any(o.get("id") == nid for o in (hive.get("orders") or []) + (hive.get("moves") or []) if isinstance(o, dict)):
            return "moved after %.1f gh" % ((i + 1) * 0.4)
    return "never in 4 gh"
sp = lambda H, hive, dev, nid: dev.setdefault("proc", {}).update(ripe=1.0)
sm = lambda H, hive, dev, nid: H.s.npcs.index[nid]["med"].update(hush=0.5)
print("med.hush >= 0.4            :", moved([["med.hush", ">=", 0.4]], sm))
print("dev.proc.ripe >= 1         :", moved([["dev.proc.ripe", ">=", 1.0]], sp))
print("dev.st.run >= 0            :", moved([["dev.st.run", ">=", 0.0]]))
print("ah.hits >= 5 out of world  :", moved([["ah.hits", ">=", 5.0]]))
print("ah.hits <= 5 out of world  :", moved([["ah.hits", "<=", 5.0]]))
print("notes.ripe_n               :", end=" ")
try:
    print(moved([["notes.falter", ">=", 1.0]], lambda H, hive, dev, nid: CANTOR.note(hive, nid, "falter", n=1, now=H.now())))
except Exception as e:
    print(e)
