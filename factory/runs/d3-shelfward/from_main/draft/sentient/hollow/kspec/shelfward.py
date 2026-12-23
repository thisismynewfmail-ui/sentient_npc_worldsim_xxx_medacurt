"""KindSpec row: the Shelf Ward Tier (WP-D3.3).  Plain data: it imports nothing.  DRAFT, never loaded yet: check every field
name against the stub and kindspec.STRICT/STRICT_HOLDING; the stub's identity fields win."""

ROW = dict(
    key="shelfward", name="Shelf Ward", label="Shelf Ward Tier",
    noun="the shelf ward",
    describe="One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black grille that "
             "slides up on sap. Every step taken on the sprung floors winds the springs that hold the grilles shut.",
    alien=("Azoul-Oss", "the shelving of the stock"), gen=(2,), tier="A", module="dev_shelfward",
    hooks=("tick", "bg", "work", "exposure", "vals", "snap", "find", "on_free", "retune", "eco_units", "scores", "body_text"),
    deck=(1,), hall=("shelf_s", "shelf_n"),
    block={"id": 487, "label": "Shelf Ward Tier", "shape": "carpet", "rgb": (40, 34, 32), "light": 3},
    slots=10, holds=True, capacity=True, pose="shelfward", crowned=False, recovery=True, care=False,
    draw=0.001, idle=0.0, needs_power=False, shed=4,          # needs_power False: the dark never opens it, its springs let go
    makes={"mainspring": 0.004}, eats={"sap": 0.002, "gel": 0.02, "water": 0.0}, stores={}, heat=0.002, mult=(), tray={},
    st={"g": 0, "w": 0.1, "sp": 0, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": 0},
    session={"kind": "hold"},
    exit=[], entry=[{"rule": "any held captive between two stations"}],
    fit={"apt": None, "hist": None},
    free_label="Raise the grille", free_s=0.0, passage=False,
    med={"tone": {"in": -0.1 / 24.0, "cap": 0.0}},            # an hour, while she keeps still; her pacing holds it (0)
    harsh={"on": "up", "sp": "down", "lamp": "down"},          # spouts opening and warmer lamps are kindnesses
    stops=[],
    body={"fed": True, "warmth": 1.0, "exertion": 0.1, "temp_band": (35.9, 37.7), "touches": (), "stasis": False,
          "conscious_floor": 0.0, "posture": "free"},
    chores=[
        {"job": "water", "caste": "drone", "when": "dry", "w": 1.2, "dur": 8.0, "anim": "work", "needs": {"water": 1}, "fn": "chore_water",
         "unseen_h": 0.5, "claim": "dev", "ttl": 60.0},
        {"job": "bowl", "caste": "keeper", "when": "hungry", "w": 0.55, "dur": 4.0, "anim": "work", "needs": {"gel": 0.2}, "fn": "chore_bowl",
         "unseen_h": None, "claim": "slot", "ttl": 60.0, "score": "bowl_score"},
        {"job": "crank", "caste": "wright", "when": "stuck", "w": 0.9, "dur": 8.0, "anim": "work", "needs": {}, "fn": "chore_crank",
         "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"spouts": "care", "jam_open": "sabotage", "bl_open": "sabotage", "bl_pawl": "sabotage", "tumble": "release",
           "free": "release", "sigil": "release", "open_tier": "release", "dial": "care"},
    effects={"jam_open": "-", "bl_open": "-", "bl_pawl": "line_zero:mainspring@dev:0"},
    mind={
        "modes": ("rest", "pace", "knock", "whisper", "sing", "comfort", "still", "despair"),
        "hm": {"rest": "doze", "pace": "walk", "knock": "call", "whisper": "talk", "sing": "hum", "comfort": "talk", "still": "endure"},
        # mode: (sg struggle, sa sag, ey eyes, (line gap low, high) clock s, gaze, shout)
        "spec": {"rest": (0.0, 0.35, 0.3, (30.0, 50.0), "down", None), "pace": (0.05, 0.05, 1.0, (16.0, 26.0), "ahead", None),
                 "knock": (0.1, 0.0, 1.0, (14.0, 22.0), "ahead", None), "sing": (0.0, 0.1, 0.8, (18.0, 28.0), "up", None),
                 "comfort": (0.0, 0.05, 1.0, (12.0, 20.0), "side", None), "still": (0.0, 0.1, 0.9, (20.0, 34.0), "down", None)},
        "class": {"still": "resisting", "knock": "resisting", "pace": "quiet", "rest": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "grille": ("watch", 3.0, "%s.grille", [("fear", 0.08, "a grille moved on this tier"), ("hope", 0.04, "a grille can move at all")], None),
            "bowl": (None, 0.0, "%s.bowl", [("discomfort", -0.05, "something warm to eat")], None),
            "call": ("watch", 4.0, "%s.call", [("fear", 0.1, "the bells are calling somebody's pattern")], None),
            "dark": ("watch", 6.0, "%s.dark", [("fear", 0.12, "the lamps went out along the tier")], None),
            "open": ("watch", 4.0, "%s.open", [("surprise", 0.3, "every grille on the tier went up at once"), ("hope", 0.25, "the way is open")],
                     ("The springs ran down in the dark and every grille on our tier went up at once", 0.6, 0.8)),
        },
        "will": {"still": "still", "knock": "knock"},
        "reads": {"still": "what her treadle winds x (1 - 1.0 still)", "knock": "the tier's disquiet + 0.1 knock"},
        "readers": {"still": "ShelfWard._wind", "knock": "ShelfWard._disquiet"},
        "bg": {"still": 0.1, "knock": 0.15},
        "context": ("tone", "strain", "hoarse"),
        "words": {"rest": "resting on the floor of her niche", "pace": "pacing her niche", "knock": "knocking on the pier",
                  "whisper": "whispering through the grille", "sing": "singing under her breath", "comfort": "comforting a neighbour",
                  "still": "sitting quite still, so that nothing winds", "despair": "lying with her face to the wall", "watch": "watching the grilles"},
        "pains": "shelfward", "persona": "shelfward",
        "lines": ("enter", "rest", "pace", "knock", "whisper", "sing", "comfort", "still", "despair", "grille", "bowl", "call", "dark", "open"),
    },
    social={"adjacent": "tier", "range": 3.0, "channel": "knock"},           # knocking carries along the whole tier (rate x 0.3)
    amb={"sight": True, "adds": ("disquiet",)},
    doctrine={"wants": {}, "gate": None},
    distressing=True,
    live=False,
)
