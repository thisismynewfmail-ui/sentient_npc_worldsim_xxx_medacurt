"""What every reachable cell stands on (scratch): the walking-surface rule for the v2 test."""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check, walk
from grid import B
from sentient.world import blocks as BL
names = {v: k for k, v in vars(B).items() if isinstance(v, int) and k.isupper() and not k.startswith("_")}
for size in sys.argv[1:] or ["large"]:
    h = check.build(1234, "harvest", size)
    R, w = check.walks(h, verbose=False)
    by = collections.Counter()
    ex = {}
    for c in R:
        if c[1] >= 1:
            continue
        b = w.get(c[0], c[1] - 1, c[2])
        f = w.get(*c)
        key = (names.get(b, str(b)), names.get(f, str(f)) if f else "-")
        by[key] += 1
        ex.setdefault(key, c)
    print(size, "below-ground reachable cells by (support, feet block):")
    for k, n in by.most_common():
        print("   %-40s %6d  e.g. %s" % (k, n, ex[k]))
