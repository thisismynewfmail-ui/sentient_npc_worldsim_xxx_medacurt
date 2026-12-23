"""The two wall-clock checks of test_hollow_registry under load: the same work on the CPU clock and on the wall, three times.
Run from a worktree root."""
import contextlib, importlib.util, io, os, re, sys, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
sys.argv = [T.__file__]
for r in range(3):
    rows = []
    orig = T.r11_world
    def timed(seed, orig=orig):
        a, b = time.process_time(), time.time()
        try:
            return orig(seed)
        finally:
            rows.append((time.process_time() - a, time.time() - b))
    T.r11_world = timed
    T.FAILS.clear()
    a, b = time.process_time(), time.time()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            T.main()
        except SystemExit:
            pass
    T.r11_world = orig
    print("run %d (load %.1f): whole suite cpu %.2f s, wall %.2f s (limit 3); R-11 section cpu %.2f s, wall %.2f s (limit 1.5); fails %s" % (
        r + 1, os.getloadavg()[0], time.process_time() - a, time.time() - b, rows[0][0], rows[0][1], [f[:80] for f in T.FAILS]), flush=True)
