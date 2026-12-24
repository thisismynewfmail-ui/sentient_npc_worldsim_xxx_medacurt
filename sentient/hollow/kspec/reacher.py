"""KindSpec row: the Reacher, a stub until its package d7-reacher (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 5, 6 and 9).  Plain data."""

ROW = dict(
    key="reacher", name="Reacher", label="Reacher", noun="the reacher",
    describe="A girder of fused ribs riding on rails under the vault, a trolley along it, and a grab on a sinew below. "
             "It takes cassettes off the racks, lays them into the stacks and loads the harrow-ships. One lens watches "
             "what it carries. It has learned how hard it may close, and it flinches back from anyone who stands "
             "beneath.",
    alien=("Khaerak-Venn", "the hand above the hall"), gen=(2,), tier="B", module="dev_reacher", hooks=(),
    deck=(1, 3), hall=("yard", "loom_hall", "flight_works"),
    block={"id": 599, "label": "Reacher", "shape": "cube", "rgb": (58, 66, 62), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.004, needs_power=True, shed=2,
    # the girder and the grab run on torque 0.3 and power
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"gx": 0.05, "gz": 0.05, "gy": 0.05, "grip": 0, "ld": 0, "q": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
