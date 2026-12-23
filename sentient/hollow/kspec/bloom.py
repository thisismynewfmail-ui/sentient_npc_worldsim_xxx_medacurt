"""KindSpec row: the Root Bloom, a stub until WP-D4.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="bloom", name="Root Bloom", label="Root Bloom", noun="the root bloom",
    describe="A trough-bed of bone ribs under five hanging flasks of living glass. The young cells in her blood grow "
             "white coral there, and from three ripe flasks the hive grows itself a new machine.",
    alien=("Oruiranx-Arath", "the root of the hive"), gen=(2,), tier="A", module="dev_bloom", hooks=(),
    deck=(2,), hall=("root_hall", "warm_gallery"),
    block={"id": 501, "label": "Root Bloom", "shape": "carpet", "rgb": (120, 140, 110), "light": 5},
    slots=1, holds=True, capacity=True, pose="bloom", crowned=False, care=False, free_label="Release her",
    draw=0.02, idle=0.0, shed=3,
    # a cycle
    makes={"bloom": 1.0}, eats={"ichor": 60.0}, stores={"bloom": 3.0}, heat=0.02,
    mult=("perfusion", "heat", "anatomy"), tray={"bloom": 3},
    st={"mob": 0.05, "col": 0.05, "fl": 0.1, "sep": 0.1, "chill": 0, "wth": 0},
    body={"posture": "lying"},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
