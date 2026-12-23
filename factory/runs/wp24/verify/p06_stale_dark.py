"""Probe 6: a deck that failed while its hive was far (the record is not kept far) - when the player comes near again,
is the old failure told to the women as a fresh 'dark' (the lights going out now)?"""
import os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
from sentient.hollow import ambient as AMB, kindspec as KS
random.seed(5)
H, hive = M2.v2_world()
eco = hive["eco"]
H.s.player.pos = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]          # near
AMB.update(H, hive, H.now())
print("near, band", eco["amb"][0].get("band"), "dark_t", eco["amb"][0].get("dark_t"))
H.s.player.pos = [hive["x"] + 600.0, 60.0, hive["z"]]                   # far
eco["power"]["band"][0] = "failed"                                        # it fails while nobody is near
t_fail = H.now()
H.s.clock.t += 2 * KS.GAME_DAY                                           # two game days later
AMB.update(H, hive, H.now())                                              # (far: not kept)
H.s.player.pos = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]          # the player comes back
AMB.update(H, hive, H.now())
rec = eco["amb"][0]
print("failed at %.0f; back near at %.0f: dark_t %s (%.0f game hours after it failed)"
      % (t_fail, H.now(), rec.get("dark_t"), (rec.get("dark_t", 0) - t_fail) / KS.GAME_HOUR))
frames = [d for d in hive["devices"].values() if KS.deck_index(d) == 0 and d["kind"] in ("frame", "loom", "cradle", "memory")]
print("deck-1 devices:", sorted({d["kind"] for d in hive["devices"].values() if KS.deck_index(d) == 0}))
if frames:
    dev = frames[0]
    n = M2.v2_woman(H, hive, dev, "stale1", 21, courage=0.2)
    n.hollow_cm = {}
    got = AMB.word(H, n, hive, dev, dev["kind"], n.d["ahold"], n.hollow_cm, {}, H.now())
    print("the word she is told now:", got[0] if got else None)
