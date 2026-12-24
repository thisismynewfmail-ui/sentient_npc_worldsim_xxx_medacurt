"""KindSpec row: the Shunt, a stub until its package d7-shunt (sentient/hollow/kindspec.py; what it is, where it stands
and what it makes and uses from the design of the factory's transport, sections 3.7, 5, 6 and 9).  Plain data."""

ROW = dict(
    key="shunt", name="Shunt", label="Shunt", noun="the shunt",
    describe="A waist-high post of vertebrae under the rail, fused, no two of them from the same back, its crown a fan "
             "of levers worn bright. It halts its way, slows it, sets the points overhead, and lets a hook down that "
             "brings one rack to the hand. On its face the whole way runs in small, rack by rack.",
    alien=("Eshourn-Tesh", "the hand on the ways"), gen=(2,), tier="B", module="dev_shunt", hooks=(),
    deck=(1, 2, 3),
    hall=("vault_hall", "flight_works", "intake", "hub", "shelf_n", "shelf_s", "racks", "throat_d2", "sanguine",
          "recovery", "warm_gallery", "root_hall", "throat_d3", "loom_hall", "coil_hall", "well_hall", "galley_hall",
          "yard"),
    block={"id": 993, "label": "Shunt", "shape": "cube", "rgb": (186, 176, 150), "light": 5},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.001, needs_power=False, shed=4,
    # its lamps; the lever, the points and the hook are worked by hand
    makes={}, eats={}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"lv": 0, "pt": 0, "hk": 0.1, "v": 0.1, "nx": 0, "wdg": 0},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
