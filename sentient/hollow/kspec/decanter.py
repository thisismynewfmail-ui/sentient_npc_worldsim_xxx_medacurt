"""KindSpec row: the Decanter, a stub until its package d7-decanter (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 5, 6 and 9).  Plain data."""

ROW = dict(
    key="decanter", name="Decanter", label="Decanter", noun="the decanter",
    describe="A wheel of twenty-four flasks turning slowly in a frame of black bone, square-shouldered and ribbed. "
             "Nozzles fill them from the mains with haem, ichor, serum and gel, and a claw presses each stopper home "
             "and hangs the day on its neck. What is bottled does not spoil, and a ward can live on it when its main "
             "fails.",
    alien=("Morauhl-Ulm", "the wheel of stopped glass"), gen=(2,), tier="B", module="dev_decanter", hooks=(),
    deck=(2, 3), hall=("yard", "sanguine", "gut_annex"),
    block={"id": 601, "label": "Decanter", "shape": "cube", "rgb": (84, 104, 82), "light": 5},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.004, needs_power=True, shed=3,
    # its pumps; what it bottles is moved, never used up, and the tray is its wheel of 24 flasks
    makes={}, eats={}, stores={}, heat=0.0,
    mult=(), tray={"haem": 6, "ichor": 6, "serum": 6, "gel": 6},
    st={"a": 0, "lvl": 0.05, "fill": 0, "seal": 0, "vlv": 0, "aside": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
