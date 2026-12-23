"""KindSpec row: the Mind's-Eye Lathe, a stub until WP-D6.4 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="mindseye", name="Mind's-Eye Lathe", label="Mind's-Eye Lathe", noun="the mind's-eye lathe",
    describe="A tall slab of clouded resin where fragments of a machine glow. The Hollow cannot imagine; whiskers "
             "resting at her temples draw what her mind completes, line by line, into plans they will build.",
    alien=("Vesisk-Ithe", "the slate that imagines for us"), gen=(2,), tier="C", module="dev_mindseye", hooks=(),
    deck=(3,), hall=("wright_studio",),
    block={"id": 513, "label": "Mind's-Eye Lathe", "shape": "chair", "rgb": (210, 200, 180), "light": 5},
    slots=1, holds=True, capacity=True, pose="mindseye", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.02, idle=0.0, shed=1,
    # a tool a design
    makes={"designs": 0.15}, eats={"tools": 1.0}, stores={"designs": 3.0}, heat=0.0,
    mult=("rhythm",), tray={"designs": 1},
    st={"des": 0.05, "rest": 0, "smear": 0, "tools": 0, "kind": 0},
    body={"posture": "reclined"},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
