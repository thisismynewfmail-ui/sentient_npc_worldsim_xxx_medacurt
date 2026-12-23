"""KindSpec row: the Replenishment Orchard, a stub until WP-D2.4 (sentient/hollow/kindspec.py; identity, place and block
from integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md
R2 and integration.md 2.3).  Plain data."""

ROW = dict(
    key="orchard", name="Replenishment Orchard", label="Replenishment Orchard", noun="the replenishment orchard",
    describe="A tree of twisted vertebrae over six couches, hung with swollen fruit of grey broth. Each drips through "
             "a fine line into a forearm: here the drained and the starved are filled again, so that they can give "
             "again.",
    alien=("Kaeul-Nai", "the refilling grove"), gen=(2,), tier="A", module="dev_orchard", hooks=(),
    deck=(2,), hall=("recovery",),
    block={"id": 502, "label": "Replenishment Orchard", "shape": "chair", "rgb": (160, 150, 130), "light": 4},
    slots=6, holds=True, capacity=False, pose="orchard", crowned=False, care=True, free_label="Open the cuffs",
    draw=0.005, idle=0.004, shed=5,
    # a couch; haem a transfusion
    makes={}, eats={"gel": 0.05, "salt": 0.005, "water": 0.1, "haem": 1.0}, stores={}, heat=0.004,
    mult=(), tray={"gel": 6},
    st={"dr": 0.25, "fr": 0.1, "tx": 0, "warm": 0.25},
    body={"posture": "reclined"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
