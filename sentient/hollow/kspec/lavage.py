"""KindSpec row: the Lavage Colonnade (sentient/hollow/kindspec.py; identity and place from integration.md 2.1 and
layout.md 8.5, the tile's keys from 2.2, the economy from economy_minds.md R2-R4, the panel from controls.md 4.1.6).  A
moving floor under a row of ribbed arches: a warm, dry antiseptic vapour, then warm air.  Plain data; every rate is a game
hour's (50 clock seconds)."""

ROW = dict(
    key="lavage", name="Lavage Colonnade", label="Lavage Colonnade", noun="the lavage colonnade",
    describe="A moving floor of black scales under a row of ribbed arches: the first breathe a warm, dry antiseptic vapour, "
             "the last breathe warm air. Four walk through at a time, just as they are, and come out clean.",
    alien=("Sseithl-Rau", "the cleansing walk"), gen=(2,), tier="B", module="dev_lavage", hooks=(),
    deck=(1,), hall=("lavage_lane", "shelf_s"),
    block={"id": 568, "label": "Lavage Colonnade", "shape": "carpet", "rgb": (36, 44, 42), "light": 4},
    slots=4, holds=True, capacity=False, pose="lavage", crowned=False, recovery=None, care=False, passage=False,
    free_label="Slip her loop", free_s=2.0, med_drift=False,
    # ---- the economy: a floor on the line shaft, lumen-warmed vapour, arches that want the deck's warmth.  No water
    draw=0.004, idle=0.0, needs_power=True, shed=2,
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.01, mult=(), tray={},
    # ---- the tile.  d: metres the floor has carried anyone since it last stood empty, v: its pace (m a clock second),
    #      o: a place's own zero on it (she is d - o metres along; -99: nobody), vap / ht: how hard the vapour arches and
    #      the warm ones breathe, vw: how much warmer than the hive's own a hand has made the vapour,
    #      n: how many are on it.  The browser runs d on by v itself, so a push every 2 m will do
    st={"d": 2.0, "v": 0.02, "o": 0.01, "vap": 0.25, "ht": 0.25, "vw": 0.15, "jam": 0, "n": 0},
    # ---- the Cantor.  A pass is a goal: session_s gives the clock for her place in the line, about a game hour (two for the
    #      last of four on foot behind one who stops); she is let off when she is out.  notes.washed: the hive's note on a
    #      woman who stands aside clean, which holds near and far alike (dev_lavage._washed)
    session={"kind": "pass", "cap_h": 2.0},
    entry={"any": [[["body.hygiene", "<", 0.35]], [["ledger.t", "==", None]]]},
    exit=[([["notes.washed", "is", True]], ("carousel", "shelfward"), "washed")],
    fit={},
    med={"body.hygiene": {"in": 0.55, "cap": 0.95}},           # (a pass: its vapour arches, all in its first hour)
    stops=[[["body.consciousness", "<", 0.6]]],
    body={"fed": True, "warmth": 1.1, "exertion": 0.2, "temp_band": (35.9, 37.7),
          "touches": (("r_forearm", "pressure", 0.1),),        # (the loop round her right wrist, over the cuff)
          "stasis": False, "conscious_floor": 0.0, "posture": "walking"},
    # ---- the hive's hands: only ever on the machine
    chores=[{"job": "restart", "caste": ("wright", "keeper"),
             "when": [["dev.st.on", "==", False], ["dev.st.jam", "is", False], ["dev.broken", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
             "ttl": 60.0},
            {"job": "unjam", "caste": ("wright",), "when": [["dev.st.jam", "is", True], ["dev.broken", "is", False]],
             "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev",
             "ttl": 60.0}],
    verbs={"halt": "care", "vent": "sabotage", "jam": "sabotage", "catch": "release", "free": "release",
           "restart": "hive", "unjam": "hive",
           # (the framework's own, which every panel of this kind has: its words, its dials, its override, its overload)
           "speak": "care", "tap": "care", "dial": "care", "override": "release", "ov_open": "sabotage",
           "ov_push": "sabotage", "retune": "hive"},
    effects={"vent": "stop", "jam": "jam", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={
        "modes": ("walk", "stop", "count", "whisper", "endure", "panic"),
        "hm": {"walk": "walk", "stop": "resist", "whisper": "talk"},
        # mode: (struggle, sag, eyes, the gap between lines, where she looks, shout)
        "spec": {"walk": (0.0, 0.15, 1.0, (15.0, 24.0), None, None),
                 "stop": (0.35, 0.05, 1.0, (9.0, 15.0), None, None),
                 "count": (0.0, 0.1, 1.0, (14.0, 22.0), "up", None)},
        "class": {"stop": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "loop": (None, 0.0, "%s.loop", [("discomfort", 0.03, "the loop drawing me along by the wrist")], None),
            "vapour": ("endure", 2.0, "%s.vapour", [("discomfort", 0.05, "a dry, sharp warmth in my nose and my clothes")],
                       None),
            "warm": (None, 0.0, "%s.warm", [("contentment", 0.05, "the warm arches at the end of the lane")], None),
            "still": (None, 0.0, "%s.still", [("surprise", 0.1, "the floor stood still under us")], None),
            "out": (None, 0.0, "%s.out", [("contentment", 0.04, "off the moving floor and clean")],
                    ("I was walked under a row of black bone arches and came out clean and dry", -0.2, 0.4)),
            "unwashed": (None, 0.0, "%s.unwashed", [("surprise", 0.1, "arches that breathed on me and did nothing")],
                         ("I was walked under a row of black bone arches and stepped off just as I went in", -0.1, 0.35)),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None),
        },
        "will": {"stop": "stop"},
        "reads": {"stop": "the floor's pace x (1 - 0.2 stop)"},
        "readers": {"stop": "Lavage._run"},
        "bg": {"stop": 0.1},
        "context": (),
        "words": {"watch": "listening for the voice outside the lane", "stop": "digging her heels in on the moving floor"},
        "pains": "lavage", "persona": "lavage",
        "lines": ("enter", "walk", "stop", "count", "whisper", "endure", "panic", "loop", "vapour", "warm", "still", "out",
                  "unwashed", "phrase"),
    },
    social={"adjacent": "string", "range": 3.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
