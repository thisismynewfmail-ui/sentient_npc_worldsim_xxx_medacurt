"""KindSpec row: the Ganglion, a stub until WP-D5.4 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="ganglion", name="Ganglion", label="Ganglion", noun="the ganglion",
    describe="A narrow seat of bone grown into a knot of the hive's nerve-trunk. Every order passes through the mind "
             "of the woman in it, her palms on two glowing plates: she hears the hive think, and the crowns hold by "
             "her.",
    alien=("Sseitesh-Esk", "where the will passes"), gen=(2,), tier="B", module="dev_ganglion", hooks=(),
    deck=(1, 2, 3), hall=("landing_d1", "shelf_s", "landing_d2", "sanguine", "landing_d3", "galley_hall", "coil_hall"),
    block={"id": 595, "label": "Ganglion", "shape": "stool", "rgb": (200, 200, 210), "light": 5},
    slots=1, holds=True, capacity=True, pose="ganglion", crowned=False, care=False, free_label="Free her palms",
    draw=0.01, idle=0.0, shed=3,
    makes={"nerve": 1.0}, eats={}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"nv": 0.05, "fe": 0, "fid": 0.1, "sh": 0, "gnd": 0, "damp": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=False, distressing=True,
)
