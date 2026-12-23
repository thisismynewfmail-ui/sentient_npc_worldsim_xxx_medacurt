"""KindSpec row: the Murmur Conduit, a stub until WP-D5.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="murmur", name="Murmur Conduit", label="Murmur Conduit", noun="the murmur conduit",
    describe="A narrow alcove with a cowl of ribbed membrane, open at the face, and a horn of bone before her mouth. "
             "The words she speaks into it run through veins in the walls to quiet the halls - the hive's script, or "
             "whatever she slips into it.",
    alien=("Arehhl-Iru", "the soft throat"), gen=(2,), tier="C", module="dev_murmur", hooks=(),
    deck=(2,), hall=("choir_crown",),
    block={"id": 506, "label": "Murmur Conduit", "shape": "stool", "rgb": (150, 120, 130), "light": 3},
    slots=1, holds=True, capacity=True, pose="murmur", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.005, idle=0.0, shed=1,
    # each deck its veins reach
    makes={"calm": 0.4}, eats={}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"ph": 0, "hope": 0.25, "cut": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=False, distressing=True,
)
