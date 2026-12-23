"""KindSpec row: the Fever Thorn and its Root-Press (WP-D4.3; economy_minds.md R1-R8, integration.md 2.1-2.3, audit B2 and
D2).  Plain data; what the numbers do to her is in sentient/hollow/dev_thorn.py, in words in docs/hollow-kinds/thorn.md."""

ROW = dict(
    key="thorn", name="Fever Thorn", label="Fever Thorn", noun="the fever thorn",
    describe="A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her blood has "
             "learned a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above ground.",
    alien=("Iraeth-Nai", "the kindling tree"), gen=(2,), tier="A", module="dev_thorn",
    hooks=("restart", "refill", "elute", "press_rate"),
    deck=(2,), hall=("warm_gallery",),
    block={"id": 499, "label": "Fever Thorn", "shape": "chair", "rgb": (40, 34, 30), "light": 5},
    slots=1, holds=True, capacity=True, pose="thorn", crowned=False, recovery=None, care=False, passage=False,
    free_label="Unbind her", free_s=2.5, med_drift=False,

    # ---- the economy, by the event (0 an hour): 3 x titre doses of serum a three-hour press (Thorn.step, the elute chore), one
    # town dust for four charges (the refill chore draws it, never the settle).  By the hour: a fever's warmth in the roots
    draw=0.01, idle=0.0, needs_power=True, shed=3,
    makes={"serum": 0.0, "heat": 0.05, "_how": "press_rate"}, eats={"towndust": 0.0}, stores={"serum": 6.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"serum": 12},
    st={"tmp": 0.05, "fan": 0.25, "dose": 0, "press": 0, "fr": 0.05, "vi": 0, "bind": 0, "gall": 0.25, "clue": 0, "line": 0, "bough": 0, "ch": 0},

    # ---- the Cantor: one appointment, a dose (6 gh: the whole fever is watched) or a press (3 gh)
    session={"kind": "appointment", "cap_h": 6.0},
    # a dose: fewer than three in the course, three days since the last; a press: at her titre's peak +-12 gh (day 5 after a
    # first dose, day 3 after a booster), a day clear of any other draw.  Never barred, never short of plasma.
    entry=[["med.dose.bar", "is", False], ["med.plasma", "<", 0.2],
           {"any": [[["med.dose.n", "<", 3], ["med.dose.h", ">=", 72.0]],
                    [["med.titre", ">=", 0.43], ["med.draw_h", ">=", 24.0], ["med.dose.n", "==", 1], ["med.dose.h", ">=", 108.0],
                     ["med.dose.h", "<=", 132.0]],
                    [["med.titre", ">=", 0.43], ["med.draw_h", ">=", 24.0], ["med.dose.n", ">=", 2], ["med.dose.h", ">=", 60.0],
                     ["med.dose.h", "<=", 84.0]]]}],
    exit=[([["med.dose.bar", "is", True]], ("arbour", "berth"), "barred"),
          ([["ah.fin", "==", "pressed"]], ("orchard", "cradle", "berth"), "pressed"),
          ([["med.plasma", ">=", 0.29], ["med.dose.h", ">=", 24.0]], ("orchard", "cradle", "berth"), "pressed"),
          ([["ah.fin", "==", "primed"]], ("shelfward", "berth"), "primed"),
          ([["med.dose.n", ">=", 1], ["med.dose.h", ">=", 5.0], ["med.dose.h", "<", 24.0]], ("shelfward", "berth"), "primed")],
    fit={"apt": (("ledger.titre", 1.0), ("calm", 0.2)), "hist": ()},
    # moved by events, not by the hour (the first hour is the wait for the boughs): the caps are the promise.  The plasma's rate
    # is a course's mean - it makes the Thorn a draw in the Cantor's daily budget (alloc.DRAW_RULE, D6)
    med={"titre": {"in": 0.0, "cap": 0.95}, "plasma": {"in": 0.0048, "cap": 0.35}, "body.temp": {"in": 0.0, "cap": 38.5},
         "dose": {"in": 0.0}},
    stops=[[["med.plasma", ">=", 0.34]], [["med.dose.bar", "is", True]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.03, "temp_band": (35.9, 38.5),
          "touches": (("l_upper_arm", "prick", 0.3), ("r_upper_arm", "prick", 0.3), ("l_forearm", "pain", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},

    # ---- the hive's hands: at the boughs, the bole and the rack, never on her
    chores=[{"job": "refill", "caste": ("wright",), "when": [["dev.proc.ch", "<", 1], ["dev.broken", "is", False]],
             "w": 0.8, "dur": 6.0, "anim": "work", "needs": {"towndust": 1.0}, "fn": "refill", "unseen_h": 1.0, "claim": "dev",
             "ttl": 60.0},
            {"job": "elute", "caste": ("wright",), "when": [["dev.proc.load", ">=", 0.05], ["dev.st.press", "==", 0],
                                                            ["dev.broken", "is", False]],
             "w": 1.0, "dur": 6.0, "anim": "work", "needs": {}, "fn": "elute", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
            {"job": "unjam", "caste": ("wright",), "when": [{"any": [[["dev.proc.lt", ">=", 1]], [["dev.jam", "is", True]]]},
                                                            ["dev.broken", "is", False]],
             "w": 1.6, "dur": 5.0, "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.jam", "is", False],
                                                              ["dev.broken", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
            {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.serum", ">=", 1]], "w": 0.9, "dur": 4.0,
             "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release", "ret": "release", "withdraw": "release",
           "fan": "care", "gall": "care", "skip": "care", "speak": "care", "tap": "care",
           "latch": "sabotage", "pin": "sabotage", "glyph": "sabotage", "drain": "sabotage", "flood": "sabotage",
           "vials": "loot", "restart": "hive", "unjam": "hive", "refill": "hive", "elute": "hive", "retune": "hive",
           "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"latch": "(step)", "pin": "(step)", "glyph": "jam", "drain": "stock_spoil:towndust:2",
             "flood": "stock_spoil:serum:session", "vials": "take:serum_vial:3",
             "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "press": "up", "line": "up", "tmp": "up", "dose": "up", "fan": "down", "gall": "down"},

    mind={
        "modes": ("endure", "fever", "plead", "watch", "struggle", "despair"),
        "hm": {"fever": "sag"},
        "spec": {"fever": (0.12, 0.55, 0.35, (10.0, 17.0), "up", None)},       # heavy, half-lidded, talking more than she knows
        "class": {}, "scores": "scores", "body_text": "body_text",
        "events": {
            "branch": ("watch", 4.0, "%s.branch", [("fear", 0.12, "the boughs are coming down to me")], None),
            "dose": ("endure", 3.0, "%s.dose", [("fear", 0.1, "a thorn of glass went through my sleeve")],
                     ("A tree bent down and tapped a glass thorn into each of my arms, through the sleeves", -0.65, 0.75)),
            "miss": ("struggle", 3.0, "%s.miss", [("pride", 0.2, "I moved, and the thorn missed me")],
                     ("I would not hold still, and the thorn broke its drop on the chair instead of in me", 0.4, 0.6)),
            "fever": ("fever", 10.0, "%s.fever", [("discomfort", 0.2, "the heat behind my eyes")],
                      ("The tree gave me a fever and stood over me fanning its leaves while I burned", -0.6, 0.7)),
            "ease": ("endure", 5.0, "%s.ease", [("contentment", 0.1, "the heat let go of me a little")], None),
            "press": ("endure", 3.0, "%s.press", [("disgust", 0.15, "my own blood climbing into a tree")],
                      ("The roots drew my blood up into a window in the trunk and kept the gold of it", -0.7, 0.8)),
            "return": (None, 0.0, "%s.return", [("discomfort", -0.05, "it is giving it back, warm")], None),
            "reaction": ("panic", 5.0, "%s.reaction", [("fear", 0.3, "my heart began to run and the tree stopped dead")],
                         ("The thorn did not agree with me; it pulled away and never tried me again", -0.4, 0.8)),
        },
        "will": {"struggle": "flinch"},
        "reads": {"flinch": "the thorn waits for her arm to be still (half as fast), and misses her one time in two"},
        "readers": {"flinch": "Thorn._still"}, "bg": {"flinch": 0.05}, "context": ("titre", "plasma", "dose"),
        "words": {"endure": "holding still under the tree", "fever": "burning and dreaming in the trunk-chair",
                  "plead": "pleading with the boughs", "watch": "watching the boughs overhead",
                  "struggle": "twisting her arms away from the thorns", "despair": "staring up into the leaves",
                  "panic": "fighting for breath as the thorns pull away"},
        "pains": "thorn", "persona": "thorn",
        "lines": ("enter", "endure", "fever", "plead", "watch", "struggle", "despair", "branch", "dose", "miss", "ease", "press",
                  "return", "reaction"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None}, amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=True, distressing=True,
)
