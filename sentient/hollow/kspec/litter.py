"""KindSpec row: the Litter, a stub until its package d7-litter (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 7 and 9).  Plain data."""

ROW = dict(
    key="litter", name="Litter", label="Litter", noun="the litter",
    describe="A low step under a hatch, and the frame that stops there: open ribs of bone, a footboard, a back brace, a "
             "padded bar. A woman who is moved between two halls stands in it, awake, her hands where others have worn "
             "the ribs smooth, and is carried at walking pace over the heads of the rest to the next step.",
    alien=("Kheirael-Nai", "the carried, standing"), gen=(2,), tier="B", module="dev_litter", hooks=(),
    deck=(1, 2, 3),
    hall=("vault_hall", "flight_works", "intake", "hub", "shelf_n", "shelf_s", "throat_d2", "recovery", "throat_d3",
          "yard"),
    block={"id": 1001, "label": "Litter", "shape": "carpet", "rgb": (164, 150, 126), "light": 5},
    slots=1, holds=True, capacity=False, pose="litter", crowned=False, care=False, free_label="Lower the litter",
    draw=0.0, idle=0.001, needs_power=False, shed=5,
    # its own lamp; the way carries it
    makes={}, eats={}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"dock": 0, "bar": 0, "low": 0.1, "lamp": 0.25},
    session={"kind": "transit"},
    body={"posture": "standing"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
