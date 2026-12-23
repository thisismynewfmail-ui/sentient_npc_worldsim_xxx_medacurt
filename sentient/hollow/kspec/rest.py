"""KindSpec row: the Rest Niche, a fixture (sentient/hollow/kindspec.py; v1 values from dev_basic.Rest and dev_fixtures;
the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="rest", name="Rest Niche", label="Rest Niche", noun="the rest niche",
    describe="A ribbed niche where one of the Hollow stands still and mends.",
    alien=None, gen=(1, 2), tier="old", module="dev_fixtures", hooks=("rest",),
    deck=(0, 1, 2, 3), hall=("quarters", "keepers_hall", "mending_hall", "quarters_d3"),
    block={"id": 483, "label": "Rest Niche", "shape": "carpet", "rgb": (30, 36, 32), "light": 3},
    slots=0, holds=False, capacity=False, pose="rest", crowned=False, care=False,
    draw=0.0, idle=0.0, needs_power=True, shed=None,
    # the Hollow's own mending (x1.6 with ichor in a v2 hive: 10 ml a mend-hour)
    makes={}, eats={"ichor": 10.0}, stores={}, heat=0.01, mult=("heat",), tray={},
    st={},
    chores=[],
    verbs={"foul": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage", "restart": "hive"},
    effects={"foul": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
    v2={
        # a fouled niche (CONTROLS 4.4.13 `foul`): a Drone cleans it (or a Wright: integration 2.3)
        "chores": [{"job": "restart", "caste": ("drone", "wright"),
                    "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "is", True], ["hive.band", "<=", 1]],
                    "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
