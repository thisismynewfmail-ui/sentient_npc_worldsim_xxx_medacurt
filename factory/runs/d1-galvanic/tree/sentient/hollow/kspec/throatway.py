"""KindSpec row: the Throatway Station, a stub until WP-D1.6 (sentient/hollow/kindspec.py; identity, place and block
from integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md
R2 and integration.md 2.3).  Plain data."""

ROW = dict(
    key="throatway", name="Throatway Station", label="Throatway Station", noun="the throatway station",
    describe="A station on the tubes that run through every deck. An opaque, ribbed, padded car carries one seated "
             "captive or a crate of goods, swallowed along by a slow bulge of the wall; without pressure it coasts to "
             "the nearest station and opens.",
    alien=("Kheissa-Tesh", "the swallowing ways"), gen=(2,), tier="A", module="dev_throatway", hooks=(),
    deck=(0, 1, 2, 3),
    hall=("courtyard", "intake", "hub", "bell_well", "landing_d2", "recovery", "sanguine", "landing_d3", "coil_hall"),
    block={"id": 515, "label": "Throatway Station", "shape": "carpet", "rgb": (196, 132, 44), "light": 5},
    slots=1, holds=True, capacity=False, pose="throatway", crowned=False, care=False, free_label="Open the hatch",
    draw=0.0, idle=0.002, shed=4,
    # pneuma a trip, sap a dock, a plate every 40 trips
    makes={}, eats={"pneuma": 0.02, "sap": 0.001, "plates": 0.025}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"dock": 0, "ir": 0.25, "pn": 0.1, "lock": 0, "bleed": 0, "who": 0, "clue": 0},
    body={"posture": "seated"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
