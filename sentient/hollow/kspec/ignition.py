"""KindSpec row: the Spark Gallery (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.3, 3.1).  Plain
data."""

ROW = dict(
    key="ignition", name="Spark Gallery", label="Spark Gallery", noun="the spark gallery",
    describe="Four pedestals of resin round a spire of bone and glass, a globe at each. A belt hums up the column "
             "and the charge gathers on whoever stands there; the bolt goes up the spire, never through her, and lights a "
             "harrow-ship's drive.",
    alien=("Azaesh-Kael", "the raised field"), gen=(2,), tier="A", module="dev_ignition",
    hooks=("restart", "unjam", "spark", "service"),
    deck=(1,), hall=("flight_works",),
    block={"id": 495, "label": "Spark Gallery", "shape": "stool", "rgb": (196, 150, 70), "light": 5},
    slots=4, holds=True, capacity=True, pose="ignition", crowned=False, recovery=None, care=False, passage=False,
    free_label="Lift the straps", free_s=2.0, med_drift=False,
    # ---- the economy: the pile (eco line `charge`; it leaks 0.02 a game hour, a launch spends 0.6, a black start 1.0)
    draw=0.01, idle=0.0, needs_power=True, shed=2,
    makes={"charge": 0.125},                 # a woman a game hour, x (0.6 + 0.4 calm) x (1 - 0.5 unrest): Ignition.eco_units
    eats={"torque": 0.3},                    # (a line read as a threshold: under it the belt drags and gathers nothing)
    stores={}, heat=0.0, mult=("rhythm",), tray={},
    st={"ch": 0.02, "bs": 0.1, "gat": 0, "gnd": 0, "slip": 0, "bleed": 0},
    # ---- the Cantor
    session={"kind": "session", "cap_h": 4.0, "min_h": 1.0},
    entry=[["med.strain", "<", 0.25], ["body.energy", ">=", 0.6]],
    exit=[({"any": [[["med.strain", ">=", 0.4]], [["ah.hot", ">=", 2]]]}, ("shelfward", "berth"), "spent")],
    fit={"apt": (("med.grade.nerve", 1.0), ("calm", 1.0)), "hist": ("spent",)},
    med={"strain": {"in": 0.02, "cap": 0.45}},
    stops=[[["body.hr", ">", 130.0]]],       # a racing heart: her globe gathers nothing, and the spire holds its bolt
    body={"fed": True, "warmth": 0.9, "exertion": 0.12, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "pressure", 0.2), ("r_hand", "pressure", 0.2), ("l_hand", "tingle", 0.05)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    # ---- the hive's hands
    chores=[{"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0, "anim": "work",
             "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "restart", "caste": ("wright",),
             "when": {"any": [[["dev.st.slip", ">=", 1], ["dev.jam", "is", False], ["dev.broken", "is", False]],
                              [["dev.proc.stopped", "is", True], ["dev.jam", "is", False], ["dev.broken", "is", False]]]}, "w": 1.25, "dur": 4.0,
             "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
            {"job": "spark", "caste": ("wright",), "when": [["dev.proc.dark", ">", 0], ["hive.line.charge", ">=", 1.0]],
             "w": 2.0, "dur": 8.0, "anim": "work", "needs": {}, "fn": "spark", "unseen_h": 1.0, "claim": "hive:spark",
             "ttl": 60.0}],
    verbs={"ground": "care", "slip": "sabotage", "chain1": "sabotage", "chain2": "sabotage", "chain3": "sabotage",
           "chain4": "sabotage", "free": "release", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage",
           "restart": "hive", "unjam": "hive", "spark": "hive", "service": "hive"},
    effects={"slip": "stop", "chain1": "(step)", "chain2": "(step)", "chain3": "(step)", "chain4": "line_zero:charge:0",
             "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "gnd": "down"},
    mind={
        "modes": ("endure", "calm", "fear", "unrest", "watch"),
        "hm": {"fear": "panic", "unrest": "resist"},
        # mode: (struggle, sag, eyes, (seconds between its lines), gaze, a call others hear)
        "spec": {"calm": (0.0, 0.05, 0.5, (20.0, 28.0), "down", None),
                 "fear": (0.5, 0.0, 1.0, (7.0, 12.0), "dart", None),
                 "unrest": (0.35, 0.05, 1.0, (10.0, 16.0), "alien", None)},
        "class": {"fear": "urgent", "unrest": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "arc": ("struggle", 2.0, "%s.arc", [("fear", 0.1, "the crack, and the light going up"), ("surprise", 0.15, "the crack, and the light going up")],
                    ("Lightning climbed the spire a few steps from my face, and not one spark of it touched me", -0.45, 0.6)),
            "tingle": (None, 0.0, "%s.tingle", [("anxiety", 0.05, "every hair on my arms standing up")], None),
            "grounded": (None, 0.0, "%s.grounded", [("contentment", 0.15, "the prickle ran out of my hands and was gone")], None),
        },
        "will": {"unrest": "unrest"},
        "reads": {"unrest": "her charge x (1 - 0.5 unrest)"},
        "readers": {"unrest": "Ignition.share"},
        "bg": {"unrest": 0.1},
        "context": ("strain",),
        "words": {"struggle": "starting back from the crack of the arc"},
        "pains": "ignition", "persona": "ignition",
        "lines": ("enter", "endure", "calm", "fear", "unrest", "watch", "arc", "tingle", "grounded"),
    },
    social={"adjacent": "ring", "range": 4.5, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=True, distressing=True,
)
