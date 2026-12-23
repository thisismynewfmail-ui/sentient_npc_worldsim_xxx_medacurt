"""KindSpec row: the Twin Yoke (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.3, CONTROLS
4.3.4).  Rates are a game hour's; `makes` counts a whole beam (Yoke.eco_units).  Plain data."""

ROW = dict(
    key="yoke", name="Twin Yoke", label="Twin Yoke", noun="the twin yoke",
    describe="A beam of black bone rocking on a pivot like a skull, with a yoke at each end. Two women who care for each other "
             "work it, one down as the other rises, and lift the hive's water from the rock.",
    alien=("Eshoul-Kael", "the two who lift"), gen=(2,), tier="A", module="dev_yoke", hooks=(),
    deck=(3,), hall=("well_hall",),
    block={"id": 510, "label": "Twin Yoke", "shape": "cube", "rgb": (190, 180, 160), "light": 4},
    slots=2, holds=True, capacity=True, pose="yoke", crowned=False, recovery=None, care=False, passage=False,
    free_label="Unyoke her", free_s=2.0, med_drift=False,
    draw=0.0, idle=0.0, needs_power=False, shed=None,                 # (two women lift it: no power, never shed)
    makes={"water": 8.0, "heat": 0.08}, eats={}, stores={"water": 20.0}, heat=0.0, mult=("rhythm",), tray={},
    # sr strokes a minute; lock the beam level; car who carries for both (0 nobody, 1, 2); cis the cisterns 0..1;
    # vlv the check valve fouled; bias the pivot's bias (1 the hive's)
    st={"sr": 1, "lock": 0, "car": 0, "cis": 0.05, "vlv": 0, "bias": 0.25},
    session={"kind": "shift", "cap_h": 8.0},
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],     # (and a tie: alloc's pairs)
    exit=[({"any": [[["body.energy", "<", 0.1]], [["med.strain", ">=", 0.6]]]}, ("somnarium",), "spent")],
    fit={"apt": (("med.tone", 1.0), ("med.grade.stamina", 0.5)), "hist": ("spent",)},
    med={"strain": {"in": 0.05, "cap": 0.6}, "body.energy": {"in": -0.05}},
    stops=[[["body.energy", "<", 0.1]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.4, "temp_band": (35.9, 37.7),
          "touches": (("back", "pressure", 0.3), ("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[{"job": "restart", "caste": ("wright",),
             "when": {"any": [[["dev.st.vlv", "==", 1], ["dev.broken", "is", False]],
                              [["dev.st.on", "is", False], ["dev.broken", "is", False]]]},
             "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release"}, effects={},                            # (written from the panel's table at registration)
    harsh={"on": "up", "lock": "down", "bias": "up", "sr": "up"},
    mind={
        "modes": ("lift", "carry", "rest", "defy", "answer", "wait", "despair"),
        "hm": {"lift": "work", "carry": "work", "rest": "endure", "defy": "defiant", "answer": "talk", "wait": "watch"},
        "spec": {"lift": (0.05, 0.2, 0.8, (16.0, 26.0), "down", None),
                 "carry": (0.15, 0.1, 1.0, (12.0, 20.0), "fellow", None),
                 "rest": (0.0, 0.55, 0.3, (16.0, 25.0), "down", None),
                 "defy": (0.25, 0.0, 1.0, (9.0, 15.0), "alien", None),
                 "answer": (0.05, 0.1, 1.0, (9.0, 15.0), "fellow", None),
                 "wait": (0.0, 0.2, 0.9, (14.0, 24.0), "up", None)},
        "class": {"defy": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "lock": ("rest", 5.0, "%s.lock", [("contentment", 0.08, "the beam came level and the weight went off my shoulders")], None),
            "alone": ("wait", 6.0, "%s.alone", [("sadness", 0.15, "the other end of the beam is empty")], None),
            "joined": ("wait", 4.0, "%s.joined", [("affection", 0.1, "someone took up the other end")], None),
            "dry": ("wait", 4.0, "%s.dry", [("surprise", 0.2, "the pump coughed and brought up nothing")],
                    ("The pump coughed dry, and for a while nothing down here could make us lift", 0.4, 0.45)),
            "carried": (None, 0.0, "%s.carried", [("affection", 0.12, "she is lifting for both of us")],
                        ("When I had nothing left she lifted the beam for both of us", 0.6, 0.65)),
            "drink": (None, 0.0, "%s.drink", [("trust", 0.1, "someone held a cup of water for me")], None),
            "parted": ("despair", 8.0, "%s.parted", [("grief", 0.3, "they took her from the other end of the beam")],
                       ("They took her from the other end of the beam", -0.8, 0.8)),
            "phrase": ("wait", 4.0, "%s.phrase", [("trust", 0.1, "words from outside")], None),
        },
        "will": {"carry": "carry", "rest": "rest", "defy": "defy"},
        "reads": {"carry": "her strain x (1 + 0.5 carry)", "rest": "the stroke x (1 - 0.5 rest)",
                  "defy": "the stroke x (1 - 0.5 defy)"},
        "readers": {"carry": "Yoke._heed", "rest": "Yoke._heed", "defy": "Yoke._heed"},
        "bg": {"carry": 0.1, "rest": 0.05, "defy": 0.05},
        "context": ("strain", "tone"),
        "words": {"lift": "lifting her end of the beam", "carry": "lifting for both of them", "rest": "hanging on the level bar",
                  "defy": "refusing the beam", "answer": "calling along the beam", "wait": "standing at a level beam",
                  "despair": "weeping at the bar"},
        "pains": "yoke", "persona": "yoke",
        "lines": ("enter", "lift", "carry", "rest", "defy", "answer", "wait", "despair", "lock", "alone", "joined", "dry",
                  "carried", "drink", "parted", "phrase"),
    },
    social={"adjacent": "pair", "range": 13.0, "channel": None},      # (the beam is twelve metres: they call along it)
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=False, distressing=True,
)
