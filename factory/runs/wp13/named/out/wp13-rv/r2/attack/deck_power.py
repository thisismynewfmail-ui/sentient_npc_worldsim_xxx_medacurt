"""DP (my own, focus 4): the deck bank a tile publishes (pw) after the economy closer (econz): v1 hive = hive['power']; v2 hive = its deck's bank;
off = 0; junk eco / decks / banks never break a tile, and the pushed JSON is clean.  Also the console map: every shape, every turn, real blueprints."""
import json, math, os, sys, contextlib, io
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D, economy as E, stamp as ST, hive_gen as G1, hive_gen2 as G2, panel as P
bad, n = [], 0
NAN = float("nan")


def ck(ok, what):
    global n
    n += 1
    if not ok:
        bad.append(what)


def clean(m):
    try:
        json.dumps(m, allow_nan=False)
        return True
    except (TypeError, ValueError):
        return False


# v1: the hive's power
H = HS.stand_h(); hive = HS.v1_hive(H, hid="p1")
dev = HS.device(H, hive, "frame", i=1, a=[3, 46, 0])
for p, want in ((1.0, 1.0), (0.37, 0.37), (0.0, 0.0), (1.7, 1.0), (-2, 0.0), (None, 1.0), ("x", 1.0), (NAN, 1.0)):
    hive["power"] = p
    t = H.devices.state(hive, dev)
    ck(abs(t["pw"] - want) < 1e-9 and clean(t), "v1 power %r -> pw %r (want %r)" % (p, t["pw"], want))
hive["power"] = 0.8
dev["on"] = False
ck(H.devices.state(hive, dev)["pw"] == 0.0, "off -> 0")
# v2: decks
print("eco functions", [f for f in ("ensure", "make", "init", "deck_index", "is_v2", "new_eco", "migrate") if hasattr(E, f)])
H = HS.stand_h()
plan = G2.build_hive2(7, "harvest", "medium", blocks=False)
hive = HS._base_record("p2", 7, "harvest", "medium", (1000, 100, 1000)); hive["gen"] = 2
H.hives["p2"] = hive
to_world, rot = ST.transform(hive, plan)
for spec in plan["devices"]:
    if spec["kind"] in D.KINDS:
        d = H.devices.make(hive, spec, to_world, rot); hive["devices"][d["id"]] = d
hive["decks"] = plan.get("decks")
print("is_v2", E.is_v2(hive), "decks", str(plan.get("decks"))[:200])
for name in ("ensure", "ensure_eco", "start", "init_eco", "begin"):
    if hasattr(E, name):
        print("has", name)
json_ok = 0
if E.is_v2(hive) or isinstance(hive.get("eco"), dict):
    pass
import inspect
print([k for k, v in vars(E).items() if inspect.isfunction(v)][:120])
print("bad", len(bad), "of", n)
for b in bad:
    print("BAD", b)
