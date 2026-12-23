"""KindSpec row: the Labor Loom (sentient/hollow/kindspec.py; v1 values from dev_basic.Loom, dev_loom and the v1 tables of
cantor, holds, devices and alien_mind; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain
data."""

_RESTED = [["med.plasma", "<=", 0.25], ["med.strain", "<=", 0.3], ["med.bone", ">=", 0.8]]   # (cantor._rested)

ROW = dict(
    key="loom", name="Labor Loom", label="Labor Loom", noun="the labour loom",
    describe="A bench of fused bone; graft sleeves of tendrils move a crowned worker's hands to make the hive's parts. "
             "Drawn free of the sleeves she is still crowned, until the crown is prised off.",
    alien=None, gen=(1, 2), tier="old", module="dev_loom", hooks=("collect",),
    deck=(3,), hall=("loom_hall",),
    block={"id": 475, "label": "Labor Loom Seat", "shape": "stool", "rgb": (40, 36, 40), "light": 3},
    slots=1, holds=True, capacity=True, pose="loom", crowned=True, recovery=None,
    care=False, passage=False, free_label="Draw her arms free", free_s=3.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=True, shed=3,
    # a part a seat-hour (dev_loom.PARTS: v1 shares; a v2 hive's split below); a crown a worker (not by the hour)
    makes={"plates": 0.35, "silk": 0.45, "lumen": 0.2}, eats={"crowns": 0.0}, stores={}, heat=0.0,
    mult=("rhythm", "tone", "hands", "grip"), tray={"plates": 4, "silk": 4, "lumen": 4},   # (TRAY_MAX parts in all)
    st={"tray": 0, "on": 0},
    session={"kind": "session"},                                      # (v1: until the strain exit)
    exit=[([["med.strain", ">=", 0.85]], ("cradle", "berth"), "spent")],
    entry=_RESTED,
    fit={"apt": (("med.grade.stamina", 1.0), ("med.tone", 1.0), ("hands.crafting", 0.3)), "hist": ("spent",)},
    med={"strain": {"in": 0.05, "cap": 0.85}},                        # (dev_loom.STRAIN_H)
    stops=[],
    body={"fed": False, "warmth": 0.9, "exertion": 0.3, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "grab", 0.45), ("r_forearm", "grab", 0.45), ("l_hand", "grab", 0.5),
                      ("r_hand", "grab", 0.5), ("neck", "pain", 0.25)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    # alien_mind._wright and _drone: a tray with parts in it is carried to the stores (DELIVER_H unseen); a Wright scores
    # it w x (0.6 + 0.6 tend), a Drone 0.8 + 0.3 tend (its own v1 score)
    chores=[{"job": "collect", "caste": ("wright", "drone"), "when": [["dev.st.tray", ">", 0]], "w": 0.9, "dur": 4.0,
             "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0,
             "score": {"drone": (0.8, 0.3)}}],
    verbs={"rest": "care", "still": "release", "crown": "release", "free": "release", "snap": "sabotage", "tray": "loot",
           "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive",
           "unjam": "hive", "retune": "hive"},
    effects={"snap": "jam", "tray": "take:tray", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={"modes": ("work", "resist", "weep", "whisper", "slump"),
          "hm": {"weep": "despair", "whisper": "talk"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "loom", "persona": "loom",
          "will": {"resist": "resist"}, "reads": {"resist": "her hands slowed - and the crown's pulse for it"},
          "readers": {"resist": "Loom.tick"},
          "lines": ("enter", "work", "resist", "weep", "whisper", "slump", "pulse")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "makes": {"plates": 0.5, "silk": 0.3, "lumen": 0.2},
        "session": {"kind": "shift"},
        "exit": [({"any": [[["med.strain", ">=", 0.6]], [["body.energy", "<", 0.12]]]}, ("somnarium",), "spent")],
        "entry": [["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
        "chores": [{"job": "collect", "caste": ("wright", "drone"), "when": [["dev.st.tray", ">", 0]], "w": 0.9,
                    "dur": 4.0, "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0},
                   # the Loom Hall's crown racks (economy_minds.md R6: while the stock of crowns runs short)
                   {"job": "crown", "caste": ("wright",), "when": [["hive.stock.crowns", "<", 2]], "w": 1.0, "dur": 10.0,
                    "anim": "work", "needs": {"silk": 3, "lumen": 1}, "fn": "crown", "unseen_h": 2.0,
                    "claim": "hive:crown", "ttl": 60.0},
                   # a snapped warp (CONTROLS 4.4.5 `snap`): a Wright unjams it
                   {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0,
                    "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
                   # its sleeves sprung (the override left it stopped)
                   {"job": "restart", "caste": ("wright",),
                    "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "is", True], ["dev.jam", "is", False],
                             ["hive.band", "<=", 1]],
                    "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
