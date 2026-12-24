"""KindSpec row: the Marrow Hoist, a stub until its package d7-hoist (sentient/hollow/kindspec.py; what it is, where it
stands and what it makes and uses from the design of the factory's transport, sections 3.6, 5, 6 and 9).  Plain data."""

ROW = dict(
    key="hoist", name="Marrow Hoist", label="Marrow Hoist", noun="the marrow hoist",
    describe="A chain as thick as an arm, running over toothed wheels of bone up a shaft through three decks. Buckets "
             "of black chitin climb on it, a crate in each, and a counterweight slides down past them: the hive's "
             "second way up. On the wall beside it somebody scratched a mark for every bucket, as high as she could "
             "reach.",
    alien=("Ouraeth-Kael", "the marrow that climbs"), gen=(2,), tier="B", module="dev_hoist", hooks=(),
    deck=(3,), hall=("yard",),
    block={"id": 598, "label": "Marrow Hoist", "shape": "cube", "rgb": (72, 62, 54), "light": 4},
    slots=0, holds=False, capacity=False, pose=None, crowned=False, care=False,
    draw=0.0, idle=0.003, needs_power=False, shed=3,
    # it hangs on the line shaft and lifts while torque stands at 0.3; the power is its load cell's and its lamps'
    makes={}, eats={"torque": 0.3}, stores={}, heat=0.0,
    mult=(), tray={},
    st={"v": 0.05, "n": 0, "ld": 0.1, "brk": 0, "pawl": 0, "cw": 0.1},
    doctrine={"wants": {}, "gate": None},
    live=False, distressing=False,
)
