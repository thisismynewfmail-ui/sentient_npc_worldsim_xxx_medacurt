"""KindSpec row: the Throatway Station (WP-D1.6) - a dock on the tracheae that join the hive's decks.  An opaque ribbed
car stands in its cradle with its tail in the iris; a captive sits upright in it and is swallowed to another deck.

Where the numbers come from: ECONOMY's trip (0.02 pneuma and 0.001 sap a trip, a plate worn in 40 trips: `eats` is A
TRIP's price, taken at the launch - dev_throatway._launch -, and the plate, a thing of the bank, is 0 by the hour), economy_minds 4 (touches, modes, events), plan 2.4
F3 (the far Keeper, the 60 s), CONTROLS 4.3.9 (the verbs).  Plain data."""

ROW = dict(
    key="throatway", name="Throatway Station", label="Throatway Station", noun="the throatway capsule",
    describe="A blunt, ribbed car of black chitin with its tail in an iris of bone. One sits upright inside, knees up; the "
             "hatch slides shut, the tube swallows, and she is on another deck. It goes only when somebody waits at the "
             "far end, and when the pressure fails it stops at the nearest station and opens by itself.",
    alien=("Kheissa-Tesh", "the swallowing ways"), gen=(2,), tier="A", module="dev_throatway", hooks=(),
    deck=(0, 1, 2, 3),
    hall=("courtyard", "intake", "hub", "bell_well", "landing_d2", "recovery", "sanguine", "landing_d3", "coil_hall"),
    block={"id": 593, "label": "Throatway Station", "shape": "carpet", "rgb": (196, 132, 44), "light": 5},
    slots=1, holds=True, capacity=False, pose="throatway", crowned=False, recovery=None, care=False,
    passage=True,                                      # (a way through: it takes a failing woman too - to the recovery hall)
    free_label="Open the hatch", free_s=2.0, med_drift=False,
    draw=0.0, idle=0.002, needs_power=True, shed=4,
    makes={}, eats={"pneuma": 0.02, "sap": 0.001, "plates": 0.0}, stores={}, heat=0.0, mult=(), tray={},
    # dock 0 empty, 1 closed, 2 open; ir how far the iris stands open; pn the pressure; who 0 nobody, 1 a captive, 2 goods; hat how far the hatch
    # stands open; jam the iris is jammed
    st={"dock": 0, "ir": 0.25, "pn": 0.1, "lock": 0, "bleed": 0, "who": 0, "clue": 0, "hat": 0.1, "jam": 0},
    session={"kind": "transit", "cap_h": 3.0, "min_h": 0.0},
    entry=None, exit=[], fit={},
    # moved by the launch and the docking only, never by the hour; the cap is the kind's own
    med={"body.nausea": {"in": 0.0, "cap": 0.35}},
    stops=[[["body.nausea", ">", 0.5]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.0, "temp_band": (35.9, 37.7),
          "touches": (("back", "pressure", 0.1), ("l_shin", "pressure", 0.1), ("r_shin", "pressure", 0.1)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[
        {"job": "meet", "caste": ("keeper",), "when": [["dev.proc.due_meet", "==", 1]], "w": 1.2, "dur": 1.6,
         "anim": "work", "needs": {}, "fn": "meet", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "free_capsule", "caste": ("wright",), "when": [["dev.proc.due_free_capsule", "==", 1]], "w": 1.0,
         "dur": 6.0, "anim": "work", "needs": {}, "fn": "free_capsule", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.proc.due_unjam", "==", 1]], "w": 1.6, "dur": 5.0, "anim": "work",
         "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "goods", "caste": ("drone",), "when": [["dev.proc.due_goods", "==", 1]], "w": 0.6,
         "dur": 30.0, "anim": "carry", "needs": {}, "fn": "goods", "unseen_h": 1.0, "claim": "dev", "ttl": 90.0},
        {"job": "restart", "caste": ("wright",), "when": [["dev.proc.due_restart", "==", 1]], "w": 1.4, "dur": 4.0, "anim": "work",
         "needs": {}, "fn": "restart", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"free": "release", "equalise": "release", "reroute": "release", "vent": "sabotage", "wheels": "sabotage",
           "goods": "loot", "air": "care", "speak": "care", "tap": "care", "unjam": "hive", "restart": "hive",
           # (what the panel engine gives every table)
           "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"vent": "line_zero:pneuma:0", "wheels": "lockout:2", "goods": "take:hoard",
             "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up"},
    mind={
        "modes": ("curl", "count", "wedge", "call", "panic", "despair"),
        "hm": {"curl": "endure", "count": "listen", "wedge": "resist", "panic": "claustro"},
        "spec": {"curl": (0.0, 0.15, 0.3, (14.0, 24.0), "down", None),
                 "count": (0.0, 0.05, 0.9, (12.0, 20.0), "up", None),
                 "wedge": (0.45, 0.0, 1.0, (9.0, 15.0), "up", None)},
        "class": {"wedge": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "hatch": ("curl", 3.0, "%s.hatch", [("fear", 0.1, "the hatch slid shut on me")], None),
            "swallow": (None, 0.0, "%s.swallow", [("fear", 0.12, "the wall took a breath and swallowed me")],
                        ("The tube swallowed the car with me in it and I felt the floors go by in the dark", -0.6, 0.6)),
            "dock": (None, 0.0, "%s.dock", [("surprise", 0.2, "it stopped as softly as a boat")], None),
            "coast": ("watch", 6.0, "%s.coast", [("surprise", 0.3, "the push went out of it"),
                                                 ("hope", 0.1, "it is not as strong as it sounds")],
                      ("The breath went out of the tube and the car rolled to a stop and opened by itself", 0.2, 0.55)),
            "open": ("watch", 5.0, "%s.open", [("surprise", 0.2, "the hatch opened and nobody was there")], None),
            "air": (None, 0.0, "%s.air", [("contentment", 0.05, "cold clean air on my face")], None),
        },
        "will": {"count": "count", "wedge": "wedge"},
        "reads": {"wedge": "how fast the hatch closes x (1 - 0.8 wedge)",
                  "count": "the seconds of the ride she has counted: her chance to learn the way (0.08 a trip at a full count), and "
                           "up to half the time to gather herself once it opens"},
        "readers": {"wedge": "Throatway.wedge", "count": "Throatway.tick"},
        "bg": {"wedge": 0.0, "count": 0.0},
        "context": (), "words": {"watch": "watching the hatch"},
        "pains": "throatway", "persona": "throatway",
        "lines": ("enter", "curl", "count", "wedge", "call", "panic", "despair", "hatch", "swallow", "dock", "coast", "open",
                  "air"),
    },
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    live=True, distressing=True,
)
