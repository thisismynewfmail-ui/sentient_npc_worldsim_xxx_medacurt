"""KindSpec row: the Mending Arbour, a stub until WP-D2.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="arbour", name="Mending Arbour", label="Mending Arbour", noun="the mending arbour",
    describe="An arbour grown from a ribcage over a sloped board. Its jointed fingers of bone set a broken limb, close "
             "a splint of amber resin round it and dress wounds in clot-silk, while a captive with healing hands "
             "stands by to help.",
    alien=("Thovaul-Ulm", "the knitting lattice"), gen=(2,), tier="A", module="dev_arbour", hooks=(),
    deck=(2,), hall=("recovery",),
    block={"id": 581, "label": "Mending Arbour", "shape": "carpet", "rgb": (200, 170, 110), "light": 5},
    slots=2, holds=True, capacity=False, pose=("arbour", "healer"), crowned=False, care=True,
    free_label="Open the cage",
    draw=0.005, idle=0.0, shed=5,
    # medicine learned with a healer at the board; geodes a fracture, clot-silk a dressing, ichor a cast, medicine an
    # injury
    makes={"medicine": 0.02},
    eats={"geodes": 1.0, "clotsilk": 1.0, "ichor": 10.0, "medicine": 1.0}, stores={}, heat=0.01,
    mult=("hands",), tray={"medicine": 2, "clotsilk": 4},
    st={"lim": 0, "knit": 0.05, "cg": 0.25, "fing": 0.25, "clue": 0},
    body={"posture": "lying"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
