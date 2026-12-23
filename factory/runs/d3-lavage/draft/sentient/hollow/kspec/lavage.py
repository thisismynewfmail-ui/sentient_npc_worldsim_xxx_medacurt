"""KindSpec row: the Lavage Colonnade (DRAFT by the first builder, 09:52 UTC: written from the designs, never imported or
validated by kindspec._K; live=False).  Plain data."""

ROW = dict(
    key="lavage", name="Lavage Colonnade", label="Lavage Colonnade", noun="the lavage colonnade",
    describe="A moving floor of black scales under eight ribbed arches: five breathe a warm, dry antiseptic vapour, three "
             "breathe warm air. Four walk through at a time, just as they are, and come out clean.",
    alien=("Sseithl-Rau", "the cleansing walk"), gen=(2,), tier="B", module="dev_lavage", hooks=(),
    deck=(1,), hall=("lavage_lane", "shelf_s"),
    block={"id": 490, "label": "Lavage Colonnade", "shape": "carpet", "rgb": (36, 44, 42), "light": 4},
    slots=4, holds=True, capacity=False, pose="lavage", crowned=False, recovery=None, care=False, passage=False,
    free_label="Slip her loop", free_s=2.0, med_drift=False,
    draw=0.004, idle=0.0, needs_power=True, shed=2, makes={}, eats={"torque": 0.3}, stores={}, heat=0.01, mult=(), tray={},
    # (o: the four entry marks in metres, the first builder's addition: see design.md, needs.md 1)
    st={"d": 0.1, "v": 0.02, "vap": 0.25, "ht": 0.25, "jam": 0, "n": 0, "o": 0.1},
    session={"kind": "pass"},                       # (session_s: len(path) / 0.5 m/s + margin)
    # newcomers have no body clause out of the world: held_h keeps the row true for them there too
    entry=[{"any": [[["body.hygiene", "<", 0.35]], [["held_h", "<", 3.0]]]}],
    exit=[([["ah.passed", "is", True]], ("carousel", "shelfward"), "washed")],   # CHECK: newcomers -> carousel, others -> her niche
    med={"body.hygiene": {"in": 1.1, "cap": 0.95}},   # CHECK against the runner's U2: 0.55 a pass of about 0.5 gh or more
    stops=[],
    body={"fed": True, "warmth": 1.1, "exertion": 0.2, "temp_band": (36.2, 37.6),        # CHECK the hall band
          "touches": (("r_forearm", "pressure", 0.1),), "stasis": False, "conscious_floor": 0.0, "posture": "walking"},
    chores=[{"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0, "anim": "work",
             "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "restart", "caste": ("wright", "keeper"), "when": [["dev.st.on", "is", False], ["dev.broken", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0}],
    # verbs/effects are filled by the Controls table of dev_lavage; here for reading only
    verbs={"free": "release", "halt": "care", "vent": "sabotage", "jam": "sabotage", "catch": "release"},
    effects={"vent": "stop", "jam": "jam"},
    harsh={},
    mind={"modes": ("walk", "stop", "whisper", "endure", "panic"), "hm": {"walk": "walk", "stop": "resist", "whisper": "talk"},
          "spec": {}, "class": {"stop": "resisting"},              # spec: an own row for "stop" is still to write
          "events": {"vapour": ("endure", 2.0, "vapour", [("discomfort", 0.05, "a dry, sharp warmth")], None),
                     "warm": (None, 0.0, "warm", [("contentment", 0.05, "the warm arches")], None),
                     "loop": (None, 0.0, "loop", [], None)},
          "will": {"stop": "stop"}, "reads": {"stop": "the floor stops 3 s (a pass +0.1 gh, never past her session's end)"},
          "bg": {"stop": 0.1}, "context": (), "words": {},
          "lines": ("enter", "walk", "stop", "whisper", "endure", "panic")},
    social={"adjacent": "string", "range": 3.0, "channel": "whisper"},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=False,
)
