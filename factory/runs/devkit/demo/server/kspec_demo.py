"""KindSpec row: the Pulse Bench (sentient/hollow/kindspec.py).  Plain data: imports nothing.  -> kspec/<key>.py"""

ROW = dict(
    # -- identity (a stub's values win: block, label, deck, hall, slots, pose, st keys, tier, module)
    key="demo", name="Pulse Bench", label="Pulse Bench", noun="the pulse bench",
    describe="Two bone seats at a low bar; a warm loop at each wrist counts the pulse of whoever sits there.",
    alien=("Ithur-Nael", "the counted warmth"), gen=(2,), tier="B", module="dev_demo", hooks=("restart",),
    deck=(2,), hall=("sanguine",),
    block={"id": 999, "label": "Pulse Bench", "shape": "stool", "rgb": (58, 52, 44), "light": 4},
    slots=2, holds=True, capacity=True, pose=("demo", "demo"), crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the wrist loops", free_s=2.5, med_drift=True,        # (dev_demo drifts every med field itself)
    # -- power and the ledger, a game hour (makes: a woman at work)
    draw=0.01, idle=0.002, needs_power=True, shed=3,
    makes={"salt": 0.5, "anatomy": 0.01}, eats={}, stores={}, heat=0.0, mult=(), tray={"salt": 2},
    # -- the tile: key -> the least change worth a push (0: any); `on` is generic: a stop writes it, no stub declares it
    st={"beat": 0.05, "loop": 0.1},
    # -- her stay
    session={"kind": "session", "cap_h": 4.0, "min_h": 1.0},
    exit=[([["med.strain", ">=", 0.45]], ("cradle",), "strained")],
    entry=[["med.strain", "<", 0.3], ["med.plasma", "<", 0.3]],
    fit={"apt": (("calm", 1.0),), "hist": ("strained",)},
    # -- what the procedure does to her, a game hour, and where it ends (every field dev_demo moves, and no other)
    med={"strain": {"in": 0.04, "cap": 0.5}, "body.energy": {"in": -0.03}, "body.blood_loss": {"in": 0.0, "cap": 0.012}},
    stops=[[["med.strain", ">=", 0.5]]],                    # (read by the allocator alone: dev_demo stops itself)
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7), "stasis": False, "conscious_floor": 0.0,
          "posture": "seated", "touches": (("l_forearm", "pressure", 0.2), ("r_forearm", "pressure", 0.2), ("back", "pressure", 0.2))},
    # -- the castes' work on it: fn names a method of the Kind, fn(H, hive, dev, by=None, ...)
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.proc.stopped", "is", True], ["dev.broken", "is", False]],
             "w": 1.2, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0}],
    # -- the player's verbs and the hive's levers: the compiled table's exactly ("free" comes with free_label, "dial" with a
    #    Dial, a "hive" entry with each of its hive_verbs)
    verbs={"free": "release", "dial": "care", "halt": "sabotage", "restart": "hive", "retune": "hive"},
    effects={"halt": "stop"}, harsh={"on": "up", "beat": "up"},
    mind={"modes": ("struggle", "watch", "endure", "plead", "slump", "despair"),
          "hm": {"slump": "slump"},
          "events": {"tally": ("watch", 6.0, None, (("fear", 0.03),), None),
                     "stiff": ("endure", 8.0, None, (("frustration", 0.05),),
                               ("My wrists locked stiff in the loops of %(noun)s.", -0.3, 0.3))},
          "will": {"struggle": "fidget"}, "reads": {"fidget": "the count x (1 - 0.35 fidget)"},
          "readers": {"fidget": "Demo.yield_of"}, "bg": {"fidget": 0.15},
          "pains": "demo", "persona": "demo", "scores": "scores", "body_text": "body_text",
          "lines": ("struggle", "watch", "endure", "plead", "slump", "despair"), "line_kind": "demo"},
    social={"adjacent": "pair", "range": 2.5, "channel": "whisper"}, amb={"sight": False, "adds": ()},
    doctrine={"wants": {"archive": 1.2}, "gate": None},
    live=True, distressing=True,
)
