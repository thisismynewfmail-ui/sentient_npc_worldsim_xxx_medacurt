"""Probe: does the twin harness see a death the lever causes (out of the world, and in the world)?"""
import os, sys
WT = os.environ.get("WT", os.getcwd())
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hivetwin as T
import hollowstand as HS
from sentient.hollow import economy as ECO

T._drawer_kind(); T._genset_kind()
H, hive, gs, dr = T._world(5)
hid = hive["id"]
out_ids = [nid for nid in hive["captives"] if nid not in H.s.npcs.active]
victim = out_ids[0]
print("victim (out of the world):", victim, "held in", (H.s.npcs.index[victim].get("taken") or {}).get("dev"))

def kill_out(H_, hive_):
    # as the game's own death bookkeeping does it (npcs._death / a record death): the index says dead
    sm = H_.s.npcs.index[victim]
    sm["alive"] = False
    sm["state"] = "dead"

worse, ta, tb = T.check(H, hid, kill_out, 2 * T.GAME_HOUR, seed=5)
print("lever = a death out of the world -> worse:", worse)
print("victim in base end:", victim in ta["end"]["people"], " in lever end:", victim in tb["end"]["people"])
print("CAUGHT" if any(w[1] == "alive" or "alive" in w[1] for w in worse) else "MISSED: a lever that kills a captive is not reported")

# in the world: kill one of the drawer's women through the game's own _death if the stand-in has it
def kill_in(H_, hive_):
    n = H_.s.npcs.active.get("tw_a")
    n.body.alive = False
    H_.s.npcs.index["tw_a"]["alive"] = False   # (npcs._death writes the index too)
worse2, ta2, tb2 = T.check(H, hid, kill_in, 2 * T.GAME_HOUR, seed=5)
print("lever = a death in the world -> worse:", [w for w in worse2 if w[0] == "tw_a"][:5])
print("CAUGHT" if any(w[0] == "tw_a" and "alive" in w[1] for w in worse2) else "MISSED: an in-world death is not reported")
HS.forget_kind("twin_drawer"); HS.forget_kind("twin_genset")
