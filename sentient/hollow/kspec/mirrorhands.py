"""KindSpec row: the Mirror Hands, a stub until WP-D6.5 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="mirrorhands", name="Mirror Hands", label="Mirror Hands", noun="the mirror hands",
    describe="Two long sleeves of glass lined with fine filaments. A woman good at a trade works it here on nothing, "
             "and every motion of her hands is kept and given to the looms.",
    alien=("Thaesk-Venn", "the kept hands"), gen=(2,), tier="C", module="dev_mirrorhands", hooks=(),
    deck=(3,), hall=("atelier_hands",),
    block={"id": 514, "label": "Mirror Hands", "shape": "stool", "rgb": (50, 60, 70), "light": 4},
    slots=1, holds=True, capacity=True, pose="mirrorhands", crowned=False, care=False, free_label="Free her",
    draw=0.01, idle=0.0, shed=1,
    makes={"hands": 0.25}, eats={}, stores={}, heat=0.0,
    mult=(), tray={"hands": 1},
    st={"sk": 0, "rec": 0.05, "scr": 0, "rest": 0},
    body={"posture": "working"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
