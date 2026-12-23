# DRAFT, never imported or validated (first builder, 09:52 UTC). When the stub lands ITS identity fields win (block, label, deck, hall, slots, pose, st keys, tier, module); take from here only what the stub leaves open.
# Block 503 "Mending Arbour", carpet, rgb (200,170,110), light 5. Full source record: docs/factory-build/kit/plan/kinds_all.json key "arbour".
OPEN_FIELDS = dict(
    recovery={"treats": ("injury", "blood"), "prio": 1, "rates": {"bone": 0.02}},          # rates: only what every occupant of the board gets (runner's U2)
    makes={"medicine": 0.02},                                                              # a healer's hour only: answer through eco_units, slot 1
    eats={"geodes": 0.0, "clotsilk": 0.0, "ichor": 0.0, "medicine": 0.0},                  # paid per event: resin chore needs geodes 1 + ichor 10; a dressing 1 clotsilk; draught 1 medicine
    heat=0.01, mult=("hands",), draw=0.005, idle=0.0, shed=5, care=True, capacity=False,
    st={"lim": 0, "knit": 0.05, "cg": 0.25, "fing": 0.25, "clue": 0},                      # steps
    session={"healer_gh": 4.0},                                                            # NOT the validator's shape: {kind, cap_h, min_h, cap_vol}; slot 1 only, through session_s
    chores=(
        {"key": "resin", "job": "resin", "caste": "wright", "when": ["dev.proc.cast", "==", "wait"], "w": 1.2, "dur": 6, "needs": {"geodes": 1, "ichor": 10}, "unseen_h": 1.0},
        {"key": "carry", "job": "carry", "caste": "drone", "when": ["dev.tray.clotsilk", "<", 2], "w": 0.8, "dur": 4, "unseen_h": 1.0},
    ),
)
