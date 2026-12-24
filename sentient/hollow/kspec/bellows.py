"""KindSpec row: the Ichor Bellows (sentient/hollow/kindspec.py; economy_minds.md R1-R8 row 16, integration.md 2.1-2.4 row
16, CONTROLS 4.2.4).  Plain data; the procedure is dev_bellows.py, the words klines/bellows.py."""

ROW = dict(
    key="bellows", name="Ichor Bellows", label="Ichor Bellows", noun="the ichor bellows",
    describe="An open ribbed bed. Dark sleeves over bone hoops press her arms, and her lower legs where no long cloth is in "
             "the way, in slow waves, over her clothes; a fine line draws plasma, the hive's ichor is filtered from it, and the rest goes back.",
    alien=("Uloura-Seth", "the breathing sleeves"), gen=(2,), tier="A", module="dev_bellows",
    hooks=("restart", "collect", "retune", "scores", "feel", "body_text", "safe_circuit", "scale_session"),
    deck=(2,), hall=("lower_ward", "sanguine"),
    block={"id": 578, "label": "Ichor Bellows", "shape": "carpet", "rgb": (60, 80, 60), "light": 4},
    slots=1, holds=True, capacity=True, pose="bellows", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open the four limb latches", free_s=2.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=True, shed=3,
    # ichor goes by vein straight into its bank (2.8: a fluid, never a tray); lumen +1 a 150 ml: 35 / 150 a game hour.
    # The five flasks at the bed's head are a view of the bank (dev["proc"]["crown"], ml), so `tray` stays empty.
    makes={"ichor": 35.0, "lumen": 35.0 / 150.0}, eats={"water": 0.04}, stores={"ichor": 300.0}, heat=0.005,
    mult=("rhythm", "perfusion", "anatomy"), tray={},
    # wv the sleeves' waves 0..1 (of the hive's own pace), pr how hard they press 0..1, fl the crown of flasks 0..1 (each
    # of the five fills a fifth), punct the tank holed, back the flasks burst: both until a Wright's hand
    st={"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0},
    session={"kind": "session", "min_h": 0.5, "cap_vol": {"ichor": 300.0}},          # (dev_bellows.Bellows.session_s)
    exit=[({"any": [[["ah.ichor_ml", ">=", 299.5]], [["med.plasma", ">=", 0.45]], [["body.thirst", ">=", 0.75]],
                    [["body.sys_bp", "<", 95]]]}, ("orchard", "cradle", "berth"), "drained")],
    entry=[["med.plasma", "<", 0.1], ["med.hb", "<", 0.15], ["med.draw_h", ">=", 24.0]],
    fit={"apt": (("ledger.plasma", 1.0),), "hist": ("drained", "faint")},
    # +0.024 a game hour of the full draw; the drip gives her thirst back while the cisterns do; the bladder's blood is
    # hers and goes back (100 ml: under 0.03 of an average woman's)
    med={"plasma": {"in": 0.024, "cap": 0.45}, "body.thirst": {"in": 0.0, "cap": 0.7},
         "body.blood_loss": {"in": 0.0, "cap": 0.08}},
    stops=[[["body.thirst", ">=", 0.7]], [["med.plasma", ">=", 0.45]], [["body.sys_bp", "<", 95]],
           [["ah.ichor_ml", ">=", 299.5]]],
    body={"fed": True, "warmth": 1.1, "exertion": 0.02, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.25), ("r_forearm", "pressure", 0.25), ("l_upper_arm", "pressure", 0.2),
                      ("r_upper_arm", "pressure", 0.2), ("l_shin", "pressure", 0.2), ("r_shin", "pressure", 0.2),
                      ("l_forearm", "pain", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "lying"},
    chores=[
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.broken", "is", False]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
         "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.proc.crown", ">=", 60.0]], "w": 0.9,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
    ],
    # (what the panel's own table, dev_bellows.Bellows.controls, writes here at registration: the same, so that a tool that
    # reads the rows alone sees every verb)
    verbs={"retlast": "care", "drip": "care", "seat": "care", "speak": "care", "tap": "care", "dial": "care",
           "valve": "release", "withdraw": "release", "free": "release", "sigil": "release", "override": "release",
           "puncture": "sabotage", "backflush": "sabotage", "cam": "sabotage", "rings": "sabotage", "ov_open": "sabotage",
           "ov_push": "sabotage", "vials": "loot", "rekey": "hive", "restart": "hive", "retune": "hive"},
    effects={"sigil": "lockout:3", "puncture": "stock_spoil:ichor:150", "backflush": "stock_spoil:ichor:session",
             "cam": "jam", "rings": "lockout:3", "vials": "take:ichor_vial:2", "override": "stop", "ov_open": "(step)",
             "ov_push": "break"},
    harsh={"on": "up", "wv": "up", "pr": "up"},
    mind={
        "modes": ("endure", "drift", "plead", "struggle", "despair", "watch"),
        "hm": {}, "spec": {}, "class": {"struggle": "resisting", "drift": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "wave": ("endure", 2.0, "%s.wave", [("discomfort", 0.06, "the sleeves close and climb again")], None),
            "flask": (None, 0.0, "%s.flask", [("disgust", 0.1, "another flask of me, shining")],
                      ("I watched a flask fill above my head, a drop at a time, and knew it was mine", -0.55, 0.6)),
            "still": ("watch", 6.0, "%s.still", [("surprise", 0.25, "the sleeves went slack"),
                                                 ("hope", 0.2, "the sleeves went slack")],
                      ("The sleeves stopped, and the hall went on breathing without me", 0.2, 0.55)),
            "warm": (None, 0.0, "%s.warm", [("contentment", 0.12, "warmth running back into my arm")], None),
            "dry": ("plead", 6.0, "%s.dry", [("discomfort", 0.2, "my tongue is like cloth")], None),
        },
        "will": {"struggle": "tense"}, "reads": {"tense": "the ichor x (1 - 0.4 tense)"},
        "readers": {"tense": "Bellows.tense"}, "bg": {"tense": 0.1}, "context": ("plasma",),
        "words": {}, "pains": "bellows", "persona": "bellows",
        "lines": ("enter", "endure", "drift", "plead", "struggle", "despair", "watch", "wave", "flask", "still", "warm",
                  "dry"),
    },
    social={"adjacent": "row", "range": 3.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
)
