"""WP-22 verifier probe 13: an out-of-world handover's swap carried out (the two moves allocate makes, outgoing first):
does the incoming woman's background.move to the Heart land a pending move?  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import alloc as A     # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

GD = T.GD
HS = T._hs()
T.live_kind("sx_heart", **T.HEART_ROW)
try:
    HS_, H, hive, ids = T._world(2, kinds=("berth", "cradle", "organ"))
    for _ in range(3):
        HS.device(H, hive, "berth", deck=2)
    hd = HS.device(H, hive, "sx_heart", deck=2)
    o = HS.woman(H, "hO", seed=11)
    nw = HS.woman(H, "hN", seed=12)
    for n in (o, nw):
        n.d["taken"] = {"hive": hive["id"], "stage": "held", "t": H.now() - 5 * GD}
        H.s.npcs._write(n.d)
    HS.hold_out(H, hive, hd, o, 0)
    bd, slot = T._free_place(H, hive, "berth")
    HS.hold_out(H, hive, bd, nw, slot)
    for nid in ("hO", "hN"):
        if nid not in hive["captives"]:
            hive["captives"].append(nid)
    cs = C._cs(hive)
    s = C.snapshot(H, hive, H.now(), cs)
    rest, rslot = T._free_place(H, hive, "berth")
    moves = [A.Move("hO", rest["id"], "berth", "handover", 3, (), "bg", None),
             A.Move("hN", hd["id"], "sx_heart", "handover", 3, ("sx_heart",), "bg", None)]
    moved = C._carry_out(H, hive, cs, s, moves, H.now())
    pend = {m.get("id"): m.get("to") for m in hive.get("moves") or ()}
    from sentient.hollow import background as BG
    print(("ok   " if "hN" in pend else "BAD  ") + "P21 an out-of-world handover's two moves carried out: moved %r, pending %r "
          "(background.move for the incoming: %r)" % (sorted(moved), pend, BG.move(H, hive, "hN", hd["id"], why="probe",
                                                                                   prio=3, now=H.now())))
finally:
    T.forget_live("sx_heart")
