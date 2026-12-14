"""Rule D7 (scratch): every edge a player could walk off underground, by drop height: is it railed or walled?"""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check
from grid import B
from sentient.ai import nav


def collides(b):
    return bool(b) and B.SOLID[b] and B.SHAPE[b] not in ("carpet", "layer")


for size in sys.argv[1:] or ["large"]:
    h = check.build(1234, "harvest", size)
    R, w = check.walks(h, verbose=False)
    drops = collections.Counter()
    ex = {}
    for (x, y, z) in R:
        if y >= 1:
            continue
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            f0 = w.get(nx, y, nz)
            f1 = w.get(nx, y + 1, nz)
            if collides(f0) or B.SHAPE.get(f0) == "stairs" if isinstance(B.SHAPE, dict) else (f0 and (collides(f0) or B.SHAPE[f0] == "stairs")):
                continue
            if nav.node_ok(w, nx, y, nz):
                continue                      # level floor (or a stair top) beside: no edge
            # how far would she fall?
            yl = None
            for yy in range(y - 1, y - 40, -1):
                if nav.node_ok(w, nx, yy, nz):
                    yl = yy
                    break
                b = w.get(nx, yy, nz)
                if collides(b):
                    break
            if yl is None:
                key = "no floor below (void)"
            else:
                d = y - yl
                if d == 1:
                    continue                  # a one-block step down: stairs' sides and landings, allowed
                key = "drop %d" % d if d < 4 else "drop >=4"
            drops[key] += 1
            ex.setdefault(key, ((x, y, z), (nx, nz)))
    print(size, "unrailed open edges underground:", dict(drops))
    for k in drops:
        print("   ", k, "e.g. from", ex[k][0], "over", ex[k][1])
