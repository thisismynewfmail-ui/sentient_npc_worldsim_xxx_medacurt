"""KindSpec row: the Galvanic String (sentient/hollow/kindspec.py; the numbers from economy_minds.md R1-R8 and 2.5.1, integration.md
2.1-2.3).  Plain data.   DRAFT of the first builder: never run through kindspec._K yet."""

_SPENT = {"any": [[["med.strain", ">=", 0.6]], [["body.energy", "<", 0.12]]]}

ROW = dict(
    key="galvanic", name="Galvanic String", label="Galvanic String", noun="the string",
    describe="Eight stools in eight ribbed shells, wired one to the next. Forearms on warm sealed cushions, palms on resin plates: "
             "each woman is a cell, too faint a current to feel, and one empty shell drops the whole string.",
    alien=("Khaessa-Iru", "the strung"), gen=(2,), tier="A", module="dev_galvanic", hooks=("restart", "brine"),
    deck=(3,), hall=("coil_hall",),
    block={"id": 507, "label": "Galvanic String", "shape": "stool", "rgb": (40, 60, 50), "light": 5},
    slots=8, holds=True, capacity=True, pose="galvanic", crowned=False, recovery=None,
    care=False, passage=False, free_label="Unstrap her", free_s=2.0, med_drift=False,
    draw=0.0, idle=0.0, needs_power=False, shed=None,                 # (it makes the power: never shed)
    # a closed cell: .075 x the weakest cell's quality (eco_units); heat and salt water a running string; lumen from surplus only
    makes={"power": 0.075, "heat": 0.05, "lumen": 0.0}, eats={"salt": 0.02, "water": 0.1, "charge": 0.2}, stores={"lumen": 20.0},
    heat=0.0, mult=("rhythm", "grip"), tray={},
    # cur the current 0..1; cells the closed shells, br the bridged ones (8 bits each); open a hand held off a plate, or the switch
    # up; pile its charge; q each cell's quality (a list of eight)
    st={"cur": 0.05, "cells": 0, "br": 0, "open": 0, "pile": 0.1, "q": 0.1},
    session={"kind": "shift"},
    exit=[(_SPENT, ("somnarium",), "spent")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
    fit={"apt": (("med.grade.stamina", 1.0), ("med.tone", 1.0)), "hist": ("spent",)},
    med={"strain": {"in": 0.06, "cap": 0.7}},                         # (a cell shunts itself at 0.7)
    stops=[[["med.strain", ">=", 0.7]]],
    body={"fed": True, "warmth": 1.2, "exertion": 0.15, "temp_band": (36.0, 37.6),
          "touches": (("l_forearm", "pressure", 0.2), ("r_forearm", "pressure", 0.2), ("l_hand", "pressure", 0.15), ("r_hand", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0,
          "posture": "seated on the stool, the forearms forward on the cushions, the palms down"},
    chores=[
        # the switch stands up (halted, or opened by a hand): a Wright throws it, if the deck still has the light for it
        {"job": "restart", "caste": ("wright",), "when": [["dev.st.open", "is", True]], "w": 1.25, "dur": 4.0, "anim": "work",
         "needs": {"charge": 0.2}, "fn": "restart", "unseen_h": 3.0, "claim": "dev", "ttl": 60.0},
        # salt and water into the funnel when the hive's brine runs low (OPEN: a rule on the hive's line, not on dev.*; see design)
        {"job": "brine", "caste": ("wright",), "when": [["dev.p_low", "is", True]], "w": 0.6, "dur": 6.0, "anim": "pour",
         "needs": {"salt": 1, "water": 2}, "fn": "brine", "unseen_h": 3.0, "claim": "hive:brine", "ttl": 60.0},
    ],
    # (compile_controls writes verbs and effects from dev_galvanic.py's table)
    verbs={}, effects={},
    harsh={"cur": "down", "br": "down", "open": "up"},                # (OPEN: a care verb may raise br only if it is not "up")
    mind={
        "modes": ("endure", "share", "slump", "open", "despair", "watch", "whisper", "plead", "hum"),
        "hm": {"share": "endure", "open": "resist", "whisper": "talk"},
        "class": {"open": "resisting", "whisper": "quiet", "hum": "quiet"},
        "scores": "scores",
        "events": {
            "drop": ("watch", 3.0, "drop", [("fear", 0.05, "the light went out of the whole string at once")],
                     ("the light ran out of the string, from my shell to the pile, all in a breath", -0.4, 0.5)),
            "run": (None, 0.0, "run", [("fear", -0.02, "the light runs again")], None),
            "shunt": ("slump", 4.0, "shunt", [("shame", 0.06, "the machine closed her cell and went on without her")],
                      ("the plate went dull under my palms and the light went past me", -0.5, 0.5)),
        },
        "will": {"share": "share", "open": "open"},
        "reads": {"share": "a fifth of the weakest neighbour's strain moves onto her", "open": "while her palms are off the plate no current runs"},
        "bg": {"share": 0.15, "open": 0.03},
        "context": ("strain",), "words": {}, "pains": "galvanic", "persona": "galvanic", "body_text": None,
        "lines": ("enter", "drop", "run", "shunt"),
    },
    social={"adjacent": "string", "range": 2.4, "channel": None},     # (seats exactly 2.0 m apart)
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"labor": 1.0}, "gate": None},
    live=False, distressing=True,
)
