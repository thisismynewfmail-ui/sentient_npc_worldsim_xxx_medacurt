"""WP-25 verifier: tests/test_hollow_decks.py run with Node's default flags (without --no-concurrent-recompilation, the
builder's deviation 8), to see whether its heap bounds hold without it.

    PYTHONDONTWRITEBYTECODE=1 python3 -B decks_default_flags.py <repo> [runs]
"""
import importlib.util, subprocess, sys
repo = sys.argv[1]
runs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
sys.path.insert(0, repo); sys.path.insert(0, repo + "/tests")
spec = importlib.util.spec_from_file_location("tdecks", repo + "/tests/test_hollow_decks.py")
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
real = subprocess.run
def run(cmd, *a, **k):
    if isinstance(cmd, list):
        cmd = [c for c in cmd if c != "--no-concurrent-recompilation"]
    return real(cmd, *a, **k)
T.subprocess.run = run
rc = 0
for i in range(runs):
    T.FAILS.clear()
    print("=== run", i + 1)
    rc |= T.main()
sys.exit(rc)
