"""KindSpec row: the Transport Rack Berth (sentient/hollow/kindspec.py; v1 values from dev_basic.Berth, dev_berth and the
v1 tables of cantor and devices; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="berth", name="Transport Rack Berth", label="Transport Rack - stasis berth", noun="the stasis pod",
    describe="A coffin pod of ribbed resin under a fogged green lid: the hive's store. Nothing in it ages, heals or wears.",
    alien=None, gen=(1, 2), tier="old", module="dev_berth", hooks=(),
    deck=(1,), hall=("racks",),
    block={"id": 472, "label": "Transport Rack Berth", "shape": "carpet", "rgb": (40, 70, 56), "light": 4},
    slots=1, holds=True, capacity=True, pose="berth", crowned=False,
    # the vital floor's last resort (devices.RECOVERY's second): stasis stops her clock - any vital (v1); in a v2 hive not
    # for air (economy_minds.md 8.2: a cradle, else set down in fresh air)
    recovery={"treats": ("blood", "water", "food", "air", "cold", "heat", "plasma", "hb", "plt"), "prio": 3, "rates": {}},
    care=True, passage=False, free_label="Open the pod", free_s=3.0, med_drift=True,
    draw=0.01, idle=0.0, needs_power=True, shed=5,
    makes={}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"on": 0, "fog": 0.05},
    session={"kind": "hold"},
    # cantor._stock's berth branch: now and then (a roll of 0.15, drawn once) a stored woman is taken out for work - the
    # unread to the Memory Loom, the read where the doctrine wants her (else a frame)
    exit=[([["idx.read", "is", False], ["roll", "<", 0.15]], ("memory",), "needed"),
          ([["idx.read", "is", True], ["roll", "<", 0.15]], ("@wants", "frame"), "needed")],
    entry=None, fit={},
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.3), ("r_forearm", "pressure", 0.3), ("l_shin", "pressure", 0.25),
                      ("r_shin", "pressure", 0.25), ("head", "pressure", 0.2)),
          "stasis": True, "conscious_floor": 0.0, "posture": "lying"},
    chores=[],
    verbs={"wake": "release", "free": "release", "drain": "sabotage", "restart": "hive"},
    effects={"drain": "stop"},
    harsh={"on": "up"},
    mind={"modes": ("struggle", "panic", "muffled", "plead", "endure", "watch", "dream", "despair", "wake"),
          "hm": {"muffled": "call", "wake": "panic"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "berth", "persona": "berth",
          "lines": ("enter", "struggle", "panic", "muffled", "plead", "endure", "watch", "dream", "despair", "wake")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "recovery": {"treats": ("blood", "water", "food", "cold", "heat", "plasma", "hb", "plt"), "prio": 3, "rates": {}},
        # the pod drained (CONTROLS 4.4.1 `drain`): a Wright recharges it (integration 2.3)
        "chores": [{"job": "restart", "caste": ("wright",),
                    "when": [["dev.st.on", "==", False], ["dev.proc.stopped", "is", True], ["hive.band", "<=", 1]],
                    "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
                    "ttl": 60.0}],
    },
)
