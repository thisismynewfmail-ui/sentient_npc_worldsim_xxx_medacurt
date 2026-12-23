"""Verifier probe p8: plan WP-ECONZ (c) in the world - a woman held IN THE WORLD in a care kind (a cradle) on a dark deck,
every deck dark, nothing generating, no ward free, the reserve and a cell: once the cells run dry she is let out
("set down for the Keepers") - is she given an order to warmth (a lit pen), or left loose on the dark deck?

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p8_world_cold.py <worktree>
"""
import math
import os
import sys

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.hollow import cantor as CANTOR               # noqa: E402

CANTOR.decide = lambda *a, **kw: None
GH = ECO.GAME_HOUR


def build():
    from sentient.hollow import devices as D
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"] = "small", "labor"
    cr = HS.device(H, hive, "cradle", deck=2, i=100, slots=1)
    be = HS.device(H, hive, "berth", deck=1, i=101, slots=1)
    w = HS.woman(H, "pw_world", seed=8301)
    H.s.npcs.active[w.id] = w
    HS.hold_in(H, hive, cr, w, 0)
    w2 = HS.woman(H, "pw_out", seed=8302)
    assert HS.hold_out(H, hive, be, w2, 0) is None
    pw = hive["eco"]["power"]
    pw["bank"] = [0.04, 0.04, 0.04]
    hive["eco"]["line"]["heat"] = [0.2, 0.2, 0.2]
    hive["lumen"] = int(math.ceil(ECO.care_reserve(hive))) + 1
    pw["lumen_f"] = 0.0
    return H, hive, cr, be, w


for dt in (20.0, 120.0):
    H, hive, cr, be, w = build()
    t0 = H.now()
    left, dry = 14.0 * GH, None
    while left > 1e-9:
        step = min(dt, left)
        H.s.clock.t += step
        beat2.run(H, hive, step, H.now())
        if dry is None and hive["eco"]["power"].get("dry_t") is not None:
            dry = (hive["eco"]["power"]["dry_t"] - t0) / GH
        left -= step
    orders = [o for o in hive.get("orders") or () if o.get("id") == w.id]
    sm = H.s.npcs.index.get(w.id) or {}
    print("dt %g: cells dry at %s gh; the woman in the world: in the cradle %s, ahold %s, stage %s, pos %s (deck %s), "
          "orders for her %s; the berth's woman out of the world: %s" % (
              dt, None if dry is None else round(dry, 2), w.id in (cr["occ"] or ()), bool(w.d.get("ahold")),
              (sm.get("taken") or {}).get("stage"), [round(x, 1) for x in w.pos] if hasattr(w, "pos") else None,
              ECO.deck_of_pos(hive, w.pos) if hasattr(w, "pos") else None, orders,
              (H.s.npcs.index.get("pw_out") or {}).get("taken")))
