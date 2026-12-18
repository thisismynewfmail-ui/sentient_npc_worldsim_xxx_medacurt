"""No duck spots (scratch): every reached cell has standing headroom (>= nav.STAND_H), on every doctrine x size."""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/plan/proto_amended")
import check, table
from sentient.ai import nav
for size in ("small", "medium", "large"):
    for d in table.DOCTRINES:
        h = check.build(1234, d, size)
        R, w = check.walks(h, verbose=False)
        duck = []
        for c in R:
            ok = nav.node_ok(w, *c)
            if ok and ok[1] < nav.STAND_H:
                duck.append(c)
        under = [c for c in duck if c[1] < 1]
        print("%-6s %-9s reached %d, duck spots %d (underground %d) e.g. %s" % (size, d, len(R), len(duck), len(under),
                                                                              sorted(duck)[:5]))
