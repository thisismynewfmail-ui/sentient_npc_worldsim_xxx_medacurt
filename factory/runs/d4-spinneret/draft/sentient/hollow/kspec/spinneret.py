"""KindSpec row: the Clot Spinneret (sentient/hollow/kindspec.py; economy_minds.md R1-R10, integration.md row 14).  Plain
data."""

ROW = dict(
    key="spinneret", name="Clot Spinneret", label="Clot Spinneret", noun="the clot spinneret",
    describe="Two great spindles whirl in a frame of bone, spinning a thread of clot-silk out of her blood; what they do "
             "not need goes back to her. Wrights mend the hive's machines and walls with it.",
    alien=("Thyssa-Kael", "the binding thread"), gen=(2,), tier="A", module="dev_spinneret",
    hooks=("restart", "unjam", "collect"),
    deck=(2,), hall=("mill_gallery", "sanguine"),
    block={"id": 498, "label": "Clot Spinneret", "shape": "carpet", "rgb": (150, 110, 100), "light": 4},
    slots=1, holds=True, capacity=True, pose="spinneret", crowned=False, recovery=None, care=False, passage=False,
    free_label="Release the spars", free_s=2.0, med_drift=True,
    draw=0.01, idle=0.0, needs_power=True, shed=3,
    # a bobbin a game hour and a half, 20 ml of ichor each; whole bobbins come off the spindle (work())
    makes={"clotsilk": 0.667}, eats={"ichor": 13.3}, stores={"clotsilk": 8.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"clotsilk": 6},
    # sp -1..1: the spindles' speed, backwards while the circuit goes home; the others 0..1, rk 0..6, clue the lock's
    st={"sp": 0.1, "bob": 0.05, "drip": 0.1, "ten": 0.1, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "clue": 0},
    session={"kind": "session", "cap_h": 5.0, "min_h": 0.5},
    exit=[({"any": [[["med.plt", ">=", 0.35]], [["body.blood_loss", ">=", 0.1]], [["body.consciousness", "<", 0.7]]]},
           ("orchard", "cradle"), "spun")],
    entry=[["med.plt", "<", 0.08], ["med.plasma", "<", 0.25], ["med.hb", "<", 0.15]],   # (alloc adds the draw clock: D6)
    fit={"apt": (("med.grade.plt", 1.0),), "hist": ("spun", "faint")},
    # the circuit (200 ml, 0.05 of her blood) stands outside her while it runs and comes back on every way out
    med={"plt": {"in": 0.08, "cap": 0.35}, "body.blood_loss": {"in": 0.0, "cap": 0.06}},
    stops=[[["med.plt", ">=", 0.35]], [["body.bleeding", ">", 0.0]], [["body.blood_loss", ">=", 0.1]],
           [["body.consciousness", "<", 0.7]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.06, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.2), ("r_forearm", "pain", 0.2), ("back", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[{"job": "restart", "caste": ("wright",),            # (also rethreads a snarled spool: costs the hive nothing)
             "when": {"any": [[["dev.st.on", "==", False]], [["dev.proc.stopped", "==", True]], [["dev.st.snarl", "==", 1]]]},
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
            {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0, "anim": "work",
             "needs": {"bloom": 1}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "collect", "caste": ("drone", "wright"),
             "when": {"any": [[["dev.tray.clotsilk", ">=", 3]], [["hive.line.torque", "<", 0.3], ["dev.tray.clotsilk", ">", 0]]]},
             "w": 0.9, "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    # verbs / effects: written by panel.compile_controls from dev_spinneret's table (kept here for the row's own checks)
    verbs={"free": "release", "spars": "care", "brake": "care", "toggle": "sabotage", "snarl": "sabotage", "rinse": "release",
           "withdraw": "release", "bobbin": "loot", "dial": "care", "override": "release", "ov_open": "sabotage",
           "ov_push": "sabotage", "restart": "hive", "unjam": "hive"},
    effects={"toggle": "jam", "snarl": "stock_spoil:clotsilk:tray", "bobbin": "take:clot_silk:1"},
    harsh={"sp": "up", "rest": "down"},
    mind={"modes": ("endure", "whisper", "struggle", "watch", "dizzy", "despair"),
          "hm": {"whisper": "talk", "dizzy": "sag"},
          "class": {"struggle": "resisting"}, "scores": "mind_scores",
          "events": {"bobbin": ("watch", 3.0, "bobbin", [("disgust", 0.08, "watching a bobbin of my own blood come off")], None),
                     "unwind": ("watch", 4.0, "unwind", [("fear", -0.04, "the wheel turning back")], None)},
          "will": {"struggle": "slack"}, "reads": {"slack": "clotsilk x (1 - 0.4 slack)"}, "bg": {"slack": 0.1},
          "context": ("plt", "loss", "bob", "whirr"), "words": "klines", "pains": "klines", "persona": "klines",
          "lines": ("enter", "endure", "whisper", "struggle", "watch", "dizzy", "despair", "bobbin", "unwind")},
    social={"adjacent": "row", "range": 4.0, "channel": "facing"},   # (5.5 once deck2.py interleaves the facing row: needs.md)
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
