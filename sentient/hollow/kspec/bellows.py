"""KindSpec row: the Ichor Bellows, a stub until WP-D4.4 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="bellows", name="Ichor Bellows", label="Ichor Bellows", noun="the ichor bellows",
    describe="An open ribbed bed. Dark sleeves over bone hoops press her arms and lower legs in slow waves, over her "
             "clothes; a fine line draws plasma, the hive's ichor is filtered from it, and the rest goes back.",
    alien=("Uloura-Seth", "the breathing sleeves"), gen=(2,), tier="A", module="dev_bellows", hooks=(),
    deck=(2,), hall=("lower_ward", "sanguine"),
    block={"id": 500, "label": "Ichor Bellows", "shape": "carpet", "rgb": (60, 80, 60), "light": 4},
    slots=1, holds=True, capacity=True, pose="bellows", crowned=False, care=False,
    free_label="Open the four limb latches",
    draw=0.005, idle=0.0, shed=3,
    # ml of ichor; the water is what the draw takes, given back at her lips
    makes={"ichor": 35.0, "lumen": 0.23}, eats={"water": 0.04}, stores={"ichor": 300.0}, heat=0.005,
    mult=("rhythm", "perfusion", "anatomy"), tray={"ichor": 6},
    st={"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0},
    body={"posture": "lying"},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
