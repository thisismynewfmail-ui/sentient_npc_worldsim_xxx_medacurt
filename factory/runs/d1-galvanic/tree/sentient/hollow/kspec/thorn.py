"""KindSpec row: the Fever Thorn, a stub until WP-D4.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="thorn", name="Fever Thorn", label="Fever Thorn", noun="the fever thorn",
    describe="A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her "
             "blood has learned a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above "
             "ground.",
    alien=("Iraeth-Nai", "the kindling tree"), gen=(2,), tier="A", module="dev_thorn", hooks=(),
    deck=(2,), hall=("warm_gallery",),
    block={"id": 499, "label": "Fever Thorn", "shape": "chair", "rgb": (40, 34, 30), "light": 5},
    slots=1, holds=True, capacity=True, pose="thorn", crowned=False, care=False, free_label="Unbind her",
    draw=0.01, idle=0.0, shed=3,
    # the press: 3 doses times her titre in 3 hours; the fever's heat; town-dust a dose. Air alone fans her
    makes={"serum": 1.0, "heat": 0.05}, eats={"towndust": 0.25}, stores={"serum": 6.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"serum": 12},
    st={"tmp": 0.05, "fan": 0.25, "dose": 0, "press": 0, "fr": 0.05, "vi": 0, "bind": 0, "gall": 0.25, "clue": 0},
    body={"posture": "reclined"},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
