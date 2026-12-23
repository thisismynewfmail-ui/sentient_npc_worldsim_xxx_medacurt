"""KindSpec row: the Hush Cradle (sentient/hollow/kindspec.py; v1 values from dev_basic.Cradle, dev_cradle and the v1
tables of cantor and devices; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="cradle", name="Hush Cradle", label="Hush Cradle", noun="the hush cradle",
    describe="An open bed of ribbed bone hung on three fleshy cords under a lit canopy; its sweet vapour sedates, and the "
             "drained and the hurt are mended there. Then they go back.",
    alien=None, gen=(1, 2), tier="old", module="dev_cradle", hooks=(),
    deck=(2,), hall=("recovery",),
    block={"id": 477, "label": "Hush Cradle Cord", "shape": "chain", "rgb": (110, 80, 120), "light": 6},
    slots=1, holds=True, capacity=True, pose="cradle", crowned=False,
    # the hive's recovery station: the vital floor's first place for a failing woman (devices.RECOVERY's first), three
    # times the outside rates (dev_cradle.IN_CRADLE, a game day / 24)
    recovery={"treats": ("blood", "water", "food", "air", "cold", "heat", "plasma", "hb", "plt", "strain", "energy",
                         "hoarse", "injury", "bone"),
              "prio": 2,
              "rates": {"plasma": -0.03125, "strain": -0.025, "hoarse": -0.025, "hush": 0.04, "bone": 0.012083}},
    care=True, passage=False, free_label="Cut her down", free_s=3.0, med_drift=True,
    draw=0.005, idle=0.0, needs_power=True, shed=5,
    makes={"resin": 0.02}, eats={}, stores={}, heat=0.004, mult=("perfusion", "hands"), tray={"resin": 4},
    st={"on": 0, "pulse": 0.1},
    session={"kind": "stay"},
    # cantor._stock: recovered (the drained, the leached, the spent and the hoarse mended, and conditioned) - where the
    # doctrine wants her (else a berth).  F-11: a purged cradle waives the hush mark (kindspec.rested)
    exit=[([["med.plasma", "<", 0.12], ["med.bone", ">", 0.85], ["med.strain", "<", 0.2], ["med.hoarse", "<", 0.3],
            ["med.hush", ">=", 0.35]], ("@wants", "berth"), "rested")],
    entry=None, fit={},
    med={"hush": {"in": 0.04, "cap": 1.0}},                           # (dev_cradle.HUSH_UP)
    stops=[],
    body={"fed": True, "warmth": 1.3, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("back", "pressure", 0.2), ("l_upper_arm", "cold", 0.2), ("l_thigh", "pressure", 0.2)),
          "stasis": False, "conscious_floor": 0.0, "posture": "curled"},
    chores=[],
    verbs={"purge": "care", "free": "release", "resin": "loot"},
    effects={"resin": "take:hush_resin:1"},
    harsh={"on": "up"},
    mind={"modes": ("drift", "haze", "calm", "wake_panic", "despair", "doze"),
          "hm": {"wake_panic": "panic"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "cradle", "persona": "cradle",
          "lines": ("enter", "drift", "haze", "calm", "wake_panic", "despair")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=True,
    v2={
        # the condensed resin scraped off into its tray (integration 2.3: a Wright's `scrape`)
        "chores": [{"job": "scrape", "caste": ("wright",), "when": [["dev.tray.resin", ">=", 1]], "w": 0.5, "dur": 4.0,
                    "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    },
)
