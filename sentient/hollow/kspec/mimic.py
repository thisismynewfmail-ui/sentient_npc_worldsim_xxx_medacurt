"""KindSpec row: the Mimic Glass, a stub until WP-D6.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="mimic", name="Mimic Glass", label="Mimic Glass", noun="the mimic glass",
    describe="A tall oval of dark glass with a Mask seated behind it. It talks with her in her own town's words while "
             "a veil of filaments, a hand's breadth from her face, records how a living face moves.",
    alien=("Zheisk-Esk", "the glass that learns faces"), gen=(2,), tier="C", module="dev_mimic", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 493, "label": "Mimic Glass", "shape": "stool", "rgb": (40, 60, 58), "light": 4},
    slots=1, holds=True, capacity=True, pose="mimic", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.01, idle=0.0, shed=1,
    # her town's words are read, never used up
    makes={"mimic": 0.06}, eats={"lexicon": 0.0}, stores={}, heat=0.0,
    mult=(), tray={"mimic": 1},
    st={"rec": 0.05, "cov": 0, "dim": 0.25, "spoil": 0, "mask": 0, "clue": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
