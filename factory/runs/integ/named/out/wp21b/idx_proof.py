"""Run from a checkout's root: does the factory's Cantor know that a woman was read (idx.read, the rows' exits)?"""
import sys
sys.path.insert(0, "."); sys.path.insert(0, "tests")
import hollowstand as HS
from sentient.hollow import alloc as A, cantor as C
H = HS.stand_h(); hive = HS.v2_hive(H, kinds=())
b = HS.device(H, hive, "berth", deck=1, i=901); HS.device(H, hive, "memory", deck=1, i=902)
m = HS.device(H, hive, "memory", deck=1, i=903)
w = HS.woman(H, "read_already", seed=3); HS.hold_out(H, hive, b, w)
H.s.npcs.index[w.id]["taken"]["read"] = True
u = HS.woman(H, "read_in_the_chair", seed=4); HS.hold_out(H, hive, m, u)
H.s.npcs.index[u.id]["taken"]["read"] = True
snap = C.snapshot(H, hive, H.now())
print("candidate keys:", sorted(snap["cands"][0]))
import random
hits = {}
for i in range(200):
    for p, nid, to, why in A.exits(snap, rng=random.Random(i)):
        hits.setdefault((nid, why, tuple(to)[:2]), 0); hits[(nid, why, tuple(to)[:2])] += 1
print("exits in 200 decisions:", hits)
for c in snap["cands"]: c["idx"] = dict(H.s.npcs.index[c["nid"]]["taken"])
hits = {}
for i in range(200):
    for p, nid, to, why in A.exits(snap, rng=random.Random(i)):
        hits.setdefault((nid, why, tuple(to)[:2]), 0); hits[(nid, why, tuple(to)[:2])] += 1
print("... with c['idx'] = her taken mirror:", hits)
