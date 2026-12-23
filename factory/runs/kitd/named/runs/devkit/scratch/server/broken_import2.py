"""A LIVE new kind whose own module fails to import: what do make, put, the tile and the ledger do?"""
import sys; W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"; sys.path[:0] = [W, W + "/tests"]
import importlib.abc, importlib.util
class Broken(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path, target=None):
        return importlib.util.spec_from_loader(name, self) if name == "sentient.hollow.dev_lung" else None
    def exec_module(self, mod): raise SyntaxError("a slip in this file")
if "broken" in sys.argv: sys.meta_path.insert(0, Broken())
import hollowstand as HS
from sentient.hollow import devices as D, kindspec as KS
from sentient.core import errors
D.load_kinds(); errors.reset() if hasattr(errors, "reset") else None
print("registered:", "lung" in D.KINDS, "| in SPECS:", "lung" in KS.SPECS, "| live:", KS.live("lung"))
H = HS.stand_h(); hive = HS.v2_hive(H, kinds=())
spec = {"id": "x0", "kind": "lung", "a": [20, 0, 20], "f": 0, "stand": [20, 0, 18], "room": "hub", "deck": 1, "hall": "hub"}
try:
    dev = H.devices.make(hive, spec, lambda x, y, z: (x, y, z), 0); print("make ->", None if dev is None else sorted(dev)[:30])
except Exception as x:
    print("make raises", type(x).__name__, x); dev = None
if dev:
    hive["devices"][dev["id"]] = dev; H.devices.index_hive(hive)
    n = HS.woman(H, "w0", seed=1, age=30.0); H.s.npcs.active["w0"] = n
    for what, f in (("put", lambda: H.devices.put(n, dev["id"])), ("tile", lambda: H.devices.tile(hive, dev)), ("work", lambda: H.devices.work(hive, 1.2, H.now()))):
        try: print(what, "->", str(f())[:150])
        except Exception as x: print(what, "raises", type(x).__name__, x)
print(errors.counts())
