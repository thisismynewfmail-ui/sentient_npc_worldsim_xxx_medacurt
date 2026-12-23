"""KindSpec row: the Echo Cistern (sentient/hollow/kindspec.py; the v1 values as dev_echo and the v1 tables of cantor had
them; the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data.

The describe, touches and posture are the decided ones (WP-08): decisions.md "she sits upright on a bone bench ... a
resonator plate rests at the jaw line (never the throat, nothing in or at the mouth)" (errata D-2) and audit A1/E1 - no
kneeling, touches at most head pressure 0.1.  This row is where they live: dev_basic.Echo takes its label, noun,
describe, pose, touches and the rest from it (dev_basic.from_spec, WP-13), and the seated posture is what the held
woman's flags read (kindspec.flags: she sits).  Every other value is v1's."""

ROW = dict(
    key="echo", name="Echo Cistern", label="Echo Cistern", noun="the echo cistern",
    describe="A bell of dark glass over a woman seated upright on a low bone seat; a resonator plate rests at the side of "
             "her jaw: it makes her speak, and keeps her voice.",
    alien=None, gen=(1, 2), tier="old", module="dev_echo", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 481, "label": "Echo Cistern", "shape": "carpet", "rgb": (40, 60, 70), "light": 5},
    slots=1, holds=True, capacity=True, pose="echo", crowned=False, recovery=None,
    care=False, passage=False, free_label="Lift the bell", free_s=2.5, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=1,
    makes={"voices": 1.0}, eats={}, stores={}, heat=0.0, mult=(), tray={},   # (a voice kept a session: VOICE_H)
    st={"on": 0},
    # the hive waits half as long again as a voice takes to learn (dev_echo.HOLD_H): a woman who holds hers back that long
    # keeps it
    session={"kind": "session", "cap_h": 1.5},
    exit=[([["med.voice", "is", True]], ("@wants", "berth"), "voice kept")],
    entry=None, fit={},
    med={}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          # the resonator plate at the side of her jaw - never the throat, nothing at the mouth
          "touches": (("head", "pressure", 0.1),),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[],
    verbs={"free": "release", "reed": "sabotage", "dial": "care", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"reed": "stale:voice", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={"modes": ("speak", "silence", "rage", "despair"),
          "hm": {"rage": "struggle"},  # (captive_mind.SPEC: the hold.m shown)
          "branch": "v1", "pains": "echo", "persona": "echo",
          "will": {"silence": "silence"}, "reads": {"silence": "her voice held back: it learns it more slowly"},
          "readers": {"silence": "Echo.tick"}, "bg": {"silence": 0.25},
          "lines": ("enter", "speak", "silence", "rage", "despair")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=True, distressing=True,
    v2={
        # her voice kept - or she was heard out and none was (dev_echo._heard: a muffled bell, a cracked reed; audit F4:
        # an eased session counts as done) - she is moved on, and nobody is put under the bell a second time for it
        "exit": [([["med.voice", "is", True]], ("@wants", "berth"), "voice kept"),
                 ([{"any": [[["idx.voice", "is", True]], [["taken.voice", "is", True]]]}], ("@wants", "berth"), "heard")],
        "entry": [["med.voice", "is", False], ["idx.voice", "is", False], ["taken.voice", "is", False]],
    },
)
