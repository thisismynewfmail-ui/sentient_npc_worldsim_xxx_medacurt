"""Only the U sections of tests/test_hollow_growth.py named on the command line, in the tree it is started from; with
`live=<kind,...>` those kinds set live first (what the suite will say once their packages are merged)."""
import os, sys
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
names = [a for a in sys.argv[1:] if not a.startswith("live=")]
on = [k for a in sys.argv[1:] if a.startswith("live=") for k in a[5:].split(",") if k]
sys.argv = sys.argv[:1]
import test_hollow_growth as T
from sentient.hollow import kindspec as K
import sentient.hollow.devices                                 # noqa: F401
for k in (list(K.SPECS) if on == ["all"] else on):
    K.SPECS[k]["live"] = True
for n in names:
    try:
        getattr(T, n)()
    except Exception as e:
        print("FAIL %s ran (%r)" % (n, e))
        T.FAILS.append(n)
print("live %d; %d failure(s)" % (len(K.live_kinds()), len(T.FAILS)))
