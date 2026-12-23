"""KindSpec row: the Mending Arbour (sentient/hollow/kindspec.py; economy_minds.md 8.2 and R1-R8, integration.md row 19).
Plain data.  Slot 0 is the patient's board, slot 1 the healer's step: what each does is dev_arbour.py's."""

ROW = dict(
    key="arbour", name="Mending Arbour", label="Mending Arbour", noun="the mending arbour",
    describe="An arbour grown from a ribcage over a sloped board. Its jointed fingers of bone set a broken limb, close a "
             "splint of amber resin round it and dress wounds in clot-silk, while a captive with healing hands stands by to "
             "help.",
    alien=("Thovaul-Ulm", "the knitting lattice"), gen=(2,), tier="A", module="dev_arbour", hooks=(),
    deck=(2,), hall=("recovery",),
    block={"id": 503, "label": "Mending Arbour", "shape": "carpet", "rgb": (200, 170, 110), "light": 5},
    slots=2, holds=True, capacity=False, pose=("arbour", "healer"), crowned=False,
    # fractures and wounds, and a woman losing blood through an open one: this is the first place for both
    recovery={"treats": ("injury", "blood"), "prio": 1, "rates": {"bone": 0.02}},
    care=True, passage=False, free_label="Open the cage", free_s=3.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=True, shed=5,
    # nothing here is made for the stores or eaten by the hour (0.0: the settle draws nothing).  Medicine is the hive's knowledge, 0.02 a
    # game hour with a healer at work (Arbour.advance: ECO.learn); the eats come by the event: a geode's dust and ichor in a
    # cast (the `resin` chore's needs), clot-silk in a dressing, a splint (a stolen medicine) on a break: the tray, or ECO.draw
    makes={}, eats={"geodes": 0.0, "clotsilk": 0.0, "ichor": 0.0, "medicine": 0.0}, stores={},
    heat=0.01, mult=("hands",), tray={"medicine": 2, "clotsilk": 4},
    # lim: the limb in the cage (0 none, 1 left forearm, 2 right forearm, 3 left shin, 4 right shin); knit: her worst break;
    # cg: how far the cage has closed; fing: how busy the fingers are; tie: the cage's bands drawn (1) or hanging (0); silk: the
    # limb last bound in clot-silk (as lim); roll, spl: the rolls of silk and the splints on the rack
    st={"lim": 0, "knit": 0.05, "cg": 0.25, "fing": 0.25, "clue": 0, "tie": 0, "silk": 0, "roll": 0, "spl": 0},
    session={"kind": "stay"},
    exit=[([["ah.slot", "==", 0], ["ah.mended", "==", 1]], ("rest", "berth"), "mended"),
          ([["ah.slot", "==", 0], ["ah.trunk", "==", 1]], ("cradle",), "not the limbs"),
          ([["ah.slot", "==", 1], ["ah.hurt", "==", 1]], ("cradle",), "no board free"),
          ([["ah.slot", "==", 1], ["ah.spell", ">=", 4.0]], ("rest", "berth"), "her hands are tired"),
          ([["ah.slot", "==", 1], ["med.strain", ">=", 0.4]], ("rest", "berth"), "her hands are tired")],
    entry=[{"any": [[["body.fracture", "is", True]], [["body.bleeding", ">", 0.0]],
                    [["body.energy", ">=", 0.6], ["med.strain", "<", 0.25]]]}],
    fit={"apt": (("skill.medicine", 1.0), ("calm", 0.2))},
    med={"strain": {"in": 0.0, "cap": 0.4}, "bone": {"in": 0.0, "cap": 1.0}, "body.sedation": {"in": 0.0, "cap": 0.3},
         "body.pain": {"in": 0.0, "cap": 1.0}, "body.temp": {"in": 0.0, "cap": 37.5}},
    stops=[],
    body={"fed": True, "warmth": 1.1, "exertion": 0.02, "temp_band": (35.9, 37.7), "touches": (), "stasis": False,
          "conscious_floor": 0.0, "posture": "lying"},
    chores=[{"job": "resin", "caste": ("wright",), "when": [["dev.proc.wait", "is", True]], "w": 1.2, "dur": 6.0,
             "anim": "work", "needs": {"geodes": 1, "ichor": 10}, "fn": "cast", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
            {"job": "carry", "caste": ("drone",), "when": [["dev.tray.clotsilk", "<", 2]], "w": 0.8, "dur": 4.0,
             "anim": "work", "needs": {"clotsilk": 1}, "fn": "stock_silk", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
            {"job": "splint", "caste": ("drone",), "when": [["dev.tray.medicine", "<", 1]], "w": 0.5, "dur": 4.0,
             "anim": "work", "needs": {"medicine": 1}, "fn": "stock_splint", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0}],
    # (what the panel's own Controls give the class, and what the engine adds to every panel: the row read alone says the same)
    verbs={"guide": "care", "draught": "care", "warm": "care", "speak": "care", "tap": "care", "dial": "care",
           "bands": "release", "fingers": "release", "free": "release", "override": "release", "splint": "loot", "silk": "loot",
           "retune": "hive", "restart": "hive", "rekey": "hive"},
    effects={"splint": "take:splint:1", "silk": "take:clot_silk:1", "override": "stop"}, harsh={"cg": "up"},
    mind={
        "modes": ("endure", "pain", "calm", "watch", "plead", "tend", "hide", "chat"),
        "hm": {"pain": "sag", "tend": "work", "hide": "resist", "chat": "talk"},
        "spec": {"pain": (0.1, 0.55, 0.5, (9.0, 15.0), "down", None),
                 "tend": (0.0, 0.1, 0.9, (15.0, 24.0), "down", None),
                 "hide": (0.05, 0.1, 1.0, (12.0, 20.0), "down", None),
                 "chat": (0.0, 0.05, 1.0, (10.0, 16.0), "fellow", None)},
        "class": {"hide": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "set": ("endure", 4.0, "%s.set", [("fear", 0.15, "the bone fingers closing on the break"),
                                              ("discomfort", 0.35, "the break going home")],
                    ("Fingers made of bone set my broken limb, and did it better than any surgeon I have met", -0.45, 0.7)),
            "cast": (None, 0.0, "%s.cast", [("surprise", 0.15, "warm resin running round my splint")], None),
            "dress": (None, 0.0, "%s.dress", [("discomfort", 0.08, "cold silk drawn tight on the wound")], None),
            "knit": (None, 0.0, "%s.knit", [("contentment", 0.2, "the limb takes my weight again")],
                     ("My broken limb was whole again in hours, and I knew what they wanted it for", -0.2, 0.6)),
            "tended": (None, 0.0, "%s.tended", [("trust", 0.15, "another captive's warm hands on my splint")],
                       ("A captive like me looked after me when only machines were left", 0.5, 0.6)),
            "taken_note": (None, 0.0, "%s.taken_note", [("anger", 0.1, "the lattice copying my hands")], None),
        },
        "will": {"hide": "hide"},
        "reads": {"hide": "the medicine the hive learns from her x (1 - 0.7 hide)"},
        "readers": {"hide": "Arbour.teach"},
        "bg": {"hide": 0.2},
        "context": ("strain", "bone"), "words": {},
        "pains": "arbour", "persona": "arbour",
        "lines": ("enter", "endure", "pain", "calm", "watch", "plead", "tend", "hide", "chat",
                  "set", "cast", "dress", "knit", "tended", "taken_note"),
    },
    social={"adjacent": "pair", "range": 2.5, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
