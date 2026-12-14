"""Light on every doctrine x size (scratch): the generator's coverage pass, then the browser's flood - dark walked cells."""
import sys, time
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check, gen2, walk, table
for size in ("small", "medium", "large"):
    for d in table.DOCTRINES:
        h = check.build(1234, d, size)
        R, w = check.walks(h, verbose=False)
        added = gen2.light_cover_bfs(h, R)
        w = walk.World(check.plan_of(h))
        t0 = time.time()
        _, dark = gen2.light_cover(h, R, w, passes=0)
        print("%-6s %-9s coverage pass added %3d nodes; flood: %d walked cells under 5 (%.1f s)" % (
            size, d, added, dark, time.time() - t0))
