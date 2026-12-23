"""KindSpec row: the Memory Loom (sentient/hollow/kindspec.py; v1 values from dev_basic.Memory, dev_memory and the v1
tables of cantor; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data.

The describe and touches are the decided ones, word for word as WP-08 gives them to dev_basic.Memory: decisions.md "The
v1 Memory Loom: no needles and no nosebleed - contact filaments resting on the hair" (errata D-6) and audit D4 - nothing
pierces her and nothing hurts: the halo at pressure 0.1 on her head, her arms along the chair's rests.  Every other
value is today's."""

ROW = dict(
    key="memory", name="Memory Loom", label="Memory Loom", noun="the memory loom",
    describe="A reclined chair of bone under a halo of fine contact filaments resting on her hair: it reads out what she "
             "knows - her town, her roads, her people.",
    alien=None, gen=(1, 2), tier="old", module="dev_memory", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 476, "label": "Memory Loom", "shape": "chair", "rgb": (190, 184, 164), "light": 5},
    slots=1, holds=True, capacity=True, pose="memory", crowned=False, recovery=None,
    care=False, passage=False, free_label="Lift the halo", free_s=2.0, med_drift=False,
    draw=0.03, idle=0.0, needs_power=True, shed=1,
    # a session (READ_H, about a game hour) reads her home town, the places she knows, her people and a face
    makes={"known": 1.0, "known_places": 1.0, "lures": 1.0, "faces": 1.0}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"on": 0, "img": 0},
    # the hive waits half as long again as a reading takes (dev_memory.HOLD_H): her will may draw it out no further - a
    # strong one keeps what is read last (audit F4: what was read by then is all the hive takes)
    session={"kind": "session", "cap_h": 1.5},
    # cantor._stock: read (the index's taken.read, or her record's while she is in the world) - moved on
    exit=[({"any": [[["idx.read", "is", True]], [["taken.read", "is", True]]]}, ("@wants", "berth"), "read")],
    entry=None, fit={},
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          # the halo's filaments resting on her hair (no needle, no pain), her arms along the chair's rests
          "touches": (("head", "pressure", 0.1), ("l_forearm", "pressure", 0.1), ("r_forearm", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    chores=[],
    verbs={"still": "care", "free": "release", "scramble": "sabotage", "dial": "care", "ov_open": "sabotage",
           "ov_push": "sabotage"},
    effects={"scramble": "stale:reading", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={"modes": ("shield", "panic", "plead", "relive", "drift", "despair"),
          "branch": "v1", "pains": "memory", "persona": "memory",
          "will": {"shield": "shield"}, "reads": {"shield": "the reading slowed (x (1 - 0.7 shield))"},
          "readers": {"shield": "Memory.tick"}, "bg": {"shield": 0.25},
          "lines": ("enter", "shield", "panic", "plead", "relive", "drift", "despair", "taken_home", "taken_kin",
                    "taken_map")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=True, distressing=True,
    # (a woman read is never put under the halo a second time: her exit would hold the moment she sat down)
    v2={"entry": [["idx.read", "is", False], ["taken.read", "is", False]]},
)
