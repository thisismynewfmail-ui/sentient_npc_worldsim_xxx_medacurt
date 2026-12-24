"""KindSpec row: the Vigil Lantern, a stub until WP-D2.6 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="vigil", name="Vigil Lantern", label="Vigil Lantern", noun="the vigil lantern",
    describe="A cylinder of dark green glass at a junction, and a woman standing in it. A net of filaments over her "
             "sleeves turns her into the hall's lamp, and a ring of small lenses above shows the Cantor what she sees.",
    alien=("Ithirn-Esk", "the lamp that sees"), gen=(2,), tier="A", module="dev_vigil", hooks=(),
    deck=(0, 1, 2, 3),
    hall=("courtyard", "vestibule", "spoke1_w", "spoke1_s", "spoke_d2_n", "spoke_d2_e", "spoke_d2_s", "spoke_d2_w",
          "spoke_d3_n", "spoke_d3_e", "spoke_d3_s", "spoke_d3_w"),
    block={"id": 594, "label": "Vigil Lantern", "shape": "carpet", "rgb": (46, 96, 66), "light": 6},
    slots=1, holds=True, capacity=True, pose="vigil", crowned=False, care=False, free_label="Open the glass",
    draw=0.0, idle=0.0, shed=None,
    # her light; the water is her spout's
    makes={"light": 1.0, "seen": 0.1, "lumen": 0.125}, eats={"water": 0.005}, stores={}, heat=0.002,
    mult=(), tray={"lumen": 1},
    st={"lt": 0.5, "fl": 0.1, "rel": 0, "perch": 0, "shade": 0, "hood": 0, "loop": 0, "open": 0, "gd": 0, "clue": 0},
    body={"posture": "standing"},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=True,
)
