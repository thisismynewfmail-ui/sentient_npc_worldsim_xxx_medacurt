"""KindSpec row: the Calling Carillon, a stub until WP-D3.4 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="carillon", name="Calling Carillon", label="Calling Carillon", noun="the calling carillon",
    describe="A peal of bone tubes on a ring of vertebrae, struck from a pinned drum. Each pattern was taught in the "
             "Hush Cradles; those who learned it too well get up and walk where it calls.",
    alien=("Vesirn-Ohm", "the bells that move them"), gen=(2,), tier="B", module="dev_carillon", hooks=(),
    deck=(1,), hall=("bell_well",),
    block={"id": 489, "label": "Calling Carillon", "shape": "cube", "rgb": (190, 180, 160), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.005, shed=2,
    # a grille opened by a call
    makes={}, eats={"sap": 0.002}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"wedge": 0, "muf": 0, "scr": 0, "call": 0, "clue": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
