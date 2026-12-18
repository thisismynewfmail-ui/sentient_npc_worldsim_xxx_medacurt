"""Verifier probe: the monitor's own cost (CONTROLS 6.5: <= 0.1 ms) - _measure twice and _breaches for the ten-place
ward and the Orrery; an act end to end on the ward."""
import os, sys, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
sys.argv = [sys.argv[0]]
import test_hollow_panel as TP
P, DV, PM = TP.P, TP.DV, TP.PM
r = TP.Rig(kinds=("orrery", "tk_ward", "tk_lab"))
H = r.H
for kd in ("orrery", "tk_lab", "tk_ward"):
    dev = r.dev[kd]
    k, C = P.kind_of(dev, H, r.hive)
    c = P.Ctx(H, r.hive, dev, k, C, 0, r.D)
    for _ in range(20):
        m0 = P._measure(c); m1 = P._measure(c); P._breaches(c, m0, m1)
    ts = []
    for _ in range(300):
        t0 = time.perf_counter()
        m0 = P._measure(c); s = P._snapshot(c); m1 = P._measure(c); P._breaches(c, m0, m1)
        ts.append((time.perf_counter() - t0) * 1000)
    ts.sort()
    print("%-8s places %2d  monitor (2 measures + snapshot + compare) median %.3f ms" % (kd, sum(1 for o in dev["occ"] if o), ts[len(ts)//2]))
# an act end to end on the ten-place ward (its per-place lamp dial, turned up by one step each time, put back after)
dev = r.dev["tk_ward"]; r.near(dev)
conn = TP.Conn("t")
TP.open_panel(H, conn, dev, focus=0, tab="held")
ts = []
for i in range(60):
    dev["p"] = {}
    t0 = time.perf_counter()
    P.on_message(r.D, conn, {"t": "hdev_act", "pos": list(dev["a"]), "a": "dial", "slot": 0, "arg": ["lamp", 18.5], "rid": i})
    ts.append((time.perf_counter() - t0) * 1000)
ts.sort()
print("ward dial act end to end median %.3f ms, last code %s" % (ts[len(ts)//2], TP.last(H, conn, "hdev_result")["code"]))
