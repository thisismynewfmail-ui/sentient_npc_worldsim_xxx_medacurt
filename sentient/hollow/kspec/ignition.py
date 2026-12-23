"""KindSpec row: the Spark Gallery, a stub until WP-D5.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="ignition", name="Spark Gallery", label="Spark Gallery", noun="the spark gallery",
    describe="Four pedestals of resin round a spire of bone and glass, a globe at each. A belt hums through the "
             "columns and the charge gathers on whoever stands there; the bolt goes up the spire, never through her, "
             "and lights a harrow-ship's drive.",
    alien=("Azaesh-Kael", "the raised field"), gen=(2,), tier="A", module="dev_ignition", hooks=(),
    deck=(1,), hall=("flight_works",),
    block={"id": 573, "label": "Spark Gallery", "shape": "stool", "rgb": (196, 150, 70), "light": 5},
    slots=4, holds=True, capacity=True, pose="ignition", crowned=False, care=False, free_label="Lift the straps",
    draw=0.01, idle=0.0, shed=2,
    # a woman on a pedestal, times how calm she is; the belt needs torque 0.3
    makes={"charge": 0.125}, eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=("rhythm",), tray={},
    st={"ch": 0.02, "bs": 0.1, "gnd": 0, "slip": 0, "bleed": 0},
    body={"posture": "standing"},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=False, distressing=True,
)
