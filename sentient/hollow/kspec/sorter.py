"""KindSpec row: the Sorting Crown, a stub until its package d7-sorter (sentient/hollow/kindspec.py; what it is, where
it stands and what it makes and uses from the design of the factory's transport, sections 5, 6 and 9).  Plain data."""

ROW = dict(
    key="sorter", name="Sorting Crown", label="Sorting Crown", noun="the sorting crown",
    describe="Thirty arms round a turning crown, bone to the wrist and black wire beyond it, taking the vessels from "
             "the racks that come in and hanging them on the racks that leave. Fifteen pairs, and they still work in "
             "pairs. With the hive's nerve behind them they are never wrong; without, goods go to the wrong hall, and "
             "nobody notices.",
    alien=("Ithaersk-Varr", "the crown that sorts"), gen=(2,), tier="B", module="dev_sorter", hooks=(),
    deck=(3,), hall=("yard",),
    block={"id": 998, "label": "Sorting Crown", "shape": "cube", "rgb": (150, 140, 116), "light": 6},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.004, needs_power=True, shed=2,
    # under nerve 0.3 it sorts wrong, under torque 0.3 it stands
    makes={}, eats={"torque": 0.3, "nerve": 0.3}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"v": 0.05, "act": 0, "n": 0, "err": 0, "care": 0, "mix": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
