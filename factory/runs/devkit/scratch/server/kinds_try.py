"""kinds_demo.checks on wp31r's library (its branch's file, run from scratch) with a ten-line ctx until its runner lands."""
import sys, random, types, zlib
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import D, KS
M.mount()
path = M.ROOT + "/tests/kinds/__init__.py"
lib = types.ModuleType("kinds_lib"); lib.__file__ = path; sys.modules["kinds_lib"] = lib
exec(compile(open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/server/wp31r_lib.py").read(), path, "exec"), lib.__dict__)
class Ctx:
    kind, k, sp, seed, GH, DAY = "demo", D.KINDS["demo"], KS.SPECS["demo"], 7, 50.0, 1200.0
    def __init__(self): self.results = []
    def rng(self, tag=""): return random.Random(zlib.crc32(("%d:%s" % (self.seed, tag)).encode()))
    def check(self, ok, what): self.results.append((bool(ok), what)); return bool(ok)
    def near(self, what, got, want, rel=0.02, tol=0.0): return self.check(abs(got - want) <= max(tol, rel * abs(want)), "%s: got %.4f, want %.4f" % (what, got, want))
    def bed(self, **kw): return lib.Bed(self, **kw)
import kinds_demo
for ok, what in kinds_demo.checks(Ctx()): print("ok  " if ok else "FAIL", what)
print(M.errors.counts(), dict(D.GUARDED))
