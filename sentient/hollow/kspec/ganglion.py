"""KindSpec row: the Ganglion (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 33).  A relay
of the hive's nerve-trunk: orders pass through the mind of the woman whose palms rest on its plates.  Plain data."""

ROW = dict(
    key="ganglion", name="Ganglion", label="Ganglion", noun="the ganglion",
    describe="A narrow seat of bone grown into a knot of the hive's nerve-trunk. Every order passes through the mind of the woman "
             "in it, her palms on two glowing plates: she hears the hive think, and the crowns hold by her.",
    alien=("Sseitesh-Esk", "where the will passes"), gen=(2,), tier="B", module="dev_ganglion", hooks=(),
    deck=(1, 2, 3), hall=("landing_d1", "shelf_s", "landing_d2", "sanguine", "landing_d3", "galley_hall", "coil_hall"),
    block={"id": 595, "label": "Ganglion", "shape": "stool", "rgb": (200, 200, 210), "light": 5},
    slots=1, holds=True, capacity=True, pose="ganglion", crowned=False, recovery=None, care=False, passage=False,
    free_label="Free her palms", free_s=2.0, med_drift=False,
    # ---- the economy: nerve[d] = the mean over a deck's relays of alert x (1 - noise); 0.5 with nobody at the plates --------
    draw=0.01, idle=0.0, needs_power=True, shed=3, makes={"nerve": 1.0}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    # nv the deck's nerve 0..1; fe what the knot feels (0 calm, 1 fear, 2 anger, 3 hope); fid what she carries true 0..1;
    # sh the junction shunted round her; gnd 0 whole, 1 the cap off (the plates dark), 2 the rod on the core; damp the crown damped;
    # sig counts the orders that pass through her (0..99, round again)
    st={"nv": 0.05, "fe": 0, "fid": 0.1, "sh": 0, "gnd": 0, "damp": 0, "sig": 0},
    # ---- her shift ------------------------------------------------------------------------------------------------------
    session={"kind": "shift", "cap_h": 8.0, "min_h": 1.0},
    entry=[["med.strain", "<", 0.3], ["med.plasma", "<=", 0.25], ["body.energy", ">=", 0.7]],
    exit=[({"any": [[["ah.ns", ">=", 0.6]], [["body.energy", "<", 0.2]]]}, ("shelfward", "somnarium"), "spent")],
    fit={"apt": (("med.grade.nerve", 1.0), ("med.grade.mind", 1.0)), "hist": ("scream",)},
    med={"body.energy": {"in": -0.06}, "body.head_pain": {"in": 0.0, "cap": 0.25}, "ah.ns": {"in": 0.075, "cap": 0.6}},
    stops=[[["ah.ns", ">=", 0.6]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.05, "temp_band": (35.9, 37.7),
          # her palms on the plates; the filaments rest on her scalp (nothing enters the skin)
          "touches": (("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15), ("head", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    # ---- the hive's hands -----------------------------------------------------------------------------------------------
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.st.gnd", ">=", 1], ["dev.broken", "is", False]], "w": 1.25,
             "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
            {"job": "rejoin", "caste": ("wright",), "when": [["dev.st.sh", ">=", 1], ["dev.st.gnd", "==", 0], ["dev.broken", "is", False],
                                                              ["dev.proc.rejoin", "is", True]],
             "w": 0.8, "dur": 4.0, "anim": "work", "needs": {}, "fn": "rejoin", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release", "shunt": "care", "tap": "care", "cap": "sabotage", "rod": "sabotage", "filaments": "release",
           "dial": "care", "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive", "rejoin": "hive"},
    effects={"cap": "(step)", "rod": "nerve_zero:@deck:1", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "sh": "down", "damp": "down"},
    # ---- her mind -------------------------------------------------------------------------------------------------------
    mind={
        "modes": ("relay", "tap", "scream", "drift", "hush", "fear", "shaken", "despair"),
        "hm": {"relay": "work", "tap": "talk", "scream": "break", "drift": "doze", "hush": "listen", "fear": "panic", "shaken": "panic"},
        "spec": {"relay": (0.05, 0.1, 0.7, (15.0, 24.0), "up", None), "tap": (0.05, 0.05, 0.8, (11.0, 18.0), "down", None),
                 "scream": (0.6, 0.0, 1.0, (9.0, 15.0), "up", None), "drift": (0.0, 0.6, 0.0, (20.0, 28.0), None, None),
                 "hush": (0.0, 0.15, 0.6, (18.0, 28.0), None, None),
                 "fear": (0.75, 0.0, 1.0, (5.0, 9.0), "dart", None), "shaken": (0.5, 0.0, 0.9, (7.0, 12.0), "dart", None)},
        "class": {"scream": "resisting", "tap": "resisting", "fear": "urgent", "shaken": "urgent"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "glimpse": ("watch", 3.0, "%s.glimpse", [("surprise", 0.2, "I saw a place through eyes that are not mine")],
                        ("I looked at a corridor I have never stood in, through one of them", -0.3, 0.55)),
            "order": (None, 0.0, "%s.order", [("fear", 0.05, "an order went through me")],
                      ("An order went through my head before it reached the one who had to obey it", -0.4, 0.5)),
            "scream": (None, 0.0, "%s.scream", [("hope", 0.1, "for a breath the hive could not hear itself"),
                                                ("anger", 0.05, "I filled their nerve from wall to wall")],
                       ("I filled the hive's nerve until it could not hear itself think", 0.35, 0.7)),
            "tap": ("watch", 2.0, "%s.tap", [("trust", 0.08, "a hand on the other side of the plate")],
                    ("Somebody tapped on my plate, and it was not one of them", 0.5, 0.6)),
            "eased": (None, 0.0, "%s.eased", [("contentment", 0.08, "they go round me now, and it is quiet")], None),
            "dark": ("watch", 4.0, "%s.dark", [("surprise", 0.15, "the plates went dark under my hands")], None),
        },
        "will": {"scream": "scream", "tap": "tap"},
        "reads": {"scream": "what she carries x (1 - 0.35 scream); at its height the whole knot screams",
                  "tap": "what she carries x (1 - 0.1 tap); a sign may run along the trunk"},
        "readers": {"scream": "Ganglion.wills", "tap": "Ganglion.wills"},
        "bg": {"scream": 0.02, "tap": 0.1},
        "context": ("strain", "tone"),
        "words": {"watch": "looking at something that is not here"},
        "pains": "ganglion", "persona": "ganglion",
        "lines": ("enter", "relay", "tap", "scream", "drift", "hush", "fear", "shaken", "despair", "glimpse", "order", "eased", "dark"),
    },
    social={"adjacent": "string", "range": 0.0, "channel": "trunk"}, amb={"sight": True, "adds": ()},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=True, distressing=True,
)
