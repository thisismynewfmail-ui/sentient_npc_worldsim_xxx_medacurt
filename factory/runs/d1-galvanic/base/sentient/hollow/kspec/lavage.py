"""KindSpec row: the Lavage Colonnade, a stub until WP-D3.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="lavage", name="Lavage Colonnade", label="Lavage Colonnade", noun="the lavage colonnade",
    describe="A moving floor of black scales under eight ribbed arches: five breathe a warm, dry antiseptic vapour, "
             "three breathe warm air. Four walk through at a time, just as they are, and come out clean.",
    alien=("Sseithl-Rau", "the cleansing walk"), gen=(2,), tier="B", module="dev_lavage", hooks=(),
    deck=(1,), hall=("lavage_lane", "shelf_s"),
    block={"id": 490, "label": "Lavage Colonnade", "shape": "carpet", "rgb": (36, 44, 42), "light": 4},
    slots=4, holds=True, capacity=False, pose="lavage", crowned=False, care=False, free_label="Slip her loop",
    draw=0.004, idle=0.0, shed=2,
    # the floor; its vapour and its air are dry, and it draws no water
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.01,
    mult=(), tray={},
    st={"d": 0.1, "v": 0.02, "vap": 0.25, "ht": 0.25, "jam": 0, "n": 0},
    body={"posture": "walking"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
