"""Run the whole registry suite in-process with one mutation applied (argv[1])."""
import copy, importlib.util, os, sys, io, contextlib
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K
which = sys.argv[1]
if which == "staff":
    K.REST_MARKS["staff"] = [c if c[0] != "med.strain" else ["med.strain", "<=", 0.35] for c in K.REST_MARKS["staff"]]
elif which == "hush":
    K.SPECS["cradle"]["exit"] = [([c if c[0] != "med.hush" else ["med.hush", ">=", 0.3] for c in r], to, why)
                                 for r, to, why in K.SPECS["cradle"]["exit"]]
elif which == "feeders":
    okw = K.kinds_with_hook
    K.kinds_with_hook = lambda hook, gen=1: () if hook == "serve" else okw(hook, gen)
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    try:
        T.main()
    except SystemExit:
        pass
fails = [l for l in buf.getvalue().splitlines() if l.startswith("FAIL")]
print(("CAUGHT " if fails else "MISSED ") + which, [f[:150] for f in fails[:2]])
