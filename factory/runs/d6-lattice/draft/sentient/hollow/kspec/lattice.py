"""KindSpec row: the Reckoning Lattice (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.3, CONTROLS
4.2.9).  Plain data.  DRAFT, never validated: load it through kindspec before trusting it; live stays False until the gates pass."""

_RESTED = [["med.strain", "<", 0.25], ["body.energy", ">", 0.7], ["body.energy", ">=", 0.6]]     # (as the live v2 loom and dynamo)
_SPENT = [[["body.energy", "<", 0.15]], [["body.head_pain", ">=", 0.4]]]

ROW = dict(
    key="lattice", name="Reckoning Lattice", label="Reckoning Lattice", noun="the reckoning lattice",
    describe="Six thrones grown from one hand of bone, its fingers closed over a turning sphere of glyphs. Fine filaments rest on "
             "the sitters' hair, and what the six of them guess together, the hive flies by.",
    alien=("Kaeyrek-Tesh", "the ring that counts"), gen=(2,), tier="C", module="dev_lattice",
    hooks=("body_at", "work", "restart", "do_pause", "do_lift", "do_easeseat", "do_housing", "do_rings", "do_closeh"),
    deck=(2,), hall=("cognition_vault",),
    block={"id": 505, "label": "Reckoning Lattice", "shape": "chair", "rgb": (190, 184, 164), "light": 6},
    slots=6, holds=True, capacity=True, pose="lattice", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open the cuffs", free_s=3.0, med_drift=False,
    draw=0.005, idle=0.005, needs_power=True, shed=1,
    # a sixth of consensus is one mind-hour; known and known_places are READ, never used up
    makes={"reckon": 0.05}, eats={"known": 0.0, "known_places": 0.0, "power": 0.005}, stores={}, heat=0.0,
    mult=("rhythm",), tray={},
    # sum: how far this sum is; cons: how far they agree; cnt: sums finished (wraps at 1000); mind: whose filaments are on (6 bits);
    # pause: it rests; fal: how much of the ring counts wrong on purpose
    st={"sum": 0.05, "cons": 0.05, "cnt": 0, "mind": 0, "pause": 0, "fal": 0.05},
    session={"kind": "session", "cap_h": 4.0, "min_h": 0.5},
    exit=[({"any": _SPENT}, ("shelfward", "somnarium"), "spent")],
    entry=_RESTED,
    fit={"apt": (("med.grade.mind", 1.0),), "hist": ("collude",)},
    med={"body.head_pain": {"in": 0.1, "cap": 0.4}, "body.energy": {"in": -0.06, "cap": 0.85}},   # (dev_lattice.HEAD_H, ENERGY_H)
    stops=_SPENT,
    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 37.7),
          "touches": (("head", "pressure", 0.1), ("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "==", True]], "w": 1.25,
             "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0}],
    verbs={"pause": "care", "lift": "care", "easeseat": "care", "speak": "care", "tap": "care", "housing": "sabotage", "rings": "sabotage",
           "closeh": "sabotage", "free": "release"},
    effects={"housing": "(step)", "rings": "(step)", "closeh": "false_sum"},
    harsh={"on": "up", "pause": "down"},                              # (a pause is ease: st.pause may rise under a care verb)
    mind={
        "modes": ("reckon", "collude", "strain", "bargain", "jest", "drift", "despair"),
        "hm": {"reckon": "work", "collude": "defiant", "strain": "sag", "bargain": "plead", "jest": "talk"},
        "spec": {"reckon": (0.0, 0.1, 0.7, (16.0, 25.0), "up", None), "collude": (0.0, 0.0, 0.95, (14.0, 22.0), "fellow", None),
                 "strain": (0.0, 0.4, 0.5, (14.0, 22.0), "down", None), "bargain": (0.05, 0.05, 1.0, (12.0, 20.0), "alien", None),
                 "jest": (0.0, 0.05, 1.0, (15.0, 24.0), "fellow", None)},
        "class": {"collude": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "sum": ("watch", 3.0, "%s.sum", [("surprise", 0.1, "the answer we made between us, hanging there in light")], None),
            "check": ("panic", 3.0, "%s.check", [("fear", 0.25, "it went back over our sum and it is looking for who lied")],
                      ("It went back over the sum we had falsified, one mind after another", -0.6, 0.6)),
            "flew": ("watch", 4.0, "%s.flew", [("contentment", 0.2, "they came home empty and nobody burned"), ("pride", 0.2, "our wrong number")],
                     ("They flew where we told them and came home with nothing", 0.7, 0.7)),
            "slack": ("watch", 3.0, "%s.slack", [("relief", 0.15, "the hum went out of my skull")], None),
        },
        "will": {"collude": "collude"}, "reads": {"collude": "the true sum x (1 - collude); three who agree make it false"},
        "readers": {"collude": "Lattice.work"}, "bg": {"collude": 0.05},
        "context": ("strain",), "words": {"watch": "watching the sphere"},
        "pains": "lattice", "persona": "lattice",
        "lines": ("enter", "reckon", "collude", "strain", "bargain", "jest", "drift", "despair", "sum", "check", "flew", "slack"),
    },
    social={"adjacent": "ring", "range": 3.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
