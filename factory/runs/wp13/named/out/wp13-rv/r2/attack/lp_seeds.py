"""looks_places of the proposed suite over many seeds in one process (cwd = fixtry/): no seed may give a red."""
import contextlib, importlib.util, io, os, sys, time
ROOT = os.getcwd(); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("tfw2", os.path.join(ROOT, "tests", "test_hollow_framework2.py"))
FW = importlib.util.module_from_spec(spec); spec.loader.exec_module(FW)
t0 = time.process_time(); bad = []
for i in range(40):
    FW.FAILS.clear()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        FW.looks_places(20261218 + i * 101)
    if FW.FAILS:
        bad.append((i, FW.FAILS[:2]))
print("40 seeds, red:", bad, "%.1f s of CPU" % (time.process_time() - t0))
