"""KindSpec row: the Root Bloom (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 17, controls.md 4.2.5).
Plain data.  `makes` and `eats` are what a COLLECTING hour makes and eats: a cycle collects for 4 game hours, so 1 bloom and 60 ml
of ichor a cycle (dev_bloom.eco_units is 1 only while cells are coming)."""

ROW = dict(
    key="bloom", name="Root Bloom", label="Root Bloom", noun="the root bloom",
    describe="A trough-bed of bone ribs under five hanging flasks of living glass. The young cells in her blood grow white "
             "coral there, and from three ripe flasks the hive grows itself a new machine.",
    alien=("Oruiranx-Arath", "the root of the hive"), gen=(2,), tier="A", module="dev_bloom", hooks=("restart",),
    deck=(2,), hall=("root_hall", "warm_gallery"),
    block={"id": 501, "label": "Root Bloom", "shape": "carpet", "rgb": (120, 140, 110), "light": 5},
    slots=1, holds=True, capacity=True, pose="bloom", crowned=False, recovery=None,
    care=False, passage=False, free_label="Release her", free_s=3.0, med_drift=False,
    draw=0.02, idle=0.0, needs_power=True, shed=3,
    makes={"bloom": 0.25, "_how": "flask"}, eats={"ichor": 15.0},
    # (growth pays 3 bloom at once and the hive's own cap is 2: this store is what lets a hive with a Bloom grow at all)
    stores={"bloom": 3.0}, heat=0.02, mult=("perfusion", "heat", "anatomy"), tray={"bloom": 3},
    # mob: her marrow 0..1; col: how fast it collects 0..1; fl: the five flasks 0..1; sep: the separator's speed 0..1;
    # chill: 1 frosted; wth: the withered flask (-1 none); ln: the two lines (0 out, 1 in her elbows, 2 running home);
    # tn: the thorn on the rim: 1 up (a tonic waits), 2 it has been given; tray: how many cut flasks stand in it; dry: 1 no ichor
    st={"mob": 0.05, "col": 0.05, "fl": 0.1, "sep": 0.1, "chill": 0, "wth": 0, "ln": 0, "tn": 0, "tray": 0, "dry": 0},
    session={"kind": "appointment", "cap_h": 4.0},                  # (a tonic visit: 0.2 h, dev_bloom.session_s)
    exit=[([["med.mob.bar", "is", True]], ("orchard", "cradle"), "barred"),
          ([["ah.done", "is", True]], ("orchard", "cradle"), "collected")],
    entry=[["med.marrow", ">=", 0.8], ["med.plasma", "<", 0.2], ["med.mob.n", "<", 3], ["med.mob.days", ">=", 20],
           ["med.mob.bar", "is", False]],
    fit={"apt": (("ledger.marrow", 1.0), ("calm", 0.2)), "hist": ("barred",)},
    med={"plasma": {"in": 0.025, "cap": 0.3}, "hb": {"in": 0.005, "cap": 0.1}, "body.pain": {"in": 0.0, "cap": 0.35},
         "body.blood_loss": {"in": 0.0, "cap": 0.08}},
    stops=[[["med.mob.bar", "is", True]], [["body.temp", ">=", 37.5]], [["body.blood_loss", ">=", 0.2]]],
    body={"fed": True, "warmth": 1.1, "exertion": 0.02, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pain", 0.2), ("r_forearm", "pain", 0.2), ("back", "pressure", 0.2)),
          "stasis": False, "conscious_floor": 0.0, "posture": "lying"},
    chores=[
        {"job": "tonic", "caste": ("wright",), "when": [["dev.occ", ">=", 1], ["dev.proc.want", "is", True]], "w": 1.0, "dur": 4.0,
         "anim": "work", "needs": {}, "fn": "tonic", "unseen_h": 0.1, "claim": "dev", "ttl": 60.0},
        {"job": "cut", "caste": ("wright",), "when": [["dev.proc.ripe", ">=", 1]], "w": 1.1, "dur": 6.0, "anim": "work",
         "needs": {}, "fn": "cut", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "grow", "caste": ("wright",), "when": [["dev.proc.grow", "is", True]], "w": 1.1, "dur": 20.0, "anim": "work",
         "needs": {}, "fn": "grow", "unseen_h": 4.0, "claim": "hive:grow", "ttl": 90.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["hive.power", ">", 0.15]], "w": 1.25,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
    ],
    # (wither: dev_bloom.do_wither halves the flask itself; the effect only signs the deed - nothing of a flask that still grows is
    # in the bank, and the ledger's `flask` would take three from there)
    # (dev_bloom.controls' own, as the panel writes them back here: the registry reads the row before any table is compiled)
    verbs={"ease": "care", "cancel": "care", "wither": "sabotage", "chill": "sabotage", "flask": "loot", "ret": "release", "withdraw": "release",
           "free": "release", "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage", "retune": "hive", "restart": "hive"},
    effects={"wither": "stock_spoil:bloom:session", "chill": "stop", "flask": "take:bloom_flask:1", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "col": "up", "sep": "up"},
    mind={
        "modes": ("endure", "ache", "watch", "plead", "struggle", "despair"),
        "hm": {"ache": "sag"},
        "spec": {"ache": (0.0, 0.45, 0.7, (14.0, 24.0), "up", None), "watch": (0.0, 0.1, 1.0, (15.0, 26.0), "up", None)},
        "class": {"struggle": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "tonic": ("endure", 3.0, "%s.tonic", [("fear", 0.1, "the thorn through my sleeve")], None),
            "ribs": ("ache", 6.0, "%s.ribs", [("discomfort", 0.2, "an ache under my left ribs")],
                     ("An ache came up under my ribs, and the machine stopped at once, as if it were the one afraid", -0.35, 0.5)),
            "flask": ("watch", 4.0, "%s.flask", [("disgust", 0.1, "the white thing in the glass")],
                      ("They filled a glass to the neck with what they had taken out of my blood", -0.5, 0.6)),
        },
        "will": {"struggle": "tense"},
        "reads": {"tense": "the collection x (1 - 0.3 tense)"}, "readers": {"tense": "Bloom.speed"}, "bg": {"tense": 0.1},
        "context": ("plasma", "hb"), "words": {},
        "pains": "bloom", "persona": "bloom",
        "lines": ("enter", "endure", "ache", "watch", "plead", "struggle", "despair", "tonic", "ribs", "flask"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
)
