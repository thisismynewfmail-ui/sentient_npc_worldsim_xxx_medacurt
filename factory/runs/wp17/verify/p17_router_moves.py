"""Probe 17 (run from the merged scratch tree factory + fp/wp17): pending moves on a REAL large v2 hive with LAYOUT's
router - build_hive2's full plan kept as the hive's plan meta (H.plans) so route.graph exists; background.move between
random devices on all decks: the legs (kinds, decks), the ETA, the CPU cost of one move's planning (route.legs), the
moves message on the player's deck.  Run from the scratch tree's root."""
import os
import random
import sys
import time

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                    # noqa: E402
import test_hollow_background as T          # noqa: E402
from sentient.hollow import background as BG, hive_gen2, route  # noqa: E402

T.register()
try:
    H = HS.stand_h()
    full = hive_gen2.build_hive2(3, "labor", "large", blocks=False)
    plan = HS.trim_plan(full)
    hive = HS.v2_hive(H, plan=plan)
    ex = plan["extent"]
    hive["bounds"] = [ex[0], ex[1], ex[2], ex[3]]
    H.plans = getattr(H, "plans", None) or {}
    H.plans[hive["id"]] = full
    g = route.graph(H, hive)
    print("graph:", type(g).__name__ if g is not None else None, "devices", len(hive["devices"]))
    ids = HS.fill(H, hive, 60, seed=3, kinds=("frame", "loom", "cocoon", "organ", "memory", "echo", "dynamo", "berth", "cradle"))
    held = [nid for nid in ids if T.where(H, nid)]
    free = [d for d in hive["devices"].values() if None in (d.get("occ") or ()) and d["kind"] in ("berth", "cradle")]
    rng = random.Random(7)
    costs, kinds, decks, etas, fails = [], {}, {}, [], 0
    for i in range(40):
        nid = rng.choice(held)
        to = rng.choice(free)
        t0 = time.thread_time()
        m = BG.move(H, hive, nid, to["id"], why="p17", now=H.now())
        costs.append(1000 * (time.thread_time() - t0))
        if not isinstance(m, dict):
            fails += 1
            continue
        etas.append(m["eta"] - m["t"])
        for lg in m["legs"]:
            kinds[lg["kind"]] = kinds.get(lg["kind"], 0) + 1
            decks[lg["deck"]] = decks.get(lg["deck"], 0) + 1
        BG.cancel(H, hive, nid)
    costs.sort()
    print("40 moves planned (%d refused): cost per move median %.2f ms, max %.2f ms; ETA %.0f..%.0f s; leg kinds %s; "
          "leg decks %s" % (fails, costs[len(costs) // 2], costs[-1], min(etas or [0]), max(etas or [0]), kinds, decks))
    # the moves message with real legs: a few moves pending, the player on deck 1 near the first leg
    ms = []
    for nid in held[:6]:
        to = rng.choice(free)
        m = BG.move(H, hive, nid, to["id"], why="p17", now=H.now())
        if isinstance(m, dict):
            ms.append(m)
    lg = next((lg for m in ms for lg in m["legs"] if lg["deck"] in (1, 2, 3)), None)
    if lg:
        H.s.player.pos = [lg["from"][0], lg["from"][1] + 0.5, lg["from"][2]]
        msg = BG.moves_msg(H, hive, H.now())
        print("moves message on deck %s: %s women, %s legs" % (lg["deck"], len((msg or {}).get("list") or ()),
                                                               sum(len(it["legs"]) for it in (msg or {}).get("list") or ())))
finally:
    T.forget()
