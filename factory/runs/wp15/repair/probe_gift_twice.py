"""Repair probe (WP-15): a gift put into a stock chest is shown twice (the stock chest keeps it, the hoard chest shows
it the same pass): taking both copies within one pass duplicates it?  Run from the worktree root."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
from sentient.items import items as I
from sentient.hollow import logistics as L

H, hive = T.rig()
hive["vault_q"] = []
T.hall(H, hive); H.logi.mirror(hive)
v = [tuple(c) for c in hive["a"]["vaults"]]
t3 = T.tile_of(H, v[3])
free = [i for i, s in enumerate(t3["inv"]) if s is None]
t3["inv"][free[0]] = I.make("necklace", 1)
with T.Alarms():
    H.logi.mirror(hive)                     # the gift booked: into the hoard; the hoard chest written with it
t3 = T.tile_of(H, v[3]); t4 = T.tile_of(H, v[4])
shown = (T.inv_count(t3, "necklace"), T.inv_count(t4, "necklace"))
got = 0
for t in (t3, t4):                          # the player takes the necklace from both chests before the next pass
    for i, s in enumerate(t["inv"]):
        if s and s["k"] == "necklace":
            got += s["n"]; t["inv"][i] = None
with T.Alarms():
    H.logi.mirror(hive)
left = L.stock_items(hive, "necklace")
print("gift: shown in chest 3 and the hoard chest %s; the player took %d; the hoard holds %d; looted %s -> %s"
      % (shown, got, left, hive["eco"]["stats"].get("looted"), "DUPLICATED" if got > 1 else "ok"))
