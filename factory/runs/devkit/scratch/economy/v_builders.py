"""The device builders' economic finds (runs/d*/needs.md, "read, not run"), run."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
from run_demo import *
TE.register_standins(); install()
def fresh(rows, **kw):
    ECO._ROWS.clear(); A._PLANS.clear()
    return TE.hive_with(rows, seed=3, **kw)
# 1 the hoard as a chore's need
H, hive, dv = fresh([("sx_gen", 3, 0), ("demo", 2, 0)])
H.logi.store(hive, [{"k": "clothes", "n": 1}, {"k": "clothes", "n": 1}])
print("1 hoard: stock_of", ECO.stock_of(hive, "hoard"), "items", LG.stock_items(hive, "hoard") if hasattr(LG, "stock_items") else "?", "len vault_q", len(hive.get("vault_q") or ()), "chores.have", CH.have(hive, "hoard"), "affordable{hoard:1}", CH.affordable(hive, {"hoard": 1}))
# 2 fluids and knowledge in a tray; stock_spoil on a fluid
HS.standin_kind("sx_fluid", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(2,), needs_power=False, makes={"ichor": 5.0, "hands": 0.1}, stores={"ichor": 100.0}, tray={"ichor": 6, "hands": 1})
H, hive, dv = fresh([("sx_gen", 3, 0), ("sx_fluid", 2, 1)])
d = [x for x in hive["devices"].values() if x["kind"] == "sx_fluid"][0]
i0 = ECO.stock_of(hive, "ichor")
hive["eco"]["stock"]["ichor"] = i0 = 100.0
r1, r2 = LG.put(hive, "ichor", 5.0, d), LG.put(hive, "hands", 0.1, d)
print("2 LG.put ichor ->", r1, "bank", ECO.stock_of(hive, "ichor") - i0, "tray", d.get("tray"), "| hands ->", r2, "study", hive["eco"]["study"].get("hands"), "| collect ->", LG.collect(hive, d))
d["tray"] = {"ichor": 3.0}
b0 = ECO.stock_of(hive, "ichor")
r = ECO.sabotage(H, hive, d, "stock_spoil:ichor:tray", "p", H.now())
print("  stock_spoil:ichor:tray ->", {k: r.get(k) for k in ("ok", "eff", "why", "n", "tags")}, "tray", d["tray"], "bank", ECO.stock_of(hive, "ichor") - b0)
# 3 dev.proc in an exit rule: what the Cantor's snapshot of a device holds
H, hive, dv = fresh([("sx_gen", 3, 0), ("demo", 2, 2)])
snap = CANTOR._devices_snap(H, hive) if CANTOR._devices_snap.__code__.co_argcount == 2 else None
print("3 snapshot keys of a device:", sorted((snap[0] if isinstance(snap, list) else next(iter(snap.values()))).keys()) if snap else CANTOR._devices_snap.__code__.co_varnames[:CANTOR._devices_snap.__code__.co_argcount])
# 5 resume adds st.on
HS.standin_kind("sx_plain", cls=None, slots=1, holds=True, capacity=True, pose="stand", deck=(2,), makes={"silk": 1.0}, st={"run": 0.1})
H, hive, dv = fresh([("sx_plain", 2, 1)])
d = list(hive["devices"].values())[0]; d["st"] = {"run": 0.0}
ECO.sabotage(H, hive, d, "stop", "p", H.now()); ECO.resume(d, "a1", hive=hive)
print("5 a row without `on`: after stop + resume st =", d["st"])
# 6 stale:alloc
HS.standin_kind("sx_dais", cls=None, slots=0, holds=False, pose=None, deck=(1,), makes={}, st={})
H, hive, dv = fresh(AROUND + [("demo", 2, 0), ("berth", 1, 1), ("berth", 1, 1), ("sx_dais", 1, 0)])
hive["cantor"] = unit(H, hive, "uC", "cantor") or "uC"
dais = [x for x in hive["devices"].values() if x["kind"] == "sx_dais"][0]
ECO.sabotage(H, hive, dais, "stale:alloc", "p", H.now())
for h in (4, 24, 24):
    HS.run(H, hive, h * GH, dt=20.0)
    print("6 stale:alloc after %+d gh: %r (t %.0f, decisions %s)" % (h, hive["eco"].get("stale_alloc"), H.now(), (hive["eco"].get("cantor") or {}).get("n")))
# 7 the notes
hive.setdefault("notes", {})["w"] = {"mine": 3, "best": "demo"}
CANTOR.note(hive, "w", "falter", n=1, now=H.now())
print("7 notes after cantor.note:", hive["notes"]["w"])
