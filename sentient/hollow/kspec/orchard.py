"""KindSpec row: the Replenishment Orchard (sentient/hollow/kindspec.py; identity, place and block from integration.md
2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2 and integration.md
2.3, the recovery from 8.2-8.4, the mind from 7.2).  Plain data."""

ROW = dict(
    key="orchard", name="Replenishment Orchard", label="Replenishment Orchard", noun="the replenishment orchard",
    describe="A tree of twisted vertebrae over six couches, hung with swollen fruit of grey broth. Each drips through a "
             "fine line into a forearm: here the drained and the starved are filled again, so that they can give again.",
    alien=("Kaeul-Nai", "the refilling grove"), gen=(2,), tier="A", module="dev_orchard", hooks=(),
    deck=(2,), hall=("recovery",),
    block={"id": 502, "label": "Replenishment Orchard", "shape": "chair", "rgb": (160, 150, 130), "light": 4},
    slots=6, holds=True, capacity=False, pose="orchard", crowned=False,
    # the first place for whoever is drained, hungry, thirsty or cold (8.2); rates a game hour: 3.7's a day / 24
    recovery={"treats": ("water", "food", "blood", "cold", "heat", "plasma", "hb", "plt"),
              "prio": 1,
              "rates": {"hb": -0.0075, "plt": -0.5 / 24, "plasma": -0.03125, "strain": -0.2 / 24, "hoarse": -0.2 / 24,
                        "tone": -0.1 / 24}},
    care=True, passage=False, free_label="Open the cuffs", free_s=2.0, med_drift=True,
    # a couch; haem (0: nothing by the hour) is drawn by the transfusion (dev_orchard: one unit, one a stay), never by the hour
    draw=0.005, idle=0.004, needs_power=True, shed=5,
    makes={}, eats={"gel": 0.05, "salt": 0.005, "water": 0.1, "haem": 0.0}, stores={}, heat=0.004,
    mult=(), tray={"gel": 6},
    st={"dr": 0.25, "fr": 0.1, "tx": 0, "warm": 0.25, "ln": 0, "up": 0, "po": 0},
    session={"kind": "stay", "cap_h": 20.0},
    # (its own class's ease never runs: it is care.  She is moved on when she is whole enough to be used)
    exit=[([["med.plasma", "<", 0.12], ["med.hb", "<", 0.08], ["med.plt", "<", 0.1], ["body.hunger", "<", 0.3],
            ["body.thirst", "<", 0.3], ["body.energy", ">", 0.6]], ("shelfward", "berth"), "replenished")],
    entry=None, fit={},
    # what the tree moves in a rested woman, a game hour, over what living costs her (the deficits: recovery.rates)
    # (her tone is recovery.rates' alone: a med row that names it tells the drift the kind moves it itself)
    med={"body.energy": {"in": 0.095}, "body.hunger": {"in": 0.0}, "body.thirst": {"in": 0.0},
         "body.temp": {"in": 0.0}, "body.blood_loss": {"in": 0.0}, "body.starve": {"in": 0.0}, "body.dehyd": {"in": 0.0}},
    stops=[],
    body={"fed": True, "warmth": 1.3, "exertion": 0.02, "temp_band": (36.6, 37.7),
          "touches": (("l_forearm", "pain", 0.1), ("back", "pressure", 0.15), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    chores=[{"job": "carry", "caste": ("drone",), "when": [["dev.st.fr", "<", 0.34], ["dev.broken", "is", False]],
             "w": 1.4, "dur": 4.0, "anim": "work", "needs": {"gel": 1, "salt": 0.1}, "fn": "pour", "unseen_h": 1.0,
             "claim": "dev", "ttl": 60.0}],
    verbs={"full": "care", "transfuse": "care", "pour": "care", "speak": "care", "tap": "care", "close": "release",
           "easeout": "release", "free": "release", "dripflask": "loot", "salt": "loot", "dial": "care", "override": "release"},
    effects={"dripflask": "take:drip_flask:1", "salt": "take:salt:1", "override": "stop"},
    harsh={"on": "up"},
    mind={
        "modes": ("rest", "whisper", "eat", "refuse", "despair", "doze"),
        "readers": {"refuse": "Orchard.tick"},
        "hm": {"rest": "drift", "whisper": "talk", "eat": "endure", "refuse": "resist"},
        # mode: (sg struggle, sa sag, ey eyes, (line gap low, high) clock s, gaze, shout)
        "spec": {"rest": (0.0, 0.4, 0.5, (18.0, 25.0), None, None),
                 "whisper": (0.05, 0.05, 1.0, (9.0, 15.0), "fellow", None),
                 "eat": (0.03, 0.2, 0.7, (14.0, 22.0), "up", None),
                 "refuse": (0.45, 0.05, 1.0, (9.0, 15.0), "down", None)},
        "class": {"refuse": "resisting", "doze": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "drip": (None, 0.0, "%s.drip", [("contentment", 0.03, "the drip keeps its own slow time")], None),
            "transfusion": ("watch", 4.0, "%s.transfusion", [("disgust", 0.1, "somebody's blood is coming down the line to me")],
                            ("A fruit went red over my couch and a stranger's blood came down the line into my arm", -0.35, 0.6)),
            "warm": (None, 0.0, "%s.warm", [("contentment", 0.05, "the cold has gone out of my hands and feet")], None),
            "warmer": (None, 0.0, "%s.warmer", [("surprise", 0.05, "somebody turned the warmth of the couch up")], None),
            "sealed": (None, 0.0, "%s.sealed", [("pride", 0.08, "I pulled their line and it had to stop")], None),
            "mended": ("watch", 4.0, "%s.mended", [("anxiety", 0.15, "I am nearly well, and I know what well is for")],
                       ("The tree made me strong again and I lay there working out what for", -0.45, 0.65)),
        },
        "will": {"refuse": "refuse"},
        "reads": {"refuse": "her drip x (1 - 0.5 refuse)"},
        "bg": {"refuse": 0.1},
        "context": ("plasma", "hb", "plt"),
        "words": {"watch": "watching the fruit over her"},
        "pains": "orchard", "persona": "orchard",
        "lines": ("enter", "rest", "whisper", "eat", "refuse", "despair", "doze", "drip", "transfusion", "warm", "warmer", "sealed",
                  "mended"),
    },
    social={"adjacent": "ring", "range": 3.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
