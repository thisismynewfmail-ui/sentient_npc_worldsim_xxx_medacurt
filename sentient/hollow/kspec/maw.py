"""KindSpec row: the Sorting Maw (sentient/hollow/kindspec.py; the v1 values as dev_maw and the v1 tables had them; the
v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data.

The describe and touches are the decided ones (WP-08): decisions.md "The v1 Maw: a removable band, never a burned
mark" (errata D-5, which overrides integration F-13's fading glyph) and audit A2 and D5 - she empties her pockets into its
tray, no feelers on her body, her hands only, at pressure 0.2 or less, and a removable band closes round her left wrist in
every hive, v1 included: nothing marks her skin.  This row is where they live: dev_basic.Maw takes its label, noun,
describe, touches, passage and the rest from it (dev_basic.from_spec, WP-13); dev_maw keeps the arch's phases (search,
scan, band) and the one door that bands a record.  Every other value is v1's."""

ROW = dict(
    key="maw", name="Sorting Maw", label="Sorting Maw", noun="the sorting maw",
    describe="An arch of fused ribs like a jaw: what is in her pockets goes into its tray, a pale light scans her, and a "
             "band of black chitin closes round her left wrist - the hive's tally of her.",
    alien=None, gen=(1, 2), tier="old", module="dev_maw", hooks=("intake", "collect"),
    deck=(0,), hall=("maw",),
    block={"id": 480, "label": "Sorting Maw", "shape": "carpet", "rgb": (200, 190, 170), "light": 5},
    slots=1, holds=True, capacity=False, pose="maw", crowned=False, recovery=None,
    care=False, passage=True, free_label="Pull her out", free_s=1.5, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=2,
    makes={}, eats={}, stores={}, heat=0.0, mult=(), tray={},
    st={"busy": 0},
    session={"kind": "pass"},                                         # (a few real seconds: dev_maw.T_THROUGH)
    exit=[], entry=None, fit={},
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          # her pockets emptied into the tray, the band closed round her left wrist (painless)
          "touches": (("l_hand", "pressure", 0.2), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[],
    verbs={"stay": "care", "free": "release", "back": "loot", "jaw": "sabotage", "ov_open": "sabotage",
           "ov_push": "sabotage", "unjam": "hive"},
    effects={"stay": "-", "back": "take:hoard", "jaw": "jam", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={"modes": ("terror", "struggle"), "branch": "v1", "pains": "maw", "persona": "maw", "lines": ()},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=True,
    v2={
        # (the describe is the same in both generators: the band in every hive)
        # the jaw jammed (CONTROLS 4.4.9 `jaw`): a Wright unjams it; what lay in its crop for an hour goes down to the
        # ossuary (out of sight the arch has it done itself: dev_maw._carry)
        "chores": [{"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0,
                    "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
                   {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.proc.due", "is", True]], "w": 0.7, "dur": 4.0,
                    "anim": "work", "needs": {}, "fn": "collect", "unseen_h": None, "claim": "dev", "ttl": 60.0}],
    },
)
