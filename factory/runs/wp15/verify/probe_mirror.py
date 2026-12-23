"""Verifier probes (WP-15): reconcile by identity, router-moved goods, a stale open chest, far-away writes, the
capsule burst.  Run from the worktree root: PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import json, math, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_logistics as T
import hollowstand as HS
from sentient.hollow import economy as ECO
from sentient.hollow import logistics as L
from sentient.items import items as I

def vaults(hive):
    return [tuple(c) for c in hive["a"]["vaults"]]

# P-A: goods the router moved since the chest was written, then taken: debited from where they went?
H, hive = T.rig()
hive["vault_q"] = [I.make("bread", 5)]
T.hall(H, hive); H.logi.mirror(hive)
v = vaults(hive); t4 = T.tile_of(H, v[4])
f0 = ECO.stock_of(hive, "food")
L.hoard_route(hive, 10)                       # the router banks the bread (5) - the chest still shows it (not rewritten yet)
f1 = ECO.stock_of(hive, "food")
for i, s in enumerate(t4["inv"]):
    if s and s["k"] == "bread":
        t4["inv"][i] = None
with T.Alarms():
    H.logi.mirror(hive)
f2 = ECO.stock_of(hive, "food")
print("P-A router moved 5 bread to food (%.0f -> %.0f); the player took the 5 shown: food %.0f (want %.0f)" % (f0, f1, f2, f0))

# P-B: the hoard debited by identity: a's ring and b's ring; the player takes b's
H, hive = T.rig()
ra = dict(I.make("ring_gold", 1), owner="a"); rb = dict(I.make("ring_gold", 1), owner="b")
hive["vault_q"] = [ra, rb]
T.hall(H, hive); H.logi.mirror(hive)
t4 = T.tile_of(H, vaults(hive)[4])
for i, s in enumerate(t4["inv"]):
    if s and s.get("owner") == "b":
        t4["inv"][i] = None
with T.Alarms():
    H.logi.mirror(hive)
print("P-B hoard after b's ring taken: %s (want only a's)" % [s.get("owner") for s in hive["vault_q"]])

# P-C: a stale open chest of a stock with no reserve: the hive uses plates meanwhile, the player takes what is shown
H, hive = T.rig()
T.hall(H, hive); H.logi.mirror(hive)
v = vaults(hive); t1 = T.tile_of(H, v[1])
shown = T.inv_count(t1, "chitin_plate")
H.s.player.open = {"kind": "container", "pos": list(v[1])}
used = ECO.draw(hive, "plates", shown - 1)     # repairs / growth draw plates while the chest stays open
p_before = ECO.stock_of(hive, "plates")
for i, s in enumerate(t1["inv"]):
    if s and s["k"] == "chitin_plate":
        t1["inv"][i] = None
with T.Alarms():
    H.logi.mirror(hive)
p_after = ECO.stock_of(hive, "plates")
print("P-C open chest showed %d plates; the hive used %.0f; the player took %d: stock %.0f -> %.0f (debited %.0f, %d made from nothing)"
      % (shown, used, shown, p_before, p_after, p_before - p_after, shown - round(p_before - p_after)))

# P-D: far from the Vault Hall nothing is written (the stocks change while the player is away)
H, hive = T.rig()
T.hall(H, hive); H.s.tick_n = 10000; H.logi.step(0.05)
H.s.player.pos = list(T.FAR); H.s.tick_n += 100; H.logi.step(0.05)      # the leaving pass (reads only)
hive["eco"]["stock"]["plates"] += 7
nw = len(H.s.world.writes)
for k in range(5):
    H.s.tick_n += 100; H.logi.step(0.05)
print("P-D writes while far with a stock changed: %d (want 0)" % (len(H.s.world.writes) - nw))

# P-G: the capsule burst - fx messages in one beat when goods wait at a gullet and the player is near the Spine
H, hive = T.rig(kinds=None)
lung = {"id": "h1:lung:x", "kind": "lung", "a": [0, 0, 0], "occ": [None]}
hive["devices"][lung["id"]] = lung
hive["eco"]["line"]["pneuma"] = 1.0
st = {s["name"]: s for s in hive["a"]["stations"]}
H.s.player.pos = [st["spine_d2"]["dock"][0] + 2.0, st["spine_d2"]["dock"][1], st["spine_d2"]["dock"][2]]
L.gullet_put(hive, 2, {"n": {"plates": 3000.0}, "q": []})
H.s.app.sent.clear()
r = H.logi.beat(hive, H.now() + 1.0)
fx = [m for m in H.s.app.sent if m.get("kind") == "hollow_capsule"]
print("P-G one beat: %d crates launched, %d hollow_capsule fx sent at once, pneuma now %.3f" % (r["launched"], len(fx), ECO.level(hive, "pneuma")))
