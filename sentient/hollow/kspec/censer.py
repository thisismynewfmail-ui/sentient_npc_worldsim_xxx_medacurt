"""KindSpec row: the Lull Censer, a stub until WP-D5.1 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="censer", name="Lull Censer", label="Lull Censer", noun="the lull censer",
    describe="A thurible-organ of chitin and smoked glass on a chain of vertebrae. Its bone tines quiver with the "
             "ward's unrest, and when they quiver hard enough it breathes a pale haze that dulls fear.",
    alien=("Vohra-Iru", "the slow breath"), gen=(2,), tier="A", module="dev_censer", hooks=(),
    deck=(1,), hall=("shelf_s", "shelf_n", "pens_d1"),
    block={"id": 488, "label": "Lull Censer", "shape": "cube", "rgb": (60, 50, 70), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.005, shed=2,
    # while it breathes; a charge of resin is four breaths
    makes={"calm": 0.3}, eats={"resin": 0.25}, stores={"resin": 6.0}, heat=0.0,
    mult=(), tray={"resin": 4},
    st={"dq": 0.1, "hz": 0.25, "ch": 0.1, "cap": 0, "crack": 0, "br": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
