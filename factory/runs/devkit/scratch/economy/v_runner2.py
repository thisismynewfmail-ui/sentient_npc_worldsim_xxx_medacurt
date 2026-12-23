"""The per-kind runner's newest checks (fp/wp31r) on the demo: which lines fail?"""
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
R.TE.register_standins(); R.install()
assert R.borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx") is not None
T = R.borrowed("test_hollow_kind", "tests/test_hollow_kind.py", "fp/wp31r")
only = tuple((sys.argv[1] if len(sys.argv) > 1 else "U-E,U-C,U-W").split(","))
t0 = time.process_time()
r = T.run_kind("demo", only=only)
print("%.1f s CPU" % (time.process_time() - t0), {s: sum(1 for x in r.out if x[0] == s) for s in ("ok", "FAIL", "skip")})
