"""Each draft row (runs/wp31s/stub_data.py ECON) full of women for a game hour in the stand-in hive, everything it eats in plenty: what the settle takes and makes."""
import sys, importlib.util
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
spec = importlib.util.spec_from_file_location("stub_data", "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/stub_data.py")
SD = importlib.util.module_from_spec(spec); spec.loader.exec_module(SD)
TE.register_standins()
blk = {}
for nm in dir(SD):
    v = getattr(SD, nm)
    if isinstance(v, (list, tuple)) and len(v) == 33 and isinstance(v[0], (list, tuple)):
        for r in v: blk[r[0]] = r
FLOWS = ("torque", "sap", "pneuma", "charge", "water", "heat", "calm", "power")
only = sys.argv[1:]
for key, (draw, idle, shed, makes, eats, stores, heat, mult, tray) in SD.ECON.items():
    if only and key not in only: continue
    sl, deck = blk[key][7], blk[key][5]
    care = key in SD.CARE
    name = "sx_t" + key
    HS.standin_kind(name, cls=None, slots=sl, holds=sl > 0, capacity=sl > 0, pose="stand" if sl else None, deck=tuple(deck), shed=shed, draw=draw, idle=idle, needs_power=shed is not None,
                    care=care, makes=dict(makes), eats=dict(eats), stores=dict(stores), heat=heat, mult=tuple(mult), tray=dict(tray), crowned=key in SD.CROWNED,
                    **({"session": {"kind": "stay" if care else "session", "cap_h": 60.0}} if sl else {}))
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
    lines = {r: round(ECO.made(H, hive, dev, r, 1.0), 4) for r in makes if r in FLOWS and isinstance(makes[r], (int, float))}
    wtr = eats.get("water")
    print("%-11s %2d women: settle takes a gh %s%s; settle makes a gh %s; mx %.2f sat %s" % (key, sl, {k: v for k, v in used.items() if v}, "" if not wtr else " water %.3f" % (wtr * (ECO.workers(H, hive, dev, sp, "water", BG.occ_of(H, dev)) if not care else sl)), lines, dev.get("mx", 1), dev.get("sat")))
    HS.forget_kind(name)
