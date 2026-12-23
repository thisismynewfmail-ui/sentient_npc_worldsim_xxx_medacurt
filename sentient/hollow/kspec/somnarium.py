"""KindSpec row: the Somnarium (WP-D2.2; economy_minds.md R1-R8 and 7.2, CONTROLS 4.3.6).  Four beds under one canopy of
glass filaments: the labour shifts sleep here, and the hive's one shift clock hangs over them.  Plain data; every rate is
a game hour's (50 clock seconds)."""

ROW = dict(
    key="somnarium", name="Somnarium", label="Somnarium", noun="the somnarium",
    describe="Four beds under a canopy of glass filaments pulsing at the pace of sleep. Workers off their shift lie here "
             "until the clock over the beds calls them.",
    alien=("Morahnn-Ithe", "the shut eye"), gen=(2,), tier="A", module="dev_somnarium", hooks=(),
    deck=(3,), hall=("night_ward",),
    block={"id": 590, "label": "Somnarium", "shape": "carpet", "rgb": (50, 50, 70), "light": 4},
    slots=4, holds=True, capacity=False, pose="somnarium", crowned=False,
    # (energy +0.3 net and stress -0.04 besides: a rates table holds med fields only)
    recovery={"treats": ("strain", "energy"), "prio": 1,
              "rates": {"strain": -0.06, "plasma": -0.010417, "hoarse": -0.008333, "hb": -0.0025, "plt": -0.010417}},
    care=True, passage=False, free_label="Lift the bands", free_s=2.0, med_drift=True,
    draw=0.005, idle=0.0, needs_power=True, shed=5,
    makes={}, eats={}, stores={}, heat=0.004, mult=(), tray={},
    # stage: a digit a bed (0 awake, 1 light, 2 deep, 3 dreaming); dim, warm: how far the canopy is dimmed and warmed;
    # sh: the shift clock's phase, 0..1; wake: a bit a bed (she is being woken, or was); cut: the hive's clock is cut
    st={"stage": 0, "dim": 0.25, "warm": 0.25, "sh": 0.05, "wake": 0, "cut": 0},
    session={"kind": "stay"},
    # rested: back to a holding place - never "@wants" (in a labour hive that names only working kinds, and she would be
    # sent round the beds for want of one).  Out of the world her energy cannot be read (ah.t reads 0 there): the ache
    # nearly gone stands in for it.  (held_h counts from her capture, not from the bed: it cannot say how long she lay.)
    # The other way out, "or the shift change", is the Keeper's `wake` below: he calls her up and leads her off
    exit=[([["med.strain", "<", 0.2],
            {"any": [[["body.energy", ">", 0.85]], [["ah.t", "==", 0.0], ["med.strain", "<", 0.1]]]}],
           ("shelfward", "berth"), "off")],
    # a worker off her shift: she aches, or she is spent
    entry=[{"any": [[["med.strain", ">=", 0.2]], [["body.energy", "<", 0.6]]]}], fit={},
    # (0.3 net of what living costs her; what mends is in recovery.rates: the strain is the bed's, the rest her own drift, med_drift)
    med={"body.energy": {"in": 0.345, "cap": 1.0}},
    stops=[],
    body={"fed": True, "warmth": 1.2, "exertion": 0.0, "temp_band": (35.9, 37.7),
          "touches": (("l_shin", "pressure", 0.05), ("r_shin", "pressure", 0.05),
                      ("l_upper_arm", "pressure", 0.05), ("r_upper_arm", "pressure", 0.05)),
          "stasis": False, "conscious_floor": 0.0, "posture": "lying"},
    chores=[
        # those whose night ends at the coming bell (proc.due: a bit a bed) called up, and led off: the beds are the next
        # shift's.  (A quarter of an hour unseen, so that the row is clear when the bell goes)
        {"job": "wake", "caste": ("keeper",), "when": [["dev.occ", ">", 0], ["dev.proc.due", ">", 0]], "w": 1.1,
         "dur": 4.0, "anim": "work", "needs": {}, "fn": "call_up", "unseen_h": 0.25, "claim": "dev", "ttl": 60.0},
        # the shift clock cut, or the canopy stopped
        {"job": "restart", "caste": ("wright",),
         "when": [{"any": [[["dev.st.on", "==", False]], [["dev.proc.cut", ">", 0]]]}, ["dev.broken", "is", False]],
         "w": 1.25, "dur": 5.0, "anim": "work", "needs": {}, "fn": "restart", "unseen_h": 3.0, "claim": "dev",
         "ttl": 60.0}],
    verbs={"cutclock": "sabotage", "wake": "release", "free": "release", "free_all": "release", "settle": "care",
           "speak": "care", "tap": "care", "hush": "care", "restart": "hive",
           "dial": "care", "override": "release", "retune": "hive"},                      # (the panel engine's own)
    effects={"cutclock": "shift_cut", "override": "stop"},
    harsh={"on": "up"},
    mind={
        "modes": ("sleep", "dream", "wake", "drift", "lie_awake", "whisper"),
        "hm": {"sleep": "doze", "dream": "dream", "wake": "calm", "drift": "drift", "lie_awake": "watch",
               "whisper": "talk"},
        "spec": {"sleep": (0.0, 0.6, 0.0, None, None, None), "dream": (0.0, 0.6, 0.0, None, None, None),
                 "wake": (0.0, 0.3, 0.6, (14.0, 22.0), "up", None), "drift": (0.0, 0.5, 0.35, (18.0, 25.0), None, None),
                 "lie_awake": (0.03, 0.2, 1.0, (14.0, 22.0), "up", None)},
        "class": {"sleep": "quiet", "dream": "quiet"},
        "scores": "scores", "body_text": "body_text",
        "events": {
            "woken": ("wake", 4.0, "%s.woken", [("contentment", 0.06, "I slept, and nobody hurt me for it")], None),
            "shift": ("wake", 4.0, "%s.shift", [("anxiety", 0.12, "the bell that ends my sleep")],
                      ("The bell rang over my bed, and that was all the sleep there was", -0.3, 0.45)),
            "dreaming": ("dream", 6.0, "%s.dream", [("contentment", 0.08, "I was home for a while, asleep")], None),
            "nightmare": ("wake", 6.0, "%s.nightmare", [("fear", 0.18, "I dreamed it all over again")],
                          ("I woke shouting under the glass threads and did not know where I was", -0.45, 0.5)),
            "stirred": ("whisper", 6.0, "%s.stirred", [("affection", 0.08, "she cried out in her sleep, and I know why")],
                        None),
            "phrase": ("wake", 4.0, "%s.phrase", [("trust", 0.1, "a kind voice in the dark")], None)},
        "will": {}, "reads": {}, "readers": {}, "bg": {},
        "context": ("strain",), "words": {}, "pains": "somnarium", "persona": "somnarium",
        "lines": ("enter", "wake", "drift", "lie_awake", "whisper", "dream", "woken", "shift", "nightmare", "stirred",
                  "phrase")},
    # (seats on the row are 2 m apart: the next bed, no further)
    social={"adjacent": "row", "range": 2.6, "channel": None},
    amb={"sight": True, "adds": ("shift",)},
    doctrine={"wants": {}, "gate": None}, live=True, distressing=False,
)
