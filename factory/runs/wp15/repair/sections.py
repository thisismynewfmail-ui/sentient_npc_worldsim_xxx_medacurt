"""Run tests/test_hollow_logistics.py section by section (each under a 10 s alarm) in the tree it is run from:
the new checks against old code show which fail before the fix.  PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import os, signal, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T

class Slow(Exception):
    pass

def on(*a):
    raise Slow()

signal.signal(signal.SIGALRM, on)
for name in [n for n in dir(T) if n.startswith("sec_")]:
    n0 = len(T.FAILS)
    signal.alarm(10)
    try:
        getattr(T, name).__wrapped__() if hasattr(getattr(T, name), "__wrapped__") else getattr(T, name)()
    except Slow:
        T.FAILS.append("%s: HUNG (still running after 10 s)" % name)
        print("FAIL %s: HUNG (still running after 10 s)" % name)
    finally:
        signal.alarm(0)
    print("== %s: %d FAIL" % (name, len(T.FAILS) - n0))
print("TOTAL FAILS %d" % len(T.FAILS))
