"""Probe 5: an event row whose forced mode is not one of the kind's own modes (the design's 7.2 rows do this: the
Drover's daylight -> watch, the Consoler's phrase -> watch, the Thorn's reaction -> panic).  KindSpec admits such a mode
(hm/spec/class keys of an event mode) and load_minds builds its SPEC row - is it ever forced?"""
import os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
import test_hollow_minds2 as M2
import test_hollow_captive_mind as CMT
from sentient.hollow import captive_mind as CM
from sentient.hollow import devices as D

KIND = "kinny"
MIND = {
    "modes": ("rigid", "turn", "lean", "weep", "listen"),
    "hm": {"rigid": "endure", "turn": "resist", "lean": "calm", "weep": "despair", "watch": "watch"},
    "spec": {"watch": (0.1, 0.1, 1.0, (10.0, 16.0), "player", None)},
    "events": {"phrase": ("watch", 4.0, "kinny.phrase", [("hope", 0.1, "a voice from outside")], None),
               "voice": ("listen", 8.0, "kinny.voice", [("grief", 0.3, "a voice I love")], None)},
    "will": {"turn": "turn"}, "reads": {"turn": "its comfort x0.5"}, "bg": {"turn": 0.2},
    "lines": ("enter", "rigid", "turn", "lean", "weep", "listen", "phrase", "voice"),
}

class Kinny(D.Kind):
    kind = KIND
    label = "Stand-in Consoler"
    noun = "the soft one"
    slots = 1
    pose = KIND
    verbs = {"free": "release"}
    def st0(self, dev):
        return {"on": True}
    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        return []

HS.standin_kind(KIND, cls=Kinny, slots=1, holds=True, capacity=True, pose=(KIND,), mind=MIND,
                body={"fed": True, "warmth": 1.0, "exertion": 0.0, "temp_band": (35.9, 37.7), "touches": (("r_hand", "pressure", 0.1),),
                      "stasis": False, "conscious_floor": 0.0, "posture": "seated"})
print("load_minds:", CM.load_minds((KIND,)), "KSPEC watch row:", (KIND, "watch") in CM.KSPEC)
H = M2.fresh_cm_world(3)
for ev in ("voice", "phrase"):
    n, dev, k = M2.held(H, "km-" + ev, KIND, 77)
    M2.tick_n(H, n, dev, k, 3)
    if ev == "phrase":
        n.d["ahold"]["phrase_ev"] = "help"
        M2.tick_n(H, n, dev, k, 1)
    else:
        M2.tick_n(H, n, dev, k, 1, events={0: [ev]})
    print("%-6s row forces %-7s -> her mode %s, force %s" % (ev, MIND["events"][ev][0], n.ahold_rt.get("cm"), n.ahold_rt.get("force")))
