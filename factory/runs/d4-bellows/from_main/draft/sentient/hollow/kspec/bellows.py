"""KindSpec row: the Ichor Bellows (sentient/hollow/kindspec.py; dev_bellows.py; docs/hollow-kinds/bellows.md).  Plain
data: imports nothing.  Rates are a game hour's at the hive's own pace."""

ROW = dict(
    key="bellows", name="Ichor Bellows", label="Ichor Bellows", noun="the ichor bellows",
    describe="An open ribbed bed. Dark sleeves over bone hoops press her arms and lower legs in slow waves, over her "
             "clothes; a fine line draws plasma, the hive's ichor is filtered from it, and the rest goes back.",
    alien=("Uloura-Seth", "the breathing sleeves"), gen=(2,), tier="A", module="dev_bellows", hooks=("restart",),
    deck=(2,), hall=("lower_ward", "sanguine"),
    block={"id": 500, "label": "Ichor Bellows", "shape": "carpet", "rgb": (60, 80, 60), "light": 4},
    slots=1, holds=True, capacity=True, pose="bellows", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the four limb latches", free_s=2.5, med_drift=True,     # (dev_bellows drifts what it does not move)
    # -- the ledger: 35 ml of ichor and 0.23 of lumen (one a 150 ml) a woman at work, her drip's water
    draw=0.005, idle=0.0, needs_power=True, shed=3,
    makes={"ichor": 35.0, "lumen": 0.23}, eats={"water": 0.04}, stores={"ichor": 300.0}, heat=0.005,
    mult=("rhythm", "perfusion", "anatomy"), tray={"ichor": 6},              # (six flasks of 50 ml: the crown, a view of the bank)
    # -- the tile: the wave's pace and depth, the crown, the tank holed, the flasks burst
    st={"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0},
    # -- her stay: one crown of ichor (300 ml) or its cap, then rest
    session={"kind": "session", "cap_h": 8.5, "min_h": 0.5, "cap_vol": {"ichor": 300.0}},
    exit=[({"any": [[["ah.ml", ">=", 300]], [["med.plasma", ">=", 0.45]], [["body.thirst", ">=", 0.7]],
                    [["body.sys_bp", "<", 95]]]}, ("orchard", "cradle", "berth"), "filtered")],
    entry=[["med.plasma", "<", 0.1], ["med.hb", "<", 0.15]],                 # (and med.draw_h >= 24: see the open question in design.md)
    fit={"apt": (("ledger.plasma", 1.0),)},
    med={"plasma": {"in": 0.024, "cap": 0.45}, "body.thirst": {"in": 0.04, "cap": 0.7}},
    stops=[[["body.thirst", ">=", 0.7]], [["med.plasma", ">=", 0.45]], [["body.sys_bp", "<", 95]]],
    body={"fed": True, "warmth": 1.1, "exertion": 0.02, "temp_band": (35.9, 37.7), "stasis": False, "conscious_floor": 0.0,
          "posture": "lying",
          "touches": (("l_forearm", "pressure", 0.25), ("r_forearm", "pressure", 0.25), ("l_upper_arm", "pressure", 0.2),
                      ("r_upper_arm", "pressure", 0.2), ("l_shin", "pressure", 0.2), ("r_shin", "pressure", 0.2),
                      ("l_forearm", "pain", 0.1))},
    chores=[
        {"job": "restart", "caste": ("wright",),
         "when": [["dev.st.wv", "<=", 0], ["dev.occ", ">=", 1], ["dev.broken", "is", False]],      # (not checked: a stopped bellows' own path, not wv)
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.st.fl", ">=", 0.17]],     # (a full flask stands in the crown)
         "w": 0.9, "dur": 4.0, "anim": "lift", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release", "dial": "care", "retlast": "care", "valve": "release", "withdraw": "release",
           "puncture": "sabotage", "backflush": "sabotage", "vials": "loot"},
    effects={"puncture": "stock_spoil:ichor:150", "backflush": "stock_spoil:ichor:tray", "vials": "take:ichor_vial:n"},
    harsh={"wv": "up", "pr": "up"},
    mind={"modes": ("endure", "drift", "plead", "struggle", "despair", "watch"), "hm": {},
          "events": {"wave": ("endure", 2.0, "bellows.wave", (), None),
                     "flask": (None, 0.0, "bellows.flask", (("frustration", 0.04, "they took another flask of me"),),
                               ("%(noun)s filled a flask from me and they hung an empty one.", -0.25, 0.3))},
          "will": {"struggle": "tense"}, "reads": {"tense": "ichor x (1 - 0.4 tense)"},
          "readers": {"tense": "Bellows.yield_of"}, "bg": {"tense": 0.1},
          "pains": "bellows", "persona": "bellows", "scores": "scores", "body_text": "body_text", "line_kind": "bellows",
          "lines": ("enter", "endure", "drift", "plead", "struggle", "despair", "watch", "wave", "flask")},
    social={"adjacent": "row", "range": 3.0, "channel": "whisper"}, amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
