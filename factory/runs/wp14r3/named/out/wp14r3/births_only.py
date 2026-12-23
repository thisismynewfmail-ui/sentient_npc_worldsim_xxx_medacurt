"""The suite's two birth sections alone, for the mutated trees. Run from a tree's root."""
import importlib.util, os, sys
ROOT = os.getcwd(); sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("ttw", os.path.join(ROOT, "tests", "test_hollow_town_watch.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
T.SECTIONS = [(n, f) for n, f in T.SECTIONS if f.__name__ in ("sec_birth_clear", "sec_one_child")]
assert len(T.SECTIONS) == 2
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(T.main())
