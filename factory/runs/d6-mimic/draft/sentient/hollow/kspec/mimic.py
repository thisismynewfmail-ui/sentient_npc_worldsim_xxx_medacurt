"""KindSpec row: the Mimic Glass (sentient/hollow/kindspec.py; identity, place and block from integration.md 2.1 and
layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2, the words' keys and the will
from economy_minds.md 7.2).  Plain data."""

ROW = dict(
    key="mimic", name="Mimic Glass", label="Mimic Glass", noun="the mimic glass",
    describe="A tall oval of dark glass with a Mask seated behind it. It talks with her in her own town's words while a veil of "
             "fine threads, a hand's breadth from her face, records how a face moves.",
    alien=("Zheisk-Esk", "the glass that learns faces"), gen=(2,), tier="C", module="dev_mimic", hooks=(),
    deck=(1,), hall=("atelier",),
    block={"id": 493, "label": "Mimic Glass", "shape": "stool", "rgb": (40, 60, 58), "light": 4},
    slots=1, holds=True, capacity=True, pose="mimic", crowned=False, recovery=None,
    care=False, passage=False, free_label="Open the cuffs", free_s=2.0, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=1,
    # her town's words are read, never used up
    makes={"mimic": 0.06}, eats={"lexicon": 0.0}, stores={}, heat=0.0, mult=(), tray={"mimic": 1},
    st={"rec": 0.05, "cov": 0, "dim": 0.25, "spoil": 0, "mask": 0, "clue": 0},
    session={"kind": "session", "cap_h": 2.0},
    exit=[([["held_h", ">=", 2.0]], ("shelfward", "cradle"), "recorded")],
    # (a rested woman; "a Mask at the glass" is no clause: the gate is read before a device is chosen, alloc.py 1633, so
    #  dev.st.mask would always read its default there.  The need for `mimic` rises only when a lure is planned.)
    entry=[["med.strain", "<", 0.4]],
    fit={"apt": (("med.grade.mind", 0.6),)},
    med={"energy": {"in": -0.02}}, stops=[],
    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.12), ("r_forearm", "pressure", 0.12)),
          "stasis": False, "conscious_floor": 0.0, "posture": "seated"},
    chores=[{"job": "collect", "caste": ("drone", "wright"), "when": [["dev.tray.mimic", ">=", 1]], "w": 0.9, "dur": 4.0,
             "anim": "work", "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"cover": "care", "wipe": "sabotage", "veil": "release", "free": "release", "catch": "loot",
           "dial": "care", "ov_open": "sabotage", "ov_push": "sabotage"},
    effects={"wipe": "stale:reel", "catch": "take:mimic_reel:1"},
    harsh={"on": "up", "cov": "down", "dim": "down"},
    mind={"modes": ("answer", "blank", "spoil", "watch", "endure"),
          # (never a mode called "talk": captive_mind reads that name as "engaged with the player")
          "hm": {"answer": "speak", "blank": "resist", "spoil": "defiant"},
          "spec": {"answer": (0.0, 0.05, 0.95, (9.0, 15.0), "alien", None),
                   "blank": (0.05, 0.05, 1.0, (18.0, 28.0), "alien", None),
                   "spoil": (0.05, 0.0, 1.0, (10.0, 16.0), "alien", None),
                   "watch": (0.0, 0.05, 1.0, (14.0, 22.0), "alien", None)},
          "class": {"blank": "resisting", "spoil": "resisting"},
          "scores": "scores", "body_text": "body_text",
          "events": {
              "reel": (None, 0.0, "%s.reel", [("disgust", 0.1, "they wear what I gave them")],
                       ("A thing behind a glass learned my face and I watched it practise", -0.45, 0.6)),
              "spoiled": (None, 0.0, "%s.spoiled", [("pride", 0.12, "I taught it wrong and it believed me")],
                          ("I taught their Mask the wrong face, on purpose, and it went away pleased", 0.4, 0.65)),
              "covered": (None, 0.0, "%s.covered", [("fear", -0.12, "the glass is shut and nothing is looking")], None),
              "sat": ("watch", 4.0, "%s.sat", [("fear", 0.08, "it sat down and put my neighbour's smile on")], None),
          },
          "will": {"blank": "blank", "spoil": "spoil"},
          "reads": {"blank": "what the reel learns x (1 - 0.6 blank)", "spoil": "the reel spoiled: that Mask's tell +0.1"},
          "readers": {"blank": "Mimic.work", "spoil": "Mimic.tick"},
          "bg": {"blank": 0.15, "spoil": 0.05},
          "context": ("strain",), "words": {}, "pains": "mimic", "persona": "mimic",
          "lines": ("enter", "answer", "blank", "spoil", "watch", "endure", "reel", "spoiled", "covered", "sat")},
    social={"adjacent": None, "range": 6.0, "channel": None},
    amb={"sight": True, "adds": ()},
    doctrine={"wants": {"archive": 1.3}, "gate": None},
    live=False, distressing=True,
)
