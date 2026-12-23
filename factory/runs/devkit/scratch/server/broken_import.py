"""A kind's own module that fails to import: what is registered afterwards?  (the finder is told, no file is written)"""
import sys; W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"; sys.path[:0] = [W, W + "/tests"]
import importlib.abc, importlib.util
class Broken(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path, target=None):
        return importlib.util.spec_from_loader(name, self) if name in ("sentient.hollow.dev_lung", "sentient.hollow.dev_loom") else None
    def exec_module(self, mod): raise SyntaxError("a slip in this file")
sys.meta_path.insert(0, Broken())
from sentient.hollow import devices as D, kindspec as KS
from sentient.core import errors
D.load_kinds()
print("lung (one of the 33) registered:", "lung" in D.KINDS, "| loom (one of the 14):", type(D.KINDS.get("loom")).__module__, "|", errors.counts())
