"""Verifier probe p2: plan WP-ECONZ (c) - "once the care reserve is spent no woman stays in an unpowered care device on
a FAILED deck (she is moved to warmth, never left)".  A ward whose warmth is a comfort rule (ECONOMY 2.6: the Shelf
Wards must stay warm - care; the audit's D3: "the spring-held niches keep their women in a cooling dark deck") but that
needs no power to hold (the springs) - the economy suite's own stand-in sx_ward - beside a powered care kind (the
berth): every deck dark, nothing generating, the reserve and a cell; past the reserve at 20 s / 120 s / one-day beats,
where is everyone, how warm is the deck, are the comfort lamps fed?

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p2_ward_cold.py <worktree>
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
GH, DAY = ECO.GAME_HOUR, ECO.GAME_DAY
HS.standin_kind("sx_ward", slots=4, deck=(1,), shed=4, needs_power=False, heat=0.002, session={"kind": "hold"})
ECO.COMFORT_KINDS = tuple(ECO.COMFORT_KINDS) + ("sx_ward",)


def build():
    from sentient.hollow import devices as D
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"] = "small", "labor"
    out, k = [], 0
    for i, (kind, deck, n) in enumerate([("sx_ward", 1, 4), ("berth", 1, 1), ("cradle", 2, 1), ("cocoon", 2, 1)]):
        kd = D.KINDS.get(kind)
        dev = HS.device(H, hive, kind, deck=deck, i=100 + i, slots=max(n, kd.slots if kd is not None else 1))
        for s in range(n):
            w = HS.woman(H, "pw%d_%d" % (i, k), seed=8100 + k)
            assert HS.hold_out(H, hive, dev, w, s) is None
            k += 1
        out.append(dev)
    pw = hive["eco"]["power"]
    pw["bank"] = [0.04, 0.04, 0.04]
    hive["eco"]["line"]["heat"] = [0.2, 0.2, 0.2]
    hive["lumen"] = int(math.ceil(ECO.care_reserve(hive))) + 1
    pw["lumen_f"] = 0.0
    return H, hive, out


def where(H, nid):
    sm = H.s.npcs.index.get(nid) or {}
    tk = sm.get("taken") or {}
    return tk.get("stage"), tk.get("dev")


for dt in (20.0, 120.0, DAY):
    H, hive, devs = build()
    ward = devs[0]
    who = [o for o in ward["occ"] if o]
    reserve = ECO.care_reserve(hive)
    t0 = H.now()
    hours = 24.0 if dt >= DAY else 12.0
    left = hours * GH
    dry = None
    while left > 1e-9:
        step = min(dt, left)
        H.s.clock.t += step
        beat2.run(H, hive, step, H.now())
        if dry is None and hive["eco"]["power"].get("dry_t") is not None:
            dry = hive["eco"]["power"]["dry_t"] - t0
        left -= step
    pw = hive["eco"]["power"]
    print("dt %6.0f: reserve %.2f cells, cells now %.2f, dry at %s gh, decks failed %s, heat %s, care_f %s" % (
        dt, reserve, ECO.lumen_total(hive), None if dry is None else round(dry / GH, 2), pw["failed"],
        [round(x, 3) for x in hive["eco"]["line"]["heat"]], pw["care_f"]))
    print("   the spring-held ward's women (comfort, unpowered holder, deck 1):",
          [(nid, where(H, nid)) for nid in who])
    for dv in devs[1:]:
        print("   %-7s deck %d occ %s" % (dv["kind"], dv["deck"], dv["occ"]))
