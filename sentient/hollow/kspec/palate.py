"""KindSpec row: the Palate, a stub until WP-D2.3 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="palate", name="Palate", label="Palate", noun="the palate",
    describe="A seat grown into the wall of the hive's gut. A small bone cup is offered, a spoonful she may refuse, "
             "and her face teaches the hive what people can stomach - in time, what her own home tastes like.",
    alien=("Ulehhssa-Oss", "the tasting fold"), gen=(2,), tier="A", module="dev_palate", hooks=(),
    deck=(3,), hall=("landing_d3",),
    block={"id": 511, "label": "Palate", "shape": "chair", "rgb": (110, 90, 80), "light": 4},
    slots=1, holds=True, capacity=True, pose="palate", crowned=False, care=False, free_label="Open the cuffs",
    draw=0.005, idle=0.0, shed=2,
    # four items digested a game hour; the taster's face teaches gel_q and home
    makes={"gel": 0.16, "salt": 0.03, "gel_q": 0.02, "home": 0.05},
    eats={"food": 4.0, "water": 0.05}, stores={"salt": 6.0, "gel": 10.0}, heat=0.0,
    mult=("heat",), tray={"gel": 4, "salt": 10},
    st={"bt": 0.1, "home": 0, "cup": 0, "gel": 0.1, "sour": 0, "clue": 0},
    body={"posture": "reclined"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
