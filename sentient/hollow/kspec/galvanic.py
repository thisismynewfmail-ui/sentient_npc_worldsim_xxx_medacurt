"""KindSpec row: the Galvanic String (sentient/hollow/kindspec.py; economy_minds.md R1-R8 and 2.5.1, controls.md 4.3.1,
integration.md 2.1-2.3).  Plain data.

Rates are a game hour's.  `power` is a closed cell's at quality 1 (panel_math.galvanic_power has the string's rule: the
weakest cell sets the current for all); `salt` and `water` are a running string's, not a woman's; `lumen` is what the
economy charges from surplus (no rate of the String's own) and `charge` what one restart costs."""

ROW = dict(
    key="galvanic", name="Galvanic String", label="Galvanic String", noun="the galvanic string",
    describe="Eight half-shells grown along one black cord. Eight women sit in them, forearms on sealed brine cushions, "
             "and the hive draws its current from the line: it runs as strongly as the most tired of them.",
    alien=("Khaessa-Iru", "the strung"), gen=(2,), tier="A", module="dev_galvanic", hooks=(),
    deck=(3,), hall=("coil_hall",),
    block={"id": 507, "label": "Galvanic String", "shape": "stool", "rgb": (40, 60, 50), "light": 5},
    slots=8, holds=True, capacity=True, pose="galvanic", crowned=False, recovery=None, care=False, passage=False,
    free_label="Unstrap her", free_s=3.0, med_drift=False,
    # ---- the economy
    draw=0.0, idle=0.0, needs_power=False, shed=None,
    makes={"power": 0.075, "lumen": 0.0, "heat": 0.05}, eats={"salt": 0.02, "water": 0.1, "charge": 0.0},
    stores={"lumen": 20.0}, heat=0.0, mult=("rhythm", "grip"), tray={},
    # cur: the current, 0..1 of a perfect string's; cells, br: eight bits (seat 0 the lowest) - closed, bridged; open: the
    # string stands open; pile: its charge; q: each cell's quality
    st={"on": 0, "cur": 0.05, "cells": 0, "br": 0, "open": 0, "pile": 0.1, "q": 0.1},
    # ---- the Cantor
    session={"kind": "shift"},
    exit=[({"any": [[["med.strain", ">=", 0.6]], [["body.energy", "<", 0.12]]]}, ("somnarium",), "spent")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
    fit={"apt": (("med.grade.stamina", 1.0), ("med.tone", 1.0)), "hist": ("spent", "open")},
    med={"strain": {"in": 0.06, "cap": 0.7}, "body.energy": {"in": -0.03}},
    stops=[[["med.strain", ">=", 0.7]]],
    body={"fed": True, "warmth": 1.2, "exertion": 0.15, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.2), ("r_forearm", "pressure", 0.2),
                      ("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    # ---- the hive's hands
    chores=[{"job": "restart", "caste": ("wright",), "when": [["dev.st.on", "==", False], ["dev.broken", "is", False],
                      {"any": [[["hive.line.charge", ">=", 0.2]], [["dev.proc.seeded", "is", True]]]}],
             "w": 1.25, "dur": 4.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
             "ttl": 60.0},
            {"job": "brine", "caste": ("wright",), "when": [["hive.line.brine", "<", 0.5]], "w": 0.6, "dur": 6.0,
             "anim": "work", "needs": {"salt": 1, "water": 2}, "fn": "brine", "unseen_h": 3.0, "claim": "hive:brine",
             "ttl": 60.0}],
    # as the panel's table has them (it writes them again when the module is loaded; here for whoever reads the rows alone)
    verbs={"cover": "care", "lay": "care", "closec": "care", "dial": "care", "lift": "release", "free": "release",
           "override": "release", "open": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage", "tap": "loot",
           "restart": "hive", "brine": "hive", "retune": "hive"},
    effects={"open": "stop", "override": "stop", "ov_open": "(step)", "ov_push": "break", "tap": "take:lumen_cell:1"},
    harsh={"on": "up"},
    # ---- her mind
    mind={"modes": ("endure", "share", "slump", "open", "watch", "panic", "despair"),
          "hm": {"share": "endure", "open": "resist"},
          "spec": {"share": (0.0, 0.2, 1.0, (14.0, 24.0), "down", None),
                   "slump": (0.0, 0.75, 0.45, (20.0, 34.0), "down", None),
                   "open": (0.3, 0.0, 1.0, (10.0, 16.0), "up", None)},
          "class": {"open": "resisting", "share": "quiet", "slump": "quiet"},
          "scores": "scores", "body_text": "body_text",
          "events": {
              "drop": ("watch", 3.0, "%s.drop", [("fear", 0.05, "the light on the cord went out"),
                                                  ("surprise", 0.15, "the whole line fell quiet")],
                       ("The whole string stopped at once and for a while nobody was drawn on", 0.25, 0.5)),
              "run": (None, 0.0, "%s.run", [("sadness", 0.08, "the light came back along the cord")], None),
              "carry": (None, 0.0, "%s.carry", [("affection", 0.12, "the woman beside me took some of the weight"),
                                                 ("hope", 0.08, "somebody here is looking after me")],
                        ("The woman beside me on the string took part of my weight onto herself", 0.6, 0.6)),
              "shunt": ("slump", 8.0, "%s.shunt", [("contentment", 0.06, "it let go of me by itself"),
                                                    ("discomfort", 0.15, "my arms are lead")],
                        ("The machine let go of me because I had nothing left to give it", -0.35, 0.6))},
          "will": {"share": "share", "open": "open"},
          "reads": {"share": "she takes 0.2 share of the weakest neighbour's strain onto her own arms",
                    "open": "the whole string gives nothing while a cell not bridged has open over 0.5"},
          "readers": {"share": "sharer", "open": "opener"},
          "bg": {"share": 0.15, "open": 0.03},
          "context": ("strain", "tone"),
          "words": {"watch": "watching the light run the cord"},
          "pains": "galvanic", "persona": "galvanic",
          "lines": ("enter", "endure", "share", "slump", "open", "watch", "panic", "despair", "drop", "run", "carry",
                    "shunt")},
    social={"adjacent": "string", "range": 2.6, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=True, distressing=True,
)
