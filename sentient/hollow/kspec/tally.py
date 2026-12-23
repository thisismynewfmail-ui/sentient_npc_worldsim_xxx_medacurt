"""KindSpec row: the Tally Spindle, a stub until WP-D3.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="tally", name="Tally Spindle", label="Tally Spindle", noun="the tally spindle",
    describe="A tall drum of glass vials on a bone spindle, each the twin of a band on someone's wrist and glowing "
             "with how she fares: green well, amber hungry or cold, red hurt or drained, violet asleep, dim out of "
             "reach.",
    alien=("Nyrouss-Esk", "the count that does not sleep"), gen=(2,), tier="A", module="dev_tally", hooks=(),
    deck=(1,), hall=("tally_room",),
    block={"id": 486, "label": "Tally Spindle", "shape": "cube", "rgb": (70, 90, 80), "light": 7},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.005, shed=2,
    # what the bands tell it
    makes={"census": 1.0}, eats={}, stores={}, heat=0.0,
    mult=(), tray={"census": 12},
    st={"c": 0.05, "sort": 0, "tg": 0, "dimv": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
