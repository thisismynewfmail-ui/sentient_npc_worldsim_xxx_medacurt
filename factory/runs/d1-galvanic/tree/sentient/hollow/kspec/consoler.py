"""KindSpec row: the Consoler, a stub until WP-D5.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="consoler", name="Consoler", label="Consoler", noun="the consoler",
    describe="A faceless figure of warm, clouded resin on a bench grown from the wall. It lays its hand over hers and "
             "hums in a voice she knows, taken by the Echo Cistern: the hive has measured that fear spoils its work.",
    alien=("Nyrehhl-Nai", "the soft one"), gen=(2,), tier="C", module="dev_consoler", hooks=(),
    deck=(1, 2), hall=("hub", "landing_d1", "spoke1_w", "intake", "recovery"),
    block={"id": 492, "label": "Consoler", "shape": "stool", "rgb": (196, 132, 64), "light": 5},
    slots=1, holds=True, capacity=False, pose="consoler", crowned=False, care=False, free_label="Open the cuff",
    draw=0.005, idle=0.0, shed=1,
    # a voice the Echo Cistern keeps is read, never used up
    makes={"calm": 0.05}, eats={"voices": 0.0}, stores={}, heat=0.005,
    mult=(), tray={"voices": 1},
    st={"hum": 0.1, "vc": 0, "hand": 0, "ph": 0},
    body={"posture": "seated"},
    doctrine={"wants": {"choir": 1.3}, "gate": None},
    live=False, distressing=False,
)
