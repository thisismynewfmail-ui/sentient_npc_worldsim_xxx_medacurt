"""KindSpec row: the Twin Yoke, a stub until WP-D2.1 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="yoke", name="Twin Yoke", label="Twin Yoke", noun="the twin yoke",
    describe="A beam of black bone rocking on a pivot like a skull, with a yoke at each end. Two women who care for "
             "each other work it, one down as the other rises, and lift the hive's water from the rock.",
    alien=("Eshoul-Kael", "the two who lift"), gen=(2,), tier="A", module="dev_yoke", hooks=(),
    deck=(3,), hall=("well_hall",),
    block={"id": 588, "label": "Twin Yoke", "shape": "cube", "rgb": (190, 180, 160), "light": 4},
    slots=2, holds=True, capacity=True, pose="yoke", crowned=False, care=False, free_label="Unyoke her",
    draw=0.0, idle=0.0, shed=None,
    # a beam with both ends worked
    makes={"water": 8.0, "heat": 0.08}, eats={}, stores={"water": 20.0}, heat=0.0,
    mult=("rhythm",), tray={},
    st={"sr": 1, "lock": 0, "car": 0, "cis": 0.05, "vlv": 0, "bias": 0.25},
    body={"posture": "standing"},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=False, distressing=True,
)
