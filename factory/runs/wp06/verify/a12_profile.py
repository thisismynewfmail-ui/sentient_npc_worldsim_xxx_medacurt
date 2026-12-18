"""Profile one harsh decision set (verifier)."""
import cProfile, importlib.util, os, pstats, random, sys, io
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("a12p", "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verify/a12_probe.py")
sys.argv = [sys.argv[0]]
# load the probe module without running its measurements: exec only the definitions
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verify/a12_probe.py").read()
src = "\n".join(l for l in src.splitlines() if not l.lstrip().startswith(("measure(", 'print("load"', 'if "--more"')))
g = {"__name__": "a12p", "__file__": "a12_probe.py"}
exec(compile(src, "a12_probe.py", "exec"), g)
A, NOW = g["A"], g["NOW"]
snaps = [g["harsh_somn"](s) for s in range(5)]
for s in snaps:
    A.allocate(s, NOW, random.Random(0))
pr = cProfile.Profile()
pr.enable()
for rep in range(20):
    for s in snaps:
        A.allocate(s, NOW, random.Random(rep))
pr.disable()
out = io.StringIO()
pstats.Stats(pr, stream=out).sort_stats("tottime").print_stats(18)
print(out.getvalue()[:4000])
