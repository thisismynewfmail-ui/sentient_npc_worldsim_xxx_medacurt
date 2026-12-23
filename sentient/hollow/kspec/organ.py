"""KindSpec row: the Choir Organ alcove (sentient/hollow/kindspec.py; v1 values from dev_basic.Organ, dev_organ and the v1
tables of cantor and manager; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="organ", name="Choir Organ alcove", label="Choir Organ - alcove", noun="the choir organ",
    describe="An alcove fused to pipes of bone; a resonator at her throat makes her hum, and her voice carries the hive's "
             "will.",
    alien=None, gen=(1, 2), tier="old", module="dev_organ", hooks=(),
    deck=(2,), hall=("choir_crown",),
    block={"id": 478, "label": "Choir Organ Alcove", "shape": "carpet", "rgb": (190, 180, 160), "light": 6},
    slots=1, holds=True, capacity=True, pose="organ", crowned=False, recovery=None,
    care=False, passage=False, free_label="Unfasten her", free_s=4.0, med_drift=False,
    draw=0.0, idle=0.0, needs_power=True, shed=3,
    # every voice raises the hive's reach target by 0.15 (manager._hive_beat: 0.25 + 0.15 a voice, the Cantor alive)
    makes={"reach": 0.15}, eats={}, stores={}, heat=0.0, mult=("perfusion",), tray={},
    st={"hum": 0.05, "n": 0, "brk": 0.05},
    session={"kind": "session"},                                      # (until the hoarse exit)
    exit=[([["med.hoarse", ">=", 0.85]], ("cradle", "berth"), "voiceless")],
    entry=None,
    fit={"apt": (("med.grade.voice", 1.0), ("calm", 0.2)), "hist": ("voiceless",)},
    med={"hoarse": {"in": 0.06, "cap": 0.85}},                        # (dev_organ.HOARSE_H)
    stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("back", "pressure", 0.5), ("neck", "pressure", 0.45), ("neck", "pain", 0.3)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[],
    verbs={"rest": "care", "water": "care", "free": "release", "crack": "sabotage", "ov_open": "sabotage",
           "ov_push": "sabotage", "restart": "hive", "unjam": "hive"},
    effects={"crack": "jam", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={"modes": ("hum", "break", "weep", "breathless", "endure", "despair", "faint"),
          "hm": {"weep": "hum", "breathless": "sag"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "organ", "persona": "organ",
          "will": {"break": "break"}, "reads": {"break": "the chord breaks (st.brk, a dissonance the halls hear)"},
          "readers": {"break": "Organ.tick"},
          "lines": ("enter", "hum", "break", "weep", "breathless", "endure", "despair")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        "entry": [["med.hoarse", "<", 0.2]],
        # a cracked alcove (CONTROLS 4.4.7 `crack`): a Wright unjams it
        "chores": [{"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0,
                    "anim": "work", "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    },
)
