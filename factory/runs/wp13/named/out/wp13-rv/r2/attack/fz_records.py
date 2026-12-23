"""FZ (my own attack, focus 1): a systematic fuzz of the saved records - every key of a device record (v1's and a
generator-v2 record's), the hive's own keys, the ahold and the index mirror - with junk of every JSON shape, through
every path a load and the first seconds after it run: index_hive (outside any try in the restore), HollowManager._heal,
a join's send_states (how many of the hive's three devices go out), the chunk hook, a push, the held update of a live
woman, the devices at work, the background cursor, and the ways out and in (release, release_record, put_record).
Outcome per case and op: "ok" (with what was sent), or the exception and where; errors swallowed by errors.report are
listed too.  Runs on any tree (cwd = the tree's root), writes JSON to the path given; fz_diff.py compares two trees.
"""
import contextlib, copy, io, json, math, os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.world import blocks as B
from sentient.hollow import devices as D
from sentient.hollow.manager import HollowManager
from sentient.core import errors as ERR
try:
    from sentient.hollow import background as BG
except Exception:
    BG = None

import pickle
from sentient.life import npc as NPCM
_make, _memo = NPCM.make_npc, {}


def _made(rng, nid, *a, **kw):
    """make_npc once a woman (the same draws every time), a fresh copy per setup: the fuzz's speed."""
    if nid not in _memo:
        _memo[nid] = pickle.dumps(_make(rng, nid, *a, **kw))
    return pickle.loads(_memo[nid])


NPCM.make_npc = _made
NAN = float("nan")
INF = float("inf")
JUNK = [("None", None), ("5", 5), ("-1", -1), ("True", True), ("False", False), ("2.5", 2.5), ("nan", NAN),
        ("'x'", "x"), ("[]", []), ("{}", {}), ("[1]", [1]), ("['x']", ["x"]), ("[None]", [None]),
        ("[['x',0,0,0]]", [["x", 0, 0, 0]]), ("[[nan..]]", [[NAN, 0.0, 0.0, 0.0]]),
        ("[[1,2]]", [[1, 2]]), ("[1.5,2.5,'z']", [1.5, 2.5, "z"]), ("[nan,1,2]", [NAN, 1, 2]), ("{'a':1}", {"a": 1}),
        ("[{'cell':5,'dev':'x'}]", [{"cell": 5, "dev": "x"}]), ("[[1,2,3,4]]*3", [[1, 2, 3, 4]] * 3)]


class World:
    """The devices' blocks are there and their chunks loaded."""
    def __init__(self):
        self.b, self.t = {}, {}

    def get(self, x, y, z):
        try:
            return self.b.get((x, y, z), 0)
        except TypeError:
            return 0

    def get_meta(self, *a):
        return 0

    def get_tile(self, x, y, z):
        return self.t.get((x, y, z))

    def update_tile(self, x, y, z, t, notify=False):
        self.t[(x, y, z)] = t
        return True


class Chunk:
    def __init__(self, cx, cz, w):
        self.cx, self.cz, self.w = cx, cz, w

    def get_tile(self, x, y, z):
        return None


def setup(kind, hold, v2=False):
    """A hive of three devices (the junk goes into the middle one), a woman held in each - in the world, or out."""
    H = HS.stand_h()
    H.s.world = World()
    H.s.player.pos = [8.5, 47.0, 8.5]
    hive = HS.v1_hive(H, hid="jk", doctrine="harvest")
    if v2:
        hive["gen"] = 2
    devs = [HS.device(H, hive, "cocoon", i=1, a=[2, 46, 0]), HS.device(H, hive, kind, i=2, a=[6, 46, 0]),
            HS.device(H, hive, "frame", i=3, a=[10, 46, 0])]
    for d in devs:
        H.s.world.b[tuple(d["a"])] = B.HOLLOW_DEVICE[d["kind"]]
    wom = []
    for j, d in enumerate(devs):
        n = HS.woman(H, "w%d" % j, seed=20 + j)
        if hold == "in":
            HS.hold_in(H, hive, d, n, 0)
        else:
            assert HS.hold_out(H, hive, d, n, 0) is None
        wom.append(n)
    H.s.sent[:] = []
    return H, hive, devs, wom


def where(e):
    tb = traceback.extract_tb(e.__traceback__)
    fr = [f for f in tb if os.sep + "sentient" + os.sep in f.filename]
    f = (fr or tb)[-1]
    return "%s in %s:%s" % (type(e).__name__, os.path.basename(f.filename), f.name)


def errs():
    return dict(ERR.counts())


def sent(H):
    return [m for _, m in H.s.sent if isinstance(m, dict) and m.get("t") == "hdev_state"]


def strict(m):
    try:
        json.dumps(m, allow_nan=False)
        return True
    except (TypeError, ValueError):
        return False


def op_index(H, hive, devs, wom, dev):
    H.devices.index_hive(hive)
    return "indexed"


def op_heal(H, hive, devs, wom, dev):
    HollowManager._heal(H)
    return "held %d" % sum(1 for d in hive["devices"].values() if isinstance(d, dict) for o in (d.get("occ") or ()) if o) \
        if all(isinstance(d.get("occ"), (list, type(None))) for d in hive["devices"].values()) else "?"


def op_join(H, hive, devs, wom, dev):
    H.devices.send_states(None)
    s = sent(H)
    return "sent %d clean %d" % (len(s), sum(1 for m in s if strict(m)))


def op_chunk(H, hive, devs, wom, dev):
    H.devices._on_chunk(Chunk(0, 0, H.s.world))
    s = [m for m in H.s.app.sent if m.get("t") == "hdev_state"]
    return "pushed %d clean %d" % (len(s), sum(1 for m in s if strict(m)))


def op_push(H, hive, devs, wom, dev):
    H.devices.push(devs[1]["id"])
    return "pushed"


def op_held(H, hive, devs, wom, dev):
    for n in wom:
        H.devices.update_held(n, 0.1, 0.0, H.now())
    return "held %s" % [bool(n.d.get("ahold")) for n in wom]


def op_step(H, hive, devs, wom, dev):
    H.devices.step(0.1, H.now())
    return "stepped"


def op_work(H, hive, devs, wom, dev):
    H.s.clock.t += 60.0
    H.devices.work(hive, 60.0, H.now())
    return "worked"


def op_bg(H, hive, devs, wom, dev):
    if BG is None or not hasattr(BG, "work_one"):
        return "n/a"
    H.s.clock.t += 60.0
    for d in list(hive["devices"].values()):
        BG.work_one(H, hive, d, H.now())
    return "worked"


def op_release(H, hive, devs, wom, dev):
    H.devices.release(wom[1], "admin")
    return "out %s" % (not wom[1].d.get("ahold"))


def op_release_record(H, hive, devs, wom, dev):
    H.devices.release_record("w1", "admin")
    return "out %s" % (not (H.s.npcs.records["w1"].get("ahold")))


def op_put_record(H, hive, devs, wom, dev):
    H.devices.release_record("w0", "admin")
    r = H.devices.put_record("w1", devs[0]["id"], 0, by="a1")
    r2 = H.devices.put_record("w0", devs[1]["id"], 0, by="a1")
    return "moved %s, in %s" % (r, r2)


def op_misc(H, hive, devs, wom, dev):
    H.devices.capacity(hive); H.devices.held_count(hive); H.devices.devices_of(hive, "frame"); H.devices.at([1, 2, 3])
    H.devices.at(devs[1]["a"] if isinstance(devs[1].get("a"), list) else [0, 0, 0])
    return "read"


OPS = {"in": [("index", op_index), ("heal", op_heal), ("join", op_join), ("chunk", op_chunk), ("push", op_push), ("held", op_held),
              ("release", op_release), ("misc", op_misc)],
       "out": [("index", op_index), ("heal", op_heal), ("join", op_join), ("work", op_work), ("bg", op_bg),
               ("release_record", op_release_record), ("put_record", op_put_record)]}

DEV_KEYS = ["id", "kind", "a", "f", "stand", "room", "hall", "slots", "occ", "cfg", "st", "on", "v", "out", "t", "deck", "body",
            "walk", "looks", "g", "proc", "p", "locks", "sab", "sc", "fp", "hub", "gut", "spire", "wheel", "hang", "peal", "sp",
            "path", "var", "broken", "fault", "wt", "ws", "cells"]
HIVE_KEYS = ["consoles", "gen", "size", "power", "eco", "decks", "deck_power", "lumen", "grown", "edits", "captives", "doctrine", "stands",
             "orders", "pens", "seed"]
AH_KEYS = ["slot", "end_t", "t", "last", "kind", "at", "yaw", "m", "how", "hive", "ease", "by"]
IX_KEYS = ["hl", "med", "taken", "failing", "age", "sex"]


def one(target, key, val, hold, op, fn, kind="frame", v2=False):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        H, hive, devs, wom = setup(kind, hold, v2)
        val = copy.deepcopy(val)
        if target == "dev":
            devs[1][key] = val
        elif target == "hive":
            hive[key] = val
        elif target == "ahold":
            if hold == "in":
                wom[1].d["ahold"][key] = val
            else:
                H.s.npcs.records["w1"]["ahold"][key] = val
        elif target == "index":
            H.s.npcs.index["w1"][key] = val
        e0 = errs()
        try:
            r = "ok " + str(fn(H, hive, devs, wom, devs[1]))
        except Exception as e:
            r = "RAISE " + where(e)
        new = sorted("%s" % (k,) for k, v in errs().items() if e0.get(k) != v)
    return r, new


def main(path):
    out = {}
    n = 0
    for target, keys in (("dev", DEV_KEYS), ("hive", HIVE_KEYS), ("ahold", AH_KEYS), ("index", IX_KEYS)):
        for v2 in ((False, True) if target in ("dev", "hive") else (False,)):
            for key in keys:
                for label, val in JUNK:
                    for hold, ops in OPS.items():
                        for name, fn in ops:
                            if v2 and target == "dev" and name not in ("index", "join", "chunk", "push"):
                                continue
                            r, new = one(target, key, val, hold, name, fn, v2=v2)
                            out["%s%s|%s|%s|%s" % (target, "2" if v2 else "", key, label, name)] = [r, new]
                            n += 1
    with open(path, "w") as f:
        json.dump(out, f)
    print("cases", n, "->", path)


if __name__ == "__main__":
    main(sys.argv[1])
