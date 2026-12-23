"""Where the Choir Lung stands: the plan's spec per size, its slot cells, hub and the tile geometry (read only)."""
import sys, os, json, math
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G2
from sentient.hollow import devices as D
import inspect
print([n for n in dir(G2) if not n.startswith("_")][:60])
