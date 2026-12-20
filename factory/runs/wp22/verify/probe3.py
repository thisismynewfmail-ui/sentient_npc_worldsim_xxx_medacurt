"""WP-22 verifier probes 3 (the stand-in hive): a lure that waits a day for its dose and is dropped - its bait and
coins; the out-of-world handover through decide; ask_v2 for an out-of-world woman.  Run from the worktree root:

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

GH, GD = T.GH, T.GD
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "BAD  ") + what)


def p8_wait_lure_bait():
    from sentient.hollow import economy as ECO, logistics as LOGI
    HS, H, hive, ids = T._world(6, kinds=("berth", "cradle", "organ"))
    cs = C._cs(hive)
    H.capacity_of = lambda hv: 6                           # (a full hive: the need is low - it waits for a dose)
    hive["known"] = {"t1": {"x": hive["x"] + 300, "z": hive["z"], "y": 60}}
    hive["eco"]["stock"]["serum"] = 0.0
    T._unit(H, hive, "uM", "mask")
    hive["money"] = 10.0
    LOGI.hoard_add(hive, [{"k": "ring_gold", "n": 1, "name": "Ilsa's ring"}], why="haul")
    LOGI.hoard_route(hive, 99)

    def hoard_has():
        out = []
        got = LOGI.take(hive, "bait", 1, why="probe", out=out)
        if got:
            LOGI.hoard_add(hive, out, why="probe")
            LOGI.hoard_route(hive, 99)
        return [it.get("name") for it in out]
    before = hoard_has()
    m = C._launch_v2(H, hive, "lure", "uM", "t1", random.Random(4), H.now())
    st0 = (m or {}).get("state")
    money_after_plan = hive["money"]
    # a game day passes without a dose
    H.s.clock.t += GD + 60.0
    C._missions_v2(H, hive, cs, H.now(), random.Random(5), 30.0)
    after = hoard_has()
    gone = m not in (hive.get("missions") or [])
    say(not (gone and before and not after), "P8 a lure waiting for its dose (state %r) dropped after a day (%r): the "
        "bait in the hoard before %r, after %r; money 10 -> %.0f (nothing refunded)"
        % (st0, gone, before, after, hive["money"]))


def p9_handover_out_of_world():
    """Both women out of the world: the outgoing heart's session ends within 0.25 gh; the next heart through the full
    gate in a berth.  decide: are both moved (a swap), or only the outgoing one?"""
    from sentient.hollow import background as BG
    HS = T._hs()
    T.live_kind("sx_heart", **T.HEART_ROW)
    try:
        HS_, H, hive, ids = T._world(4, kinds=("berth", "cradle", "organ"))
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        nw = HS.woman(H, "hN", seed=12)
        for n in (o, nw):
            n.d["taken"] = {"hive": hive["id"], "stage": "held", "t": H.now() - 5 * GD}
            H.s.npcs._write(n.d)
        r1 = HS.hold_out(H, hive, hd, o, 0)
        bd, slot = T._free_place(H, hive, "berth")
        r2 = HS.hold_out(H, hive, bd, nw, slot)
        for nid in ("hO", "hN"):
            if nid not in hive["captives"]:
                hive["captives"].append(nid)
            hive["ledger"][nid] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
            sm = H.s.npcs.index[nid]
            print("     %s index taken %r (hold_out %r)" % (nid, sm.get("taken"), r1 if nid == "hO" else r2))
        # the outgoing heart's session ends in 0.1 gh (the index's taken end_t, F-1's mirror)
        H.s.npcs.index["hO"]["taken"]["end_t"] = H.now() + 0.1 * GH
        cs = C._cs(hive)
        s = C.snapshot(H, hive, H.now(), cs)
        cN = next((c for c in s["cands"] if c["nid"] == "hN"), None)
        D = A._Decision(s, H.now(), random.Random(1))
        print("     hN heart_ok %r (held_h %.1f, kind %r, world %r)" % (A.heart_ok(cN, D=D), cN.get("held_h", -1),
                                                                         cN.get("kind"), cN.get("world")))
        T._decide(C, H, hive)
        pend = {m.get("id"): (m.get("to"), m.get("why")) for m in hive.get("moves") or () if isinstance(m, dict)}
        print("     pending moves %r; orders %r; heart rec %r" % (pend, hive.get("orders"), cs["heart"]))
        both = "hO" in pend and "hN" in pend
        say(both or ("hO" not in pend and "hN" not in pend),
            "P9 an out-of-world handover through decide: the outgoing and the incoming both pending (a swap) or neither "
            "(pending %r)" % pend)
    finally:
        T.forget_live("sx_heart")


if __name__ == "__main__":
    for fn in (p8_wait_lure_bait, p9_handover_out_of_world):
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            say(False, "%s raised %s: %s" % (fn.__name__, type(e).__name__, e))
    print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
