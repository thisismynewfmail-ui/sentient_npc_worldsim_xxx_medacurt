"""Chosen sections of a suite, in the tree it is started from:  some_sections.py <suite module> <section> ..."""
import importlib, os, sys, time
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
mod, names = sys.argv[1], sys.argv[2:]
sys.argv = sys.argv[:1]
T = importlib.import_module(mod)
for n in names:
    t = time.time()
    try:
        getattr(T, n)()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("FAIL %s ran (%r)" % (n, e))
    print("-- %s in %.0f s" % (n, time.time() - t), flush=True)
