"""JR (my own, finding A's reach): a device whose saved body frame is junk - the player frees the woman in it.  Trunk or base (cwd)."""
import contextlib, io, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.world import blocks as B
from sentient.core import errors as ERR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class World:
    def __init__(self):
        self.b = {}

    def get(self, x, y, z):
        return self.b.get((x, y, z), 0)

    def get_meta(self, *a):
        return 0

    def get_tile(self, *a):
        return None

    def update_tile(self, *a, **k):
        return True


for junk in (None, ["x", 0, 0, 0], [None, 0.0, 0.0, 0.0]):
    H = HS.stand_h()
    H.s.world = World()
    H.s.player.pos = [4.5, 47.0, 4.5]
    hive = HS.v1_hive(H, hid="jr", doctrine="harvest")
    dev = HS.device(H, hive, "cocoon", i=2, a=[6, 46, 0])
    H.s.world.b[tuple(dev["a"])] = B.HOLLOW_DEVICE["cocoon"]
    n = HS.woman(H, "w1", seed=21)
    HS.hold_in(H, hive, dev, n, 0)
    n.d["taken"] = {"hive": "jr", "stage": "held", "dev": dev["id"], "slot": 0}
    H.s.npcs.index["w1"]["taken"] = dict(n.d["taken"])
    if junk is not None:
        dev["body"] = [junk]
    before = list(n.pos)
    e0 = dict(ERR.counts())
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        H.devices.release(n, "freed", by="player")
    print("body %-22s occ %s ahold %s | taken.stage %s placed %s | moved %.2f m | pose %s | reported %s" % (
        junk, dev["occ"], n.d.get("ahold"), (n.d.get("taken") or {}).get("stage"), (n.d.get("placed") or {}).get("how"),
        sum((a - b) ** 2 for a, b in zip(n.pos, before)) ** 0.5, getattr(n, "pose", None), sorted(k for k, v in ERR.counts().items() if e0.get(k) != v)))
