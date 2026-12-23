"""KindSpec row: the Consoler (sentient/hollow/kindspec.py; the hive's values from economy_minds.md R/7.2, integration.md and the
plan's D5.2).  Plain data.

DRAFT, never loaded.  Open: the fear path of the rules ("mind.fear"), an order's `after` is the Cantor's own (_plan_after; the only token is '@wants'), the classes of the
overload's verbs (take them from the compile error), needs_power, med_drift."""

ROW = dict(
    key="consoler", name="Consoler", label="Consoler", noun="the consoler",
    describe="A faceless figure of warm, clouded resin on a bench grown from the wall. It holds an open hand over hers and hums in a voice she "
             "knows, taken by the Echo Cistern: the hive has measured that fear spoils its work.",
    alien=("Nyrehhl-Nai", "the soft one"), gen=(2,), tier="C", module="dev_consoler", hooks=(),
    deck=(1, 2), hall=("hub", "landing_d1", "spoke1_w", "intake", "recovery"),
    block={"id": 492, "label": "Consoler", "shape": "stool", "rgb": (196, 132, 64), "light": 5},
    slots=1, holds=True, capacity=False, pose="consoler", crowned=False, recovery=None,
    care=True, passage=False, free_label="Open the cuff", free_s=1.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=False, shed=1,                       # (power is a factor of the hum: a flicker never puts her out)
    makes={"calm": 0.05}, eats={"voices": 0.0}, stores={}, heat=0.005, mult=(), tray={"voices": 1},
    st={"hum": 0.1, "vc": 0, "hand": 0, "ph": 0},
    session={"kind": "goal", "cap_h": 2.0},
    exit=[([["mind.fear", "<", 0.25]], ("berth",), "calmer")],
    entry=[["mind.fear", ">=", 0.6]], fit={},
    med={"hush": {"in": 0.02, "cap": 0.45}, "calls": {"in": 0.02, "cap": 0.45}},       # (audit D7: both capped)
    stops=[],
    body={"fed": True, "warmth": 1.2, "exertion": 0.03, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "touch", 0.15),),                        # (the cuff over her sleeve at the wrist: the effigy's hand touches nothing)
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[],
    verbs={"plain": "care", "silence": "care", "lift": "care", "speak": "care", "free": "release", "reed": "loot"},
    effects={"reed": "take:voice_reed:1"}, harsh={"hum": "up", "vc": "up", "hand": "up"},
    mind={"modes": ("rigid", "turn", "lean", "weep", "listen"),
          "hm": {"rigid": "endure", "turn": "resist", "lean": "calm", "weep": "despair", "listen": "listen"},
          "events": {"voice": ("listen", 8.0, "voice", (("grief", 0.3, "a voice she knows"),),
                               ("It hummed in the voice of someone I love.", -0.2, 0.7)),
                     "phrase": ("listen", 4.0, "phrase", (), None)},
          "will": {"turn": "turn"}, "reads": {"turn": "its comfort x (1 - 0.5 turn), what it teaches her x (1 - 0.7 turn)"},
          "readers": {"turn": "Consoler.turned"}, "bg": {"turn": 0.2},
          "pains": "consoler", "persona": "consoler", "scores": "scores", "body_text": "body_text",
          "lines": ("enter", "rigid", "turn", "lean", "weep", "listen", "voice", "phrase")},
    social={"adjacent": None, "range": 0.0, "channel": None}, amb={"sight": False, "adds": ()},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=False, distressing=False,
)
