"""Coordinator probe: where does the server hold the wheel's three walkers - on the blueprint's walker cells (real hives)
versus Dynamo.body_at's fallback (a device record without 'walk', as WP-18's server_geometry() builds it)?"""
import sys, os
sys.path.insert(0, os.getcwd())
from sentient.hollow import devices as HD
from sentient.hollow import hive_gen
HD.load_kinds()
K = HD.KINDS["dynamo"]
print("DIRS-like facing table check; dev_basic Dynamo.body_at fallback vs walk cells")
# a v1 blueprint
bp = None
for name in ("generate", "build", "make_blueprint", "blueprint"):
    if hasattr(hive_gen, name):
        bp = name
print("hive_gen entry points:", [n for n in dir(hive_gen) if not n.startswith('_')][:40])
