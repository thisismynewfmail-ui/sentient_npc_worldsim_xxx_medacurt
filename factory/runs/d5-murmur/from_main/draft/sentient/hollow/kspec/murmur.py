"""KindSpec row: the Murmur Conduit (WP-D5.3).  DRAFT of the first builder: checked by nothing but work/check_row.py.
One woman speaks into a horn of bone; the veins in the walls carry her voice to three decks.  Plain data."""

ROW = dict(
    key="murmur", name="Murmur Conduit", label="Murmur Conduit", noun="the murmur conduit",
    describe="A narrow alcove with a cowl of ribbed membrane, open at the face, and a horn of bone before her mouth. "
             "The words she speaks into it run through veins in the walls to quiet the halls - the hive's script, or "
             "whatever she slips into it.",
    alien=("Arehhl-Iru", "the soft throat"), gen=(2,), tier="C", module="dev_murmur", hooks=(),
    deck=(2,), hall=("choir_crown",),
    block={"id": 506, "label": "Murmur Conduit", "shape": "stool", "rgb": (150, 120, 130), "light": 3},
    slots=1, holds=True, capacity=True, pose="murmur", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.005, idle=0.0, needs_power=False, shed=1, makes={"calm": 0.4}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"ph": 1, "hope": 0.25, "cut": 1},
    session={"kind": "session", "cap_h": 3.0, "min_h": 0.5},
    # mind.* reads False out of the world: there, a steady nerve and a day already held stand for "calm enough to speak"
    entry=[{"any": [[["mind.fear", "<", 0.4]],
                    [["ah.t", "==", 0.0], ["med.grade.nerve", ">=", 0.5], ["held_h", ">=", 24.0]]]},
           ["med.hoarse", "<", 0.3]],
    exit=[([["med.hoarse", ">=", 0.6]], ("shelfward",), "hoarse")],      # (restless halls: cantor.note("restless_h"), not a rule)
    stops=[[["med.hoarse", ">=", 0.6]]],
    fit={"apt": (("med.grade.voice", 1.0), ("med.grade.nerve", 1.0)), "hist": ("restless_h",)},
    med={"hoarse": {"in": 0.08, "cap": 0.6}},
    body={"fed": True, "warmth": 1.0, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    distressing=True,
    mind={
        "modes": ("speak", "hope", "silence", "hoarse", "listen", "rest", "endure", "panic", "despair"),
        "hm": {"speak": "speak", "hope": "defiant", "silence": "silence", "hoarse": "sag", "listen": "listen", "rest": "calm"},
        # the kind says the script and her own words itself (dev_murmur.tick): their line gap is None, or she would speak twice
        "spec": {"speak": (0.0, 0.05, 1.0, None, "down", None), "hope": (0.0, 0.0, 1.0, None, "up", None),
                 "silence": (0.0, 0.05, 1.0, (18.0, 30.0), "down", None), "hoarse": (0.0, 0.4, 0.7, (14.0, 22.0), "down", None),
                 "listen": (0.0, 0.05, 1.0, (16.0, 26.0), "up", None), "rest": (0.0, 0.2, 0.6, (18.0, 30.0), "down", None)},
        "class": {"hope": "resisting", "silence": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "answer": (None, 0.0, "%s.answer", [("hope", 0.1, "somewhere in the walls they grew quiet for me")],
                       ("I spoke into the wall and felt a whole hall below me grow calm", 0.4, 0.55)),
            "cut": ("listen", 5.0, "%s.cut", [("hope", 0.12, "someone cut a vein of the thing that borrows my voice")], None),
            "mended": (None, 0.0, "%s.mended", [("sadness", 0.06, "they mended the vein again")], None),
            "rest": ("rest", 8.0, "%s.rest", [("relief", 0.15, "I may be quiet for a while")], None),
            "water": (None, 0.0, "%s.water", [("trust", 0.1, "someone gave me water")], None),
            "cowl": ("listen", 5.0, "%s.cowl", [("hope", 0.15, "the cowl is lifting")], None),
            "dry": ("hoarse", 6.0, "%s.dry", [("discomfort", 0.12, "my voice cracked on the words")], None),
        },
        "will": {"hope": "hope", "silence": "silence"},
        "reads": {"hope": "her calm x (1 - 0.625 hope)", "silence": "her calm x (1 - silence)"},
        "readers": {"hope": "Murmur.eco_units", "silence": "Murmur.eco_units"},
        "bg": {"hope": 0.1, "silence": 0.1},
        "context": ("hoarse",),
        "words": {}, "pains": "murmur", "persona": "murmur",
        "lines": ("enter", "speak", "hope", "silence", "hoarse", "listen", "rest", "endure", "panic", "despair",
                  "answer", "cut", "mended", "water", "cowl", "dry"),
    },
    social={"adjacent": None, "range": 0.0, "channel": "veins"},
    amb={"sight": True, "adds": ("murmur",)},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    # a live row declares these too (the panel's compile writes verbs and effects from the control table: keep them equal)
    verbs={"water": "care", "rest": "care", "cut": "sabotage", "cowl": "release", "free": "release"},
    effects={"cut": "line_zero:calm@deck:0"}, chores=[], recovery=None, passage=False, free_s=2.0, med_drift=False, harsh={"on": "up"},
    live=False,
)
