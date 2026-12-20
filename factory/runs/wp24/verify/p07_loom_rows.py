"""Probe 7: the v1 Labor Loom's whisper adjacency (social.V1_SOCIAL: a row within 3.6 m) - does a real-layout hive give
loom pairs to the background pass, and do held loom workers in the world grow ties and whisper?"""
import os, sys, random, math
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
from sentient.hollow import social as SOC, kindspec as KS
random.seed(3)
H, hive = M2.v2_world(kinds=("loom", "frame", "berth"))
looms = [d for d in hive["devices"].values() if d["kind"] == "loom"]
print("looms:", len(looms), "slots each:", [len(d.get("occ") or ()) for d in looms][:6])
print("loom halls:", sorted({(d.get("hall") or d.get("room"), KS.deck_index(d)) for d in looms})[:6])
ds = sorted(round(math.dist(a["a"], b["a"]), 1) for i, a in enumerate(looms) for b in looms[i + 1:])
print("loom-to-loom distances (first 8):", ds[:8])
SOC._GROUPS.clear()
pairs = SOC._groups(hive)
lp = [p for p in pairs if (hive["devices"].get(p[0][0]) or {}).get("kind") == "loom"]
print("background pairs among looms:", len(lp), lp[:3])
