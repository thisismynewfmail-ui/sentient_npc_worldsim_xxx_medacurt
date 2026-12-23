"""R-11's fixture hives timed n times in the tree it is started from: r11_time.py <n>"""
import os, sys, io, contextlib
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
n = int(sys.argv[1]); sys.argv = sys.argv[:1]
import test_hollow_registry as T
from sentient.hollow import devices
for i in range(n):
    with contextlib.redirect_stdout(io.StringIO()):
        dt, sh = T.processor(lambda: T.r11_world(20261214))
    print("%.2f s, %.1f fixed works of %.1f ms" % (dt, sh, 1000 * dt / sh), flush=True)
