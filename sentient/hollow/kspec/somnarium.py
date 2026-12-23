"""KindSpec row: the Somnarium, a stub until WP-D2.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="somnarium", name="Somnarium", label="Somnarium", noun="the somnarium",
    describe="Four beds under a canopy of glass filaments pulsing at the pace of sleep. Workers off their shift lie "
             "here and sleep naturally, and are woken gently, on the hive's own clock.",
    alien=("Morahnn-Ithe", "the shut eye"), gen=(2,), tier="A", module="dev_somnarium", hooks=(),
    deck=(3,), hall=("night_ward",),
    block={"id": 512, "label": "Somnarium", "shape": "carpet", "rgb": (50, 50, 70), "light": 4},
    slots=4, holds=True, capacity=False, pose="somnarium", crowned=False, care=True, free_label="Lift the bands",
    draw=0.005, idle=0.0, shed=5,
    makes={}, eats={}, stores={}, heat=0.004,
    mult=(), tray={},
    st={"stage": 0, "dim": 0.25, "warm": 0.25, "sh": 0.05, "wake": 0},
    body={"posture": "lying"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
