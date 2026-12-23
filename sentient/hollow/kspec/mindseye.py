"""KindSpec row: the Mind's-Eye Lathe (docs/hollow-kinds/mindseye.md; economy_minds.md R1-R8, integration.md 2.1-2.4 row
29, controls.md 4.3.7).  Plain data; every rate is a game hour's.

The Hollow cannot imagine.  A woman reclines before a slab on which fragments of a machine glow; whiskers rest on the skin
at her temples (nothing pierces her) and draw what her mind completes.  It costs her a headache with a bound."""

ROW = dict(
    key="mindseye", name="Mind's-Eye Lathe", label="Mind's-Eye Lathe", noun="the mind's-eye lathe",
    describe="A tall slab of clouded resin where fragments of a machine glow. The Hollow cannot imagine; whiskers resting at "
             "her temples draw what her mind completes, line by line, into plans they will build.",
    alien=("Vesisk-Ithe", "the slate that imagines for us"), gen=(2,), tier="C", module="dev_mindseye", hooks=(),
    deck=(3,), hall=("wright_studio",),
    block={"id": 513, "label": "Mind's-Eye Lathe", "shape": "chair", "rgb": (210, 200, 180), "light": 5},
    slots=1, holds=True, capacity=True, pose="mindseye", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the cuffs", free_s=2.0, med_drift=False,
    # 0.15 of a design a game hour x (0.5 + grade.mind) x (1 + 0.3 craft) (Mindseye.eco_units); the tool worn at the same
    # pace: one a design
    draw=0.02, idle=0.0, needs_power=True, shed=1,
    makes={"designs": 0.15}, eats={"tools": 0.15}, stores={"designs": 3.0}, heat=0.0, mult=("rhythm",), tray={"designs": 1},
    st={"des": 0.05, "rest": 0, "smear": 0, "tools": 0, "kind": 0},
    session={"kind": "session", "cap_h": 3.0},
    entry=[["body.energy", ">=", 0.4], ["med.strain", "<", 0.45], ["body.head_pain", "<", 0.15]],
    exit=[([["body.energy", "<", 0.25]], ("shelfward", "cradle", "berth"), "tired")],
    fit={"apt": (("med.grade.mind", 1.0), ("skill.crafting", 0.3)), "hist": ("flaw",)},
    med={"body.head_pain": {"in": 0.12, "cap": 0.35}, "body.pain": {"in": 0.038, "cap": 0.12}},   # (the second is the first, felt)
    stops=[[["body.energy", "<", 0.25]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.04, "temp_band": (35.9, 37.7),
          "touches": (("head", "pressure", 0.1), ("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    chores=[
        {"job": "apply", "caste": ("wright",), "when": [["dev.proc.plan", ">=", 1]], "w": 1.0, "dur": 10.0, "anim": "work",
         "needs": {"designs": 1, "plates": 1}, "fn": "apply", "unseen_h": 2.0, "claim": "hive:apply", "ttl": 60.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "is", False], ["dev.broken", "is", False]], "w": 1.25,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "tools", "caste": ("drone",), "when": [["dev.occ", ">=", 1], ["dev.proc.ref", "<=", 0]], "w": 0.7, "dur": 4.0,
         "anim": "work", "needs": {"tools": 1}, "fn": "stock_shelf", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.designs", ">=", 1]], "w": 0.9, "dur": 4.0,
         "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    # (as the panel's table compiles them: panel.compile_controls)
    verbs={"rest": "care", "cool": "care", "speak": "care", "tap": "care", "whiskers": "release", "free": "release", "smear": "sabotage",
           "bend": "sabotage", "root": "sabotage", "slate": "loot", "tool": "loot", "dial": "care", "ov_open": "sabotage",
           "ov_push": "sabotage", "retune": "hive", "rekey": "hive", "restart": "hive"},
    effects={"smear": "stale:designs", "bend": "-", "root": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "rest": "down"},
    mind={
        "modes": ("design", "flaw", "strain", "watch", "endure", "panic", "despair"),
        "hm": {"design": "work", "flaw": "defiant", "strain": "sag"},
        "spec": {"design": (0.0, 0.1, 1.0, (16.0, 26.0), None, None), "flaw": (0.05, 0.05, 0.9, (14.0, 22.0), None, None),
                 "strain": (0.05, 0.4, 0.35, (12.0, 20.0), "down", None)},
        "class": {"flaw": "resisting"}, "scores": "scores", "body_text": "body_text",
        "events": {
            "line": ("watch", 3.0, "%s.line", [("curiosity", 0.08, "a line I had only thought of came up on the slab")], None),
            "slate": (None, 0.0, "%s.slate", [("guilt", 0.12, "a whole machine out of my head, and they carried it off")],
                      ("A machine I had only imagined came up whole on a slab, and they took it away to build", -0.4, 0.6)),
            "rest": (None, 0.0, "%s.rest", [("contentment", 0.15, "the slab went dim and let my head be")], None),
            "smear": ("watch", 4.0, "%s.smear", [("amusement", 0.12, "all their careful lines ran like wet ink")],
                      ("Somebody drew a hand across their slab and the whole plan was gone", 0.35, 0.5)),
            "dark": ("watch", 4.0, "%s.dark", [("contentment", 0.1, "the slab went dead")], None)},
        "will": {"flaw": "flaw"},
        "reads": {"flaw": "the share of the drawing she draws false: a slate drawn false is built false, and faults days later"},
        "readers": {"flaw": "Mindseye.false_share"}, "bg": {"flaw": 0.05}, "context": ("strain",),
        "pains": "mindseye", "persona": "mindseye",
        "lines": ("enter", "design", "flaw", "strain", "watch", "endure", "panic", "despair", "line", "slate", "rest", "smear",
                  "dark")},
    social={"adjacent": None, "range": 0.0, "channel": None}, amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None}, live=False, distressing=True,
)
