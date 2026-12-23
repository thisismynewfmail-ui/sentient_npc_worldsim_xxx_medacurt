"""C1 (the fixer's own confirmation of finding 1, cwd = the tree under test): the three parts of the finding on hollowstand's stand-in H.
(a) hive["consoles"] that is no map: index_hive; (b) a junk body frame: geometry, a join's send_states, a rescue; (c) a hole in the frames."""
import contextlib, copy, io, json, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.core import errors as ERR
from sentient.hollow import devices as D, stamp as ST, hive_gen as G1
from sentient.world import blocks as B

NAN, INF = float("nan"), float("inf")


def quiet(fn):
    buf = io.StringIO()
    e0 = dict(ERR.counts())
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            r = fn()
        except Exception as e:
            r = "RAISES %s: %s" % (type(e).__name__, e)
    return r, sorted(str(k) for k, v in ERR.counts().items() if e0.get(k) != v)


print("tree", ROOT, "| TILE_V2", getattr(D, "TILE_V2", None))
print("(a) consoles")
for v in (5, True, 2.5, "x", [7], [None], {"1,2": "x"}, [{"cell": 5, "dev": "frame:2"}], [{"cell": [INF, 0, 0], "dev": "frame:2"}],
          {"1e400,0,0": "frame:2"}, [{"cell": [NAN, 0, 0], "dev": "frame:2"}]):
    H = HS.stand_h()
    hive = HS.v1_hive(H, hid="c1", doctrine="labor")
    HS.device(H, hive, "frame", i=2, a=[9, 46, 0])
    hive["consoles"] = v
    r, rep = quiet(lambda: H.devices.index_hive(hive))
    print("   %-44r %s %s" % (v, r if r is not None else "indexed, by_console %r" % (H.devices.by_console,), rep))


def wheel():
    H = HS.stand_h()
    plan = G1.build_hive(4242, "labor", "medium")
    hive = HS._base_record("c1w", 7, "labor", "medium", (1000, 100, 1000))
    to_world, rot = ST.transform(hive, plan)
    spec = [d for d in plan["devices"] if d["kind"] == "dynamo"][0]
    return H, hive, H.devices.make(hive, spec, to_world, rot)


print("(b)/(c) one real wheel's record, place 0's frame replaced")
H, hive, dev = wheel()
print("   whole sc", H.devices.geometry(hive, dev)["sc"], "ax", H.devices.geometry(hive, dev).get("ax"))
for what, f in (("None", None), ("short", [1, 2]), ("word", ["x", 0, 0, 0]), ("None inside", [None, 0.0, 0.0, 0.0]), ("nan", [NAN, 0.0, 0.0, 0.0]),
                ("inf", [INF, 0.0, 0.0, 0.0]), ("a number string", ["3", 0, 0, 0]), ("true", [True, 0, 0, 0])):
    d = copy.deepcopy(dev); d.pop("g", None); d["body"][0] = f
    r, rep = quiet(lambda: H.devices.state(hive, d)["g"])
    bad = ""
    if isinstance(r, dict):
        try:
            json.dumps(r, allow_nan=False)
        except ValueError:
            bad = "NOT JSON"
    print("   %-16s %s %s" % (what, r if isinstance(r, str) else (r.get("sc"), r.get("ax")), bad))
for v in (5, "x", {"a": 1}, True):
    d = copy.deepcopy(dev); d.pop("g", None); d["body"] = v
    r, rep = quiet(lambda: H.devices.state(hive, d)["g"])
    print("   body=%-11r %s" % (v, r if isinstance(r, str) else r.get("sc")))
print("(b) a join with the junk in the first of three devices; a rescue from it")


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


for junk in (None, ["x", 0, 0, 0]):
    H = HS.stand_h()
    H.s.world = World()
    H.s.player.pos = [4.5, 47.0, 4.5]
    hive = HS.v1_hive(H, hid="jr", doctrine="harvest")
    devs = [HS.device(H, hive, "cocoon", i=1, a=[2, 46, 0]), HS.device(H, hive, "frame", i=2, a=[6, 46, 0]), HS.device(H, hive, "frame", i=3, a=[10, 46, 0])]
    for d in devs:
        H.s.world.b[tuple(d["a"])] = B.HOLLOW_DEVICE[d["kind"]]
        d.pop("g", None)
    n = HS.woman(H, "w1", seed=21)
    HS.hold_in(H, hive, devs[0], n, 0)
    n.d["taken"] = {"hive": "jr", "stage": "held", "dev": devs[0]["id"], "slot": 0}
    H.s.npcs.index["w1"]["taken"] = dict(n.d["taken"])
    if junk is not None:
        devs[0]["body"] = [junk]
    H.s.sent[:] = []
    r, rep = quiet(lambda: H.devices.send_states(None))
    got = len([m for _, m in H.s.sent if isinstance(m, dict) and m.get("t") == "hdev_state"])
    before = list(n.pos)
    r2, rep2 = quiet(lambda: H.devices.release(n, "freed", by="player"))
    print("   frame %-14s join: %s, %d of 3 sent %s | release: occ %s stage %s moved %.2f m, reported %s" % (
        junk, r, got, rep, devs[0]["occ"], (n.d.get("taken") or {}).get("stage"),
        sum((a - b) ** 2 for a, b in zip(n.pos, before)) ** 0.5, rep2))
