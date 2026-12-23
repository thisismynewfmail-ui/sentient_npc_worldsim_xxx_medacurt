"""KindSpec row: the Reckoning Lattice, a stub until WP-D6.1 (sentient/hollow/kindspec.py; identity, place and block
from integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md
R2 and integration.md 2.3).  Plain data."""

ROW = dict(
    key="lattice", name="Reckoning Lattice", label="Reckoning Lattice", noun="the reckoning lattice",
    describe="Six tall thrones of bone in a ring, filaments fine as frost resting on the hair. Between them a sphere "
             "of glyphs turns through the hive's sums: which road is empty at dusk, how thin a town's watch is.",
    alien=("Kaeyrek-Tesh", "the ring that counts"), gen=(2,), tier="C", module="dev_lattice", hooks=(),
    deck=(2,), hall=("cognition_vault",),
    block={"id": 505, "label": "Reckoning Lattice", "shape": "chair", "rgb": (190, 184, 164), "light": 6},
    slots=6, holds=True, capacity=True, pose="lattice", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.005, idle=0.005, shed=1,
    # a mind in the ring; the towns and roads the hive knows are read, never used up
    makes={"reckon": 0.05}, eats={"known": 0.0, "known_places": 0.0}, stores={}, heat=0.0,
    mult=("rhythm",), tray={},
    st={"sum": 0.05, "cons": 0.05, "cnt": 0, "mind": 0, "pause": 0, "fal": 0, "clue": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
