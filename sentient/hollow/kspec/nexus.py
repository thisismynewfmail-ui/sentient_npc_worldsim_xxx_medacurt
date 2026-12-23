"""KindSpec row: the Cantor's Dais, a fixture (sentient/hollow/kindspec.py; v1 values from dev_basic.Nexus and
dev_fixtures; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3 and G-19).  Plain data."""

ROW = dict(
    key="nexus", name="Cantor's Dais", label="The Cantor's Dais", noun="the dais",
    describe="A ring of glyphs that glow when the Cantor speaks for the hive.",
    alien=None, gen=(1, 2), tier="old", module="dev_fixtures", hooks=("speak",),
    deck=(2,), hall=("choir_crown",),
    block={"id": 485, "label": "Cantor's Dais", "shape": "carpet", "rgb": (93, 255, 138), "light": 9},
    slots=0, holds=False, capacity=False, pose="nexus", crowned=False, care=False,
    draw=0.0, idle=0.0, needs_power=True, shed=None,
    makes={}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"glyphs": 0},
    chores=[],
    verbs={"smear": "sabotage"},
    effects={"smear": "stale:alloc"},
    harsh={"on": "up"},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
    v2={
        # the hive's broken walls mended block by block (integration G-19: hosted on the dais, claimed hive-wide)
        "chores": [{"job": "wall", "caste": ("wright",), "when": [["hive.walls", ">", 0]], "w": 0.6, "dur": 8.0,
                    "anim": "work", "needs": {"plates": 1}, "fn": "wall", "unseen_h": 2.0, "claim": "hive:wall",
                    "ttl": 60.0}],
    },
)
