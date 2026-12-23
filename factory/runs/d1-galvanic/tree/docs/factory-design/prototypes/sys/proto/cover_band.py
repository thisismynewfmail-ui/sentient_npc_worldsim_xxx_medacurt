"""Core + skirt columns: how many band cells (the stamp's own fill, written whatever the land) lie over the plan's highest
cell below the surface - the cover the stamp guarantees without any land (scratch)."""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check
for size in ("small", "medium", "large"):
    h = check.build(1234, "harvest", size)
    g = h.g
    cols = h.columns()
    hist = collections.Counter()
    thin = []
    openings = 0
    for (x, z), (fill_to, clear_from, top) in cols.items():
        tops = [y for y in range(g.y0, 0) if g.defined(x, y, z)]
        if not tops:
            continue
        t = max(tops)
        # an opening: the plan's cells reach up to the surface layer (-1 or 0) - shafts, stairs, the ramp, the apron
        if t >= -1:
            openings += 1
            continue
        band = [y for y in range(fill_to - 6, fill_to + 1) if y > t and not g.defined(x, y, z)]
        from grid import B
        solid_plan = [y for y in range(t + 1, 1) if g.defined(x, y, z) and g.get(x, y, z) and B.SOLID[g.get(x, y, z)]]
        n = len(band) + len(solid_plan)
        hist[min(n, 7)] += 1
        if n < 3:
            thin.append(((x, z), t, fill_to, n))
    print(size, "columns by band cover over the plan's top:", dict(sorted(hist.items())), "| openings to the surface:",
          openings, "| under 3:", len(thin), thin[:8])
