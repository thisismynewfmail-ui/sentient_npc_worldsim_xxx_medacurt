"""KindSpec row: the Husk Press, a stub until its package d7-press (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 6 and 9).  Plain data."""

ROW = dict(
    key="press", name="Husk Press", label="Husk Press", noun="the husk press",
    describe="Two jaws of black bone under a hanging weight, and a die between them. Once a breath the weight comes "
             "down, slowly, and a husk of warm resin is a plate. It keeps time with the Lung, and the floor keeps time "
             "with it. Now and then a plate comes out with the print of a hand in it. It is used like the others.",
    alien=("Vouraek-Seth", "one blow, one breath"), gen=(2,), tier="B", module="dev_press", hooks=(),
    deck=(3,), hall=("loom_hall", "wright_studio"),
    block={"id": 1000, "label": "Husk Press", "shape": "cube", "rgb": (62, 46, 34), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.002, needs_power=False, shed=2,
    # one slow blow a breath of the Lung
    makes={"plates": 0.2}, eats={"resin": 0.3, "torque": 0.3}, stores={}, heat=0.0,
    mult=("rhythm",), tray={"plates": 4},
    st={"ph": 0.05, "pr": 0.1, "n": 0, "die": 0, "hard": 0, "hop": 0.1},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
