"""KindSpec row: the Skin Vat, a fixture (sentient/hollow/kindspec.py; v1 values from dev_basic.SkinVat, dev_fixtures and
alien_mind's skin job; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="skinvat", name="Skin Vat", label="Skin Vat", noun="the skin vat",
    describe="A vat of cloudy fluid where a human face is grown for a Mask.",
    alien=None, gen=(1, 2), tier="old", module="dev_fixtures", hooks=("start", "finish"),
    deck=(1,), hall=("atelier",),
    block={"id": 483, "label": "Skin Vat", "shape": "cube", "rgb": (120, 90, 80), "light": 7},
    slots=0, holds=False, capacity=False, pose="skinvat", crowned=False, care=False,
    draw=0.0, idle=0.01, needs_power=True, shed=1,
    # a face read by the Memory Loom (hive["faces"]) and a lumen cell grown into a Mask's face over a game day
    makes={}, eats={"faces": 0.04, "lumen": 0.04}, stores={}, heat=0.02, mult=("heat",), tray={},
    st={"grow": 0.01},
    # alien_mind._skin_jobs: a worn Mask at home, a face to grow and the vat idle
    chores=[{"job": "skin", "caste": ("wright",), "when": [["hive.faces", ">", 0], ["dev.mask", "is", False]], "w": 1.1,
             "dur": 10.0, "anim": "work", "needs": {}, "fn": "start", "unseen_h": None, "claim": "dev", "ttl": 60.0}],
    verbs={"spoil": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"spoil": "stale:face", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
