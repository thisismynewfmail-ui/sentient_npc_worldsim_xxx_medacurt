"""KindSpec row: the Mimic Glass (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 9,
controls.md 4.1.9, layout.md 4.3 the Atelier of Faces).  Plain data.

She is talked with, never shown anything to frighten or grieve her; the veil hangs a hand's breadth off and touches
nothing; a session is two game hours at the most and takes nothing of her body.  What it takes is how her face moves."""

ROW = dict(
    key="mimic", name="Mimic Glass", label="Mimic Glass", noun="the mimic glass",
    describe="A tall oval of dark glass with a Mask seated behind it. It talks with her in her own town's words while a veil "
             "of filaments, a hand's breadth from her face, records how a living face moves, and a press beside it prints "
             "her face on slates for the Mask to wear.",
    alien=("Zheisk-Esk", "the glass that learns faces"), gen=(2,), tier="C", module="dev_mimic", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 493, "label": "Mimic Glass", "shape": "stool", "rgb": (40, 60, 58), "light": 4},
    slots=1, holds=True, capacity=True, pose="mimic", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the cuffs", free_s=2.0, med_drift=False,
    # ---- the economy: knowledge a game hour, and a reel a session (dev_mimic.work puts both); her town's words are read,
    # never used up
    draw=0.01, idle=0.0, needs_power=True, shed=1,
    makes={"mimic": 0.06}, eats={"lexicon": 0.0}, stores={}, heat=0.0, mult=(), tray={"mimic": 1},
    # rec: this session's reel 0..1; cov: the shutter over the glass; dim: how far the booth is dimmed (0 the hive's
    # setting .. 1 the dial's floor); spoil: her wrong faces are on the reel; mask: a Mask sits behind the glass;
    # clue: the drum's timing lock (the framework writes it)
    st={"rec": 0.05, "cov": 0, "dim": 0.25, "spoil": 0, "mask": 0, "clue": 0},
    # ---- the Cantor
    session={"kind": "session", "cap_h": 2.0},
    exit=[],            # (two game hours and she goes to rest: the clock is the exit; the Cantor sees nothing of a reel)
    entry=[["body.energy", ">=", 0.4], ["body.hunger", "<", 0.6]],
    fit={"apt": (("med.grade.mind", 0.6), ("study.lexicon", 0.2))},     # (a quick mind has a quick face; words she knows)
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.12), ("r_forearm", "pressure", 0.12)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    # ---- the hive's hands
    chores=[
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.mimic", ">=", 1]], "w": 0.9, "dur": 4.0,
         "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "uncover", "caste": ("wright", "drone"), "when": [["dev.st.cov", "==", 1], ["dev.broken", "is", False]],
         "w": 0.8, "dur": 3.0, "anim": "work", "needs": {}, "fn": "uncover", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.on", "is", False], ["dev.broken", "is", False]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"cover": "care", "speak": "care", "tap": "care", "wipe": "sabotage", "veil": "release", "free": "release",
           "catch": "loot", "restart": "hive", "retune": "hive", "rekey": "hive",
           # (the panel's own: the booth's dial, the broken cuffs, the overload's steps)
           "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"wipe": "stale:reel", "catch": "take:mimic_reel:1", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "cov": "down", "dim": "down"},      # (the shutter and the dimmed booth are her relief)
    # (`answer` is what the design calls talk: the mind keeps the name "talk" for her talk with the player)
    mind={
        "modes": ("answer", "blank", "spoil", "watch", "endure"),
        "hm": {"answer": "speak", "blank": "resist", "spoil": "defiant"},
        "spec": {"answer": (0.0, 0.05, 1.0, (9.0, 15.0), "up", None),
                 "blank": (0.1, 0.05, 0.9, (16.0, 25.0), "up", None),
                 "spoil": (0.15, 0.0, 1.0, (11.0, 18.0), "up", None)},
        "class": {"blank": "resisting", "spoil": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "reel": (None, 0.0, "%s.reel", [("disgust", 0.1, "they wear what I gave them")],
                     ("A Mask got up from behind the glass wearing the way I smile", -0.6, 0.65)),
            "greet": ("watch", 5.0, "%s.greet", [("surprise", 0.12, "it spoke to me the way they speak at home")], None),
            "mirror": ("watch", 4.0, "%s.mirror", [("disgust", 0.06, "its face did what mine did")], None),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None),
        },
        "will": {"blank": "blank", "spoil": "spoil"},
        "reads": {"blank": "the mimic gain x (1 - 0.6 blank)",
                  "spoil": "the reel is spoiled: that Mask's tell rises by 0.1 instead of falling"},
        "readers": {"blank": "Mimic.work", "spoil": "Mimic.work"},
        "bg": {"blank": 0.15, "spoil": 0.05},
        "context": ("tone",), "words": {}, "pains": "mimic", "persona": "mimic",
        "lines": ("enter", "answer", "blank", "spoil", "watch", "endure", "reel", "greet", "mirror", "phrase"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=True, distressing=True,
)
