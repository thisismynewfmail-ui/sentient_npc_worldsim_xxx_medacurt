"""KindSpec row: the Shelf Ward Tier (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.3,
controls.md 4.1.3, layout.md 4.8).  Ten niches behind sprung grilles: where the hive keeps the women it is not using.
Plain data; verbs and effects say what the panel's own table (dev_shelfward.controls) says."""

ROW = dict(
    key="shelfward", name="Shelf Ward", label="Shelf Ward", noun="the shelf ward",
    describe="One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black "
             "grille that slides up on sap. Every step taken on the sprung floors winds the springs that hold the "
             "grilles shut.",
    alien=("Azoul-Oss", "the shelving of the stock"), gen=(2,), tier="A", module="dev_shelfward", hooks=(),
    deck=(1,), hall=("shelf_s", "shelf_n"),
    block={"id": 565, "label": "Shelf Ward Tier", "shape": "carpet", "rgb": (40, 34, 32), "light": 3},
    slots=10, holds=True, capacity=True, pose="shelfward", crowned=False,
    recovery=None, care=False, passage=False, free_label="Raise the grille", free_s=2.0, med_drift=False,
    # the springs hold the grilles, not the power: the tier's own work opens it when the deck is dark and they are spent
    draw=0.001, idle=0.0, needs_power=False, shed=4,
    # mainspring: a game hour of a woman on her feet, into dev.st.w (the kind's own work); sap: a grille's lift, an event
    # (her gel and water are the universal care draw, ECONOMY 2.4.1: not counted again here)
    makes={"mainspring": 0.004}, eats={"sap": 0.002}, stores={}, heat=0.002, mult=(), tray={},
    # the tile: g open grilles (10 bits), w the wind, sp the spouts (1 gel, 2 water), lamp the floor lamps, dq the
    # disquiet, bled the pawl pulled, jam grilles jammed open (10 bits), clue the tumblers' glyphs
    st={"g": 0, "w": 0.1, "sp": 0, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": 0},
    session={"kind": "hold"}, exit=[], entry=None, fit={},
    med={"tone": {"in": -0.004167, "cap": 1.0},              # -0.1 a game day lying still; none lost while she paces
         "body.hunger": {"in": 0.0, "cap": 0.45}, "body.thirst": {"in": 0.0, "cap": 0.45},
         "body.energy": {"in": 0.0, "cap": 1.0}},                  # (eased at a running basin; slept back while she rests)
    stops=[],
    # (her pacing: kept as low as the body's heat asks, but above the older machines' .08 - at or under it alloc.rest_for
    # names the ward as the one place gentle enough to rest in, and a hive that has no ward then rests nobody)
    body={"fed": True, "warmth": 0.9, "exertion": 0.085, "temp_band": (35.9, 37.7), "touches": (), "stasis": False,
          "conscious_floor": 0.0, "posture": "free"},
    # (the water a Drone carries is gathered off the walls: the hive's own line is what has run dry)
    chores=[
        {"job": "water", "caste": ("drone",), "when": [["hive.line.water", "<", 0.25], ["dev.occ", ">", 0],
                                                       ["dev.proc.carried", "is", False]],
         "w": 1.2, "dur": 8.0, "anim": "work", "needs": {}, "fn": "water", "unseen_h": 0.5, "claim": "dev", "ttl": 60.0},
        {"job": "bowl", "caste": ("keeper",), "when": [["dev.proc.hungry", "is", True], ["dev.occ", ">", 0]],
         "w": 0.55, "dur": 4.0, "anim": "work", "needs": {"gel": 0.2}, "fn": "bowl", "unseen_h": None, "claim": "dev", "ttl": 60.0,
         "score": {"keeper": (0.55, 0.5)}},
        {"job": "crank", "caste": ("wright",), "when": [["dev.proc.owe", ">", 0], ["hive.line.sap", "<", 0.25]],
         "w": 0.9, "dur": 8.0, "anim": "work", "needs": {}, "fn": "crank", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"spouts": "care", "speak": "care", "tap": "care", "dial": "care", "tumble": "release", "prise": "release",
           "free": "release", "sigil": "release", "open_tier": "release", "jam_open": "sabotage", "bl_open": "sabotage",
           "bl_pawl": "sabotage", "rekey": "hive", "retune": "hive"},
    effects={"jam_open": "-", "bl_open": "(step)", "bl_pawl": "line_zero:mainspring@dev:0"}, harsh={"on": "up"},
    mind={
        "modes": ("rest", "pace", "knock", "whisper", "sing", "comfort", "still", "despair"),
        "hm": {"rest": "doze", "pace": "walk", "knock": "call", "whisper": "talk", "sing": "hum", "comfort": "talk",
               "still": "endure", "despair": "despair"},
        # (struggle, sag, eyes, seconds between lines, gaze, shout)
        "spec": {"rest": (0.0, 0.55, 0.3, (22.0, 36.0), "down", None),
                 "pace": (0.05, 0.05, 0.9, (15.0, 24.0), "down", None),
                 "knock": (0.2, 0.0, 1.0, (12.0, 20.0), "fellow", None),
                 "whisper": (0.0, 0.1, 0.9, (10.0, 16.0), "fellow", None),
                 "sing": (0.0, 0.1, 0.6, (16.0, 26.0), "up", None),
                 "comfort": (0.0, 0.05, 1.0, (10.0, 16.0), "fellow", None),
                 "still": (0.0, 0.2, 1.0, (18.0, 28.0), "up", None),
                 "despair": (0.0, 0.6, 0.4, (14.0, 24.0), "down", None)},
        "class": {"still": "resisting", "knock": "resisting", "rest": "quiet", "sing": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "grille": ("watch", 3.0, "%s.grille", [("fear", 0.06, "a grille moving somewhere along the tier")], None),
            "bowl": (None, 0.0, "%s.bowl", [("contentment", 0.04, "something to eat, whatever it is")], None),
            "call": ("watch", 4.0, "%s.call", [("anxiety", 0.1, "bells, and the ones who get up when they ring")], None),
            "dark": ("watch", 5.0, "%s.dark", [("fear", 0.08, "the lamps went out under the floor"),
                                               ("hope", 0.1, "whatever holds the grilles is running down")],
                     ("The power failed, and in the dark we heard the springs begin to run down", -0.2, 0.6)),
            "thread": (None, 0.0, "%s.thread", [("affection", 0.1, "somebody's hand through the bars with a knotted thread")],
                       ("A thread full of knots came along the tier from hand to hand, and I tied mine", 0.5, 0.6)),
            "learn": ("still", 6.0, "%s.learn", [("hope", 0.12, "the springs run on our own feet"), ("pride", 0.12, "I know what the clicking is, and they do not know that I know")],
                      ("It is our walking that winds the springs that keep the grilles shut", 0.4, 0.8)),
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None),
        },
        "will": {"still": "still", "knock": "knock"},
        "reads": {"still": "her treadle's wind x (1 - 2.5 still): past 0.4 her dead weight runs the ratchet back",
                  "knock": "the tier's disquiet + 0.1 knock"},
        "readers": {"still": "Shelfward.tread", "knock": "Shelfward.din"},
        "bg": {"still": 0.1, "knock": 0.15},
        "context": ("tone", "calls"),
        "words": {"rest": "lying down in her niche", "pace": "walking the length of her niche", "knock": "knocking on the rib between the niches",
                  "whisper": "whispering to the next niche", "sing": "humming under her breath", "comfort": "talking a neighbour down",
                  "still": "lying still on purpose", "despair": "curled up with her face to the wall"},
        "pains": "shelfward", "persona": "shelfward",
        "lines": ("enter", "rest", "pace", "knock", "whisper", "sing", "comfort", "still", "despair", "grille", "bowl", "call",
                  "dark", "thread", "learn", "phrase"),
    },
    social={"adjacent": "tier", "range": 4.6, "channel": None}, amb={"sight": True, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=True, distressing=False,
)
