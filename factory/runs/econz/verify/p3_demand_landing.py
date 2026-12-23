"""Verifier probe p3: plan WP-ECONZ (a) - "settle on the beat being settled (generation and occupancy over it)".  The
power window counts a woman in her old place until her ETA; does the stocks' demand (and the universal care draws:
gel for the held, drinking water) do the same?  A woman out of the world moved (a pending move, ETA late in the beat)
from a device that eats nothing into one that eats salt: the salt, gel and water a game hour of beats takes at 1 s,
20 s and 120 s beats.  Also the same with a woman the window lets go mid-beat (a RELEASE deck).

usage: PYTHONDONTWRITEBYTECODE=1 python3 -B p3_demand_landing.py <worktree>
"""
import os
import sys

WT = sys.argv[1]
sys.path.insert(0, WT)
sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.hollow import economy as ECO                 # noqa: E402
from sentient.hollow import background as BG               # noqa: E402
from sentient.hollow import beat2                          # noqa: E402
from sentient.hollow import cantor as CANTOR               # noqa: E402

CANTOR.decide = lambda *a, **kw: None
GH = ECO.GAME_HOUR
HS.standin_kind("vy_gen", slots=0, holds=False, deck=(3,), shed=None, makes={"power": 2.0}, needs_power=False)
HS.standin_kind("vy_eat", slots=1, deck=(3,), shed=None, needs_power=False, eats={"salt": 3.0})
HS.standin_kind("vy_seat", slots=1, deck=(1,), shed=None, needs_power=False)


def build():
    from sentient.hollow import devices as D
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = "small", "labor", 30
    out = []
    for i, (kind, deck, n) in enumerate([("vy_gen", 3, 0), ("vy_seat", 1, 1), ("vy_eat", 3, 0)]):
        dev = HS.device(H, hive, kind, deck=deck, i=100 + i, slots=1)
        for s in range(n):
            w = HS.woman(H, "py%d" % i, seed=8800 + i)
            assert HS.hold_out(H, hive, dev, w, s) is None
        out.append(dev)
    hive["eco"]["stock"]["salt"] = 9.0
    return H, hive, out


def run(dt):
    H, hive, d = build()
    seat, eat = d[1], d[2]
    nid = seat["occ"][0]
    t0 = H.now()
    m = BG.move(H, hive, nid, eat["id"], why="probe", prio=1, now=t0)
    eta = m["eta"] - t0 if isinstance(m, dict) else None
    eco = hive["eco"]
    s0 = (eco["stock"]["salt"], eco["stats"].get("used", {}).get("gel", 0.0), eco["stats"].get("used", {}).get("water", 0.0))
    left = 240.0
    while left > 1e-9:
        step = min(dt, left)
        H.s.clock.t += step
        beat2.run(H, hive, step, H.now())
        left -= step
    used = eco["stats"].get("used", {})
    return {"dt": dt, "eta_s": None if eta is None else round(eta, 1), "where": eat["occ"],
            "salt_taken": round(s0[0] - eco["stock"]["salt"], 4),
            "gel_used": round(used.get("gel", 0.0) - s0[1], 4), "water_used": round(used.get("water", 0.0) - s0[2], 4)}


for dt in (1.0, 20.0, 120.0):
    print(run(dt))
print("expected salt over the eater's held time: 3.0 salt a game hour x (240 - ETA) s / %g s a game hour" % GH)
