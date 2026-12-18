"""Rule D7 (scratch): every edge a player could walk off underground, by drop height: is it railed or walled?"""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/plan/proto_amended")
import check
from grid import B
from sentient.ai import nav
names = {v: k for k, v in vars(B).items() if isinstance(v, int) and k.isupper() and not k.startswith("_")}


def collides(b):
    return bool(b) and B.SOLID[b] and B.SHAPE[b] not in ("carpet", "layer")


def room_of(h, c):
    best = None
    for k, v in h.rooms.items():
        b = v["box"]
        if b[0] <= c[0] <= b[3] and b[1] - 1 <= c[1] <= b[4] and b[2] <= c[2] <= b[5]:
            vol = (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1)
            if best is None or vol < best[0]:
                best = (vol, k)
    return best[1] if best else "-"


verbose = "-v" in sys.argv
import table
runs = [(sz, "harvest") for sz in ([a for a in sys.argv[1:] if not a.startswith("-")] or ["large"])]
if "--all" in sys.argv:
    runs = [(sz, d) for sz in ("small", "medium", "large") for d in table.DOCTRINES]
for size, doctrine in runs:
    h = check.build(1234, doctrine, size)
    R, w = check.walks(h, verbose=False)
    drops = collections.Counter()
    lst = collections.defaultdict(list)
    for (x, y, z) in R:
        if y >= 1:
            continue
        on = w.get(x, y - 1, z)
        on_stairs = bool(on) and B.SHAPE[on] == "stairs"
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            f0 = w.get(nx, y, nz)
            if f0 and (collides(f0) or B.SHAPE[f0] == "stairs"):
                continue
            f1 = w.get(nx, y + 1, nz)
            if f1 and collides(f1):
                drops["opening under 2 high (not an edge)"] += 1
                continue
            if nav.node_ok(w, nx, y, nz):
                continue
            below = w.get(nx, y - 1, nz)
            if collides(below):
                key = "low headroom beside (not an edge)"
                drops[key] += 1
                continue
            yl = None
            for yy in range(y - 1, y - 40, -1):
                if nav.node_ok(w, nx, yy, nz):
                    yl = yy
                    break
            if yl is None:
                key = "void"
            else:
                d = y - yl
                if d == 1:
                    continue
                key = "drop %d" % d if d < 4 else "drop >=4"
            key += " (from stairs)" if on_stairs else ""
            drops[key] += 1
            lst[key].append(((x, y, z), (nx, nz), yl, room_of(h, (x, y, z)), names.get(on, on)))
    on_bars = sum(1 for c in R if c[1] < 1 and w.get(c[0], c[1] - 1, c[2]) == B.HOLLOW_BARS)
    print(size, doctrine, "open edges underground:", dict(drops), "| reachable cells standing on bars:", on_bars)
    for k, v in lst.items():
        rooms = collections.Counter(e[3] for e in v)
        print("   %-28s rooms %s" % (k, dict(rooms)))
        if verbose:
            for e in v[:40]:
                print("        from", e[0], "over", e[1], "lands", e[2], e[3], "on", e[4])
