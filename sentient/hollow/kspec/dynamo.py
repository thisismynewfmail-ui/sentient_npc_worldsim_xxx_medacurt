"""KindSpec row: the Lumen Dynamo (sentient/hollow/kindspec.py; v1 values from dev_basic.Dynamo, dev_dynamo and the v1
tables of cantor, holds, manager and alien_mind; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).
Plain data."""

_RESTED = [["med.plasma", "<=", 0.25], ["med.strain", "<=", 0.3], ["med.bone", ">=", 0.8]]   # (cantor._rested)

ROW = dict(
    key="dynamo", name="Lumen Dynamo", label="Lumen Dynamo", noun="the dynamo wheel",
    describe="A great wheel of ribs and membrane; crowned walkers turn it step after step, and its coil powers the hive. "
             "Jam the axle and the wheel stops - and the hive's power with it.",
    alien=None, gen=(1, 2), tier="old", module="dev_dynamo", hooks=("unjam", "jam"),
    deck=(3,), hall=("coil_hall",),
    block={"id": 478, "label": "Lumen Dynamo Axle", "shape": "cube", "rgb": (30, 40, 34), "light": 8},
    slots=3, holds=True, capacity=True, pose="wheel", crowned=True, recovery=None,
    care=False, passage=False, free_label="Step her off the wheel", free_s=2.0, med_drift=False,
    draw=0.0, idle=0.0, needs_power=True, shed=None,                  # (it makes the power: never shed)
    # manager._hive_beat: 0.35 of power a walker on her feet; waste heat (v2)
    makes={"power": 0.35, "heat": 0.04}, eats={"crowns": 0.0}, stores={}, heat=0.0, mult=("tone", "grip"), tray={},
    st={"spin": 0.01, "n": 0, "jam": 0},
    session={"kind": "session"},                                      # (v1: until the strain exit)
    exit=[([["med.strain", ">=", 0.85]], ("cradle", "berth"), "spent")],
    entry=_RESTED,
    fit={"apt": (("med.grade.stamina", 1.0), ("med.tone", 1.0)), "hist": ("spent",)},
    med={"strain": {"in": 0.07, "cap": 0.85}},                        # (dev_dynamo.STRAIN_H)
    stops=[[["body.energy", "<", 0.08]]],                             # (COLLAPSE: she drops, spent)
    body={"fed": False, "warmth": 0.9, "exertion": 0.55, "temp_band": (35.9, 37.7),
          "touches": (("l_foot", "pain", 0.35), ("r_foot", "pain", 0.35), ("l_shin", "pressure", 0.3),
                      ("r_shin", "pressure", 0.3)),
          "stasis": False, "conscious_floor": 0.0, "posture": "walking"},
    # alien_mind._wright: the wheel stands still with the hive's power - a jammed axle freed first
    chores=[{"job": "unjam", "caste": ("wright",), "when": [["dev.st.jam", "is", True]], "w": 1.6, "dur": 5.0,
             "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"brake": "release", "crown": "release", "free": "release", "jam": "sabotage", "dial": "care",
           "override": "release", "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive", "retune": "hive",
           "unjam": "hive"},
    effects={"brake": "stop", "jam": "jam", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "jam": "down", "spin": "up"},
    mind={"modes": ("walk", "resist", "stumble", "despair", "collapse"),
          "hm": {"stumble": "resist", "collapse": "faint"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "line_kind": "wheel", "pains": "dynamo", "persona": "dynamo",
          "will": {"resist": "resist"}, "reads": {"resist": "her own legs fought (her gait; no rate reads it in v1)"},
          "lines": ("enter", "walk", "resist", "stumble", "despair", "collapse")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "session": {"kind": "shift"},
        "exit": [({"any": [[["med.strain", ">=", 0.6]], [["body.energy", "<", 0.12]]]}, ("somnarium",), "spent")],
        "entry": [["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
        # the axle freed, as in v1; and a wheel braked or sprung (its brake holds it) let go again
        "chores": [{"job": "unjam", "caste": ("wright",), "when": [["dev.st.jam", "is", True]], "w": 1.6, "dur": 5.0,
                    "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
                   {"job": "restart", "caste": ("wright",),
                    "when": [["dev.proc.stopped", "is", True], ["dev.st.jam", "is", False]],
                    "w": 1.4, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
