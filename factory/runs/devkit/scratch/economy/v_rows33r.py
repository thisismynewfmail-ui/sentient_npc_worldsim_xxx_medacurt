"""The 33 rows as they stand in the registry (sentient/hollow/kspec/<key>.py), each full of women for a game hour, everything it eats in plenty: what the settle takes and makes."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
import copy
REAL = {k: {f: copy.deepcopy(K.field(k, f, 2)) for f in ("slots", "deck", "care", "makes", "eats", "shed", "draw", "idle", "needs_power", "stores", "heat", "mult", "tray", "crowned")}
        for k in K.BLOCK_ORDER if not K.SPECS[k]["live"]}      # (before the suite's stand-ins: one of them is named galvanic)
TE.register_standins()
FLOWS = ("torque", "sap", "pneuma", "charge", "water", "heat", "calm", "power")
keys = list(REAL)
print(len(K.SPECS), "rows,", len(keys), "not live;", "BLOCK_ORDER", len(K.BLOCK_ORDER))
def g(k, f): return REAL[k][f]
for key in keys:
    sl, deck, care = g(key, "slots"), g(key, "deck"), bool(g(key, "care"))
    makes, eats = {k: v for k, v in g(key, "makes").items()}, dict(g(key, "eats"))
    name = "sx_t" + key
    kw = dict(slots=sl, holds=sl > 0, capacity=sl > 0, pose="stand" if sl else None, deck=tuple(deck), shed=g(key, "shed"), draw=g(key, "draw"), idle=g(key, "idle"), needs_power=g(key, "needs_power"),
              care=care, makes=makes, eats=eats, stores=dict(g(key, "stores")), heat=g(key, "heat"), mult=tuple(g(key, "mult")), tray=dict(g(key, "tray")), crowned=bool(g(key, "crowned")))
    if sl: kw["session"] = {"kind": "stay" if care else "session", "cap_h": 60.0}
    HS.standin_kind(name, cls=None, **kw)
    ECO._ROWS.clear(); A._PLANS.clear()
    H, hive, dv = TE.hive_with([("sx_gen", 3, 0), (name, deck[0], sl)], seed=3, lumen=40)
    eco = hive["eco"]; S = eco["stock"]
    dev = [d for d in hive["devices"].values() if d["kind"] == name][0]
    for r in eats:
        if r in S: S[r] = 1e4
    for ln in ("rhythm", "torque", "flow", "pneuma", "sap", "charge", "water"): eco["line"][ln] = 1.0
    eco["water_u"] = 1e4
    u0 = dict((eco.get("stats") or {}).get("used") or {})
    with TB.Frozen():
        ECO.settle(H, hive, 0.0, H.now())
        for i in range(50):
            H.s.clock.t += 1.0
            for ln in ("rhythm", "torque"): eco["line"][ln] = 1.0
            ECO.settle(H, hive, 1.0, H.now())
    used = {r: round((eco["stats"].get("used") or {}).get(r, 0.0) - u0.get(r, 0.0), 4) for r in eats if r in K.STOCKS and r != "water"}
    sp = ECO.row(name)
    lines = {r: round(ECO.made(H, hive, dev, r, 1.0), 3) for r in makes if r in FLOWS and isinstance(makes[r], (int, float))}
    w = eats.get("water")
    if isinstance(w, (int, float)) and w: used["water"] = round(w * (sl if care else ECO.workers(H, hive, dev, sp, "water", BG.occ_of(H, dev))), 3)
    print("%-11s %2d | takes %s | makes %s | row makes %s eats %s" % (key, sl, {k: v for k, v in used.items() if v}, lines, makes, eats))
    HS.forget_kind(name)
