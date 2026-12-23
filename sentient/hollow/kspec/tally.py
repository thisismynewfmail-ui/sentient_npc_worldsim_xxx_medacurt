"""KindSpec row: the Tally Spindle, a fixture (sentient/hollow/kindspec.py; plan WP-D3.2, integration.md 2.1-2.4 row 2,
economy_minds.md 2.2 and R6, controls.md 4.1.2, layout.md 4.6).  Plain data; the numbers' reasons are in dev_tally.py."""

ROW = dict(
    key="tally", name="Tally Spindle", label="Tally Spindle", noun="the tally spindle",
    describe="A tall drum of glass vials on a bone spindle, each the twin of a band on someone's wrist and glowing with how "
             "she fares: green well, amber hungry or cold, red hurt or drained, violet asleep, dim out of reach.",
    alien=("Nyrouss-Esk", "the count that does not sleep"), gen=(2,), tier="A", module="dev_tally", hooks=("find",),
    deck=(1,), hall=("tally_room",),
    block={"id": 564, "label": "Tally Spindle", "shape": "cube", "rgb": (70, 90, 80), "light": 7},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.005, needs_power=True, shed=2,
    # the count itself (dev_tally.Tally.work reads the bands: an event, no rate), and the blank bands it buds
    makes={"census": 1.0, "_how": "count"}, eats={}, stores={}, heat=0.0, mult=(), tray={"census": 12},
    # c: the share of each colour [green, amber, red, violet, dim]; sort: re-sorts (a counter); tg: tangled; dimv: vials
    # gone dim (a counter); bd: the blank bands on its hooks (0..12, the model hangs as many)
    st={"c": 0.05, "sort": 0, "tg": 0, "dimv": 0, "bd": 0},
    session=None, mind=None,
    chores=[
        # a Keeper reads the due vials at the lectern and the hive answers them (dev_tally.Tally.read_rounds)
        {"job": "read", "caste": ("keeper",), "when": [["dev.proc.due", ">", 0]], "w": 0.7, "dur": 5.0, "anim": "read",
         "needs": {}, "fn": "read_rounds", "unseen_h": 0.5, "claim": "dev", "ttl": 60.0},
        # the bands budded on the spindle carried off once a handful hangs there
        {"job": "collect", "caste": ("drone",), "when": [["dev.tray.census", ">=", 8]], "w": 0.4, "dur": 4.0, "anim": "work",
         "needs": {}, "fn": "collect", "unseen_h": 6.0, "claim": "dev", "ttl": 60.0},
    ],
    # what its panel table (dev_tally.Tally.controls) compiles to, word for word: the dump reads the row alone
    verbs={"dim": "sabotage", "silence": "sabotage", "tangle": "sabotage", "bands": "loot", "ov_open": "sabotage",
           "ov_push": "sabotage"},
    effects={"tangle": "freeze:census:1", "bands": "take:hive_band:1", "ov_open": "(step)", "ov_push": "break"},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
