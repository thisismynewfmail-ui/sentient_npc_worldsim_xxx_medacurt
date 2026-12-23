"""Probe P9 (audit F4): a v1 Memory Loom reading at the hive's power with her will holding a little back (the usual case)
needs more than its row's 1 game hour; the session clock cuts it at 1 gh (eased, 'done'), and nothing counts the eased
session complete for scheduling - her record is not marked read, so the v1 Cantor's exit rule ('read') and the doctrine's
wants still see a reading to do (a second session, a second set of memory gaps)."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as DV, cantor as CANTOR
from sentient.life.memory import GAME_HOUR as GH

H = HS.stand_h()
if not hasattr(H.s.npcs, "entity_pos"):
    H.s.npcs.entity_pos = lambda nid: None
hive = HS.v2_hive(H, kinds=())
dev = HS.device(H, hive, "memory", deck=1, i=901)
w = HS.woman(H, "mem_goal", seed=5, age=30.0)
w.next_perceive = 1e18
a = dev["a"]
w.pos = [a[0] + 0.5, a[1], a[2] - 0.5]
H.s.npcs.active[w.id] = w
H.devices.put(w, dev["id"], 0, by="u1")
t0 = H.now()
real = CANTOR.ask
asked = []
CANTOR.ask = lambda H_, hv, d, nid, why="failing": asked.append(why) or False
try:
    while w.d.get("ahold") is not None and H.now() - t0 < 2.5 * GH:
        for _ in range(2):
            if w.d.get("ahold") is None:
                break
            H.s.tick_n += 1
            H.s.clock.t += 0.5
            H.devices.update_held(w, 0.5, 0.01, H.now())
finally:
    CANTOR.ask = real
ss = dev.get("sess") or [None]
print(json.dumps({"held_s": round(H.now() - t0, 1), "session_cap_s": GH, "asked": asked[:2],
                  "reading_progress_at_end": (w.d.get("hollow_off") or {}).get("held"),
                  "taken_read": (w.d.get("taken") or {}).get("read"), "index_read": ((H.s.npcs.index.get(w.id) or {}).get("taken") or {}).get("read"),
                  "memgaps": len((w.d.get("med") or {}).get("memgap") or []), "released_why": (w.d.get("hollow_off") or {}).get("why")}))
