"""KindSpec row: the Haem Orrery, a stub until WP-D4.1 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="orrery", name="Haem Orrery", label="Haem Orrery", noun="the haem orrery",
    describe="Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, "
             "the rest goes back.",
    alien=("Morauveth-Ulm", "the turning red"), gen=(2,), tier="A", module="dev_orrery", hooks=(),
    deck=(2,), hall=("sanguine",),
    block={"id": 497, "label": "Haem Orrery", "shape": "carpet", "rgb": (46, 70, 56), "light": 5},
    slots=1, holds=True, capacity=True, pose="orrery", crowned=False, care=False, free_label="Open the bands",
    draw=0.02, idle=0.0, shed=3,
    # 1 unit is 100 ml of packed cells
    makes={"haem": 0.58}, eats={"salt": 0.01}, stores={"haem": 6.0}, heat=0.01,
    mult=("rhythm", "perfusion", "calm", "anatomy"), tray={"haem": 3},
    st={"sp": 0.05, "bowl": 0.05, "tilt": 0.1, "cw": 0, "fl": 1},
    body={"posture": "reclined"},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
