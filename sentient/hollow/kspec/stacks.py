"""KindSpec row: the Ossuary Stacks, a stub until its package d7-stacks (sentient/hollow/kindspec.py; what it is, where
it stands and what it makes and uses from the design of the factory's transport, sections 5, 6 and 9).  Plain data."""

ROW = dict(
    key="stacks", name="Ossuary Stacks", label="Ossuary Stacks", noun="the ossuary stacks",
    describe="A wall of bays built out of ribcages laid open, every rib a shelf. A stacker climbs it and lays up "
             "plates, silk, stone and salt; and in the low bays, each under its tag, lie the bags, letters and "
             "instruments of the people who were taken. The hive keeps a list of whose. The list is always right.",
    alien=("Azoureth-Oss", "the wall that keeps"), gen=(2,), tier="B", module="dev_stacks", hooks=(),
    deck=(3,), hall=("yard",),
    block={"id": 996, "label": "Ossuary Stacks", "shape": "cube", "rgb": (178, 166, 138), "light": 3},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.002, needs_power=False, shed=2,
    # the stacker needs torque 0.3; what lies in the bays needs nothing
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"full": 0.05, "cx": 0.05, "cy": 0.05, "own": 0, "out": 0, "q": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
