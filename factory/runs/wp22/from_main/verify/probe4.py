"""WP-22 verifier probes 4: the Heart's handover when the decision lands after the outgoing heart's session end
(0.25 gh = 12.5 clock s < the 30 s decision cadence).  Run from the worktree root:

    PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>
"""
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

NOW, GH, GD = T.NOW, T.GH, T.GD
woman, dev, snap = T.woman, T.dev, T.snap
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "BAD  ") + what)


def p10_pure(late_s):
    hdev, shelf = dev("heart1", "inmost", free=0), dev("shelf1", "shelfward", free=8)
    out = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW - late_s, since=NOW - 12 * GH)
    good = woman("hg")
    cs = {"heart": {"heart1": {"next": "hg", "chosen_t": NOW - 40.0, "prepped": NOW - 40.0}}, "after": {}, "ask": {},
          "mv": {}, "view": {}}
    s = snap([out, good], [hdev, shelf])
    D = A._Decision(s, NOW, random.Random(1))
    aps = C.specials(s, cs, NOW, random.Random(1), D=D)
    s["appointments"] = aps
    mv = A.allocate(s, NOW, random.Random(1), D=D)
    got = sorted((m.nid, m.dest, m.why, m.prio) for m in mv if m.nid in ("ho", "hg"))
    hw = [m.why for m in mv if m.nid == "ho"]
    return aps, got, hw


def p10():
    for late in (-5.0, 1.0, 10.0):
        aps, got, hw = p10_pure(late)
        say(hw == ["handover"], "P10 the outgoing heart's session ended %+.0f s before the decision: appointments %r -> "
                                "moves %r (her why must be 'handover' or her leaving reads as a heart stop)"
            % (late, aps, got))


def p11_world():
    """In the stand-in, in the world: hO's session ends (ahold end_t) 10 s before a decision; hN next.  Then the Keeper
    leads hO out (the heart empty) - a heart stop?"""
    HS = T._hs()
    T.live_kind("sx_heart", **T.HEART_ROW)
    try:
        HS_, H, hive, ids = T._world(4, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        nw = HS.woman(H, "hN", seed=12)
        HS.hold_in(H, hive, hd, o, 0)
        bd, slot = T._free_place(H, hive, "berth")
        HS.hold_in(H, hive, bd, nw, slot)
        for nid in ("hO", "hN"):
            hive["ledger"][nid] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        T._unit(H, hive, "uK", "keeper", world=True)
        T._decide(C, H, hive)                                  # (the heart's occupant seen)
        cs = hive["eco"]["cantor"]
        o.d["ahold"]["end_t"] = H.now() + 60.0                 # (her session ends in 60 s: the next heart chosen)
        T._decide(C, H, hive)
        T._decide(C, H, hive)                                  # (30 s later: 30 s before her end)
        o.d["ahold"]["end_t"] = H.now() + 20.0                 # (the next decision lands 10 s after her end)
        T._decide(C, H, hive)
        ords = [(x["id"], x["to"], x["why"], x["prio"]) for x in hive.get("orders") or ()]
        h = dict(cs["heart"].get(hd["id"]) or {})
        stumble0 = hive["eco"].get("stumble_t")
        # the Keeper leads her out: the heart empty
        hd["occ"][0] = None
        o.d.pop("ahold", None)
        H.s.npcs.active.pop("hO", None)
        T._decide(C, H, hive)
        h2 = cs["heart"].get(hd["id"]) or {}
        stopped = "stop_t" in h2 or hive["eco"].get("stumble_t") != stumble0
        say(not stopped, "P11 a session-end handover in the world, the decision 10 s after her end: orders %r; heart "
                         "record %r -> after she is led out %r, stumble %r -> %r (a heart stop for an ordinary handover)"
            % (ords, h, h2, stumble0, hive["eco"].get("stumble_t")))
    finally:
        T.forget_live("sx_heart")


if __name__ == "__main__":
    for fn in (p10, p11_world):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            say(False, "%s raised %s: %s" % (fn.__name__, type(e).__name__, e))
    print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))


def p12_world(case):
    """The Heart's woman leaves by a Cantor move whose why is not 'handover': (a) her session ends while a tag lasts
    (the 'done' exit at step 0); (b) her own exit rule fires mid-session (energy < 0.3 -> 'relieved').  Then the
    Keeper leads her out: a heart stop?"""
    HS = T._hs()
    row = dict(T.HEART_ROW)
    if case == "exit":
        row["exit"] = [[[["body.energy", "<", 0.3]], ["berth"], "relieved"]]
    T.live_kind("sx_heart", **row)
    try:
        HS_, H, hive, ids = T._world(4, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        nw = HS.woman(H, "hN", seed=12)
        HS.hold_in(H, hive, hd, o, 0)
        bd, slot = T._free_place(H, hive, "berth")
        HS.hold_in(H, hive, bd, nw, slot)
        for nid in ("hO", "hN"):
            hive["ledger"][nid] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        T._unit(H, hive, "uK", "keeper", world=True)
        T._decide(C, H, hive)
        cs = hive["eco"]["cantor"]
        if case == "tag":
            hive["eco"].setdefault("sab", {})["deck:3"] = {"until": H.now() + 4 * GH, "by": "player"}
            o.d["ahold"]["end_t"] = H.now() + 60.0
            T._decide(C, H, hive)
            T._decide(C, H, hive)
            o.d["ahold"]["end_t"] = H.now() + 20.0
        else:
            o.body.energy = 0.2
        T._decide(C, H, hive)
        ords = [(x["id"], x["to"], x["why"], x["prio"]) for x in hive.get("orders") or ()]
        h = dict(cs["heart"].get(hd["id"]) or {})
        stumble0 = hive["eco"].get("stumble_t")
        hd["occ"][0] = None
        o.d.pop("ahold", None)
        H.s.npcs.active.pop("hO", None)
        T._decide(C, H, hive)
        h2 = cs["heart"].get(hd["id"]) or {}
        stopped = "stop_t" in h2 or hive["eco"].get("stumble_t") != stumble0
        say(not stopped, "P12(%s) the Heart's woman moved out by the Cantor (orders %r; record %r) -> after she is led "
                         "out %r, stumble %r -> %r" % (case, ords, h, h2, stumble0, hive["eco"].get("stumble_t")))
    finally:
        T.forget_live("sx_heart")


for _case in ("tag", "exit"):
    try:
        p12_world(_case)
    except Exception as e:
        import traceback
        traceback.print_exc()
        say(False, "p12_world(%s) raised %s: %s" % (_case, type(e).__name__, e))
print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
