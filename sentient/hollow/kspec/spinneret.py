"""KindSpec row: the Clot Spinneret, a stub until WP-D4.2 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="spinneret", name="Clot Spinneret", label="Clot Spinneret", noun="the clot spinneret",
    describe="Two great spindles whirl in a frame of bone, spinning a thread of clot-silk out of her blood; what they "
             "do not need goes back to her. Wrights mend the hive's machines and walls with it.",
    alien=("Thyssa-Kael", "the binding thread"), gen=(2,), tier="A", module="dev_spinneret", hooks=(),
    deck=(2,), hall=("mill_gallery", "sanguine"),
    block={"id": 498, "label": "Clot Spinneret", "shape": "carpet", "rgb": (150, 110, 100), "light": 4},
    slots=1, holds=True, capacity=True, pose="spinneret", crowned=False, care=False, free_label="Release the spars",
    draw=0.01, idle=0.0, shed=3,
    # a bobbin takes 20 ml of ichor
    makes={"clotsilk": 0.667}, eats={"ichor": 13.3}, stores={"clotsilk": 8.0}, heat=0.0,
    mult=("rhythm", "anatomy"), tray={"clotsilk": 6},
    st={"sp": 0.1, "bob": 0.05, "drip": 0.1, "ten": 0.1, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "clue": 0},
    body={"posture": "standing"},
    doctrine={"wants": {"harvest": 1.3}, "gate": None},
    live=False, distressing=True,
)
