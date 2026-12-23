"""KindSpec row: the Clot Spinneret (economy_minds.md R1-R8; integration.md 2.1-2.3 row 14; controls.md 4.2.2).  What it
does with these numbers is in sentient/hollow/dev_spinneret.py; docs/hollow-kinds/spinneret.md is its page.  Plain data."""

ROW = dict(
    key="spinneret", name="Clot Spinneret", label="Clot Spinneret", noun="the clot spinneret",
    describe="A bone frame like a great spinning wheel. A line in each inner elbow, a gland that sets what the blood would "
             "mend with, and two spindles that wind it into silk.",
    alien=("Thyssa-Kael", "the binding thread"), gen=(2,), tier="A", module="dev_spinneret", hooks=("restart", "unjam"),
    deck=(2,), hall=("mill_gallery", "sanguine"),
    block={"id": 498, "label": "Clot Spinneret", "shape": "carpet", "rgb": (150, 110, 100), "light": 4},
    slots=1, holds=True, capacity=True, pose="spinneret", crowned=False, recovery=None, care=False, passage=False,
    free_label="Release the spars", free_s=2.5, med_drift=False,
    # ---- the economy: a bobbin each 1.5 game hours, 20 ml of ichor to a bobbin
    draw=0.01, idle=0.0, needs_power=True, shed=3,
    makes={"clotsilk": 0.667}, eats={"ichor": 13.3}, stores={"clotsilk": 8.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"clotsilk": 6},
    # sp the spindles' speed, bob the bobbin being wound, drip the gland, ten the thread's tension (all 0..1); seal the gland
    # sealed, snarl a tangled spool, rk the bobbins on the rack, rest the spars lowered, ln the lines (0 back
    # on their rails, 1 in her arms, 2 with her blood in them), clue the seal lock's pulse order
    st={"sp": 0.1, "bob": 0.05, "drip": 0.1, "ten": 0.1, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "ln": 0, "clue": 0},
    # ---- the Cantor
    session={"kind": "session", "cap_h": 4.0, "min_h": 0.5},
    exit=[({"any": [[["med.plt", ">=", 0.35]], [["body.blood_loss", ">=", 0.12]], [["body.consciousness", "<", 0.7]]]},
           ("orchard", "cradle"), "spun")],
    entry=[["med.plt", "<", 0.08], ["med.plasma", "<", 0.25], ["med.hb", "<", 0.15]],
    fit={"apt": (("ledger.plt", 1.0),), "hist": ("spun",)},
    # the platelets it keeps; the 200 ml of her blood in the circuit are lent, not taken (in 0: only the cap is a promise)
    med={"plt": {"in": 0.08, "cap": 0.35}, "body.blood_loss": {"in": 0.0, "cap": 0.1}},
    stops=[[["med.plt", ">=", 0.35]], [["body.bleeding", ">", 0]], [["body.blood_loss", ">", 0.1]],
           [["body.consciousness", "<", 0.7]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.06, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.2), ("r_forearm", "pain", 0.2), ("back", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    # ---- the hive's hands: a sealed gland is regrown with one bloom (the hook spends it: a tangle costs nothing)
    chores=[
        {"job": "restart", "caste": ("wright",),
         "when": [["dev.st.on", "==", False], ["dev.jam", "is", False], ["dev.broken", "is", False], ["hive.band", "<=", 1]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",),
         "when": {"any": [[["dev.st.snarl", "==", True], ["dev.st.seal", "!=", True], ["dev.broken", "is", False]],
                          [["dev.st.seal", "==", True], ["dev.broken", "is", False], ["hive.stock.bloom", ">=", 1]]]},
         "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.clotsilk", ">=", 3]],
         "w": 0.9, "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"spars": "care", "brake": "care", "toggle": "sabotage", "snarl": "sabotage", "rinse": "release",
           "withdraw": "release", "free": "release", "bobbin": "loot", "dial": "care", "override": "release",
           "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive", "unjam": "hive", "retune": "hive",
           "rekey": "hive"},
    effects={"toggle": "jam", "snarl": "stock_spoil:clotsilk:tray", "bobbin": "take:clot_silk:n",
             "ov_open": "(step)", "ov_push": "break", "override": "stop"},
    harsh={"on": "up", "sp": "up", "rest": "down"},
    mind={
        "modes": ("endure", "whisper", "struggle", "dizzy", "watch", "despair"),
        "hm": {"whisper": "talk", "dizzy": "sag"},
        "spec": {"watch": (0.02, 0.1, 1.0, (14.0, 22.0), None, None),              # (no gaze: the pose follows the spindles)
                 "whisper": (0.03, 0.05, 1.0, (9.0, 15.0), "fellow", None)},
        "class": {},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "bobbin": ("watch", 3.0, "%s.bobbin", [("disgust", 0.08, "a full bobbin of me rolled into the rack")],
                       ("I watched a machine wind thread out of my own blood and put it on a shelf", -0.5, 0.5)),
            "chill": (None, 0.0, "%s.chill", [("discomfort", 0.1, "my own blood coming back cold into my arms")], None),
            "still": ("watch", 4.0, "%s.still", [("surprise", 0.12, "the spindles ran down and stopped"),
                                                 ("fear", -0.05, "the spindles stopped")], None),
        },
        "will": {"struggle": "slack"},
        "reads": {"slack": "the silk wound from her x (1 - 0.4 slack)"},
        "readers": {"slack": "Spinneret.slack"},
        "bg": {"slack": 0.1},
        "context": ("plt",),
        "words": {},
        "pains": "spinneret", "persona": "spinneret",
        "lines": ("enter", "endure", "whisper", "struggle", "dizzy", "watch", "despair", "bobbin", "chill", "still"),
    },
    social={"adjacent": "row", "range": 4.0, "channel": "facing"},          # two rows face each other: whispers cross twice as well
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
)
