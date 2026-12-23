"""An event price written as a rate: the draft stub rows' eats (runs/wp31s/stub_data.py ECON) for a day in the stand-in hive, and the two right ways."""
import sys, importlib.util
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
spec = importlib.util.spec_from_file_location("stub_data", "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/stub_data.py")
SD = importlib.util.module_from_spec(spec); spec.loader.exec_module(SD)
TE.register_standins()
E_ = SD.ECON
def row_of(key):
    draw, idle, shed, makes, eats, stores, heat, mult, tray = E_[key]
    return dict(slots=max(1, 2 if key == "arbour" else 1), holds=True, capacity=True, pose="stand", deck=(2,), shed=shed, draw=draw, idle=idle, needs_power=True, care=key in SD.CARE,
                makes=dict(makes), eats=dict(eats), stores=dict(stores), heat=heat, mult=tuple(mult), tray=dict(tray), session={"kind": "stay" if key in SD.CARE else "session", "cap_h": 60.0})
for key, n in (("arbour", 2), ("orchard", 1), ("bloom", 1), ("thorn", 1), ("mindseye", 1)):
    for way in ("row", "pend", "zero"):
        r = row_of(key)
        if way == "zero":
            r["eats"] = {k: 0.0 for k in r["eats"]}
        name = "sx_" + key
        HS.standin_kind(name, cls=None, **r); ECO._ROWS.clear()
        H, hive, dv = TE.hive_with([("sx_gen", 3, 0), ("sx_yoke", 3, 2), (name, 2, n)], seed=3, lumen=40)
        S = hive["eco"]["stock"]
        S.update({"geodes": 20.0, "clotsilk": 6.0, "ichor": 300.0, "medicine": 20.0, "haem": 6.0, "towndust": 6.0, "tools": 20.0, "gel": 8.0, "salt": 8.0})
        if way == "pend":
            dv[2]["pend"] = {k: 0.0 for k in r["eats"]}
        st0 = dict(S)
        with TB.Frozen():
            HS.run(H, hive, DAY, dt=20.0)
        u = hive["eco"]["stats"]["used"]
        print("%-9s %-4s a day used %s | debt %s" % (key, way, {k: round(u.get(k, 0.0), 2) for k in r["eats"] if k != "water"}, {k: round(v, 1) for k, v in hive["eco"]["debt"].items()}))
        HS.forget_kind(name); ECO._ROWS.clear()
