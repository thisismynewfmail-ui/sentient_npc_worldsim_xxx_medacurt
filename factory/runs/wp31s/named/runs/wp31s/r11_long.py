"""R-11's share over a fixed work as long as itself (12 pieces before, 12 after), single code and slowed 1.5 times and doubled."""
import os, sys, io, contextlib, time
sys.path.insert(0, os.path.join(os.getcwd(), "tests")); sys.path.insert(0, os.getcwd())
R = int(sys.argv[1]); sys.argv = sys.argv[:1]
import test_hollow_registry as T
from sentient.hollow import devices
def w3():
    a = []
    for _ in range(3): a += T.processor(lambda: None)[2]
    return a
def hives():
    t = time.process_time()
    with contextlib.redirect_stdout(io.StringIO()): T.r11_world(20261214)
    return time.process_time() - t
prev = w3(); sh = []
for i in range(R):
    d = hives(); nxt = w3(); sh.append(d / (sum(prev + nxt) / 24)); prev = nxt
    print("%.2f s %.1f" % (d, sh[-1]), end="  ", flush=True)
print("\nsingles %.1f..%.1f" % (min(sh), max(sh)))
b3 = [min(sh[i:i + 3]) for i in range(len(sh) - 2)]
print("best of three %.1f..%.1f; so slowed 1.5 times %.1f.., doubled %.1f.." % (min(b3), max(b3), 1.5 * min(b3), 2 * min(b3)))
