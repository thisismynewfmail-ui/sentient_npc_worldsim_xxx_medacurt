"""WP-22 verifier probes 5: the Heart's woman moved out by the Cantor's own exit or the floor's ask (a free rest place
there) - read as a heart stop?  Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this file>"""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_cantor2 as T            # noqa: E402
from sentient.hollow import cantor as C    # noqa: E402

GH = T.GH
OUT = []


def say(ok, what):
    OUT.append((ok, what))
    print(("ok   " if ok else "BAD  ") + what)


def run(case):
    HS = T._hs()
    row = dict(T.HEART_ROW)
    row["exit"] = [[[["body.energy", "<", 0.3]], ["berth"], "relieved"]]
    T.live_kind("sx_heart", **row)
    try:
        HS_, H, hive, ids = T._world(2, kinds=("berth", "cradle", "organ"))
        for _ in range(4):
            HS.device(H, hive, "berth", deck=2)           # (free rest places)
        hd = HS.device(H, hive, "sx_heart", deck=2)
        o = HS.woman(H, "hO", seed=11)
        HS.hold_in(H, hive, hd, o, 0)
        hive["ledger"]["hO"] = {"t": H.now() - 100.0, "g": {"nerve": 0.8, "c": 1.0}}
        T._unit(H, hive, "uK", "keeper", world=True)
        T._decide(C, H, hive)
        cs = hive["eco"]["cantor"]
        if case == "exit":
            o.body.energy = 0.2
        else:
            H.s.npcs.index["hO"]["failing"] = {"v": "energy"}
            C.ask(H, hive, hd, "hO", "failing:energy")
        T._decide(C, H, hive)
        ords = [(x["id"], x["to"], x["why"], x["prio"]) for x in hive.get("orders") or ()]
        h = dict(cs["heart"].get(hd["id"]) or {})
        stumble0 = hive["eco"].get("stumble_t")
        mine = [x for x in ords if x[0] == "hO"]
        if mine:                                          # (the Keeper carries the Cantor's order out: she leaves)
            hd["occ"][0] = None
            o.d.pop("ahold", None)
            H.s.npcs.active.pop("hO", None)
            H.s.npcs.index["hO"].pop("failing", None)
            T._decide(C, H, hive)
        h2 = cs["heart"].get(hd["id"]) or {}
        stopped = "stop_t" in h2 or hive["eco"].get("stumble_t") != stumble0
        say(bool(mine) and not stopped, "P13(%s) the Cantor orders the Heart's woman out (%r; record %r) -> she leaves: "
                                        "%r, stumble %r -> %r" % (case, mine, h, h2, stumble0,
                                                                  hive["eco"].get("stumble_t")))
    finally:
        T.forget_live("sx_heart")


for case in ("exit", "floor"):
    try:
        run(case)
    except Exception as e:
        import traceback
        traceback.print_exc()
        say(False, "P13(%s) raised %s: %s" % (case, type(e).__name__, e))
print("\n%d BAD of %d" % (sum(1 for ok, _ in OUT if not ok), len(OUT)))
