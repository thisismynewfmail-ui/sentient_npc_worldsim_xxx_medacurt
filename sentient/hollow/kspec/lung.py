"""KindSpec row: the Choir Lung (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 12, plan
WP-D1.2; audit F5: nothing here sets, slows or paces her breath - the lung follows it).  Plain data."""

ROW = dict(
    key="lung", name="Choir Lung", label="Choir Lung", noun="the choir lung",
    describe="Two huge lungs of veined membrane, lit from inside, breathing in a cage of black ribs in the middle of the hive. Six pacers recline "
             "round its foot, and the hive's belts and pumps keep time with their breath.",
    alien=("Azuul-Ohm", "the lung of the choir"), gen=(2,), tier="A", module="dev_lung", hooks=(),
    deck=(1,), hall=("landing_d1",),
    block={"id": 574, "label": "Choir Lung", "shape": "chair", "rgb": (120, 110, 110), "light": 5},
    slots=6, holds=True, capacity=True, pose="lung", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open her cuffs", free_s=2.5, med_drift=False,
    # what a pacer gives in a game hour: pneuma by the ledger (dev_lung.eco_units: masked pacers, less the valves shut);
    # rhythm is no sum but their synchrony (dev_lung.Lung.work), the vines' refill the ledger's (eco.pacers)
    draw=0.004, idle=0.004, needs_power=True, shed=4,
    makes={"pneuma": 0.042, "rhythm": 0.1}, eats={"water": 0.05}, stores={}, heat=0.0, mult=("perfusion",), tray={},
    # ph: the breath's phase 0..1 at the push; per: its period, s; rh, pn: the hive's rhythm and pneuma; mask: the masks
    # worn (6 bits); still, ease: flags; stut: stutters (a counter)
    st={"ph": 0.05, "per": 0.5, "rh": 0.05, "pn": 0.05, "mask": 0, "still": 0, "ease": 0, "stut": 0},
    session={"kind": "session", "cap_h": 8.0, "min_h": 1.0},
    exit=[([["mind.fear", ">=", 0.6]], ("consoler", "shelfward"), "unsteady")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7], ["med.grade.nerve", ">=", 0.4], ["notes.strike", "<", 2]],
    fit={"apt": (("med.grade.nerve", 1.0), ("calm", 1.0)), "hist": ("strike",)},
    med={},                                                          # (she rests: nothing of her is taken)
    stops=[[["mind.fear", ">=", 0.6]], [["body.nausea", ">=", 0.4]], [["body.spo2", "<", 94]]],     # (her mask lifts)
    body={"fed": True, "warmth": 1.1, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("head", "pressure", 0.15), ("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    # a Wright opens the valves, lays the masks on again and starts a stilled lung; unseen the hive does it in 3 h
    chores=[{"job": "restart", "caste": ("wright",),
             "when": {"any": [[["dev.st.still", "==", 1]], [["dev.proc.off", ">=", 1]], [["dev.proc.stopped", "is", True]]]},
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0}],
    verbs={"dial": "care", "unmask": "care", "decouple": "sabotage", "valve1": "sabotage", "valve2": "sabotage",
           "valve3": "sabotage", "free": "release", "restart": "hive",
           "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"decouple": "(step)", "valve1": "(step)", "valve2": "(step)", "valve3": "line_zero:pneuma:2",
             "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "mask": "up", "ease": "down", "still": "down"},
    mind={
        "modes": ("breathe", "strike", "stutter", "drift", "endure", "despair"),
        "hm": {"breathe": "calm", "strike": "break", "stutter": "panic", "drift": "drift"},
        "spec": {"breathe": (0.0, 0.3, 0.6, (18.0, 25.0), None, None),
                 "strike": (0.45, 0.05, 1.0, (9.0, 15.0), "fellow", None),
                 "stutter": (0.7, 0.0, 1.0, (6.0, 11.0), "dart", None)},
        "class": {"strike": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "stutter": ("watch", 4.0, "%s.gasp", [("surprise", 0.2, "the great lung choked and every belt with it")],
                        ("The big lung lost its breath and the whole place stopped to listen", 0.35, 0.6)),
            "mask": ("calm", 3.0, "%s.mask", [("fear", -0.05, "the mask came off and I had the air to myself")], None),
        },
        "will": {"strike": "strike"},
        "reads": {"strike": "synchrony 1 - 0.6 strike, over the ring; the rhythm never under 0.3"},
        "readers": {"strike": "Lung.tick"},
        "bg": {"strike": 0.02},
        "context": ("tone",),
        "words": {"watch": "listening to the lung choke", "calm": "breathing the hall's own air"},
        "pains": "lung", "persona": "lung",
        "lines": ("enter", "breathe", "strike", "stutter", "drift", "endure", "despair", "gasp", "mask"),
    },
    social={"adjacent": "ring", "range": 8.0, "channel": "knock"},     # (masked: a knuckle on the arm of the throne)
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"transport": 1.3, "choir": 1.3}, "gate": None},
    live=True, distressing=True,
)
