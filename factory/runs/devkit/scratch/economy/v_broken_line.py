"""(s) A line whose only maker is BROKEN: frozen at its last value? against the same maker stopped."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
for how in ("none", "stop", "break"):
    for kind, line in (("sx_stair", "torque"), ("sx_yoke", "water"), ("sx_galley", "sap"), ("sx_lung", "pneuma")):
        devs = [("sx_gen", 3, 0), (kind, 3 if kind != "sx_lung" else 1, 0 if how == "break" else 2), ("demo", 2, 2), ("berth", 1, 1)]
        H, hive, dv = TE.hive_with(devs, seed=2, lumen=40)
        hive["eco"]["stock"]["salt"] = 40.0
        with TB.Frozen():
            HS.run(H, hive, 4 * GH, dt=20.0)
        eco = hive["eco"]
        if line != "torque":
            pass
        for l, v in (("sap", .7), ("pneuma", .6), ("water", .6), ("torque", .6)):
            eco["line"][l] = v
            if l == "water":
                eco["water_u"] = v * ECO.caps(hive).get("water", 40) if isinstance(ECO.caps(hive), dict) and "water" in ECO.caps(hive) else v * 40
        maker = dv[1]
        if how != "none":
            r = ECO.sabotage(H, hive, maker, how, "p", H.now())
            if not r["ok"]:
                print(how, kind, r); continue
        a = eco["line"][line]
        out = []
        for i in range(4):
            with TB.Frozen():
                HS.run(H, hive, 12 * GH, dt=20.0)
            out.append(round(eco["line"][line], 4))
        print("%-6s %-9s %-7s start %.3f then every 12 gh %s  fb %s  care_critical %s  demo sat %s" % (
            how, kind, line, a, out, sorted(eco["fb"]), ECO.care_critical(hive) if ECO.care_critical.__code__.co_argcount == 1 else "?", dv[2].get("sat")))
