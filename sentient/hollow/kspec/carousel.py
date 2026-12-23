"""KindSpec row: the Grading Carousel (plan WP-D3.1; economy_minds.md 3.1 and 7.2, integration.md 2.1-2.3).  A goal session: six
stations, one game hour at the hive's pace.  Its readings are the kind's own event (makes._how), so the settle makes none of it.
Plain data."""

ROW = dict(
    key="carousel", name="Grading Carousel", label="Grading Carousel", noun="the grading carousel",
    describe="A wheel of six ribbed cradle-plates turning in heavy swings past six stations: weight, blood, breath, nerve, bone, band. "
             "What it learns of a woman decides which hall she goes to.",
    alien=("Ithaerek-Varr", "the turning that weighs"), gen=(2,), tier="A", module="dev_carousel", hooks=(),
    deck=(1,), hall=("hub",),
    block={"id": 563, "label": "Grading Carousel", "shape": "cube", "rgb": (40, 46, 42), "light": 6},
    slots=6, holds=True, capacity=False, crowned=False, pose="carousel", recovery=None, care=False, passage=False,
    free_label="Lower her plate", free_s=2.0, med_drift=False,
    # the tile: k the station the first plate stands at (0..5), tq the shaft's torque, act a bit a station at work, mute, pane
    # (the lantern lit), jam, lock, cuf a bit a plate whose cuffs hang open, ban one a woman banded, mag the whole bands on the bander's stack
    st={"k": 0, "tq": 0.1, "act": 0, "mute": 0, "pane": 0, "jam": 0, "lock": 0, "cuf": 0, "ban": 0, "mag": 0},
    draw=0.01, idle=0.0, needs_power=True, shed=2,
    makes={"ledger": 1.0, "grade": 1.0, "census": 1.0, "towndust": 0.0, "reflex": 0.0, "anatomy": 0.0, "_how": "graded"},
    # (no rate: once from each new subject, by the reading itself - dev_carousel.NEWCOMER has the amounts)
    eats={"torque": 0.3}, stores={}, heat=0.0, mult=("rhythm",), tray={"census": 12},
    session={"kind": "pass", "cap_h": 1.0, "min_h": 0.5},
    # (ledger.fin: read on THIS visit - an entry of another day is why she came, not why she goes)
    exit=[([["ledger.fin", "is", True]], ("@wants", "shelfward", "berth"), "graded")],
    entry=[],
    fit={"apt": (("stale.ledger", 1.0),), "hist": ()},
    # the grip bulb: one squeeze a session; the horn holds her breath to 94.6 and lets it go; five pricks in the fingertips
    med={"strain": {"in": 0.01, "cap": 0.6}, "body.spo2": {"in": 0.0}, "body.pain": {"in": 0.0, "cap": 0.2}, "grade": {"in": 0.0}},
    stops=[[["body.spo2", "<=", 94.0]], [["body.unconscious", "is", True]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("l_hand", "pressure", 0.1), ("r_hand", "pressure", 0.1), ("l_forearm", "pressure", 0.15),
                      ("r_forearm", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "standing"},
    chores=[
        {"job": "turn", "caste": ("keeper",), "when": [["hive.line.torque", "<", 0.3], ["dev.occ", ">", 0], ["dev.jam", "is", False],
                                                                ["dev.proc.hand", "!=", True]],
         "w": 0.9, "dur": 6.0, "anim": "work", "needs": {}, "fn": "turn", "unseen_h": None, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "is", True]], "w": 1.6, "dur": 5.0, "anim": "work",
         "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "restart", "caste": ("wright", "keeper"),
         "when": {"any": [[["dev.proc.halt", "is", True]], [["dev.st.lock", "==", 1]]]}, "w": 1.25, "dur": 4.0, "anim": "work",
         "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "service", "caste": ("wright",),
         "when": {"any": [[["dev.p_low", "is", True]], [["dev.st.mute", "==", 1]], [["dev.sab", "is", True]], [["dev.svc_h", ">=", 48.0]]]},
         "w": 0.5, "dur": 6.0, "anim": "work", "needs": {}, "fn": "service", "unseen_h": 4.0, "claim": "dev", "ttl": 60.0},
        {"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.census", ">=", 12]], "w": 0.4, "dur": 3.0,
         "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 6.0, "claim": "dev", "ttl": 60.0}],
    verbs={"free": "release", "lock": "release", "cuffs": "release", "halt": "care", "mute": "care", "cloud": "sabotage",
           "jam": "sabotage", "band": "loot", "restart": "hive", "unjam": "hive", "turn": "hive",
           "dial": "care", "override": "release", "ov_open": "sabotage", "ov_push": "sabotage"},      # (the panel engine's own four)
    effects={"jam": "jam", "cloud": "(step)", "band": "take:hive_band:1", "override": "stop", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "mute": "down", "lock": "down", "jam": "down"},
    mind={
        "modes": ("endure", "panic", "plead", "watch", "falter", "whisper"),
        "hm": {"falter": "resist", "whisper": "talk"},
        # mode: (sg struggle, sa sag, ey eyes, (line gap low, high) clock s, gaze, shout)
        "spec": {"falter": (0.15, 0.25, 0.8, (12.0, 20.0), "down", None),
                 "whisper": (0.0, 0.05, 1.0, (9.0, 15.0), None, None)},
        "class": {"falter": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "weigh": (None, 0.0, "%s.weigh", [("shame", 0.08, "being weighed like a sack of meal")], None),
            "lancet": ("endure", 3.0, "%s.lancet", [("disgust", 0.08, "five glass threads drinking at my fingertips")], None),
            "horn": (None, 0.0, "%s.horn", [("anger", 0.06, "told how to breathe by a bone cup")], None),
            "bell": ("panic", 3.0, "%s.bell", [("fear", 0.2, "the bell behind my head"), ("surprise", 0.4, "the bell behind my head")],
                     ("A bell went off a hand behind my head and it timed how long I shook", -0.5, 0.5)),
            "pane": ("watch", 3.0, "%s.pane", [("curiosity", 0.1, "my own heart, lit on a pane beside me")], None),
            "bander": (None, 0.0, "%s.bander", [("sadness", 0.1, "a bracelet with a light that is meant to be me")],
                     ("They closed a bracelet round my wrist and a vial lit up for me", -0.5, 0.6)),
            "gate": ("watch", 3.0, "%s.gate", [("fear", 0.1, "a gate they chose for me by arithmetic")], None),
            "still": ("watch", 3.0, "%s.still", [("hope", 0.05, "the wheel stood still")], None)},
        "will": {"falter": "falter"},
        "reads": {"falter": "stamina, voice and nerve x (1 - 0.35 falter)"},
        "readers": {"falter": "Carousel._press"},
        "bg": {"falter": 0.15},
        "context": ("grade", "band"),
        "words": {}, "pains": "carousel", "persona": "carousel",
        "lines": ("enter", "endure", "panic", "plead", "watch", "falter", "whisper", "weigh", "lancet", "horn", "bell", "pane",
                  "bander", "gate", "still")},
    social={"adjacent": "ring", "range": 3.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"transport": 1.3}, "gate": None},
    distressing=True, live=True,
)
