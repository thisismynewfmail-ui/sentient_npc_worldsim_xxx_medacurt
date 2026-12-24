"""The data of the Works' nine stubs (package WAYS0): the eight machines without a seat and the litters (design/transport.md
5, 6, 7 and 9, and the coordinator's notes of ways0).  gen_stubs.py turns it into files."""

# key -> what integration 2.1 / layout 8.5 gave the 33: names, the anchor block, place, places, the browser's class
KIND = {
    "shunt": dict(
        name="Shunt", shape="cube", rgb=(186, 176, 150), light=5, deck=(1, 2, 3), slots=0, cls="fixture",
        hall=("vault_hall", "flight_works", "intake", "hub", "shelf_n", "shelf_s", "racks", "throat_d2", "sanguine",
              "recovery", "warm_gallery", "root_hall", "throat_d3", "loom_hall", "coil_hall", "well_hall", "galley_hall", "yard"),
        alien=("Eshourn-Tesh", "the hand on the ways"),
        describe="A waist-high post of fused vertebrae under the rail, its crown a fan of levers. It halts its way, slows it, "
                 "sets the points overhead, and lets a hook down that brings one rack to the hand. On its face the whole way "
                 "runs in small, rack by rack."),
    "hoist": dict(
        name="Marrow Hoist", shape="cube", rgb=(72, 62, 54), light=4, deck=(3,), slots=0, cls="hero", hall=("yard",),
        alien=("Ouraeth-Kael", "the marrow that climbs"),
        describe="A chain as thick as an arm, running over toothed wheels of bone up a shaft through three decks. Buckets of "
                 "black chitin climb on it, a crate in each, and a counterweight slides down past them: the hive's second way "
                 "up, beside the capsules."),
    "reacher": dict(
        name="Reacher", shape="cube", rgb=(58, 66, 62), light=4, deck=(1, 3), slots=0, cls="hero",
        hall=("yard", "loom_hall", "flight_works"), alien=("Khaerak-Venn", "the hand above the hall"),
        describe="A girder of fused ribs riding on rails under the vault, a trolley along it, and a grab on a sinew below. It "
                 "takes cassettes off the racks, lays them into the stacks and loads the harrow-ships. One lens watches what "
                 "it carries, and it flinches back from anyone who stands beneath."),
    "stacks": dict(
        name="Ossuary Stacks", shape="cube", rgb=(178, 166, 138), light=3, deck=(3,), slots=0, cls="fixture", hall=("yard",),
        alien=("Azoureth-Oss", "the wall that keeps"),
        describe="A wall of bays built like a ribcage laid open, every rib a shelf. A stacker climbs it and lays up plates, "
                 "silk, stone and salt; and in the low bays, each under its tag, lie the bags, letters and instruments of the "
                 "people who were taken. The hive keeps a list of whose."),
    "decanter": dict(
        name="Decanter", shape="cube", rgb=(84, 104, 82), light=5, deck=(2, 3), slots=0, cls="fixture",
        hall=("yard", "sanguine", "gut_annex"), alien=("Morauhl-Ulm", "the wheel of stopped glass"),
        describe="A wheel of twenty-four flasks turning slowly in a frame of black bone, square-shouldered and ribbed. Nozzles "
                 "fill them from the mains with haem, ichor, serum and gel, and a claw presses each stopper home. What is "
                 "bottled does not spoil, and a ward can live on it when its main fails."),
    "sorter": dict(
        name="Sorting Crown", shape="cube", rgb=(150, 140, 116), light=6, deck=(3,), slots=0, cls="hero", hall=("yard",),
        alien=("Ithaersk-Varr", "the crown that sorts"),
        describe="Thirty jointed limbs of bone round a turning crown, taking the vessels from the racks that come in and "
                 "hanging them on the racks that leave. With the hive's nerve behind it, it is never wrong; without, goods go "
                 "to the wrong hall, and it does not notice."),
    "packer": dict(
        name="Packer", shape="cube", rgb=(44, 48, 46), light=5, deck=(3,), slots=0, cls="fixture", hall=("yard",),
        alien=("Zhoukaer-Rau", "the walker under load"),
        describe="A walking rack on six legs, without a head, its ribs closed round a stack of crates. It goes where no rail "
                 "does, at the pace of someone tired, by a lamp that burns on a cell of its own: when the ways stand still, "
                 "it still walks."),
    "press": dict(
        name="Husk Press", shape="cube", rgb=(62, 46, 34), light=4, deck=(3,), slots=0, cls="fixture",
        hall=("loom_hall", "wright_studio"), alien=("Vouraek-Seth", "one blow, one breath"),
        describe="Two jaws of black bone under a hanging weight, and a die between them. Once a breath the weight comes down, "
                 "slowly, and a husk of warm resin is a plate. It keeps time with the Lung, and the floor keeps time with it."),
    "litter": dict(
        name="Litter", shape="carpet", rgb=(164, 150, 126), light=5, deck=(1, 2, 3), slots=1, cls="standard",
        hall=("vault_hall", "flight_works", "intake", "hub", "shelf_n", "shelf_s", "throat_d2", "recovery", "throat_d3", "yard"),
        alien=("Kheirael-Nai", "the carried, standing"),
        describe="A low step under a hatch, and the frame that stops there: open ribs of bone, a footboard, a back brace, a "
                 "padded bar. A woman who is moved between two halls stands in it, awake, her hands on its ribs, and is "
                 "carried at walking pace over the heads of the others to the next step."),
}
KEYS = tuple(KIND)
FREE = {"litter": "Lower the litter"}
FIRST = 519                                     # (518 is the console socket)

# power (idle, needed), which band lets it go first, what it makes and uses a game hour, trays, what moves its rate.  Small
# numbers (each at most a twentieth of the hive's balance); torque 0.3 and nerve 0.3 are what the line must stand at
ECON = {
    #            idle   needs_power shed makes            eats                              mult         tray
    "shunt": (0.001, False, 4, {}, {}, (), {}),
    "hoist": (0.003, False, 3, {}, {"torque": 0.3}, (), {}),
    "reacher": (0.004, True, 2, {}, {"torque": 0.3}, (), {}),
    "stacks": (0.002, False, 2, {}, {"torque": 0.3}, (), {}),
    "decanter": (0.004, True, 3, {}, {}, (), {"haem": 6, "ichor": 6, "serum": 6, "gel": 6}),
    "sorter": (0.004, True, 2, {}, {"torque": 0.3, "nerve": 0.3}, (), {}),
    "packer": (0.0, False, None, {}, {"lumen": 0.02}, (), {}),
    "press": (0.002, False, 2, {"plates": 0.2}, {"resin": 0.3, "torque": 0.3}, ("rhythm",), {"plates": 4}),
    "litter": (0.001, False, 5, {}, {}, (), {}),
}
ECON_NOTE = {
    "shunt": "its lamps; the lever, the points and the hook are worked by hand",
    "hoist": "it hangs on the line shaft and lifts while torque stands at 0.3; the power is its load cell's and its lamps'",
    "reacher": "the girder and the grab run on torque 0.3 and power",
    "stacks": "the stacker needs torque 0.3; what lies in the bays needs nothing",
    "decanter": "its pumps; what it bottles is moved, never used up, and the tray is its wheel of 24 flasks",
    "sorter": "under nerve 0.3 it sorts wrong, under torque 0.3 it stands",
    "packer": "a cell of its own every fifty game hours: it walks when the decks are dark",
    "press": "one slow blow a breath of the Lung",
    "litter": "its own lamp; the way carries it",
}
# the tile's published keys: (step, what it says)
ST = {
    "shunt": {"lv": (0, "the lever: 0 halt, 1 slow, 2 run"), "pt": (0, "the points: which branch is open"),
              "hk": (0.1, "the lowering hook, 0 up .. 1 at the hand"), "v": (0.1, "the way's speed (m/s)"),
              "nx": (0, "the slot of the next rack"), "wdg": (0, "the points wedged")},
    "hoist": {"v": (0.05, "the chain's speed (m/s)"), "n": (0, "buckets with a crate in them"), "ld": (0.1, "the load cell, 0..1"),
              "brk": (0, "the brake on"), "pawl": (0, "the pawl down: nothing runs back"), "cw": (0.1, "the counterweight, 0..1")},
    "reacher": {"gx": (0.05, "the girder along the hall, 0..1"), "gz": (0.05, "the trolley across it, 0..1"),
                "gy": (0.05, "the grab's depth, 0..1"), "grip": (0, "the grab closed"), "ld": (0, "what hangs in it (0 nothing)"),
                "q": (0, "orders waiting")},
    "stacks": {"full": (0.05, "bays full, 0..1"), "cx": (0.05, "the stacker along the wall, 0..1"), "cy": (0.05, "its height, 0..1"),
               "own": (0, "bays that hold a person's things"), "out": (0, "the bay drawn out, -1 or its number"),
               "q": (0, "moves waiting")},
    "decanter": {"a": (0, "the wheel's place, 0..23"), "lvl": (0.05, "[haem, ichor, serum, gel]: how full its flasks are, 0..1"),
                 "fill": (0, "the valve that runs, -1 or 0..3"), "seal": (0, "flasks sealed (24 bits)"), "vlv": (0, "valves shut (4 bits)"),
                 "aside": (0, "flasks set aside for a hall (24 bits)")},
    "sorter": {"v": (0.05, "the crown's turning, 0..1"), "act": (0, "limbs at work (30 bits)"), "n": (0, "vessels sorted (a counter)"),
               "err": (0, "vessels sent wrong (a counter)"), "care": (0, "care goods first"), "mix": (0, "confused")},
    "packer": {"s": (0.5, "metres along its road"), "v": (0.1, "its pace (m/s)"), "ld": (0, "crates on it, 0..4"),
               "cell": (0.1, "its cell's charge, 0..1"), "dir": (0, "which way round, -1 or 1"), "wait": (0, "told to stop")},
    "press": {"ph": (0.05, "the stroke, 0 the weight up .. 1 down"), "pr": (0.1, "the pressure, 0..1"), "n": (0, "blows (a counter)"),
              "die": (0, "the die: 0 plates, 1 cassettes"), "hard": (0, "something hard in the die"), "hop": (0.1, "resin in the hopper, 0..1")},
    "litter": {"dock": (0, "the step: 0 empty, 1 a litter stands at it, 2 she is on her way"), "bar": (0, "the padded bar across"),
               "low": (0.1, "how far it is lowered on its line, 0..1"), "lamp": (0.25, "its own lamp, 0..1")},
}

# ---------------------------------------------------------------------------------------------- the pages' texts (design 5-9)
CONCEPT = {
    "shunt": "One stands beside every way. Its lever halts the way, slows it and lets it run again; the points overhead open one "
             "branch and close the other; the hook lowers one rack to the hand, and what hangs on it can be taken, or something "
             "of one's own put in its place and sent on to a ward. A way that stands is felt halls away: the trays behind it "
             "fill, the machines before it run dry, and a Wright comes to see why.",
    "hoist": "It lifts the bulk crates from the Marshalling Yard to the Fold, a crate every few seconds, for as long as the line "
             "shaft turns. The care goods - haem, serum, medicine, gel, clot-silk - ride the goods capsules on air, and so does "
             "everything else while the hoist stands: either way can fail and the factory goes on; without both, Drones carry on "
             "the stairs.",
    "reacher": "One works over the Marshalling Yard, one over the Loom Hall, one over the Flight Works. It is the arm between the "
               "racks, the stacks and the ships: how fast the stacks give and take is its doing, and a raid whose ship it loaded "
               "leaves better supplied.",
    "stacks": "Every one that is built lets the hive keep more of its solid stocks (15 % on their caps), and keeps the things of "
              "the people it took in bays of their own, by owner: whole, clean, tagged. Someone who looks along the tags finds "
              "whose a violin was, and can carry it back to her.",
    "decanter": "It fills haem, ichor, serum and gel from the mains into flasks for the racks. What is bottled does not spoil (20 % "
                "on that fluid's cap), and the halls of care are served from flasks when their main fails.",
    "sorter": "The knot of every way in the Marshalling Yard: racks come in on one side of it and leave on the other, and its limbs "
              "carry the vessels across. While the nerve line stands well it sorts right. Under 0.3 it errs, and goods come late "
              "or to the wrong hall.",
    "packer": "It carries crates to the places no rail reaches - the Transport Racks, the pens, a waiting ship - on its lane round "
              "the Long Throat, and it carries for the Drones when a way stands. Its crib is in the Marshalling Yard.",
    "press": "It presses resin and spoiled plates into new plates and into the racks' cassettes, one slow blow a breath of the "
             "Lung: 0.3 of resin gives 0.2 of plates a game hour. When the Lung falters, so does it.",
    "litter": "Every eighth hanger of the Fold's, the wards', the ring's and the Recovery Wing's ways may be a litter. When the "
              "hive moves a woman between two halls that both have a litter step, and the way runs, she rides instead of being "
              "walked: she steps up, the bar is laid across, and the way takes her over the factory, with all of it below her. "
              "She calls to the ones she knows. She looks for a way out, and for you.",
}
PLACE = {
    "shunt": "one a way (about 8 in a medium hive), under its rail, in a hall it runs through; the master Shunt stands on the "
             "Marshalling Yard's gallery with every way on its board.",
    "hoist": "deck 3, the Marshalling Yard (1): its foot against the west wall, its chain up through the ceiling to the Vault Hall "
             "on deck 1.",
    "reacher": "the Marshalling Yard and the Loom Hall (deck 3), the Flight Works (deck 1): 3 in a medium hive, each girder under its "
               "hall's vault.",
    "stacks": "deck 3, the Marshalling Yard: along the south wall, in a large hive along the north wall too (4 in a medium one).",
    "decanter": "the Marshalling Yard and the Gut Annex (deck 3), the Sanguine Hall (deck 2): 3 in a medium hive.",
    "sorter": "deck 3, the middle of the Marshalling Yard's floor (1).",
    "packer": "deck 3: its crib in the Marshalling Yard, its lane round the Long Throat (2 in a medium hive).",
    "press": "deck 3, the Loom Hall or the Wrights' Studio (1).",
    "litter": "a litter step at a hatch of the Fold's, the wards', the ring's and the Recovery Wing's ways: a low footboard in the "
              "floor under the hatch's side.",
}
PLACES_NOTE = {
    "litter": "1, standing (upright on the footboard, her back to the brace, the padded bar across her waist outside her clothes, "
              "both hands free to hold the side ribs).",
}
GROWS = ("shunt", "stacks", "decanter")
TENDED = {
    "shunt": "Wrights (grease and points), Drones (racks brought down).",
    "hoist": "Drones (crates in and out), Wrights (chain, pawl, brake).",
    "reacher": "Wrights (rails and sinew); the Cantor's orders.",
    "stacks": "Drones (what comes and goes), Wrights (the stacker).",
    "decanter": "Wrights (valves, nozzles), Drones (flasks to the racks), Keepers (flasks for a ward).",
    "sorter": "Wrights (its limbs), the Cantor (which goods go first).",
    "packer": "Drones (load and unload), Wrights (joints, a fresh cell).",
    "press": "Wrights (the die), Drones (husks in, plates out).",
    "litter": "a Keeper at each step (she helps her up and down), Wrights (a stopped way with somebody on it is their first job).",
}
STOP = ("It touches nobody: a warm-body stop halts every moving part within 1.2 m of a person - the visitor, a captive, one of the "
        "Hollow - and visibly: the parts flinch back.")
NEVER = {
    "shunt": STOP + " Its hook brings down goods, never a person's place: a litter is lowered by its own step.",
    "hoist": STOP + " Its buckets carry crates and nothing alive.",
    "reacher": STOP + " Its grab closes on cassettes alone.",
    "stacks": STOP + " In its bays lie goods and belongings, each belonging whole, clean and under its owner's tag; never clothes "
                     "taken from a person, never anything of a body.",
    "decanter": STOP + " Its flasks are flasks: square shoulders, stoppers, ribs of bone round them.",
    "sorter": STOP + " Its limbs carry vessels alone.",
    "packer": STOP + " It carries crates and nothing alive, and it gives way to anyone in its lane.",
    "press": STOP + " The weight never falls: it is let down, and a hand near the die holds it up.",
    "litter": "She stands, awake, dressed as she came, and nothing holds her but a padded bar across the waist outside her clothes. "
              "Adults only; never a pregnant woman, nor one who is unconscious, injured, sedated or bleeding: they go by the soft "
              "car. One to a hanger; never lying, never slung or hooked, never head down. Never faster than 1.2 m/s, never through "
              "rock without its lamp and never more than 20 s of it. A way that stands lowers her at once, so nobody is left "
              "hanging, and a visitor can lower her at any time.",
}
DESIGN = {"shunt": "3.7, 5, 6 and 9", "hoist": "3.6, 5, 6 and 9", "reacher": "5, 6 and 9", "stacks": "5, 6 and 9", "decanter": "5, 6 and 9",
          "sorter": "5, 6 and 9", "packer": "4, 5, 6 and 9", "press": "6 and 9", "litter": "7 and 9"}
