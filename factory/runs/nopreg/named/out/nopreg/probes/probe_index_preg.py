"""Probe: is the index's `preg` reliable for a woman out of the world?  The game's own functions (NPCManager.sync_record,
_summary, release's order) on a stand-in manager; writes nothing."""
import os, sys, random, types
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
from sentient.life.npc import make_npc, NPC
from sentient.sim.npcs import NPCManager as M

d = make_npc(random.Random(3), "n1", None, None, sex="f", age=28.0)
print("record has a body of its own before she was ever in the world:", bool(d.get("body")))
mgr = types.SimpleNamespace(index={}, brains={}, loose=set(), now=lambda: 1000.0, by_town={},
                            s=types.SimpleNamespace(townreg=types.SimpleNamespace(building_at=lambda x, z: None), town_by_id={}))
for f in ("_summary", "_loc_of", "_context", "sync_record", "_note_loose"):
    setattr(mgr, f, types.MethodType(getattr(M, f), mgr))
n = NPC(d)
n.state = "active"
n.to_json()                                          # a save made before (every save, every release writes one)
mgr.index["n1"] = mgr._summary(n.d)
bp = {"father": "n2", "t0": 900.0, "due": 900.0 + 9 * 36000}
n.body.pregnant = bp                                 # npcs._intimacy: on her body and in the index at once
mgr.index["n1"]["preg"] = bp
print("just after conceiving: index preg", bool(mgr.index["n1"]["preg"]), " body", bool(n.body.pregnant))
mgr.sync_record(n)                                   # "now and then during play", and first thing in save() and release()
print("after the next sync_record: index preg", bool(mgr.index["n1"]["preg"]), " body", bool(n.body.pregnant))
rec = n.to_json()                                    # what release()/save() writes after it
print("her record as written: body.pregnant", bool(rec["body"]["pregnant"]), " index preg", bool(mgr.index["n1"]["preg"]))
