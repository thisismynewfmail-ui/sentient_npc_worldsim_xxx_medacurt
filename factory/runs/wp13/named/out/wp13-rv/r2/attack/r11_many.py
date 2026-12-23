"""My own (R-11, R-1..R-10): the registry suite's A/B sections (the live cantor / registry sites against the frozen v1 code) on many seeds the
builder and the repairer did not run; the wall-clock checks are left out.  Run from a worktree root: r11_many.py <first seed> <count>."""
import contextlib, importlib.util, io, os, re, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
TIMING = re.compile(r"in under")
first, count = int(sys.argv[1]), int(sys.argv[2])
bad, moved, stand, n = {}, 0, 0, 0
for s in range(first, first + count):
    seed = (s * 2654435761) % 1000003 + 11
    T.FAILS.clear()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        T.v1_tables(seed)
        T.other_sites(seed)
        T.r11_world(seed)
    n += 1
    f = [x for x in T.FAILS if not TIMING.search(x)]
    m = re.search(r"\((\d+) standing\), puts \((\d+) moved\)", buf.getvalue())
    if m:
        stand += int(m.group(1)); moved += int(m.group(2))
    if f:
        bad[seed] = f
        print("BAD seed", seed, f[0][:300], flush=True)
print("seeds %d (12 + 2 fixture hives each), orders standing %d, women moved %d; seeds with a difference: %d" % (n, stand, moved, len(bad)))
print("RESULT", "OK" if not bad else "BAD")
