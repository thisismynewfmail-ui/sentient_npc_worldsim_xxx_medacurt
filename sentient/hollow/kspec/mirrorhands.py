"""KindSpec row: Mirror Hands (sentient/hollow/kindspec.py; economy_minds.md R1-R8, integration.md 2.1-2.4 row 30, controls.md
4.3.8).  Plain data.

What holds here and why: the sleeves rest over her own sleeves on her hands and forearms and nowhere else (two touches of
pressure, no grip); she tires at 0.03 a working game hour and nothing more is asked of her at 0.4; three game hours is the
longest session.  What the hive gets is one trade's motions (hands[skill], +0.25 a game hour x how true she worked)."""

ROW = dict(
    key="mirrorhands", name="Mirror Hands", label="Mirror Hands", noun="the mirror hands",
    describe="Two long sleeves of glass lined with fine filaments. A woman good at a trade works it here on nothing, and every "
             "motion of her hands is kept and given to the looms.",
    alien=("Thaesk-Venn", "the kept hands"), gen=(2,), tier="C", module="dev_mirrorhands", hooks=("collect", "install"),
    deck=(3,), hall=("atelier_hands",),
    block={"id": 514, "label": "Mirror Hands", "shape": "stool", "rgb": (50, 60, 70), "light": 4},
    slots=1, holds=True, capacity=True, pose="mirrorhands", crowned=False, recovery=None,
    care=False, passage=False, free_label="Free her", free_s=2.0, med_drift=False,
    draw=0.01, idle=0.0, needs_power=True, shed=1,
    makes={"hands": 0.25}, eats={}, stores={}, heat=0.0, mult=(), tray={"hands": 1},
    # sk: whose trade the reel winds (0 weave, 1 carve, 2 knead, 3 stitch, 4 set bone, 5 strings); rec: the reel, 0..1;
    # scr: the winding is scrambled; rest: the sleeves are drawn back and her hands lie still;
    # sp: a finished spool lies in the cradle (it is there whether or not anybody sits here)
    st={"sk": 0, "rec": 0.05, "scr": 0, "rest": 0, "sp": 0},
    session={"kind": "session", "cap_h": 3.0, "min_h": 0.5},
    exit=[([["med.strain", ">=", 0.4]], ("shelfward", "berth"), "spent")],
    entry=[["med.strain", "<", 0.25], ["body.energy", ">", 0.7]],
    fit={"apt": (("skill.trade", 0.6),), "hist": ("spent",)},
    med={"strain": {"in": 0.03, "cap": 0.4}, "body.pain": {"in": 0.0, "cap": 0.35}},      # (her hands ache: 0.05 + 0.3 x strain)
    stops=[[["med.strain", ">=", 0.4]]],
    body={"fed": True, "warmth": 0.9, "exertion": 0.08, "temp_band": (35.9, 37.7),
          "touches": (("l_forearm", "pressure", 0.15), ("r_forearm", "pressure", 0.15)),
          "stasis": False, "conscious_floor": 0.0, "posture": "working"},
    chores=[
        # a finished spool is cranked into the looms (or whatever its trade serves): from then on they work to her hand
        {"job": "install", "caste": ("wright",), "when": [["dev.proc.fresh", "is", True], ["dev.tray.hands", ">=", 1]], "w": 0.8,
         "dur": 6.0, "anim": "work", "needs": {}, "fn": "install", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0},
        # and then the spool itself goes to the vaults
        {"job": "collect", "caste": ("drone", "wright"),
         "when": [["dev.tray.hands", ">=", 1], ["dev.proc.fresh", "is", False]], "w": 0.9, "dur": 4.0, "anim": "work",
         "needs": {}, "fn": "collect", "unseen_h": 2.0, "claim": "dev", "ttl": 60.0}],
    verbs={"rest": "care", "warm": "care", "scramble": "sabotage", "sleeves": "release", "free": "release", "spool": "loot",
           "ov_open": "sabotage", "ov_push": "sabotage", "install": "hive", "collect": "hive"},
    effects={"scramble": "stale:hands", "spool": "take:hand_spool:1", "ov_open": "(step)", "ov_push": "break"},
    harsh={"on": "up", "rest": "down"},                      # (a rise of rest is her hands let be)
    mind={
        "modes": ("perform", "spoil", "tire", "watch", "despair"),
        "hm": {"perform": "work", "spoil": "defiant", "tire": "slump"},
        "spec": {"perform": (0.0, 0.1, 0.9, (16.0, 25.0), "down", None),
                 "spoil": (0.08, 0.05, 1.0, (12.0, 19.0), "down", None),
                 "tire": (0.0, 0.55, 0.5, (15.0, 24.0), "down", None)},
        "class": {"spoil": "resisting"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "taken": ("despair", 6.0, "%s.taken", [("sadness", 0.2, "the reel had my own hands on it")],
                      ("They took the craft out of my hands", -0.6, 0.65)),
            "eased": (None, 0.0, "%s.eased", [("contentment", 0.12, "the sleeves drew back and my hands lay in my lap")], None),
            "undone": ("watch", 5.0, "%s.undone", [("surprise", 0.2, "the reel ran backwards"),
                                                   ("contentment", 0.15, "it lost what it had of me")],
                       ("The reel ran backwards and forgot what it had taken from me", 0.5, 0.55)),
        },
        "will": {"spoil": "spoil"},
        "reads": {"spoil": "how true her hands are taken: fidelity x (1 - 0.8 spoil)"},
        "readers": {"spoil": "MirrorHands.tick"}, "bg": {"spoil": 0.05},
        "context": ("strain",),
        "pains": "mirrorhands", "persona": "mirrorhands",
        "lines": ("enter", "perform", "spoil", "tire", "watch", "despair", "taken", "eased", "undone")},
    social={"adjacent": None, "range": 0.0, "channel": None},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=True,
)
