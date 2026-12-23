"""wp14r3-v: the suite's birth section alone (tests/test_hollow_town_watch.py sec_birth_clear, unchanged), for the mutated
trees: green on the branch, red where a guard is taken out.  Run from a tree's root through hrun (heavy)."""
import importlib.util
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("ttw", os.path.join(ROOT, "tests", "test_hollow_town_watch.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
T.SECTIONS = [(n, f) for n, f in T.SECTIONS if f.__name__ == "sec_birth_clear"]
assert len(T.SECTIONS) == 1
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(T.main())
