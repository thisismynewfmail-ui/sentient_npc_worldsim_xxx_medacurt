"""KindSpec row: the Shelf Ward, a stub until WP-D3.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="shelfward", name="Shelf Ward", label="Shelf Ward", noun="the shelf ward",
    describe="One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black "
             "grille that slides up on sap. Every step taken on the sprung floors winds the springs that hold the "
             "grilles shut.",
    alien=("Azoul-Oss", "the shelving of the stock"), gen=(2,), tier="A", module="dev_shelfward", hooks=(),
    deck=(1,), hall=("shelf_s", "shelf_n"),
    block={"id": 487, "label": "Shelf Ward Tier", "shape": "carpet", "rgb": (40, 34, 32), "light": 3},
    slots=10, holds=True, capacity=True, pose="shelfward", crowned=False, care=False, free_label="Raise the grille",
    draw=0.001, idle=0.0, shed=4,
    # the springs' wind a woman moving; sap a grille lift. Her gel and water are the wards' care draw, not the tier's
    makes={"mainspring": 0.004}, eats={"sap": 0.002}, stores={}, heat=0.002,
    mult=(), tray={},
    st={"g": 0, "w": 0.1, "sp": 0, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": 0},
    body={"posture": "free"},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=False, distressing=False,
)
