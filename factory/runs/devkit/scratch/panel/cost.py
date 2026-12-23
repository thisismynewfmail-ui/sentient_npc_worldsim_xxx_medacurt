"""Scratch: how often one pass of values calls Kind.vals(), and what a pass costs in CPU time."""
import os, sys, time, collections
TREE = os.getcwd()
DEMO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "demo", "panel")
sys.path[:0] = [TREE, os.path.join(TREE, "tests"), DEMO]
sys.dont_write_bytecode = True
import gate as G
from gate import P, FZ, DV
k = G.load()
W = G.world(pack=G.PACK)
H, hive, dev = W.H, W.hive, W.dev
n = [0]
vals0 = type(k).vals
def counted(self, *a):
    n[0] += 1
    return vals0(self, *a)
type(k).vals = counted
C = P.compiled("demo"); S = P.struct(C, 3, None)
conn = FZ.Conn("c")
for tab in S.tabs:
    n[0] = 0
    P.values(H, hive, dev, 0, tab, H.devices)
    calls = n[0]
    n[0] = 0
    H.devices.on_message(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": 0, "tab": tab})
    opened = n[0]
    best = 9e9
    for _ in range(6):
        t0 = time.process_time()
        for _ in range(50):
            P.values(H, hive, dev, 0, tab, H.devices)
        best = min(best, (time.process_time() - t0) / 50 * 1e3)
    print("%-8s widgets %2d  vals() calls a pass %3d (an open: %3d)  %.3f ms CPU a pass" % (tab, len(S.view[tab]), calls, opened, best))
t0 = time.process_time()
for _ in range(500):
    vals0(k, H, hive, dev, 0, H.s.npcs.active.get(dev["occ"][0]), {})
print("one vals(): %.4f ms CPU" % ((time.process_time() - t0) / 500 * 1e3))
FZ.view(W, conn, dev, 0, "held"); n[0] = 0
ent = FZ.offers(W, conn); 
for v in ("still", "grip"):
    pass
n[0] = 0
r = FZ.act(W, conn, dev, "rest", 0, ent[("rest", 0)], None, 1)
print("one act (rest):", r.get("code"), "vals() calls", n[0])
W.H.s.clock.t += 2; W.H.s.tick_n += 40
n[0] = 0
P.tick_live(H.devices, force=True)
print("one live tick for one browser: vals() calls", n[0])
