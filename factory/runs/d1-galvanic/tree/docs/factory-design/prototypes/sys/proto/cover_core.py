"""Which core/skirt columns hold plan cells above the stamp's fill band bottom (scratch)."""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check
from grid import B, UNDEF
for size in ("small", "medium", "large"):
    h = check.build(1234, "harvest", size)
    g = h.g
    cols = h.columns()
    hi = collections.Counter()
    bad = {}
    outside_top = -99
    for x in range(g.x0, g.x0 + g.nx):
        for z in range(g.z0, g.z0 + g.nz):
            top = None
            for y in range(-1, g.y0 - 1, -1):
                if g.defined(x, y, z):
                    top = y
                    break
            if top is None:
                continue
            c = cols.get((x, z))
            if c is None:
                outside_top = max(outside_top, top)
                continue
            fill_to, clear_from, _ = c
            bottom = fill_to - 6
            if top >= bottom:
                bad[(x, z)] = top
    # group bad columns into boxes by connected components
    seen = set()
    comps = []
    for c in sorted(bad):
        if c in seen:
            continue
        comp = [c]
        seen.add(c)
        st = [c]
        while st:
            q = st.pop()
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (q[0] + d[0], q[1] + d[1])
                if n in bad and n not in seen:
                    seen.add(n)
                    comp.append(n)
                    st.append(n)
        xs = [p[0] for p in comp]
        zs = [p[1] for p in comp]
        tops = [bad[p] for p in comp]
        # which room names cover those columns
        names = set()
        for p in comp:
            for k, v in h.rooms.items():
                b = v["box"]
                if b[0] <= p[0] <= b[3] and b[2] <= p[1] <= b[5] and b[1] < 0:
                    names.add(k)
        comps.append((len(comp), min(xs), max(xs), min(zs), max(zs), min(tops), max(tops), sorted(names)[:6]))
    print(size, "columns in core+skirt with plan cells at or above the fill band bottom:", len(bad),
          "; highest defined below 0 outside core+skirt:", outside_top)
    for c in sorted(comps, key=lambda t: -t[0]):
        print("   ", c)
