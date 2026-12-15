"""KindSpec row: the Sorting Maw (sentient/hollow/kindspec.py; v1 values from dev_basic.Maw, dev_maw and the v1 tables;
the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data.

The describe and touches are the decided ones (audit A2 and D5, integration F-13: she empties her pockets into a tray,
no feelers on her body, hands only at 0.2 or less, never a burn - a painless glyph that fades in a v1 hive, a band in a
v2 hive), which WP-08 gives the module and WP-13 syncs; every other value is today's."""

ROW = dict(
    key="maw", name="Sorting Maw", label="Sorting Maw", noun="the sorting maw",
    describe="An arch of fused ribs like a jaw: she empties her pockets into its tray, it scans her, and a painless glyph "
             "glows on the back of her hand while she is the hive's.",
    alien=None, gen=(1, 2), tier="old", module="dev_maw", hooks=("intake",),
    deck=(0,), hall=("maw",),
    block={"id": 479, "label": "Sorting Maw", "shape": "carpet", "rgb": (200, 190, 170), "light": 5},
    slots=1, holds=True, capacity=False, pose="maw", crowned=False, recovery=None,
    care=False, passage=True, free_label="Pull her out", free_s=1.5, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=2,
    makes={}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"busy": 0},
    session={"kind": "pass"},                                         # (a few real seconds: dev_maw.T_THROUGH)
    exit=[], entry=None, fit={},
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "pressure", 0.2), ("r_hand", "pressure", 0.2)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[],
    verbs={"free": "release"}, effects={}, harsh={"on": "up"},
    mind={"modes": ("terror", "struggle"), "branch": "v1", "pains": "maw", "persona": "maw", "lines": ()},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=True,
    v2={
        "describe": "An arch of fused ribs like a jaw: she empties her pockets into its tray, it scans her, and it closes "
                    "the hive's band round her wrist.",
        # the jaw jammed (CONTROLS 4.4.9 `jaw`): a Wright unjams it
        "chores": [{"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0,
                    "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    },
)
