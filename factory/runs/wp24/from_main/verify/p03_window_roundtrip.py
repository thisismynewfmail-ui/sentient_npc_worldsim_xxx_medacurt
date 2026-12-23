"""Probe 3: a ripe plan whose member is loose by day - does its window open (design 7.6: a member released, night with
a member loose)?  Probe 4: the social records through a JSON round trip (a save and a load) - the background pass, the
plan and the rumours carry on."""
import os, sys, json, math, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
from sentient.hollow import social as SOC
from sentient.hollow import kindspec as KS
GH = KS.GAME_HOUR

H, hive, dev, ids = M2.ring_world(3, 7)
a, b, c3 = ids
for x, y in ((a, b), (b, a)):
    s = SOC.soc_of(H, x); s["ties"][y] = 0.7; s["tt"][y] = H.now(); s["seed"] = 1.0
rid = SOC.learn(H, hive, a, "door", at=[hive["x"] + 3, hive["y"] - 14, hive["z"]], s=0.9)
SOC._know(SOC.soc_of(H, b), rid, 0.8, H.now())
H.s.player.pos = [hive["x"] + 400.0, 60.0, hive["z"]]
t = H.now()
for i in range(12):
    t += 2 * GH
    SOC.bg(H, hive, 2 * GH, t)
sh = SOC.ensure(hive)
p = [p for p in sh["plans"].values() if a in p["m"]][0]
print("ripe plan: ready %.2f open %s" % (p["ready"], p["open"]))
# a is loose in the halls by day (not just released: she has been loose a while), b held
sm = H.s.npcs.index[a]
tk = dict(sm.get("taken") or {}); tk.pop("dev", None); tk["stage"] = "loose"; sm["taken"] = tk
if dev["occ"][0] == a:
    dev["occ"][0] = None
sm["pos"] = [dev["a"][0] + 1.5, dev["a"][1], dev["a"][2]]
H.s.npcs.night = False
states = {x: SOC._state(H, hive, x) for x in p["m"]}
print("states", states, "night", SOC._night(H))
print("window by day with a member loose (no release):", SOC._window(H, hive, p, sh["rum"][rid], states))

# Probe 4: JSON round trip of the hive's social record and the index's soc records
H2, hive2, dev2, ids2 = M2.ring_world(4, 9)
for x in ids2:
    for y in ids2:
        if x != y:
            s = SOC.soc_of(H2, x); s["ties"][y] = 0.8; s["tt"][y] = H2.now()
SOC.learn(H2, hive2, ids2[0], "door", at=[1, 2, 3], s=0.9)
SOC.learn(H2, hive2, ids2[1], "kin", who=(ids2[1], ids2[2]), s=0.9)
SOC.learn(H2, hive2, ids2[2], "strike", sign="together", s=0.9)
H2.s.player.pos = [hive2["x"] + 400.0, 60.0, hive2["z"]]
t = H2.now()
for i in range(4):
    t += GH
    SOC.bg(H2, hive2, GH, t)
before = SOC.stats(hive2)
hive2["social"] = json.loads(json.dumps(hive2["social"]))
for x in ids2:
    H2.s.npcs.index[x]["soc"] = json.loads(json.dumps(H2.s.npcs.index[x]["soc"]))
SOC._GROUPS.clear()
err = None
try:
    for i in range(10):
        t += GH
        SOC.bg(H2, hive2, GH, t)
    rid2 = SOC.learn(H2, hive2, ids2[3], "door", at=[1, 2, 3], s=0.9)
    rid3 = SOC.learn(H2, hive2, ids2[1], "kin", who=(ids2[1], ids2[2]), s=0.9)
except Exception as e:
    err = repr(e)
after = SOC.stats(hive2)
print("JSON round trip: before %s after %s error %s; same door rumour refound: %s; same kin rumour refound: %s"
      % (before, after, err, len([r for r in hive2["social"]["rum"].values() if r["k"] == "door"]) == 1,
         len([r for r in hive2["social"]["rum"].values() if r["k"] == "kin"]) == 1))
