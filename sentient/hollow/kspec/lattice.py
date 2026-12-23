"""KindSpec row: the Reckoning Lattice (sentient/hollow/kindspec.py; dev_lattice.py is its machine).  Plain data.

Six women on bone thrones in a ring under the closing fingers of one great hand; filaments fine as frost rest on their
hair and the ring counts: which road is empty at dusk, how thin a town's watch is.  No command goes to them and no pulse:
the machine only listens to six people doing sums, and what it costs them is their strength and an ache."""

ROW = dict(
    key="lattice", name="Reckoning Lattice", label="Reckoning Lattice", noun="the reckoning lattice",
    describe="Six tall thrones of bone in a ring, filaments fine as frost resting on the hair. Between them a sphere of glyphs "
             "turns through the hive's sums: which road is empty at dusk, how thin a town's watch is.",
    alien=("Kaeyrek-Tesh", "the ring that counts"), gen=(2,), tier="C", module="dev_lattice", hooks=(),
    deck=(2,), hall=("cognition_vault",),
    block={"id": 583, "label": "Reckoning Lattice", "shape": "chair", "rgb": (190, 184, 164), "light": 6},
    slots=6, holds=True, capacity=True, pose="lattice", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the cuffs", free_s=2.0, med_drift=False,
    # ---- the economy: knowledge (dev_lattice.work learns it), for two towns' names and a trickle of power
    draw=0.005, idle=0.005, needs_power=True, shed=1,
    makes={"reckon": 0.05}, eats={"known": 0.0, "known_places": 0.0}, stores={}, heat=0.0, mult=("rhythm",), tray={},
    # sum: the sum under way (0..1); cons: the ring's consensus (0..1); cnt: sums agreed (a counter); mind: which places
    # are counting (6 bits); pause: the ring rests; fal: 1 false beads, 2 a false sum let in, 4 the housing open, 8 a
    # number going round; slates: finished sums standing in the rack for the Cantor (0..9); clue: the falsifier's pattern ({lock: glyphs}, the panel engine's)
    st={"sum": 0.05, "cons": 0.05, "cnt": 0, "mind": 0, "pause": 0, "fal": 0, "slates": 0, "clue": 0},
    session={"kind": "session", "cap_h": 4.0, "min_h": 0.5},
    exit=[({"any": [[["body.energy", "<", 0.15]], [["body.head_pain", ">=", 0.4]]]},
           ("somnarium", "cradle", "berth"), "spent")],
    entry=[["body.energy", ">=", 0.5], ["body.head_pain", "<", 0.2]],
    fit={"apt": (("med.grade.mind", 1.0), ("calm", 0.2), ("rested", 0.2)), "hist": ("collude",)},
    # her strength, and an ache behind the eyes that eases by itself in a few hours: never past 0.4
    # (body.pain is the body's own sum of its parts' pain: a third of what the head feels)
    med={"body.energy": {"in": -0.06}, "body.head_pain": {"in": 0.08, "cap": 0.4}, "body.pain": {"in": 0.026}},
    stops=[[["body.energy", "<", 0.15]], [["body.head_pain", ">=", 0.4]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          # filaments on her hair, her forearms along the rests, the padded cuffs that keep her in the seat
          "touches": (("head", "pressure", 0.08), ("l_forearm", "pressure", 0.12), ("r_forearm", "pressure", 0.12)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.broken", "is", False]], "w": 1.25,
             "dur": 5.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
            # filaments someone lifted, let down again by the machine's own arm: worked at the back of the throne
            {"job": "relay", "caste": ("wright",), "when": [["dev.proc.lifted", ">=", 1], ["dev.broken", "is", False]], "w": 0.7,
             "dur": 5.0, "anim": "work", "needs": {}, "fn": "relay", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "read", "caste": ("cantor",), "when": [["dev.proc.unread", ">=", 1]], "w": 0.8, "dur": 6.0, "anim": "speak",
             "needs": {}, "fn": "read_sum", "unseen_h": 1.0, "claim": "dev", "ttl": 90.0}],
    verbs={"pause": "care", "lift": "care", "easeseat": "care", "soothe": "care", "speak": "care", "tap": "care",
           "housing": "sabotage", "rings": "sabotage", "closeh": "sabotage", "hood": "sabotage", "whisper": "sabotage",
           "cell": "loot", "free": "release", "dial": "care", "override": "release", "ov_open": "sabotage",
           "ov_push": "sabotage", "restart": "hive", "retune": "hive", "rekey": "hive"},
    effects={"housing": "(step)", "rings": "(step)", "whisper": "(step)", "closeh": "false_sum", "hood": "stop",
             "cell": "take:lumen_cell:1", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={},
    mind={
        "modes": ("reckon", "collude", "dissent", "strain", "drift", "panic", "despair"),
        "hm": {"reckon": "work", "collude": "defiant", "dissent": "resist", "strain": "sag"},
        # (struggle, sag, eyes, (gap low, high) clock s, gaze, a call)
        "spec": {"reckon": (0.0, 0.05, 0.8, (14.0, 24.0), "up", None),
                 "collude": (0.0, 0.05, 0.9, (12.0, 20.0), "fellow", None),
                 "dissent": (0.15, 0.0, 1.0, (9.0, 16.0), "up", None),
                 "strain": (0.0, 0.45, 0.45, (16.0, 28.0), "down", None)},
        "class": {"collude": "resisting", "dissent": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "sum": ("watch", 3.0, "%s.sum", [("surprise", 0.1, "the light went out over the floor and the sum was done")], None),
            "home": ("panic", 3.0, "%s.home", [("fear", 0.3, "the thing said the name of my own town"),
                                              ("anger", 0.25, "it is using me to find my own people")],
                     ("A ring of women did a sum for a machine, and the answer was %(town)s", -0.8, 0.8)),
            "false": (None, 0.0, "%s.false", [("contentment", 0.15, "it took our wrong number and believed it"), ("hope", 0.1)],
                      ("We gave the machine a false sum between us and it never knew", 0.6, 0.7)),
            "check": ("panic", 3.0, "%s.check", [("fear", 0.25, "it went back over our sum and found the lie")],
                      ("The machine went back over our sum and knew that we had lied", -0.5, 0.6)),
            "ache": ("sag", 4.0, "%s.ache", [("discomfort", 0.2, "an ache behind my eyes from the counting")], None),
            "spent": ("sag", 6.0, "%s.spent", [("contentment", 0.1, "the threads came off my hair")], None),
            "quiet": (None, 0.0, "%s.quiet", [("contentment", 0.12, "the numbers stopped for a while"), ("fear", -0.05)], None),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None),
        },
        "will": {"collude": "collude", "dissent": "dissent"},
        "reads": {"collude": "what the hive learns of her counting (x (1 - 0.6 collude)); a ring of 1.5 makes the sum false",
                  "dissent": "her share of the ring's consensus (x (1 - 0.8 dissent)), and more ache for her"},
        "readers": {"collude": "Lattice.wills", "dissent": "Lattice.wills"},
        "bg": {"collude": 0.05, "dissent": 0.05},
        "context": (),
        "words": {"watch": "watching the sphere", "sag": "resting her eyes"},
        "pains": "lattice", "persona": "lattice",
        "lines": ("enter", "reckon", "collude", "dissent", "strain", "drift", "panic", "despair",
                  "sum", "home", "false", "check", "ache", "spent", "quiet", "phrase"),
    },
    social={"adjacent": "ring", "range": 3.4, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=True, distressing=True,
)
