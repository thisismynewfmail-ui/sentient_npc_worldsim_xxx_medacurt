"""KindSpec row: the Spark Gallery (sentient/hollow/kindspec.py; economy_minds.md R1-R8, 2.2, 2.5, 5.9; integration.md
2.1-2.4 row 11; controls 4.1.11; the plan's WP-D5.5 with audit E3 and D3).  Plain data."""
# DRAFT, never validated: written before the stubs landed. The stub's identity fields win.

_CHARGE = "hive.line.charge"

ROW = dict(
    key="ignition", name="Spark Gallery", label="Spark Gallery", noun="the spark gallery",
    describe="Four pedestals of resin round a spire of bone and glass, a globe at each. A belt hums through the columns and the "
             "charge gathers on whoever stands there; the bolt goes up the spire, never through her, and lights a harrow-ship's drive.",
    alien=("Azaesh-Kael", "the raised field"), gen=(2,), tier="A", module="dev_ignition",
    hooks=("st0", "on_enter", "tick", "ease", "bg", "work", "catch_up", "on_free", "give_back", "emergency", "restart",
           "unjam", "spark", "session_s", "exposure", "vals", "scores", "body_text", "eco_units", "do_ground", "do_slip",
           "do_chain1", "do_chain2", "do_chain3", "do_chain4"),
    deck=(1,), hall=("flight_works",),
    block={"id": 495, "label": "Spark Gallery", "shape": "stool", "rgb": (196, 150, 70), "light": 5},
    slots=4, holds=True, capacity=True, pose="ignition", crowned=False, recovery=None, care=False, passage=False,
    free_label="Lift the straps", free_s=2.0, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=2,
    # the settle makes the charge; eco_units gives (0.6 + 0.4 calm) x (1 - 0.5 unrest) a woman, 0 for a grounded place
    makes={"charge": 0.125}, eats={"torque": 0.3}, stores={}, heat=0.0, mult=("rhythm",), tray={},
    st={"ch": 0.02, "bs": 0.1, "gnd": 0, "slip": 0, "bleed": 0},
    session={"kind": "session", "cap_h": 4.0},
    exit=[({"any": [[["med.strain", ">=", 0.4]], [["ah.hr130_n", ">=", 2]]]}, ("shelfward", "cradle", "berth"), "spent")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">=", 0.6]],
    fit={"apt": [("med.grade.nerve", 1.0), ("calm", 1.0)], "hist": ("spent",)},
    med={"strain": {"in": 0.02, "cap": 0.4}},
    stops=[[["med.strain", ">=", 0.4]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.12, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "pressure", 0.2), ("r_hand", "pressure", 0.2), ("l_hand", "tingle", 0.05)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "==", True]], "w": 1.6, "dur": 5.0, "anim": "work",
         "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.slip", "==", 1]], "w": 1.25, "dur": 4.0, "anim": "work",
         "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        # OPEN: "a deck failed" is no DSL path I found; the fn must test eco["power"]["failed"] itself and refuse
        {"job": "spark", "caste": ("wright",), "when": [[_CHARGE, ">=", 1.0]], "w": 2.0, "dur": 8.0, "anim": "work",
         "needs": {}, "fn": "spark", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"ground": "care", "free": "release", "slip": "sabotage", "chain1": "sabotage", "chain2": "sabotage",
           "chain3": "sabotage", "chain4": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage",
           "restart": "hive", "unjam": "hive"},
    effects={"slip": "stop", "chain4": "line_zero:charge:0", "ov_push": "break"},
    # `ground` raises st.gnd: _act_kept lets a care verb raise only what is declared "down"
    harsh={"on": "up", "ch": "up", "bs": "up", "gnd": "down", "slip": "down", "bleed": "down"},
    mind={"modes": ("endure", "calm", "fear", "unrest", "watch"),
          "hm": {"fear": "panic", "unrest": "resist"},                  # (calm and watch are documented modes)
          "spec": {"unrest": (0.35, 0.3, 0.8, (9, 16), "around", None)},   # OPEN: gaze words not checked
          "class": {"unrest": "resisting", "fear": "urgent", "calm": "quiet"},
          "scores": "scores",
          "events": {"arc": ("watch", 2.0, "ignition.arc", [("fear", 0.1, "the crack and the light of the spire")], None),
                     "tingle": (None, 0.0, "ignition.tingle", [], None)},
          "will": {"unrest": "unrest"}, "reads": {"unrest": "her charge build x (1 - 0.5 unrest)"},
          "readers": {"unrest": "eco_units"}, "bg": {"unrest": 0.1}, "context": ("strain",),
          "pains": "ignition", "persona": "ignition", "body_text": "body_text",
          "lines": ("enter", "endure", "calm", "fear", "unrest", "watch", "arc", "tingle")},
    social={"adjacent": True, "range": 6.0, "channel": None},             # OPEN: types not checked against kindspec
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=False, distressing=True,
)
