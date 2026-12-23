"""KindSpec row: the Drover's Ring, a stub until WP-D3.6 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="drover", name="Drover's Ring", label="Drover's Ring", noun="the drover's ring",
    describe="Six chitin arms swing from a bone hub at the foot of the only shaft of daylight in the hive; a soft cord "
             "runs from each to a wrist. Bodies kept still too long are walked here until their strength comes back.",
    alien=("Zhouveth-Kael", "the round"), gen=(2,), tier="B", module="dev_drover", hooks=(),
    deck=(1,), hall=("paddock",),
    block={"id": 491, "label": "Drover's Ring", "shape": "cube", "rgb": (180, 170, 150), "light": 4},
    slots=6, holds=True, capacity=False, pose="drover", crowned=False, care=False, free_label="Open her cuff",
    draw=0.002, idle=0.0, shed=2,
    # the boom; her tone is her body's own, no resource of the hive
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"a": 0.01, "w": 0.01, "sup": 0, "sat": 0, "jam": 0, "slip": 0},
    body={"posture": "walking"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
