"""WP-22 verifier probes (pure snapshots, the 47-kind model): run from the worktree root.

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


def cs0():
    return {"heart": {}, "after": {}, "ask": {}, "mv": {}, "view": {}}


# ---------------------------------------------------------------------------------------------------- P1
def p1_booked_after_full():
    """A woman calm at a Consoler (fear 0.1 < 0.25: the Consoler's exit 'calmer' -> shelfward; her session past its end)
    with an `after` plan back to a frame whose one place is now taken: _plan_after books her at prio 2, allocate skips
    her exits for the booking - and the booking cannot be carried out (no free place).  Does anyone move her?"""
    cons = dev("cons1", "consoler", free=0)
    fr = dev("fr1", "frame", free=0)                     # (her old place: taken since)
    shelf = dev("shelf1", "shelfward", free=5)
    w = woman("wa", st="sess", kind="consoler", dev="cons1", deck=1, since=NOW - 3 * GH, end_t=NOW - 1 * GH,
              mind={"fear": 0.1})
    s = snap([w], [cons, fr, shelf])
    cs = cs0()
    cs["after"]["wa"] = {"dev": "fr1", "why": "after", "t": NOW - 3 * GH}
    D = A._Decision(s, NOW, random.Random(1))
    aps = C.specials(s, cs, NOW, random.Random(1), D=D)
    s["appointments"] = aps
    mv = A.allocate(s, NOW, random.Random(1), D=D)
    mine = [(m.nid, m.dest, m.why, m.prio) for m in mv if m.nid == "wa"]
    # without the booking (no after plan): her exit takes her to rest
    s2 = snap([w], [cons, fr, shelf])
    mv2 = A.allocate(s2, NOW, random.Random(1))
    mine2 = [(m.nid, m.dest, m.why, m.prio) for m in mv2 if m.nid == "wa"]
    say(bool(mine), "P1 a calm woman past her Consoler session's end, booked back to a full frame: moved %r "
                    "(appointments %r); the same woman unbooked: moved %r" % (mine, aps, mine2))
    # repeat over 10 decisions: the after plan never lapses while she sits at the Consoler
    stuck = 0
    for i in range(10):
        t = NOW + 30.0 * (i + 1)
        s = snap([dict(w)], [cons, fr, shelf], now=t)
        D = A._Decision(s, t, random.Random(i))
        s["appointments"] = C.specials(s, cs, t, random.Random(i), D=D)
        mv = A.allocate(s, t, random.Random(i), D=D)
        if not [m for m in mv if m.nid == "wa"]:
            stuck += 1
    say(stuck == 0, "P1b 10 more decisions: %d of 10 left her at the Consoler past its end (the after plan kept: %r)"
                    % (stuck, cs["after"].get("wa")))


# ---------------------------------------------------------------------------------------------------- P2
def p2_booked_after_gate():
    """The same with the frame free but her gate refusing (plasma 0.3 >= the frame's 0.12): booked, refused, exits
    skipped."""
    cons = dev("cons1", "consoler", free=0)
    fr = dev("fr1", "frame", free=1)
    shelf = dev("shelf1", "shelfward", free=5)
    w = woman("wb", st="sess", kind="consoler", dev="cons1", deck=1, since=NOW - 3 * GH, end_t=NOW - 1 * GH,
              mind={"fear": 0.1}, med={"plasma": 0.3})
    s = snap([w], [cons, fr, shelf])
    cs = cs0()
    cs["after"]["wb"] = {"dev": "fr1", "why": "after", "t": NOW - 3 * GH}
    D = A._Decision(s, NOW, random.Random(1))
    aps = C.specials(s, cs, NOW, random.Random(1), D=D)
    s["appointments"] = aps
    mv = A.allocate(s, NOW, random.Random(1), D=D)
    mine = [(m.nid, m.dest, m.why, m.prio) for m in mv if m.nid == "wb"]
    say(bool(mine), "P2 booked back to a free frame her body may not enter (plasma 0.3): moved %r (appointments %r)"
                    % (mine, aps))


# ---------------------------------------------------------------------------------------------------- P3
def p3_prep_seat():
    """The next heart's prep seat at a Consoler: planned by specials - carried out by allocate?  (The Consoler's own
    entry is mind.fear >= 0.6; the next heart is chosen calm.)"""
    hdev, cons, shelf = dev("heart1", "inmost", free=0), dev("cons1", "consoler"), dev("shelf1", "shelfward", free=8)
    out = woman("ho", st="sess", kind="inmost", dev="heart1", deck=2, end_t=NOW + 0.5 * GH, since=NOW - 11.5 * GH)
    good = woman("hg")
    s = snap([out, good], [hdev, cons, shelf])
    cs = cs0()
    D = A._Decision(s, NOW, random.Random(1))
    aps = C.specials(s, cs, NOW, random.Random(1), D=D)
    s["appointments"] = aps
    mv = A.allocate(s, NOW, random.Random(1), D=D)
    got = [(m.nid, m.dest, m.why) for m in mv if m.nid == "hg"]
    say(bool(got), "P3 the next heart's prep seat: planned %r, carried out %r (her fear %.2f, the Consoler's entry "
                   "mind.fear >= 0.6)" % (aps, got, good["mind"]["fear"]))


# ---------------------------------------------------------------------------------------------------- P4
def p4_heart_gate_edges():
    """heart_ok edges: a body without energy/hunger/temp keys; an out-of-world woman in a pen; a woman with no held_h;
    a woman whose ledger nerve is fine but whose med.grade nerve is low; NaN fields."""
    s = snap([], [dev("heart1", "inmost", free=1)])
    base = woman("h0")
    cases = {
        "body {} (no energy/hunger/temp)": dict(base, body={}),
        "body None in the world": dict(base, body=None),
        "out of the world in a pen": dict(base, world=False, body=None, kind=None, dev=None, st="pen"),
        "no held_h": {k: v for k, v in base.items() if k != "held_h"},
        "held_h NaN": dict(base, held_h=float("nan")),
        "strain NaN": dict(base, med=dict(base["med"], strain=float("nan"))),
        "energy NaN": dict(base, body=dict(base["body"], energy=float("nan"))),
        "ledger nerve NaN": dict(base, ledger=dict(base["ledger"], g=dict(base["ledger"]["g"], nerve=float("nan")))),
        "ledger nerve 0.5 exactly": dict(base, ledger=dict(base["ledger"], g=dict(base["ledger"]["g"], nerve=0.5))),
        "out of the world in a berth": dict(base, world=False, body=None, kind="berth", dev="b1", st="hold"),
        "out of the world in a cradle": dict(base, world=False, body=None, kind="cradle", dev="c1", st="sess"),
        "hunger 0.39 temp 36.2 energy 0.6": dict(base, body=dict(base["body"], hunger=0.39, temp=36.2, energy=0.6)),
    }
    for name, c in cases.items():
        r = A.heart_ok(c, s)
        print("     heart_ok(%s) = %r" % (name, r))
    bad = [n for n in ("body {} (no energy/hunger/temp)", "out of the world in a pen", "no held_h", "held_h NaN",
                       "energy NaN", "ledger nerve NaN") if A.heart_ok(cases[n], s)]
    say(not bad, "P4 heart_ok fails closed on missing or junk fields (passing: %r)" % bad)


# ---------------------------------------------------------------------------------------------------- P5
def p5_tagged_heart():
    """A vacant heart while a tag lasts: never refilled (F1(2)); the handover swap still goes."""
    hdev, shelf = dev("heart1", "inmost", free=1), dev("shelf1", "shelfward", free=8)
    good = woman("hg")
    s = snap([good], [hdev, shelf], tags={"deck:2": {"until": NOW + 4 * GH, "by": "player"}})
    cs = cs0()
    D = A._Decision(s, NOW, random.Random(1))
    aps = C.specials(s, cs, NOW, random.Random(1), D=D)
    s["appointments"] = aps
    mv = A.allocate(s, NOW, random.Random(1), D=D)
    got = [(m.nid, m.dest, m.why) for m in mv if m.nid == "hg"]
    say(not got, "P5 a vacant heart under a tag: appointments %r, moves %r (none expected)" % (aps, got))


if __name__ == "__main__":
    for fn in (p1_booked_after_full, p2_booked_after_gate, p3_prep_seat, p4_heart_gate_edges, p5_tagged_heart):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            say(False, "%s raised %s: %s" % (fn.__name__, type(e).__name__, e))
    print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
