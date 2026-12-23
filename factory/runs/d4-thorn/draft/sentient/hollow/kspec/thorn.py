"""KindSpec row: the Fever Thorn (Iraeth-Nai, "the kindling tree"; docs/hollow-kinds/thorn.md; economy_minds.md R1-R8,
integration.md 2.1-2.3).  Plain data.  Two visits, one tree: a DOSE (six hours, the watch over a small fever) and, on her
peak day, a PRESS (three hours, her plasma drawn through the fronds and given back)."""

ROW = dict(
    key="thorn", name="Fever Thorn", label="Fever Thorn", noun="the fever thorn",
    describe="A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her blood has "
             "learned a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above ground.",
    alien=("Iraeth-Nai", "the kindling tree"), gen=(2,), tier="A", module="dev_thorn",
    hooks=("st0", "on_enter", "tick", "bg", "work", "catch_up", "on_free", "give_back", "emergency", "restart", "session_s",
           "exposure", "vals", "scores", "body_text", "refill", "elute", "do_fan", "do_gall", "do_skip", "do_ret", "do_withdraw"),
    deck=(2,), hall=("warm_gallery",),
    block={"id": 499, "label": "Fever Thorn", "shape": "chair", "rgb": (40, 34, 30), "light": 5},
    slots=1, holds=True, capacity=True, pose="thorn", crowned=False, recovery=None, care=False, passage=False,
    free_label="Unbind her", free_s=2.5, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=3,
    # a fever warms the deck; the press: three doses times her titre over its three hours (dev_thorn.Thorn.eco_units)
    makes={"serum": 1.0, "heat": 0.05}, eats={"towndust": 0.25}, stores={"serum": 6.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"serum": 12},
    st={"tmp": 0.05, "fan": 0.25, "dose": 0, "press": 0, "fr": 0.05, "vi": 0, "bind": 0, "gall": 0.25, "clue": 0},
    session={"kind": "appointment", "cap_h": 6.0},
    exit=[([["med.dose.bar", "==", True]], ("arbour", "berth"), "barred"),
          ([["med.dose.h", "<", 24]], ("shelfward", "berth"), "primed"),       # (just dosed: out to a niche while it works)
          ([["med.dose.h", ">=", 24]], ("orchard", "berth"), "pressed")],
    # a dose (fewer than three in a course, three days apart, blood not already short) or her peak day's press.
    # (the press windows are med.dose.h: 120 +- 12 game hours after a first dose, 72 +- 12 after a booster)
    entry=[["med.dose.bar", "!=", True], ["med.plasma", "<", 0.2], ["med.draw_h", ">=", 24],
           {"any": [[["med.dose.n", "<", 3], ["med.dose.h", ">=", 72]],
                    [["med.dose.n", "==", 1], ["med.dose.h", ">=", 108], ["med.dose.h", "<=", 132]],
                    [["med.dose.n", ">=", 2], ["med.dose.h", ">=", 60], ["med.dose.h", "<=", 84]]]}],
    fit={"apt": (("med.grade.titre", 1.0), ("calm", 0.2)), "hist": ("barred",)},
    med={"plasma": {"in": 0.04, "cap": 0.35}},             # (press visits only; back at the outside rate after)
    stops=[[["med.dose.bar", "==", True]], [["body.consciousness", "<", 0.5]]],
    body={"fed": True, "warmth": 1.0, "exertion": 0.03, "temp_band": (35.9, 38.5),
          "touches": (("l_upper_arm", "prick", 0.3), ("r_upper_arm", "prick", 0.3)),
          "stasis": False, "conscious_floor": 0.0, "posture": "reclined"},
    chores=[
        {"job": "restart", "caste": ("wright",), "when": [["dev.proc.stopped", "==", True], ["dev.broken", "!=", True]], "w": 1.25,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        {"job": "unjam", "caste": ("wright",), "when": [["dev.jam", "==", True]], "w": 1.6, "dur": 5.0, "anim": "work",
         "needs": {}, "fn": "unjam", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        {"job": "refill", "caste": ("wright",), "when": [["dev.proc.charge", "<", 1]], "w": 0.8, "dur": 6.0, "anim": "work",
         "needs": {"towndust": 1}, "fn": "refill", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
        {"job": "elute", "caste": ("wright",), "when": [["dev.proc.ready", ">", 0]], "w": 1.0, "dur": 6.0, "anim": "work",
         "needs": {}, "fn": "elute", "unseen_h": 1.0, "claim": "dev", "ttl": 60.0},
    ],
    verbs={"fan": "care", "gall": "care", "skip": "care", "dial": "care", "latch": "sabotage", "pin": "sabotage", "glyph": "sabotage",
           "drain": "sabotage", "flood": "sabotage", "ret": "release", "withdraw": "release", "free": "release",
           "override": "release", "vials": "loot", "ov_open": "sabotage", "ov_push": "sabotage",
           "restart": "hive", "unjam": "hive", "retune": "hive", "rekey": "hive", "refill": "hive", "unbind": "hive"},
    effects={"glyph": "jam", "drain": "stock_spoil:towndust:2", "flood": "stock_spoil:serum:session", "vials": "take:serum_vial:3",
             "override": "stop", "ov_push": "break"},
    harsh={"tmp": "up", "press": "up", "dose": "up"},
    mind={
        "modes": ("endure", "fever", "plead", "watch", "struggle", "despair"),
        "hm": {"fever": "sag"},
        "spec": {"fever": (0.05, 0.35, 0.4, (10.0, 18.0), "alien", None)},       # (murmuring, half asleep, to someone from home)
        "class": {"struggle": "resisting", "fever": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "dose": ("endure", 3.0, "%s.dose", [("fear", 0.1, "a thorn came down through my sleeve")],
                     ("A black tree put a thorn through my sleeve and a sickness from %(town)s went in with it", -0.45, 0.55)),
            "fever": ("sag", 10.0, "%s.fever", [("discomfort", 0.2, "the fever climbing")], None),
            "press": ("endure", 3.0, "%s.press", [("discomfort", 0.1, "my own blood coming back cold")],
                      ("%(noun)s drew the gold out of my blood and gave me back the rest, cold", -0.4, 0.5)),
            "breaking": (None, 0.0, "%s.breaking", [("contentment", 0.12, "the fever going out")], None),
            "reaction": ("panic", 5.0, "%s.reaction", [("fear", 0.3, "the sickness took hold the wrong way")],
                         ("The tree's sickness turned on me and the branches let go of me at once", -0.6, 0.65)),
        },
        "will": {"struggle": "flinch"}, "reads": {"flinch": "how much of the dose goes in x (1 - 0.5 flinch)"},
        "readers": {"flinch": "Thorn.prick"}, "bg": {"flinch": 0.05},
        "context": ("titre", "plasma"), "words": {"panic": "fighting for breath as the branches let go of her"},
        "pains": "thorn", "persona": "thorn",
        "lines": ("enter", "endure", "fever", "plead", "watch", "struggle", "despair", "dose", "press", "breaking", "reaction")},
    social={"adjacent": None, "range": 9.0, "channel": None},      # (the grove: from one canopy to the next)
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
