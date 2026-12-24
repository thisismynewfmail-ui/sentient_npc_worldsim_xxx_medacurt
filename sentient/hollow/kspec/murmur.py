"""KindSpec row: the Murmur Conduit (sentient/hollow/kindspec.py; numbers from economy_minds.md R1-R8, 7.2 and 7.4, controls.md
4.2.10 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="murmur", name="Murmur Conduit", label="Murmur Conduit", noun="the murmur conduit",
    describe="A narrow alcove: a broad fan of bone ribs and grey membrane behind her head, a horn of bone low by her left hand, its mouth "
             "turned up to hers. What she says runs over a turning drum and through veins in the walls to quiet the halls - the hive's "
             "script, or whatever she slips into it.",
    alien=("Arehhl-Iru", "the soft throat"), gen=(2,), tier="C", module="dev_murmur", hooks=(),
    deck=(2,), hall=("choir_crown",),
    block={"id": 584, "label": "Murmur Conduit", "shape": "stool", "rgb": (150, 120, 130), "light": 3},
    slots=1, holds=True, capacity=True, pose="murmur", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open the cuffs", free_s=2.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=True, shed=1,
    # her voice's calm for each deck a whole vein reaches; the units (how well she soothes, what she slips) are the kind's
    # own answer (dev_murmur.Murmur.eco_units)
    makes={"calm": 0.4}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    # phrases spoken (a counter); hope slipped in, 0..1; veins cut (bit 0: deck 1); how much voice is in the horn now, in
    # quarters (0: none - silent, at rest, worn out, the shell up, let be, no power)
    st={"ph": 0, "hope": 0.25, "cut": 0, "say": 0},
    session={"kind": "session", "cap_h": 3.0, "min_h": 0.5},
    # (her halls restless a game hour: dev_murmur notes restless_h, and the hive's answer to that note replaces her - no
    # rule of the row's: the Cantor sees no device's process)
    exit=[([["med.hoarse", ">=", 0.6]], ("shelfward",), "hoarse")],
    # (out of the world a woman has no feelings to read: there a steady nerve and a day in the hive stand for them)
    entry=[{"any": [[["mind.fear", "<", 0.4]],
                    [["ah.t", "==", 0.0], ["med.grade.nerve", ">=", 0.5], ["held_h", ">=", 24.0]]]},
           ["med.hoarse", "<", 0.3]],
    fit={"apt": (("med.grade.voice", 1.0), ("med.grade.nerve", 1.0)), "hist": ("restless_h",)},
    med={"hoarse": {"in": 0.08, "cap": 0.6}},
    stops=[[["med.hoarse", ">=", 0.6]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[],                                                       # (the generic service mends a cut vein)
    verbs={"water": "care", "rest": "care", "cut": "sabotage", "cowl": "release", "free": "release",
           "ov_open": "sabotage", "ov_push": "sabotage"},
    # (as the panel's compiler writes them: the row read alone - docs, browser tables - is the row in the game)
    effects={"cut": "line_zero:calm@deck:0", "ov_open": "(step)", "ov_push": "break"}, harsh={},
    mind={
        "modes": ("speak", "hope", "silent", "listen", "hoarse", "panic", "despair"),
        "hm": {"speak": "speak", "hope": "defiant", "silent": "silence", "listen": "listen", "hoarse": "sag"},
        # mode: (struggle, sag, eyes, (line gap in clock s) | None, gaze, shout)
        "spec": {"speak": (0.0, 0.1, 0.8, (10.0, 17.0), "down", None),
                 "hope": (0.02, 0.0, 1.0, (9.0, 15.0), "up", None),
                 "silent": (0.05, 0.05, 1.0, (15.0, 23.0), "alien", None),
                 "listen": (0.0, 0.1, 0.9, (13.0, 21.0), "up", None),
                 "hoarse": (0.0, 0.35, 0.6, (14.0, 22.0), "down", None)},
        "class": {"hope": "resisting", "silent": "resisting"},
        "scores": "scores", "body_text": "body_text",
        # word: (forced mode | None, clock s, line key | None, feelings, memory | None)
        "events": {
            "answer": ("watch", 5.0, "%s.answer", [("trust", 0.12, "somebody down the vein heard me"),
                                                   ("loneliness", -0.15, "somebody down the vein heard me")],
                       ("I slipped my own words into their horn, and somebody in the dark knocked back", 0.6, 0.7)),
            "soothe": (None, 0.0, "%s.soothe", [("guilt", 0.18, "my voice is what keeps them quiet"),
                                                ("affection", 0.06, "the woman who stopped crying")],
                       ("I read the hive's words so kindly that a woman I cannot see stopped crying", -0.2, 0.6)),
            "crack": ("sag", 5.0, "%s.crack", [("discomfort", 0.18, "my voice splitting like dry wood")], None),
            "hush": ("watch", 5.0, "%s.hush", [("surprise", 0.25, "one of the veins went dead in the wall")],
                     ("Somebody cut one of the horn's veins, and a whole hall went out of my voice", 0.3, 0.55)),
            "drink": (None, 0.0, "%s.drink", [("trust", 0.12, "cool water, held for me by a human hand"),
                                              ("contentment", 0.06, "cool water")],
                      ("Someone came to the alcove and gave me water", 0.6, 0.6)),
            "hold": (None, 0.0, "%s.hold", [("contentment", 0.08, "the horn let me be quiet")], None),
        },
        "will": {"hope": "hope", "silent": "silence"},
        "reads": {"hope": "her calm x (1 - 0.625 hope)", "silence": "her calm x (1 - 1 silence)"},
        "readers": {"hope": "Murmur.voice", "silence": "Murmur.voice"},
        "bg": {"hope": 0.1, "silence": 0.1},
        "context": ("hoarse",),
        "words": {"watch": "listening to the veins in the wall", "sag": "swallowing past a cracked voice"},
        "pains": "murmur", "persona": "murmur",
        "lines": ("enter", "speak", "hope", "silent", "listen", "hoarse", "panic", "despair",
                  "answer", "soothe", "crack", "hush", "drink", "hold"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ("murmur",)},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    distressing=True, live=True,
)
