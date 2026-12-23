"""KindSpec row: the Grading Carousel, a stub until WP-D3.1 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="carousel", name="Grading Carousel", label="Grading Carousel", noun="the grading carousel",
    describe="A wheel of six ribbed cradle-plates turning in heavy swings past six stations: weight, blood, breath, "
             "nerve, bone, band. What it learns of a woman decides which hall she goes to.",
    alien=("Ithaerek-Varr", "the turning that weighs"), gen=(2,), tier="A", module="dev_carousel", hooks=(),
    deck=(1,), hall=("hub",),
    block={"id": 563, "label": "Grading Carousel", "shape": "cube", "rgb": (40, 46, 42), "light": 6},
    slots=6, holds=True, capacity=False, pose="carousel", crowned=False, care=False, free_label="Lower her plate",
    draw=0.01, idle=0.0, shed=2,
    # a woman graded: an entry in the ledger, a grade, a band; town-dust a newcomer, reflex and anatomy a new subject.
    # Under torque 0.3 a Keeper turns it at a third of the pace
    makes={"ledger": 1.0, "grade": 1.0, "census": 1.0, "towndust": 0.2, "reflex": 0.04, "anatomy": 0.06},
    eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=("rhythm",), tray={"census": 12},
    st={"k": 0, "tq": 0.1, "act": 0, "mute": 0, "pane": 0, "jam": 0, "lock": 0},
    body={"posture": "standing"},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=False, distressing=True,
)
