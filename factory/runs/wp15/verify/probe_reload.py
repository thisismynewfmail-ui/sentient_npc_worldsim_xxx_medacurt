"""Verifier probe (WP-15): a save and reload mid-session (capsules in flight, chests written, a standing line, a
sorted hoard): the state round-trips through JSON; after the reload nothing is booked twice, nothing raised, the
capsules land once.  Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import copy, json, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
import hollowstand as HS
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as L
from sentient.items import items as I

H, hive = T.rig()
HS.standin_kind("sx_lungb", slots=4, deck=(1,), makes={"pneuma": 0.042}, draw=0.004)
HS.device(H, hive, "sx_lungb", deck=1)
hive["eco"]["line"]["pneuma"] = 0.9
hive["vault_q"] = [I.make("bread", 4), dict(I.make("ring_gold", 1), owner="w1")]
L.hoard_route(hive, 1)
L.gullet_put(hive, 3, {"n": {"plates": 9.0}, "q": [I.make("gem_ruby", 2)]})
hive["eco"]["line"]["torque"] = 0.1
H.logi._line_add(hive, 1, {"n": {}, "q": [I.make("gem_topaz", 1)]})
t0 = H.now()
H.logi.beat(hive, t0)                       # crates leave deck 3 (14 s ride)
T.hall(H, hive); H.logi.mirror(hive)
fly = len(L._st(hive)["fly"])
blob = json.dumps(hive, allow_nan=False)
tiles = json.dumps({"%d,%d,%d" % k: v for k, v in H.s.world.tiles.items()}, allow_nan=False)
stocks0 = {k: ECO.stock_of(hive, k) for k in ("plates", "gems", "food")}
# reload: a fresh state object read back from the save
hive.clear(); hive.update(json.loads(blob))
H.s.world.tiles = {tuple(int(x) for x in k.split(",")): v for k, v in json.loads(tiles).items()}
with T.Alarms() as al:
    nw = len(H.s.world.writes)
    H.logi.mirror(hive)
    first_writes = len(H.s.world.writes) - nw
    r1 = H.logi.beat(hive, t0 + 15.0)
    r2 = H.logi.beat(hive, t0 + 30.0)
lg = L._st(hive)
print("in flight before save: %d; after reload arrived %d then %d; left flying %d" % (fly, r1["arrived"], r2["arrived"], len(lg["fly"])))
print("stocks before %s after %s" % (stocks0, {k: ECO.stock_of(hive, k) for k in ("plates", "gems", "food")}))
print("first mirror after reload: %d writes, alarms %d, looted %s" % (first_writes, len(al.calls), hive["eco"]["stats"].get("looted")))
print("standing line kept: %s; sorted pointer %d of %d" % (lg["line"][1], lg["sorted"], len(hive["vault_q"])))
HS.forget_kind("sx_lungb")
