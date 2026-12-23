"""MB3/MB4/MB9 against the WHOLE registry suite (every section) and framework2: still green?"""
import contextlib, importlib.util, io, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tests", path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
RG = load("treg", "test_hollow_registry.py")
FW = load("tfw2", "test_hollow_framework2.py")
from sentient.hollow import devices as D, kindspec as K
def run_main(mod):
    mod.FAILS.clear()
    argv = sys.argv[:]
    sys.argv = [mod.__file__]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                mod.main()
            except SystemExit:
                pass
    finally:
        sys.argv = argv
    return list(mod.FAILS)
def run(name, apply, undo):
    apply()
    try:
        a, b = run_main(RG), run_main(FW)
    finally:
        undo()
    print(("CAUGHT " if (a or b) else "MISSED ") + name, (a + b)[:1])
okw = K.kinds_with_hook
run("MB3 _order: no feeders", lambda: setattr(K, "kinds_with_hook", lambda hook, gen=1: () if hook == "serve" else okw(hook, gen)), lambda: setattr(K, "kinds_with_hook", okw))
ohf = D.held_flags
run("MB4 devices.held_flags all False", lambda: setattr(D, "held_flags", lambda kind, gen=1: {"sitting": False, "working": False, "lies": False}), lambda: setattr(D, "held_flags", ohf))
from sentient.hollow import gallery as G
src = open(G.__file__).read()
ors = K.rested
def a9():
    def bad(med, for_kinds=(), purged=False, gen=1, body=None):
        import traceback
        st = traceback.extract_stack(limit=3)
        if any(f.name == "_rested" and f.filename.endswith("gallery.py") for f in st):
            for_kinds = tuple("staff" if f == "show" else f for f in for_kinds)
        return ors(med, for_kinds, purged, gen, body)
    K.rested = bad
run("MB9 gallery._rested: staff gate for show (only the gallery's call)", a9, lambda: setattr(K, "rested", ors))
