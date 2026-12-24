import sys, time
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import gen2, walk, render
t0 = time.time()
h = gen2.build_skeleton()
print("built %.2f s, defined %d" % (time.time() - t0, h.g.count_defined()))
plan = {"grid": h.g, "columns": h.columns(), "y_max": 20, "devices": h.devices}
w = walk.World(plan)
for feet in (1, -14, -25, -36):
    print("=== feet", feet)
    for ln in render.deck_plan(plan, w, feet, 15, 60, 0, 48, upper=4):
        print(ln)
