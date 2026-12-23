"""(1) other stocks eaten while a threshold line stops the device? (2) release order out of the world vs in it; (3) nerve watched/unwatched; (4) a full bank: does production go on? (5) eats of an EVENT_LINE (sap) by the row: taken by nobody; (6) sum of session: st.on False staffed; (7) debt"""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
print("(1) torque under its threshold: does it still eat salt and water?")
H, hive, (dev,) = hive_of()
for dv in hive["devices"].values():
    if dv["kind"] == "sx_stair": dv["on"] = False
go(H, hive, 2.0)
u = used(hive, "salt"); w = used(hive, "water"); s = silk(hive)
go(H, hive, 4.0)
print("    torque %.3f rate %.3f: salt used %.4f a gh, water %.4f a gh, silk made %.4f a gh, sat %s" % (hive["eco"]["line"]["torque"], ECO.rate(hive, dev), (used(hive, "salt") - u) / 4, (used(hive, "water") - w) / 4, (silk(hive) - s) / 4, dev["sat"]))
print("(1b) halted (stop): eats?")
H, hive, (dev,) = hive_of()
ECO.sabotage(H, hive, dev, "stop", "p", H.now()); go(H, hive, .4)
u = used(hive, "salt"); w = used(hive, "water"); go(H, hive, 4.0)
print("    salt used %.4f a gh, water %.4f a gh" % ((used(hive, "salt") - u) / 4, (used(hive, "water") - w) / 4))
print("(5) a row that eats an EVENT line (sap 0.05/gh): who takes it?")
install(eats={"salt": 0.1, "sap": 0.05, "light": 0.5})
H, hive, (dev,) = hive_of(around=AROUND + [("sx_galley", 3, 2)])
hive["eco"]["line"]["sap"] = 0.5
a = hive["eco"]["line"]["sap"]; go(H, hive, 2.0); b = hive["eco"]["line"]["sap"]
install(eats={"salt": 0.1})
H, hive, (dev,) = hive_of(around=AROUND + [("sx_galley", 3, 2)])
hive["eco"]["line"]["sap"] = 0.5
a2 = hive["eco"]["line"]["sap"]; go(H, hive, 2.0); b2 = hive["eco"]["line"]["sap"]
print("    sap with the row's eats %.5f -> %.5f, without %.5f -> %.5f" % (a, b, a2, b2), "sat keys", ECO.row("demo")["eats"], dev["sat"])
install(eats={"salt": 0.1, "sap": 0.05, "light": 0.5}); H, hive, (dev,) = hive_of(); print("    sat keys with sap, light eaten:", dev["sat"], "level light", ECO.level(hive, "light", dev))
install()
print("(3) nerve: a strained woman (ns .6) in a nerve maker, watched and not:")
HS.standin_kind("sx_nerveb", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(1,), shed=2, draw=0.01, needs_power=True, makes={"nerve": 1.0}, eats={}, session={"kind": "session", "cap_h": 60.0})
ECO._ROWS.clear()
for seen in (False, True):
    H, hive, dv = TE.hive_with([("sx_gen", 3, 0), ("sx_nerveb", 1, 1)], seed=2, lumen=40)
    d = dv[1]; nid = d["occ"][0]
    if seen:
        n = HS.npc_of(H, nid); ah = HS.hold_in(H, hive, d, n, 0); ah["ns"] = 0.6
        n.d["ahold"]["ns"] = 0.6
    with TB.Frozen():
        HS.run(H, hive, 4 * GH, dt=20.0)
    print("    in the world" if seen else "    out of it   ", "nerve", hive["eco"]["line"]["nerve"], "ah.ns", (H.s.npcs.active[nid].d["ahold"].get("ns") if seen else None))
HS.forget_kind("sx_nerveb"); ECO._ROWS.clear()
print("(6) st.on False as 'nobody works here':")
class Idle(Demo):
    kind = "demo"
    def st0(self, dev):
        return {"on": False, "tray": 0, "run": 0.0}
install(); D.register(from_spec(Idle))
H, hive, devs = TE.hive_with(AROUND + [("demo", 2, 0), ("berth", 1, 1), ("berth", 1, 1)], seed=4, lumen=30)
from test_hollow_cantor2 import _unit
_unit(H, hive, "uC", "cantor"); hive["cantor"] = "uC"; H.inside = lambda hv, pos, pad=0.0: True
hive["eco"]["stock"].update({"silk": 0.0, "salt": 20.0})
dev = devs[len(AROUND)]
print("    st", dev["st"], "running", ECO.running(dev), end=" ")
for i in range(int(12 * GH / 20)):
    H.s.clock.t += 20.0; beat2.run(H, hive, 20.0, H.now())
print("after 12 gh with silk 0: held", [o for o in dev["occ"] if o])
