"""(o) RELEASE's order: the device whose women are nearest their exit goes first - in the world; out of it ah is None."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
def first(seen):
    H, hive, devs = TE.hive_with([("sx_gen", 3, 0), ("demo", 2, 1), ("demo", 2, 1)], seed=3, lumen=0)
    hive["doctrine"], hive["lumen"] = "harvest", 0
    a, b = devs[1], devs[2]
    now = H.now()
    ends = {a["id"]: now + 20 * GH, b["id"]: now + 2 * GH}           # b's woman is nearest her exit: b should go first
    for d in (a, b):
        nid = d["occ"][0]
        H.s.npcs.index[nid]["taken"]["end_t"] = ends[d["id"]]
        if seen:
            n = HS.npc_of(H, nid); ah = HS.hold_in(H, hive, d, n, 0); n.d["ahold"]["end_t"] = ends[d["id"]]
            H.s.npcs.index[nid]["taken"]["end_t"] = ends[d["id"]]
    for dv in hive["devices"].values():
        if dv["kind"] == "sx_gen": dv["on"] = False
    hive["eco"]["power"]["bank"][:] = [0.10, 0.10, 0.10]
    order = []
    o0 = ECO._Window.release_one
    def spy(self, d):
        r = o0(self, d)
        if r: order.append((r, round(self.t - now, 2)))
        return r
    ECO._Window.release_one = spy
    for i in range(6):
        with TB.Frozen():
            HS.run(H, hive, 1.0, dt=1.0)
    ECO._Window.release_one = o0
    return order
print("a =", "h1:demo:101 (ends in 20 gh), b = h1:demo:102 (ends in 2 gh)")
print("in the world :", first(True))
print("out of it    :", first(False))
