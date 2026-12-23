"""KindSpec row: the Inmost Heart, a stub until WP-D1.1 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="inmost", name="Inmost Heart", label="Inmost Heart", noun="the inmost heart",
    describe="The hive's great heart, beating in the middle of the deck. A woman reclines on a ribbed bone couch at "
             "the root of its chamber, and it keeps her pulse: while she is calm it pumps warmth to every hall, and "
             "when she is afraid the whole hive stirs.",
    alien=("Ithouveth-Ohm", "the heart within the heart"), gen=(2,), tier="A", module="dev_inmost", hooks=(),
    deck=(2,), hall=("landing_d2",),
    block={"id": 504, "label": "Inmost Heart", "shape": "cube", "rgb": (110, 30, 40), "light": 6},
    slots=1, holds=True, capacity=True, pose="inmost", crowned=False, care=False,
    free_label="Lift her out of the heart",
    draw=0.02, idle=0.0, shed=4,
    # flow and temper at their full; it moves the engine deck's waste heat and uses none
    makes={"flow": 1.0, "temper": 0.5, "lumen": 0.125}, eats={}, stores={}, heat=0.0,
    mult=("perfusion", "calm"), tray={"lumen": 1},
    st={"bpm": 2, "fl": 0.05, "tp": 0.05, "ho": 0, "stop": 0, "bleed": 0},
    body={"posture": "reclined"},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=False, distressing=True,
)
