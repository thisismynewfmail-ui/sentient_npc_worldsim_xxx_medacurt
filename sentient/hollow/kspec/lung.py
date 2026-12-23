"""KindSpec row: the Choir Lung, a stub until WP-D1.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="lung", name="Choir Lung", label="Choir Lung", noun="the choir lung",
    describe="Two huge sacs of grey membrane in a cage of black ribs, breathing in the middle of the hive. Six pacers "
             "recline round its foot, and the hive's belts and pumps keep time with their breath.",
    alien=("Azuul-Ohm", "the lung of the choir"), gen=(2,), tier="A", module="dev_lung", hooks=(),
    deck=(1,), hall=("landing_d1",),
    block={"id": 496, "label": "Choir Lung", "shape": "chair", "rgb": (120, 110, 110), "light": 5},
    slots=6, holds=True, capacity=True, pose="lung", crowned=False, care=False, free_label="Open her cuffs",
    draw=0.004, idle=0.004, shed=4,
    # a pacer
    makes={"pneuma": 0.042, "rhythm": 0.1}, eats={"water": 0.05}, stores={}, heat=0.0,
    mult=("perfusion",), tray={},
    st={"ph": 0.05, "per": 0.5, "rh": 0.05, "pn": 0.05, "mask": 0, "still": 0, "ease": 0, "stut": 0},
    body={"posture": "reclined"},
    doctrine={"wants": {"transport": 1.3, "choir": 1.3}, "gate": None},
    live=False, distressing=True,
)
