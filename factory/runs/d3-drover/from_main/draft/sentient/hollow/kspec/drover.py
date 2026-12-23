"""KindSpec row: the Drover's Ring (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4, 3.1).
Plain data."""

ROW = dict(
    key="drover", name="Drover's Ring", label="Drover's Ring", noun="the drover's ring",
    describe="Six chitin arms swing from a bone hub at the foot of the only shaft of daylight in the hive; a soft cord runs "
             "from each to a woman's cuffed sleeve and walks her round the track until her legs are strong again. "
             "Three of them sitting down stop the round.",
    alien=("Zhouveth-Kael", "the round"), gen=(2,), tier="B", module="dev_drover", hooks=("unjam", "restart", "jam"),
    deck=(1,), hall=("paddock",),
    block={"id": 491, "label": "Drover's Ring", "shape": "cube", "rgb": (180, 170, 150), "light": 4},
    slots=6, holds=True, capacity=False, pose="drover", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open her cuff", free_s=1.5, med_drift=False,
    draw=0.002, idle=0.0, needs_power=True, shed=2,
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.0, mult=(), tray={},     # (her tone is her body's own: `med`)
    st={"a": 0.01, "w": 0.01, "sup": 0, "sat": 0, "jam": 0, "slip": 0, "rest": 0},   # rest: where each sitter sits (needs.md)
    session={"kind": "session", "cap_h": 4.0, "min_h": 0.5},
    exit=[([["med.tone", ">=", 0.9]], ("shelfward",), "walked")],
    entry=[["med.tone", "<", 0.55], ["body.energy", ">=", 0.4]],
    fit={"apt": (("low.med.tone", 1.0),)},
    med={"tone": {"in": 0.08, "cap": 0.9}},
    stops=[[["body.energy", "<", 0.2]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.35, "temp_band": (35.9, 37.7),
          "touches": (("r_forearm", "pressure", 0.1),), "stasis": False, "conscious_floor": 0.0, "posture": "walking"},
    chores=[{"job": "unjam", "caste": ("wright",), "when": [["dev.st.jam", "is", True]], "w": 1.6, "dur": 5.0,
             "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "restart", "caste": ("wright", "keeper"), "when": [["dev.proc.stopped", "is", True], ["dev.st.jam", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0}],
    verbs={"ease": "care", "bar": "care", "jam": "sabotage", "lock": "release", "pin": "release", "free": "release",
           "all": "release", "unjam": "hive", "restart": "hive"},
    effects={"jam": "jam"}, harsh={},
    social={"adjacent": "ring", "range": 6.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
