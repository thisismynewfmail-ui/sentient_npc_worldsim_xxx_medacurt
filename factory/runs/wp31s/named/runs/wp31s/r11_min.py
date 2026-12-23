"""How steady is best(R-11's hives) / best(fixed work)?  r11_min.py <rounds>: rounds of 3 of each, interleaved."""
import os, sys, io, contextlib, time, json, copy, inspect
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
R = int(sys.argv[1]); sys.argv = sys.argv[:1]
import test_hollow_registry as T
from sentient.hollow import devices
def one():
    # processor() of nothing: its four fixed works' mean; so the single work is timed here by its share
    t = time.process_time(); T.processor(lambda: None); return (time.process_time() - t) / 4
for i in range(R):
    f, w = [], []
    for j in range(3):
        f.append(one())
        t = time.process_time()
        with contextlib.redirect_stdout(io.StringIO()):
            T.r11_world(20261214)
        w.append(time.process_time() - t)
    f.append(one())
    print("best %.2f s / %.1f ms = %.1f    (runs %s; works %s)" % (min(w), 1000 * min(f), min(w) / min(f), " ".join("%.2f" % x for x in w), " ".join("%.1f" % (1000 * x) for x in f)), flush=True)
