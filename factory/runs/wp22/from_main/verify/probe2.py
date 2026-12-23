"""WP-22 verifier probes 2: the Heart's next-heart pick against the kind's own entry; the D6 draw clock after the next
move; the out-of-world handover through decide.  Run from the worktree root:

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


def p6_heart_pick_vs_entry():
    """A vacant heart; hA passes heart_ok (energy 0.65 >= 0.6, strain 0.28 <= 0.3) but not the Heart's own entry
    (energy > 0.7, strain < 0.25), with the better nerve; hB passes both.  Over 6 decisions, does the Heart get a
    heart?"""
    hdev, shelf = dev("heart1", "inmost", free=1), dev("shelf1", "shelfward", free=8)
    hA = woman("hA", body={"energy": 0.65}, med={"strain": 0.1}, ledger={"g": {"nerve": 0.95, "c": 1.0}})
    hB = woman("hB", ledger={"g": {"nerve": 0.6, "c": 1.0}})
    cs = cs0()
    filled = []
    for i in range(6):
        t = NOW + 30.0 * i
        s = snap([dict(hA), dict(hB)], [hdev, shelf], now=t)
        D = A._Decision(s, t, random.Random(i))
        s["appointments"] = C.specials(s, cs, t, random.Random(i), D=D)
        mv = A.allocate(s, t, random.Random(i), D=D)
        filled += [(m.nid, m.dest) for m in mv if m.dest == "heart1"]
    kd = A.plan_of(T.MODEL).kinds["inmost"]
    s = snap([hA, hB], [hdev, shelf])
    D = A._Decision(s, NOW, random.Random(1))
    print("     heart_ok hA %r hB %r; the Heart's entry hA %r hB %r; next chosen %r"
          % (A.heart_ok(hA, s), A.heart_ok(hB, s), A._work_ok(D, kd, D.by_nid["hA"], D.ctx(D.by_nid["hA"])),
             A._work_ok(D, kd, D.by_nid["hB"], D.ctx(D.by_nid["hB"])), cs["heart"].get("heart1")))
    say(bool(filled), "P6 a vacant heart with one woman through both gates (hB) and a better-nerve woman through "
                      "heart_ok only (hA): filled over 6 decisions %r" % filled)


def p7_draw_clock_after_rest():
    """D6 in the hive: the Cantor's record of the draw session it put her in is her draw clock - until its next move
    of her (to rest), which overwrites cs['mv'][nid].  No live kind stamps med.draw_t (the frame included)."""
    HS, H, hive, ids = T._world(4)
    cs = C._cs(hive)
    nid = ids[0]
    cs["mv"][nid] = [round(H.now() - 5 * GH, 1), "frame"]
    s = C.snapshot(H, hive, H.now(), cs)
    c = next(x for x in s["cands"] if x["nid"] == nid)
    f1 = A.fit(c, "frame", s)
    cs["mv"][nid] = [round(H.now() - 4 * GH, 1), "berth"]        # (the Cantor moved her to rest an hour after)
    s2 = C.snapshot(H, hive, H.now(), cs)
    c2 = next(x for x in s2["cands"] if x["nid"] == nid)
    f2 = A.fit(c2, "frame", s2)
    say(f2 == 0.0, "P7 D6: drawn at a frame 5 gh ago (draw clock %r, frame fit %.3f), moved to rest 4 gh ago: draw "
                   "clock %r, frame fit %.3f (0 expected: within the daily budget)"
                   % (c["med"].get("draw_t"), f1, c2["med"].get("draw_t"), f2))
    import sentient.hollow.devices as DV
    src = open(DV.__file__).read() + open(os.path.join(ROOT, "sentient/hollow/dev_frame.py")).read()
    say("draw_t" in src, "P7b a live draw kind stamps med.draw_t (devices.py / dev_frame.py mention it: %r)"
        % ("draw_t" in src))


if __name__ == "__main__":
    for fn in (p6_heart_pick_vs_entry, p7_draw_clock_after_rest):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            say(False, "%s raised %s: %s" % (fn.__name__, type(e).__name__, e))
    print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
