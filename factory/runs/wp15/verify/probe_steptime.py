"""Verifier probe (WP-15): the per-tick cost of Logistics.step for a gen-2 hive with no ledger (the real game today)
and a v1 hive, base vs package (run from each worktree's root). PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import os, random, sys, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import logistics as L
from sentient.world import blocks as B

class World:
    def __init__(self): self.b, self.t = {}, {}
    def get(self, x, y, z): return self.b.get((int(x), int(y), int(z)), 0)
    def get_meta(self, x, y, z): return 0
    def get_tile(self, x, y, z): return self.t.get((int(x), int(y), int(z)))
    def update_tile(self, x, y, z, d, notify=True): self.t[(int(x), int(y), int(z))] = d; return True

class E:
    def __init__(self, i, pos): self.id, self.pos, self.vel, self.item, self.rest, self.owner = i, list(pos), [0, 0, 0], {"k": "rope", "n": 1}, True, None

class Ents:
    def __init__(self, n):
        rnd = random.Random(5)
        self.items = {i: E(i, (rnd.uniform(-60, 120), rnd.uniform(20, 70), rnd.uniform(-60, 120))) for i in range(n)}
    def near(self, pos, r):
        out = []
        for e in self.items.values():
            d = sum((e.pos[k] - pos[k]) ** 2 for k in range(3))
            if d <= r * r: out.append((d, e))
        out.sort(key=lambda t: t[0])
        return [e for _, e in out]
    def remove(self, i): return self.items.pop(i, None)

def run(gen):
    H = HS.stand_h()
    H.s.world = World(); H.s.entities = Ents(300)
    a = {"vaults": [[58, 52, 3]], "gullet": [58, 52, 2]}
    if gen == 2:
        a["belt_lines"] = [{"id": "belt_d2", "deck": 2, "gullet": [74, 35, 31], "cells": [[74, 35, z, B.S] for z in range(10, 31)]},
                           {"id": "belt_d3", "deck": 3, "gullet": [9, 24, -12], "cells": [[x, 24, -12, B.W] for x in range(30, 9, -1)]}]
        a["gullets"] = [{"id": "g1", "deck": 1, "a": [58, 52, 2]}, {"id": "g2", "deck": 2, "a": [74, 35, 31]}, {"id": "g3", "deck": 3, "a": [9, 24, -12]}]
        a["belts"] = [c for ln in a["belt_lines"] for c in ln["cells"]]
    hive = HS.v1_hive(H, gen=gen, r=62.0, vault_q=[], a=a)
    H.s.player.pos = [20.0, 61.0, 20.0]
    t0 = time.perf_counter()
    for i in range(2000):
        H.s.tick_n = i
        H.logi.step(0.05)
    return (time.perf_counter() - t0) / 2000 * 1000.0

print("%s: v1 hive %.3f ms a step; gen-2 hive without a ledger %.3f ms a step (300 item entities)"
      % (os.path.basename(ROOT), run(1), run(2)))
