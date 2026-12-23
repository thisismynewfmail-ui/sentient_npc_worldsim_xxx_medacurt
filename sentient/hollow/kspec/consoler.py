"""KindSpec row: the Consoler (WP-D5.2; sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4,
CONTROLS 4.1.8).  Plain data; the procedure is dev_consoler.py, which takes its rates from here.

A faceless effigy on a two-seat bench.  It holds its hand over hers and hums, in a voice she knows when the hive has kept one:
fear -0.15 and stress -0.1 a game hour, and under the hum the ward call: hush +0.02, the call +0.02.  Nothing grips her."""

ROW = dict(
    key="consoler", name="Consoler", label="Consoler", noun="the consoler",
    describe="A faceless figure of warm, clouded resin on a bench grown from the wall. It holds its hand over hers and hums "
             "in a voice she knows, taken by the Echo Cistern: the hive has measured that fear spoils its work.",
    alien=("Nyrehhl-Nai", "the soft one"), gen=(2,), tier="C", module="dev_consoler", hooks=(),
    deck=(1, 2), hall=("hub", "landing_d1", "spoke1_w", "intake", "recovery"),
    block={"id": 492, "label": "Consoler", "shape": "stool", "rgb": (196, 132, 64), "light": 5},
    slots=1, holds=True, capacity=False, pose="consoler", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open the cuff", free_s=1.0, med_drift=False,

    # ---- the economy (R1, R2): calm for its deck while somebody sits there; a kept voice is drawn from the bank once, a
    # reed in its throat (the tray), never used up
    draw=0.005, idle=0.0, needs_power=True, shed=1,
    makes={"calm": 0.05}, eats={"voices": 0.0}, stores={}, heat=0.005, mult=(), tray={"voices": 1},
    st={"hum": 0.1, "vc": 0, "hand": 0, "ph": 0, "jam": 0, "calm": 0.1, "reed": 0},
    # (the hum 0..1; 1 a kept voice; 1 its hand is over hers; phrases said (#); jammed; calm sent into the deck 0..1; reeds in its throat)

    # ---- the Cantor (R3): the frantic first; on to her next device (order.after) or home once she is calmer
    session={"kind": "session", "cap_h": 2.0},
    exit=[([["mind.fear", "<", 0.25]], ("@wants", "shelfward", "berth"), "calmer"),
          ([["held_h", ">=", 2.0]], ("@wants", "shelfward", "berth"), "calmer")],
    entry=[["mind.fear", ">=", 0.6]],
    fit={"apt": (("mind.fear", 1.0),), "hist": ()},
    med={"hush": {"in": 0.02, "cap": 1.0}, "calls": {"in": 0.02, "cap": 1.0}},
    stops=[],
    body={"fed": True, "warmth": 1.2, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("r_forearm", "pressure", 0.1),),           # the loose cuff over her sleeve; its hand touches nothing
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},

    # ---- the hive's hands (G-8; `seat` is the Keeper's own put)
    chores=[
        {"job": "clear", "caste": ("wright",), "when": {"any": [[["dev.jam", "is", True], ["dev.broken", "is", False]]]},
         "w": 1.1, "dur": 5.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "attune", "caste": ("wright", "keeper"), "when": [["dev.proc.eased", "is", True], ["dev.occ", "==", 0], ["dev.broken", "is", False]],
         "w": 0.6, "dur": 6.0, "anim": "work", "needs": {}, "fn": "attune", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
    ],
    # (as the panel compiles them: dev_consoler.py's Controls)
    verbs={"plain": "care", "silence": "care", "lift": "care", "song": "care", "speak": "care", "dial": "care",
           "free": "release", "override": "release", "pith": "sabotage", "collar": "sabotage", "showsigil": "sabotage",
           "ov_open": "sabotage", "ov_push": "sabotage", "reed": "loot", "restart": "hive", "attune": "hive"},
    effects={"pith": "jam", "collar": "lockout:2", "showsigil": "lockout:2", "reed": "take:voice_reed:1", "override": "stop",
             "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},

    # ---- her mind (R7): comfort she knows is false
    mind={
        "modes": ("rigid", "turn", "lean", "weep", "listen", "ask"),
        "hm": {"rigid": "endure", "turn": "resist", "lean": "calm", "weep": "despair", "listen": "listen", "ask": "talk"},
        # (struggle, sag, eyes, (line gap), gaze, shout)
        "spec": {"rigid": (0.05, 0.05, 1.0, (15.0, 24.0), "down", None),
                 "turn": (0.25, 0.05, 1.0, (12.0, 19.0), None, None),
                 "lean": (0.0, 0.45, 0.35, (20.0, 28.0), None, None),
                 "weep": (0.1, 0.5, 0.4, (13.0, 21.0), "down", None),
                 "listen": (0.0, 0.15, 0.55, (17.0, 26.0), None, None),
                 "ask": (0.0, 0.05, 1.0, (13.0, 21.0), None, None)},
        "class": {"turn": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "hand": (None, 0.0, "%s.hand", [("surprise", 0.2, "a warm hand came out over mine, and it was not a hand"),
                                            ("disgust", 0.08, "it has too many fingers")], None),
            "voice": ("listen", 8.0, "%s.voice", [("grief", 0.3, "it hums in the voice of someone I love")],
                      ("It hummed in the voice of someone I love", -0.5, 0.85)),
            "lifted": (None, 0.0, "%s.lifted", [("pride", 0.1, "I took my hand away and it let me")], None),
            "still": ("listen", 5.0, "%s.still", [("surprise", 0.15, "the humming stopped")], None),
            "song": ("listen", 8.0, "%s.song", [("hope", 0.25, "it sang a song from home, and it was not the hive that taught it"),
                                                ("affection", 0.1, "a song from home")],
                     ("Somebody taught the machine a song from home, and it sang it to me all wrong and I cried", 0.5, 0.75)),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "a person spoke to me out of that thing")],
                       ("Somebody's real voice came out of the faceless thing beside me", 0.5, 0.7)),
        },
        "will": {"turn": "turn"},
        "reads": {"turn": "its hush x (1 - 0.7 turn), its comfort x (1 - 0.5 turn); it lifts its hand and waits"},
        "readers": {"turn": "Consoler.tick"}, "bg": {"turn": 0.2},
        "context": ("hush", "calls"),
        "words": {"watch": "staring at the smooth place where its face would be"},
        "pains": "consoler", "persona": "consoler",
        "lines": ("enter", "rigid", "turn", "lean", "weep", "listen", "ask",
                  "hand", "voice", "lifted", "still", "song", "phrase"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.1, "transport": 1.2, "choir": 1.3}, "gate": None},
    live=True, distressing=False,
)
