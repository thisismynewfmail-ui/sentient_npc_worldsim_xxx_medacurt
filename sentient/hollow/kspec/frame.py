"""KindSpec row: the Harvest Frame (sentient/hollow/kindspec.py; v1 values from dev_basic.Frame, dev_frame and the v1
tables of cantor and alien_mind; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="frame", name="Harvest Frame", label="Harvest Frame", noun="the harvest frame",
    describe="An upright ribcage of black chitin; two barbed lines draw plasma up into the Lumen Gland, where it sets "
             "into gems.",
    alien=None, gen=(1, 2), tier="old", module="dev_frame", hooks=("restart", "rate"),
    deck=(2,), hall=("sanguine",),
    block={"id": 472, "label": "Harvest Frame", "shape": "carpet", "rgb": (34, 40, 36), "light": 5},
    slots=1, holds=True, capacity=True, pose="frame", crowned=False, recovery=None,
    care=False, passage=False, free_label="Unclamp her", free_s=2.5, med_drift=True,
    draw=0.02, idle=0.0, needs_power=True, shed=3,
    # a gem a 250 ml of plasma and lumen +1 a gem: at the full draw (5 ml a clock second) one of each a game hour
    makes={"gems": 1.0, "lumen": 1.0, "_how": "rate"}, eats={}, stores={}, heat=0.0,
    mult=("rhythm", "perfusion", "calm", "anatomy"), tray={},
    st={"gem": 0.05, "gk": 0, "flow": 0.1, "on": 0},
    session={"kind": "session", "cap_vol": {"ml": 800.0}},           # (dev_frame.SESSION_ML)
    exit=[([["med.plasma", ">=", 0.55]], ("cradle", "berth"), "drained")],
    entry=None,
    fit={"apt": (("ledger.plasma", 1.0), ("calm", 0.2)), "hist": ("faint", "drained")},
    # plasma deficit at the full draw (1.7 x 250 ml / 0.55 x 4 l a game hour) up to the session's 0.6; thirst 0.0002 a ml
    med={"plasma": {"in": 0.19, "cap": 0.6}, "body.thirst": {"in": 0.05, "cap": 0.45}},
    stops=[[["body.blood_loss", ">=", 0.32]], [["body.consciousness", "<", 0.3]]],   # (STOP_LOSS; FAINT_C)
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.35), ("r_forearm", "pain", 0.35), ("l_hand", "pressure", 0.4),
                      ("r_hand", "pressure", 0.4), ("back", "pressure", 0.3), ("l_foot", "pressure", 0.3),
                      ("r_foot", "pressure", 0.3)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    # alien_mind._wright: a halted frame with a woman not yet drained is started again (dev_frame.HALT_WAIT unseen)
    chores=[{"job": "restart", "caste": ("wright",),
             "when": [["dev.st.on", "==", False], ["dev.occ", ">=", 1], ["hive.power", ">", 0.15], ["med.plasma", "<", 0.5]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
             "ttl": 60.0}],
    verbs={"halt": "sabotage", "rinse": "care", "free": "release", "choke": "sabotage", "gem": "loot", "dial": "care",
           "override": "release", "ov_open": "sabotage", "ov_push": "sabotage", "retune": "hive", "restart": "hive"},
    effects={"halt": "stop", "choke": "stop", "gem": "take:gem:1", "override": "stop", "ov_open": "(step)",
             "ov_push": "break"},
    harsh={"on": "up", "flow": "up"},
    mind={"modes": ("struggle", "endure", "count", "plead", "call", "watch_gems", "dizzy", "faint", "cold", "despair"),
          "hm": {"watch_gems": "watch", "dizzy": "sag", "cold": "endure"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "frame", "persona": "frame",
          "lines": ("enter", "struggle", "endure", "count", "plead", "call", "watch_gems", "dizzy", "faint", "cold",
                    "despair", "gem", "tingle")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "exit": [([["med.plasma", ">=", 0.55]], ("orchard", "cradle", "berth"), "drained")],
        "entry": [["med.plasma", "<", 0.12], ["med.hb", "<", 0.15]],
        # a stopped frame stands in no plan (alloc: a device that is off is not staffed), so a Wright comes to an empty
        # one too - halted, or starved by the panel's "Starve the gland" (dev_frame.restart clears it)
        "chores": [{"job": "restart", "caste": ("wright",),
                    "when": {"any": [[["dev.st.on", "==", False], ["dev.occ", ">=", 1], ["hive.power", ">", 0.15],
                                      ["med.plasma", "<", 0.5]],
                                     [["dev.st.on", "==", False], ["dev.occ", "<", 1], ["hive.band", "<=", 1]]]},
                    "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
