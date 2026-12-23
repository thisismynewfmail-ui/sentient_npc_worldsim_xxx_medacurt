"""P7: does making a look from a saved record (put_record without a cache: NPC(record)) or from a live NPC draw from the
global random stream (which would shift every later draw of a v1 world against the base)?"""
import json, os, random, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
from sentient.hollow import devices as D
from sentient.life.npc import NPC
d = os.path.join(ROOT, "tests", "data", "save_v1", "npcs")
moved = []
for f in sorted(os.listdir(d)):
    if not f.startswith("n"):
        continue
    rec = json.load(open(os.path.join(d, f)))
    random.seed(99)
    s0 = random.getstate()
    look = D.look_of(rec)
    s1 = random.getstate()
    n = NPC(json.loads(json.dumps(rec)))
    random.seed(99)
    look2 = D.look_of(n)
    s2 = random.getstate()
    if s0 != s1 or random.Random(0).getstate() is None:
        moved.append((rec["id"], "record"))
    if s2 != s0:
        moved.append((rec["id"], "live"))
    assert look == look2, (rec["id"], look, look2)
print("records tried:", len([f for f in os.listdir(d) if f.startswith("n")]), " global random moved by look_of:", moved or "never")
