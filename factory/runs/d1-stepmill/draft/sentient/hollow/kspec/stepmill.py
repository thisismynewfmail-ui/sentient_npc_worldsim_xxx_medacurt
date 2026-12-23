# FIRST DRAFT, NEVER LOADED OR RUN (written Dec 23, first builder). Lay it over the stub; the stub's identity fields win.
# To check: mind.modes/spec/events against captive_mind.load_minds, `needs` of the chores, the U2 budget of body.energy.
"""KindSpec row: the Endless Stair (sentient/hollow/kindspec.py; integration.md 2.1-2.4 row 24, 3.1; economy_minds.md 2.2, 7.2).
Plain data."""

ROW = dict(
    key="stepmill", name="Endless Stair", label="Endless Stair", noun="the endless stair",
    describe="A long drum of paddle-steps in six narrow stalls, climbed by crowned women who hear but cannot see each other. "
             "Its axle is the hive's line shaft: when they stop, every belt in the factory stops.",
    alien=("Voira-Esk", "the climb without end"), gen=(2,), tier="A", module="dev_stepmill", hooks=("unjam", "restart"),
    deck=(3,), hall=("mill_hall",),
    block={"id": 508, "label": "Endless Stair", "shape": "cube", "rgb": (50, 46, 44), "light": 4},
    slots=6, holds=True, capacity=True, pose="stepmill", crowned=True, recovery=None,
    care=False, passage=False, free_label="Open the stall", free_s=2.0, med_drift=False,
    draw=0.005, idle=0.0, needs_power=True, shed=4,
    makes={"torque": 0.15, "heat": 0.04}, eats={"crowns": 0.0}, stores={}, heat=0.0, mult=("rhythm", "tone", "grip"), tray={},
    st={"w": 0.05, "jam": 0, "stall": 0, "n": 0},
    session={"kind": "shift"},
    exit=[({"any": [[["med.strain", ">=", 0.6]], [["body.energy", "<", 0.12]]]}, ("somnarium",), "spent")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
    fit={"apt": (("med.grade.stamina", 1.0), ("med.tone", 1.0)), "hist": ("spent",)},
    med={"strain": {"in": 0.07, "cap": 0.85}, "body.energy": {"in": -0.06, "cap": 0.05}},     # (U2: on top of what living costs)
    stops=[[["body.energy", "<", 0.08]]],                                                     # (her stall stops by itself)
    body={"fed": True, "warmth": 0.9, "exertion": 0.55, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "walking"},
    chores=[{"job": "unjam", "caste": ("wright",), "when": [["dev.st.jam", "is", True]], "w": 1.6, "dur": 5.0, "anim": "work",
             "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
            {"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "is", False], ["dev.proc.stopped", "is", True],
                                                              ["dev.st.jam", "is", False]],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release"}, effects={"jam": "jam"},                                        # (compile_controls fills them)
    harsh={"jam": "down", "w": "up", "stall": "down"},
    mind={"modes": ("climb", "resist", "stumble", "slump", "knock", "despair"),
          "hm": {"climb": "walk", "stumble": "resist", "knock": "talk"},
          "spec": {"climb": (0.1, 0.15, 0.8, (16, 25), None, None),
                   "knock": (0.0, 0.1, 0.9, (12, 24), None, None)},
          "class": {"resisting": ("resist",), "quiet": ("slump",)},
          "events": {"pulse": ("climb", 6.0, "pulse", [("fear", 0.1, "the crown's pulse"), ("anger", 0.06)],
                               ("The crown pulsed and my feet went back to the steps without me.", -0.5, 0.45)),
                     "stumble": ("stumble", 4.0, "stumble", [("fear", 0.05)], None),
                     "collapse": ("slump", 10.0, "slump", [("sadness", 0.06), ("fear", 0.04)],
                                  ("My stall stopped under me. I could hear the others climb on.", -0.35, 0.5)),
                     "answered": ("knock", 8.0, "knock", [("joy", 0.05)],
                                  ("Someone I have never seen knocked back.", 0.35, 0.45))},
          "will": {"resist": "resist"}, "reads": {"resist": "her climbing x (1 - 0.6 resist); a pulse of the crown"},
          "bg": {"resist": 0.15}, "scores": "scores", "feel": "feel", "body_text": "body_text", "line_kind": "stair",
          "lines": ("enter", "climb", "resist", "stumble", "slump", "knock", "despair", "pulse")},
    social={"adjacent": "string", "range": 1.2, "channel": "knock"},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"labor": 1.0}, "gate": None},
    live=False, distressing=True,
)
