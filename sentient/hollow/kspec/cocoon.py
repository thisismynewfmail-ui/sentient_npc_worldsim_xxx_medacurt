"""KindSpec row: the Lithic Cocoon (sentient/hollow/kindspec.py; v1 values from dev_basic.Cocoon, dev_cocoon and the v1
tables of cantor and alien_mind; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="cocoon", name="Lithic Cocoon", label="Lithic Cocoon", noun="the cocoon",
    describe="An upright back-shell of ribbed amber resin, rooted by tendrils. Its cold bands hold her still before it; it leaches"
             " the minerals from her bones and grows them as geodes on its flanks and crown.",
    alien=None, gen=(1, 2), tier="old", module="dev_cocoon", hooks=("crack", "ripe"),
    deck=(3,), hall=("deep_rock",),
    block={"id": 473, "label": "Lithic Cocoon Root", "shape": "carpet", "rgb": (150, 100, 40), "light": 4},
    slots=1, holds=True, capacity=True, pose="cocoon", crowned=False, recovery=None,
    care=False, passage=False, free_label="Cut her out", free_s=8.0, med_drift=True,
    draw=0.005, idle=0.0, needs_power=False, shed=3,                  # (the resin holds without power)
    # 1-4 geodes a crack after 48 held game hours (about 0.05 a game hour), cracked by a Wright
    makes={"geodes": 0.05, "_how": "crack"}, eats={}, stores={}, heat=0.02, mult=("perfusion", "heat"), tray={},
    st={"grow": 0.02, "cr": 0},
    session={"kind": "session", "cap_h": 48.0},                       # (dev_cocoon.GROW_H)
    exit=[([["med.bone", "<=", 0.72]], ("cradle", "berth"), "leached")],
    entry=None,
    fit={"apt": (("med.grade.stamina", 1.0),), "hist": ("leached",)},
    med={"bone": {"in": -0.03, "cap": 0.6}},                          # (LEACH a game hour, down to BONE_FLOOR)
    stops=[],
    body={"fed": True, "warmth": 1.2, "exertion": 0.08, "temp_band": (35.9, 37.7),
          # where its four resin bands hold her, and nowhere else (devices.js KIND.cocoon: the shell stands clear behind her
          # and nothing is at her neck): the clamps round her upper arms, their grip - they take her weight when her knees
          # go - and their cold; the band round her shins; the cold of the band low on her hips, at her belt
          "touches": (("l_upper_arm", "pressure", 0.5), ("r_upper_arm", "pressure", 0.5), ("l_upper_arm", "cold", 0.3),
                      ("r_upper_arm", "cold", 0.3), ("l_shin", "pressure", 0.4), ("r_shin", "pressure", 0.4),
                      ("abdomen", "cold", 0.3)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    # alien_mind._wright: a Wright cracks a fully grown shell (dev_cocoon.ripe: grow >= 0.95); unseen, the shell's own
    # work cracks it full
    chores=[{"job": "crack", "caste": ("wright",), "when": [["dev.st.grow", ">=", 0.95]], "w": 1.0, "dur": 6.0,
             "anim": "work", "needs": {}, "fn": "crack", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"water": "care", "score": "release", "free": "release", "geode": "loot", "sour": "sabotage", "dial": "care",
           "restart": "hive"},
    effects={"geode": "take:gem:1", "sour": "stop"},
    harsh={"on": "up"},
    mind={"modes": ("claustro", "endure", "muffled", "plead", "listen", "numb", "despair"),
          "hm": {"muffled": "call", "numb": "drift"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "cocoon", "persona": "cocoon",
          "lines": ("enter", "claustro", "endure", "muffled", "plead", "listen", "numb", "despair", "crack")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "exit": [([["med.bone", "<=", 0.72]], ("orchard", "cradle"), "leached")],
        "entry": [["med.bone", ">=", 0.9]],
        "chores": [{"job": "crack", "caste": ("wright",), "when": [["dev.st.grow", ">=", 0.95]], "w": 1.0, "dur": 6.0,
                    "anim": "work", "needs": {}, "fn": "crack", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
                   # the resin soured (CONTROLS 4.4.3 `sour`): a Wright restarts it (integration 2.3)
                   {"job": "restart", "caste": ("wright",),
                    "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "is", True], ["hive.band", "<=", 1]],
                    "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
