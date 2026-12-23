"""KindSpec row: the Endless Stair, a stub until WP-D1.4 (sentient/hollow/kindspec.py; identity, place and block from
integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from economy_minds.md R2
and integration.md 2.3).  Plain data."""

ROW = dict(
    key="stepmill", name="Endless Stair", label="Endless Stair", noun="the endless stair",
    describe="A long drum of paddle-steps in six narrow stalls, climbed by crowned women who hear but cannot see each "
             "other. Its axle is the hive's line shaft: when they stop, every belt in the factory stops.",
    alien=("Voira-Esk", "the climb without end"), gen=(2,), tier="A", module="dev_stepmill", hooks=(),
    deck=(3,), hall=("mill_hall",),
    block={"id": 508, "label": "Endless Stair", "shape": "cube", "rgb": (50, 46, 44), "light": 4},
    slots=6, holds=True, capacity=True, pose="stepmill", crowned=True, care=False, free_label="Open the stall",
    draw=0.005, idle=0.0, shed=4,
    # a climber; the crown she wears is lent, not used up
    makes={"torque": 0.15, "heat": 0.04}, eats={"crowns": 0.0}, stores={}, heat=0.0,
    mult=("rhythm", "tone", "grip"), tray={},
    st={"w": 0.05, "jam": 0, "stall": 0, "n": 0},
    body={"posture": "walking"},
    doctrine={"wants": {"labor": 1.3}, "gate": None},
    live=False, distressing=True,
)
