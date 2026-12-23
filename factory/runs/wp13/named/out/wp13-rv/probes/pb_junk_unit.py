"""PB (re-verify, focus 1): junk and partial device records through the paths a load and the first seconds after it run
- index_hive (the restore: outside any try), tile() (every push, every chunk, a join's send_states), _update_held's
first touch, Devices.work, put/put_record/release into and out of the device, the save's copy - on the stand-in H.
For each junk case: OK, or the exception and where.  Works on any tree (base 76526d4 too: a missing function is
reported as n/a).  Run from a worktree root."""
import copy, json, os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.core import errors as ERR

CASES = {
    "looks=str": ("looks", "junk"),
    "looks=dict": ("looks", {"a": 1}),
    "looks=ints long": ("looks", [1, 2, 3, 4, 5]),
    "looks=malformed": ("looks", ["a:zz"]),
    "looks=None": ("looks", None),
    "looks=empty": ("looks", []),
    "g=str": ("g", "junk"),
    "g=list": ("g", [1, 2]),
    "g.sc=str": ("g", {"sc": "x", "ax": "y"}),
    "proc=list": ("proc", [1, 2]),
    "p=str": ("p", "x"),
    "locks=int": ("locks", 5),
    "sab=None": ("sab", None),
    "st=list": ("st", []),
    "st=None": ("st", None),
    "body=junk entry": ("body", [["x", 0, 0, 0]]),
    "body=short entry": ("body", [[1, 2]]),
    "body=None": ("body", None),
    "body=str": ("body", "xyz"),
    "body=nan": ("body", [[float("nan"), 0, 0, float("inf")]]),
    "sc=str": ("sc", "junk"),
    "sc=junk cell": ("sc", [[1, "a", 2, 0]]),
    "sc=junk f": ("sc", [[1, 2, 3, "f"]]),
    "walk=junk cell": ("walk", [[1, "a", 2]]),
    "a=floats": ("a", [3.5, 46.0, 0.25]),
    "occ short": ("occ", []),
    "deck=str": ("deck", "two"),
    "hall=list": ("hall", [1]),
}
HIVE_CASES = {
    "consoles=int": 5,
    "consoles=True": True,
    "consoles=str": "abc",
    "consoles=list ints": [1, 2],
    "consoles=bad dev": {"1,2,3": 5},
    "consoles=bad cell": {"a,b,c": "h1:frame:1"},
}
AH_CASES = {
    "ah.end_t=str": ("end_t", "x"),
    "ah.t=str": ("t", "x"),
    "ah.last=None": ("last", None),
    "ah.slot=str": ("slot", "0"),
    "ah.kind=None": ("kind", None),
}


def run(label, fn):
    try:
        r = fn()
        return "ok", r
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)
        where = "%s:%d %s" % (os.path.basename(tb[-1].filename), tb[-1].lineno, tb[-1].name) if tb else "?"
        return "RAISE %s: %s @ %s" % (type(e).__name__, str(e)[:80], where), None


def fresh(kind="frame"):
    H = HS.stand_h()
    hive = HS.v1_hive(H, hid="jk", doctrine="harvest")
    dev = HS.device(H, hive, kind, i=1, a=[3, 46, 0])
    return H, hive, dev


def device_case(key, val):
    out = {}
    H, hive, dev = fresh("frame")
    n = HS.woman(H, "jw1", seed=3)
    HS.hold_out(H, hive, dev, n, 0)
    dev[key] = copy.deepcopy(val)
    out["index_hive"] = run("index_hive", lambda: H.devices.index_hive(hive))[0]
    out["tile"] = run("tile", lambda: H.devices.tile(hive, dev))[0]
    if hasattr(H.devices, "state"):
        out["state"] = run("state", lambda: H.devices.state(hive, dev))[0]
    out["json"] = run("json", lambda: json.dumps(hive, default=str))[0]
    out["work"] = run("work", lambda: H.devices.work(hive, 1.0, H.now()))[0]
    out["release_record"] = run("release_record", lambda: H.devices.release_record("jw1", "admin"))[0]
    out["put_record"] = run("put_record", lambda: H.devices.put_record("jw1", dev["id"], 0, by="a1"))[0]
    # in the world: a live woman held in it (first touch), then let go
    H2, hive2, dev2 = fresh("frame")
    live_n = HS.woman(H2, "jw2", seed=4)
    HS.hold_in(H2, hive2, dev2, live_n, 0)
    dev2[key] = copy.deepcopy(val)
    ERR0 = dict(ERR.counts())
    st = run("update_held", lambda: H2.devices._update_held(live_n, 0.1, H2.now()))[0]
    new = {k: v for k, v in ERR.counts().items() if ERR0.get(k) != v}
    out["update_held"] = st + (" (reported: %s)" % list(new)[:2] if new else "")
    out["release"] = run("release", lambda: H2.devices.release(live_n, "admin"))[0]
    return out


def hive_case(val):
    H, hive, dev = fresh("frame")
    hive["consoles"] = copy.deepcopy(val)
    return {"index_hive": run("index_hive", lambda: H.devices.index_hive(hive))[0],
            "at": run("at", lambda: H.devices.at((1, 2, 3)))[0]}


def ah_case(key, val):
    H, hive, dev = fresh("cocoon")
    live_n = HS.woman(H, "ja1", seed=5)
    ah = HS.hold_in(H, hive, dev, live_n, 0)
    live_n.d["ahold"][key] = val
    ERR0 = dict(ERR.counts())
    st = run("update_held", lambda: H.devices._update_held(live_n, 0.1, H.now()))[0]
    new = {k: v for k, v in ERR.counts().items() if ERR0.get(k) != v}
    return {"update_held": st + (" (reported: %s)" % list(new)[:2] if new else ""),
            "snap": run("snap", lambda: H.devices.snap(live_n))[0]}


def main():
    print("tree:", ROOT)
    for label, (key, val) in CASES.items():
        try:
            res = device_case(key, val)
        except Exception as e:
            res = {"setup": "RAISE %r" % e}
        bad = {k: v for k, v in res.items() if not str(v).startswith("ok") or "reported" in str(v)}
        print("%-20s %s" % (label, "all ok" if not bad else bad))
    for label, val in HIVE_CASES.items():
        res = hive_case(val)
        bad = {k: v for k, v in res.items() if v != "ok"}
        print("%-20s %s" % (label, "all ok" if not bad else bad))
    for label, (key, val) in AH_CASES.items():
        try:
            res = ah_case(key, val)
        except Exception as e:
            res = {"setup": "RAISE %r" % e}
        bad = {k: v for k, v in res.items() if not str(v).startswith("ok") or "reported" in str(v)}
        print("%-20s %s" % (label, "all ok" if not bad else bad))


if __name__ == "__main__":
    main()
