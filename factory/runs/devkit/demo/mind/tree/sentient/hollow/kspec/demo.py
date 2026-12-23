"""KindSpec row: the Metronome Stall - the handbook's made-up kind `demo` (never a kind of the game).  Only what the mind
section needs is filled in: the identity a stub must have, and body, mind, social and amb in full.  Plain data."""

ROW = dict(
    key="demo", name="Metronome Stall", label="Metronome Stall",
    noun="the metronome stall",                       # must read after "in", and in "what <noun> does to the women held in it"
    describe="Four women sit side by side, a hand on each of two plates that rise and fall; the hall's belts run to their beat.",
    alien=None, gen=(2,), tier="A", module="dev_demo", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 485, "label": "Metronome Stall", "shape": "cube", "rgb": (52, 48, 44), "light": 4},
    slots=4, holds=True, capacity=True, pose="demo",
    st={"sy": 0.05, "err": 0.05},                     # sy: how true the beat runs (0..1); err: beats knowingly wrong (0..1)
    body={"fed": True, "warmth": 0.9, "exertion": 0.12, "touches": (("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    distressing=True,

    mind={
        # 4-7 modes of her own.  A name of captive_mind.SPEC (endure, whisper, panic, despair) brings its signs with it.
        "modes": ("endure", "press", "falter", "skew", "whisper", "panic", "despair"),
        "hm": {"press": "work", "falter": "resist", "skew": "defiant"},       # own mode -> the documented hold.m the browser gets
        # mode: (sg struggle, sa sag, ey eyes, (line gap low, high) clock s | None, gaze, shout)
        "spec": {"press": (0.0, 0.15, 0.9, (16.0, 25.0), "down", None),
                 "falter": (0.25, 0.1, 1.0, (10.0, 16.0), "up", None),
                 "skew": (0.05, 0.05, 1.0, (12.0, 18.0), "down", None)},
        "class": {"falter": "resisting", "skew": "resisting"},                # [defiant] is NOT resisting unless it is said here
        "scores": "scores", "body_text": "body_text",                         # the names of the Kind's hooks ("feel" needs no name)
        # word: (forced mode | None, clock s, line key | None, [(emotion, -1..1, why)], (memory, valence, importance) | None)
        "events": {
            "chime": ("watch", 4.0, "%s.chime", [("surprise", 0.15, "the chime over the bench")], None),    # watch: event-only
            "cramp": ("sag", 6.0, "%s.cramp", [("discomfort", 0.2, "a cramp from wrist to elbow")], None),    # sag: event-only
            "catch": ("panic", 3.0, "%s.catch", [("fear", 0.2, "the plates stopped dead under my hands")],
                      ("The plates stopped dead under my hands and the machine listened for whoever had pressed false", -0.55, 0.6)),
            "step": (None, 0.0, "%s.step", [("affection", 0.08, "a stranger's hands in step with mine")],
                     ("A stranger sat down beside me and our hands fell into step", 0.45, 0.5)),
            "lull": (None, 0.0, None, [("contentment", 0.05, "the plates lay still a while")], None),        # feelings alone
            "phrase": ("watch", 4.0, "%s.phrase", [("trust", 0.1, "words from outside the walls")], None),    # the player's words
        },
        "will": {"falter": "falter", "skew": "skew"},                         # mode -> the flag it writes into her hold
        "reads": {"falter": "her beats x (1 - 0.5 falter)", "skew": "how true the beat runs x (1 - 0.8 skew)"},
        "readers": {"falter": "Demo.tick", "skew": "Demo.tick"},              # flag -> the function of the module that reads it
        "bg": {"falter": 0.15, "skew": 0.05},                                 # out of the world: the flag's constant
        "context": ("strain", "tone"),                                        # the med fields scores() leans on (documentation)
        "words": {"watch": "watching the lamp over the bench", "sag": "nursing a cramped hand"},     # the event-only modes' words
        "pains": "demo", "persona": "demo",
        "lines": ("enter", "endure", "press", "falter", "skew", "whisper", "panic", "despair",
                  "chime", "cramp", "catch", "step", "phrase"),
    },
    social={"adjacent": "string", "range": 1.6, "channel": None},            # one bench, seats 1.2 m apart: the next seat, no further
    amb={"sight": True, "adds": ()},                                         # women in other devices of the hall see it once
    live=False,
)
