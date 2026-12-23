"""WP-22 verifier probe 7: a vacant Heart in an unwatched hive (every woman out of the world): heart_ok passes her
(its out-of-world branch), the Heart's row entry has body clauses (False out of the world) - is the Heart ever refilled?
Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>"""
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

GH, GD = T.GH, T.GD
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "BAD  ") + what)


HS = T._hs()
T.live_kind("sx_heart", **T.HEART_ROW)
try:
    HS_, H, hive, ids = T._world(2, kinds=("berth", "cradle", "organ"))
    hd = HS.device(H, hive, "sx_heart", deck=2)
    nw = HS.woman(H, "hN", seed=12)
    nw.d["taken"] = {"hive": hive["id"], "stage": "held", "t": H.now() - 5 * GD}
    H.s.npcs._write(nw.d)
    bd, slot = T._free_place(H, hive, "berth")
    HS.hold_out(H, hive, bd, nw, slot)
    if "hN" not in hive["captives"]:
        hive["captives"].append("hN")
    hive["ledger"]["hN"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
    cs = C._cs(hive)
    s = C.snapshot(H, hive, H.now(), cs)
    c = next(x for x in s["cands"] if x["nid"] == "hN")
    D = A._Decision(s, H.now(), random.Random(1))
    kd = D.plan.kinds["sx_heart"]
    print("     hN out of the world: heart_ok %r; the row's gate (_work_ok) %r" % (A.heart_ok(c, D=D),
                                                                                A._work_ok(D, kd, c, D.ctx(c))))
    got = []
    for i in range(6):
        T._decide(C, H, hive)
        got += [(m.get("id"), m.get("to"), m.get("why")) for m in hive.get("moves") or () if m.get("to") == hd["id"]]
    say(bool(got), "P14 a vacant Heart, the only woman through heart_ok out of the world: put in over 6 decisions %r "
                   "(heart record %r)" % (got, cs["heart"].get(hd["id"])))
finally:
    T.forget_live("sx_heart")
print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
