"""KindSpec row: the Galley, a stub until WP-D1.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="galley", name="Galley", label="Galley", noun="the galley",
    describe="A hull turned inside out. Crowned rowers pull eight bone oars through gaskets of flesh, and the crank "
             "between them pumps the sap that holds every door and grille in the hive shut.",
    alien=("Kaeirax-Rau", "the rowing dark"), gen=(2,), tier="A", module="dev_galley", hooks=(),
    deck=(3,), hall=("galley_hall",),
    block={"id": 587, "label": "Galley", "shape": "stool", "rgb": (60, 44, 36), "light": 4},
    slots=8, holds=True, capacity=True, pose="galley", crowned=True, care=False, free_label="Slip the loops",
    draw=0.005, idle=0.0, shed=4,
    # a rower; the crown she wears is lent, not used up
    makes={"sap": 0.055, "heat": 0.04}, eats={"crowns": 0.0}, stores={}, heat=0.0,
    mult=("rhythm", "tone", "grip"), tray={},
    st={"sr": 1, "sap": 0.05, "ship": 0, "cpl": 0, "rel": 0.25},
    body={"posture": "working"},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=False, distressing=True,
)
