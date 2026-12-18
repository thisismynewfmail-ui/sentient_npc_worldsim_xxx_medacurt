"""The chunk hand-off, in memory: chunk.hdev_tile patched as runs/wp13/handoff_chunk_hdev_tile.patch says and
devices.TILE_V2 = True - does test_hollow_safety's sec_tiles (payload, client_tile, edits, resyncs field for field) stay
green, and do the payload's lk and g arrive?"""
import importlib.util, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
from sentient.world import chunk as CH
from sentient.hollow import devices as D
orig = CH.hdev_tile
def patched(t):
    out = orig(t)
    if isinstance(t.get("lk"), list):
        out["lk"] = [x if isinstance(x, str) else None for x in t["lk"]]
    if isinstance(t.get("g"), dict):
        cp = lambda v: list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v
        out["g"] = {k: cp(x) for k, x in t["g"].items()}
    return out
CH.hdev_tile = patched
D.TILE_V2 = True
spec = importlib.util.spec_from_file_location("tsafe", os.path.join(ROOT, "tests", "test_hollow_safety.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
T.sec_tiles()
print("FAILS:", T.FAILS)
