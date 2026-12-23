"""KindSpec row: the Nutrient Vine, a fixture (sentient/hollow/kindspec.py; v1 values from dev_basic.Vine and dev_vine;
the v2 hive's from economy_minds.md R1-R8 and integration.md 2.1-2.3).  Plain data."""

ROW = dict(
    key="vine", name="Nutrient Vine", label="Nutrient Vine", noun="the nutrient vine",
    describe="A glistening vine weeping grey-green gel over a chitin basin: what the hive's captives eat.",
    alien=None, gen=(1, 2), tier="old", module="dev_vine", hooks=("bowl", "serve"),
    deck=(0, 1, 3), hall=("courtyard", "landing_d1", "gut_annex"),
    block={"id": 480, "label": "Nutrient Vine", "shape": "chain", "rgb": (80, 120, 70), "light": 5},
    slots=0, holds=False, capacity=False, pose="vine", crowned=False, care=False,
    draw=0.0, idle=0.0, needs_power=True, shed=None,
    # v1: the pods refill by themselves (REFILL_H); a v2 hive's vine makes 0.35 a game hour x lung x heat x perfusion
    makes={"gel": 0.35}, eats={"water": 0.05}, stores={"gel": 4.0}, heat=0.01, mult=("perfusion", "heat"), tray={},
    st={"pods": 0},
    chores=[],
    verbs={"bowl": "loot"},
    effects={"bowl": "take:hollow_gel:1"},
    harsh={"on": "up"},
    amb={"sight": False, "adds": ()},
    doctrine={"wants": {}, "gate": None},
    live=True, distressing=False,
)
