"""KindSpec row: the Lull Censer, a fixture of the Fold (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md
2.1-2.3, controls.md 4.1.4).  Plain data."""

ROW = dict(
    key="censer", name="Lull Censer", label="Lull Censer", noun="the lull censer",
    describe="A thurible-organ of chitin and smoked glass on a chain of vertebrae. Its bone tines quiver with the ward's "
             "unrest, and when they quiver hard enough it breathes a pale haze that dulls fear.",
    alien=("Vohra-Iru", "the slow breath"), gen=(2,), tier="A", module="dev_censer", hooks=("refill", "breathe"),
    deck=(1,), hall=("shelf_s", "shelf_n", "pens_d1"),
    block={"id": 488, "label": "Lull Censer", "shape": "cube", "rgb": (60, 50, 70), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    # ---- the economy: calm only while it breathes (Kind.eco_units); the resin is drawn by the Wright's refill, a unit for
    # four breaths - never by the settle (a cost by the event is 0.0 here and paid by the chore's needs)
    draw=0.0, idle=0.005, needs_power=True, shed=2,
    makes={"calm": 0.3}, eats={"resin": 0.0}, stores={"resin": 6.0}, heat=0.0, mult=(),
    tray={"resin": 4},
    # dq the ward's disquiet (the tines), hz the haze's density, ch the reservoir (0..1 of 24 breaths), br the breaths so far
    # (+ 0.5 while the brake holds the swing)
    st={"dq": 0.1, "hz": 0.25, "ch": 0.1, "cap": 0, "crack": 0, "br": 0},
    chores=[
        {"job": "refill", "caste": ("wright",), "when": [["dev.st.ch", "<", 0.25], ["dev.broken", "is", False]], "w": 0.8,
         "dur": 6.0, "anim": "work", "needs": {"resin": 1}, "fn": "refill", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.broken", "is", False]], "w": 1.25,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "breathe", "caste": ("keeper",), "when": [["dev.st.dq", ">=", 0.6], ["dev.proc.pull", "is", True]], "w": 0.8,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "breathe", "unseen_h": 0.5, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"purge": "care", "dial": "care", "brake": "sabotage", "cap": "sabotage", "crack": "sabotage",
           "canister": "loot", "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive", "refill": "hive",
           "breathe": "hive", "retune": "hive"},
    effects={"brake": "(step)", "cap": "stop", "crack": "stock_spoil:resin:all", "canister": "take:hush_resin:4",
             "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    amb={"sight": False, "adds": ("haze",)},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
