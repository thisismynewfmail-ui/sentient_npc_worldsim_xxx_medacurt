"""KindSpec row: the Lexicon Well (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 10,
controls.md 4.1.10).  Plain data; the procedure is dev_lexicon.py, her words klines/lexicon.py.

Every rate is a game hour's (50 clock seconds).  `lexicon` is knowledge kept a town (eco["study"]["lexicon"]); the food,
tools, medicine and coins are not made here but routed: the hoard's things to their sinks, 10 a game hour, so their
rates are 0 (the ledger's flows of them are the router's)."""

ROW = dict(
    key="lexicon", name="Lexicon Well", label="Lexicon Well", noun="the lexicon well",
    describe="A lectern-chair under a horn of bone. Stolen things are set before her one at a time and the horn keeps what "
             "she calls them: streets, mills, tools, the greeting at the baker's - so that a Mask can talk like her "
             "neighbours.",
    alien=("Ithaex-Venn", "the well of words"), gen=(2,), tier="C", module="dev_lexicon", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 572, "label": "Lexicon Well", "shape": "chair", "rgb": (170, 160, 140), "light": 4},
    slots=1, holds=True, capacity=True, pose="lexicon", crowned=False, recovery=None, care=False, passage=False,
    free_label="Open the cuffs", free_s=2.0, med_drift=False,
    # ---- the economy
    draw=0.01, idle=0.0, needs_power=True, shed=1,
    makes={"lexicon": 0.08, "food": 0.0, "tools": 0.0, "medicine": 0.0, "money": 0.0},
    eats={"hoard": 10.0},                                       # (things named and sent on: the kind routes them itself)
    stores={}, heat=0.0, mult=(), tray={},
    # it: the thing on the tray; rt: the gullet it is going to (-1 none, 0 food .. 4 valuables); q: things on the tray;
    # salt: 1 while a salted record greys the horn; swap: 1 while the plaques hang on each other's throats; jam: the tray is wedged
    st={"on": 0, "it": 0, "rt": 0, "q": 0, "salt": 0, "swap": 0, "jam": 0},
    # ---- her time in it
    session={"kind": "session", "cap_h": 3.0},
    exit=[([["held_h", ">=", 3.0]], ("shelfward", "berth"), "answered"),
          ([["med.hoarse", ">=", 0.6]], ("shelfward", "berth"), "answered")],
    entry=[["med.hoarse", "<", 0.3], ["med.plasma", "<=", 0.25], ["med.strain", "<=", 0.3]],
    fit={"apt": (("low.study.lexicon", 1.0),), "hist": ("lie",)},
    med={"hoarse": {"in": 0.08, "cap": 0.6}},
    stops=[[["med.hoarse", ">=", 0.6]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.12), ("r_forearm", "pressure", 0.12)),      # two soft cuffs, no more
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    # ---- the hive's hands (their service points: the tray's foot, the chute's rim, the horn's root - never her)
    chores=[{"job": "carry", "caste": ("drone",), "when": [["dev.st.q", "<", 2], ["dev.proc.want", "is", True],
                                                           ["dev.broken", "is", False]],
             "w": 0.8, "dur": 4.0, "anim": "work", "needs": {}, "fn": "carry", "unseen_h": 1.0, "claim": "dev",
             "ttl": 60.0},
            {"job": "restart", "caste": ("wright",),
             "when": [["dev.st.on", "==", False], ["dev.jam", "is", False], ["dev.broken", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
             "ttl": 60.0},
            {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True], ["dev.broken", "is", False]],
             "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev",
             "ttl": 60.0}],
    verbs={"rest": "care", "water": "care", "dial": "care", "speak": "care", "tap": "care", "free": "release",
           "salt": "sabotage", "swap": "sabotage", "plug": "sabotage", "wedge": "sabotage", "ov_open": "sabotage",
           "ov_push": "sabotage", "take": "loot", "restart": "hive", "unjam": "hive", "retune": "hive", "rekey": "hive"},
    effects={"salt": "stale:lexicon", "swap": "(step)", "plug": "stop", "wedge": "jam", "ov_open": "(step)",
             "ov_push": "break", "take": "take:hoard"},
    harsh={"on": "up"},
    # ---- her mind (economy_minds.md 7.2)
    mind={
        "modes": ("answer", "lie", "silence", "endure", "hoarse", "despair", "panic"),
        "hm": {"answer": "speak", "lie": "defiant", "hoarse": "sag"},
        "spec": {"answer": (0.05, 0.1, 0.9, (13.0, 21.0), "down", None),
                 "lie": (0.02, 0.05, 1.0, (12.0, 18.0), "down", None),
                 "hoarse": (0.02, 0.35, 0.6, (18.0, 26.0), "down", None)},
        "class": {"lie": "resisting", "silence": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "item": ("watch", 3.0, "%s.item", [("curiosity", 0.06, "whose was this?")], None),
            "known": ("watch", 3.0, "%s.known", [("sadness", 0.1, "I know whose that is")],
                      ("They set a thing before me and I knew whose hands it came from", -0.5, 0.6)),
            "own": ("watch", 4.0, "%s.own", [("sadness", 0.15, "that was mine"), ("anger", 0.12, "that was mine")],
                    ("They set my own things on the tray and asked me what they were called", -0.6, 0.7)),
            "hush": (None, 0.0, "%s.hush", [("contentment", 0.1, "it stopped asking")],
                     ("Somebody made the horn stop asking, for a while", 0.4, 0.5)),
            "spent": ("hoarse", 6.0, "%s.spent", [("discomfort", 0.15, "my voice has gone to gravel")], None),
            "salted": (None, 0.0, "%s.salted", [("hope", 0.12, "someone spoiled its memory")],
                       ("The horn went grey and forgot what I had told it", 0.55, 0.65)),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "a voice that asked me nothing")], None),
        },
        "will": {"lie": "lie", "silence": "silence"},
        "reads": {"lie": "the share of her answers that are false (lexicon_lie): a Mask's slips in her town x (1 + 0.6 lie)",
                  "silence": "what the horn learns of her town x (1 - 0.7 silence)"},
        "readers": {"lie": "Lexicon._will", "silence": "Lexicon._will"},
        "bg": {"lie": 0.1, "silence": 0.15},
        "context": ("hoarse",),
        "words": {"answer": "answering the horn", "lie": "telling the horn wrong names", "silence": "giving the horn nothing",
                  "endure": "sitting it out at the lectern", "hoarse": "nursing a worn voice",
                  "despair": "weeping over other people's things", "panic": "pulling at the cuffs",
                  "watch": "staring at the thing on the tray"},
        "pains": "lexicon", "persona": "lexicon",
        "lines": ("enter", "answer", "lie", "silence", "endure", "hoarse", "despair", "panic",
                  "item", "known", "own", "hush", "spent", "salted", "phrase"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=True, distressing=True,
)
