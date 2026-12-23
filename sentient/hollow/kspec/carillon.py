"""KindSpec row: the Calling Carillon (selection.md `carillon`; integration.md 2.1-2.4 row 5; economy_minds.md R1-R8, 6.4;
controls.md 4.1.5).  A fixture of the Bell-Well: it holds nobody.  Plain data."""

ROW = dict(
    key="carillon", name="Calling Carillon", label="Calling Carillon", noun="the calling carillon",
    describe="A peal of bone tubes on a ring of vertebrae, struck from a pinned drum. Each pattern was taught in the Hush "
             "Cradles; those who learned it too well get up and walk where it calls.",
    alien=("Vesirn-Ohm", "the bells that move them"), gen=(2,), tier="B", module="dev_carillon", hooks=(),
    deck=(1,), hall=("bell_well",),
    block={"id": 489, "label": "Calling Carillon", "shape": "cube", "rgb": (190, 180, 160), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    # it makes no goods: what it makes is walks without a Keeper; a grille it opens costs the sap line 0.002 (drawn a
    # walk by dev_carillon; the row's rate is the same figure, a grille a game hour, for the settle's plan)
    draw=0.0, idle=0.005, needs_power=True, shed=2,
    makes={}, eats={"sap": 0.002}, stores={}, heat=0.0, mult=(), tray={},
    st={"wedge": 0, "muf": 0, "scr": 0, "call": 0, "still": 0, "clue": 0},
    chores=[
        # the wedge drawn out of the striker's throat (a stop undone: ECO.resume)
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.broken", "is", False]],
         "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        # the tubes tuned: every muffle cut away
        {"job": "tune", "caste": ("wright",), "when": [["dev.st.muf", ">", 0], ["dev.broken", "is", False]],
         "w": 0.7, "dur": 5.0, "anim": "work", "needs": {}, "fn": "tune", "unseen_h": 6.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"spindle": "sabotage", "wedge": "sabotage", "muffle": "sabotage", "pins": "sabotage", "ov_open": "sabotage",
           "ov_push": "sabotage", "restart": "hive", "tune": "hive", "retune": "hive", "rekey": "hive"},
    effects={"spindle": "(step)", "wedge": "stop", "muffle": "-", "pins": "lockout:24", "ov_open": "(step)",
             "ov_push": "break"},
    amb={"sight": False, "adds": ("bell",)},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
