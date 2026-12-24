"""KindSpec row: the Packer, a stub until its package d7-packer (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 4, 5, 6 and 9).  Plain data."""

ROW = dict(
    key="packer", name="Packer", label="Packer", noun="the packer",
    describe="A walking rack on six legs, without a head, its ribs closed round a stack of crates. It goes where no "
             "rail does, at the pace of someone tired, and the floor is worn into its road. Its lamp burns on a cell of "
             "its own: when the ways stand still, it still walks.",
    alien=("Zhoukaer-Rau", "the walker under load"), gen=(2,), tier="B", module="dev_packer", hooks=(),
    deck=(3,), hall=("yard",),
    block={"id": 999, "label": "Packer", "shape": "cube", "rgb": (44, 48, 46), "light": 5},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.0, needs_power=False, shed=None,
    # a cell of its own every fifty game hours: it walks when the decks are dark
    makes={}, eats={"lumen": 0.02}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"s": 0.5, "v": 0.1, "ld": 0, "cell": 0.1, "dir": 0, "wait": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
