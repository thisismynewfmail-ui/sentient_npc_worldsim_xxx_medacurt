"""LG (my own): the registry suite's R-1/R-2/R-10 section with a registered class missing (a row without its class: the
break R-2 exists for).  Which sections still run, and how does the suite end?  Run from a tree's root; nothing written."""
import contextlib, importlib.util, io, os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("treg", os.path.join(ROOT, "tests", "test_hollow_registry.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
from sentient.hollow import devices as D
ran = []
for name in ("shared_numbers rows_validate block_pin validator_refusals dsl_semantics compiled_equals_test todays_values v1_tables "
             "other_sites gallery_rested r1_r2_r10 r11_world accessors strings dump_roundtrip clean_import").split():
    fn = getattr(T, name, None)
    if fn is None:
        continue
    def wrap(fn=fn, name=name):
        def run(*a, **k):
            ran.append(name)
            return fn(*a, **k)
        return run
    setattr(T, name, wrap())
D.load_kinds()
gone = D.KINDS.pop("nexus")            # (a fixture kind: nothing of R-11 needs it)
load = D.load_kinds
D.load_kinds = lambda *a, **k: None
sys.argv = ["test_hollow_registry.py"]
out = io.StringIO()
end = None
with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
    try:
        rc = T.main()
        end = "main() returned %s" % rc
    except Exception as e:
        end = "main() CRASHED: %s: %s" % (type(e).__name__, e)
D.KINDS["nexus"] = gone
txt = out.getvalue().splitlines()
print("tree", ROOT)
print("sections run:", len(ran), ran[-7:])
print("FAIL lines:", [l[:130] for l in txt if l.startswith("FAIL")])
print("summary line:", [l for l in txt if "failure(s)" in l])
print("end:", end)
