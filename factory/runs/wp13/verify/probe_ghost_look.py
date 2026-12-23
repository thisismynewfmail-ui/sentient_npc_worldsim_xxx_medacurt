"""Probe: a place freed by a path that does not clear the look (manager._heal on a dead occupant after a load) - does
Devices.state() publish the dead woman's look for the empty place?  And: an old save's held woman (no look written)
- does the first touch in the world ever write her look?"""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
H = HS.stand_h()
hive = HS.v1_hive(H, hid="g1", doctrine="harvest")
dev = HS.device(H, hive, "frame", i=1)
n = HS.woman(H, "w1", seed=3)
why = HS.hold_out(H, hive, dev, n)
print("put_record:", why, "occ", dev["occ"], "looks", dev.get("looks"))
print("state lk before:", H.devices.state(hive, dev)["lk"])
# she dies out of the world; the next load's _heal frees the place (manager.py's own lines)
H.s.npcs.index["w1"]["alive"] = False
from sentient.hollow.manager import HollowManager
try:
    HollowManager._heal(H)          # (the manager's own code, on the stand-in)
except Exception as e:
    print("(_heal on the stand-in raised %r: the manager.py lines replicated instead)" % e)
    slot = 0
    dev["occ"][slot] = None                                   # manager.py _heal: a dead occupant's place
    H.devices._leftovers(hive, dev, slot, "w1", None, None, "death")
print("after _heal: occ", dev["occ"], "looks", dev.get("looks"))
print("state lk after (empty place):", H.devices.state(hive, dev)["lk"])
ghost = any(l for l, o in zip(H.devices.state(hive, dev)["lk"], dev["occ"]) if l and not o)
print("GHOST LOOK PUBLISHED FOR AN EMPTY PLACE:", ghost)
