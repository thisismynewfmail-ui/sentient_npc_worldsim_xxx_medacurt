"""The data of the 33 stubs (WP-31 half one): transcribed by hand from integration.md 2.1-2.3 and 3.1, layout.md 8.5,
economy_minds.md 2.2-2.4, client_arch.md 6.0, 6.0b and Appendix B, controls.md 4 and the amended selection.md.
gen_stubs.py turns it into files; check_stubs.py compares it with the designs' own tables."""

# key, block name, shape, rgb, light, decks, tier, slots, capacity, posture, client class, package, aggregator
IDENT = [
    ("carousel", "Grading Carousel", "cube", (40, 46, 42), 6, (1,), "A", 6, False, "standing", "hero", "D3.1", "fold"),
    ("tally", "Tally Spindle", "cube", (70, 90, 80), 7, (1,), "A", 0, False, None, "fixture", "D3.2", "fold"),
    ("shelfward", "Shelf Ward Tier", "carpet", (40, 34, 32), 3, (1,), "A", 10, True, "free", "row", "D3.3", "fold"),
    ("censer", "Lull Censer", "cube", (60, 50, 70), 4, (1,), "A", 0, False, None, "fixture", "D5.1", "fold"),
    ("carillon", "Calling Carillon", "cube", (190, 180, 160), 4, (1,), "B", 0, False, None, "fixture", "D3.4", "fold"),
    ("lavage", "Lavage Colonnade", "carpet", (36, 44, 42), 4, (1,), "B", 4, False, "walking", "hero", "D3.5", "fold"),
    ("drover", "Drover's Ring", "cube", (180, 170, 150), 4, (1,), "B", 6, False, "walking", "hero", "D3.6", "fold"),
    ("consoler", "Consoler", "stool", (196, 132, 64), 5, (1, 2), "C", 1, False, "seated", "standard", "D5.2", "fold"),
    ("mimic", "Mimic Glass", "stool", (40, 60, 58), 4, (1,), "C", 1, True, "seated", "standard", "D6.2", "fold"),
    ("lexicon", "Lexicon Well", "chair", (170, 160, 140), 4, (1,), "C", 1, True, "seated", "standard", "D6.3", "fold"),
    ("ignition", "Spark Gallery", "stool", (196, 150, 70), 5, (1,), "A", 4, True, "standing", "hero", "D5.5", "fold"),
    ("lung", "Choir Lung", "chair", (120, 110, 110), 5, (1,), "A", 6, True, "reclined", "hero", "D1.2", "fold"),
    ("orrery", "Haem Orrery", "carpet", (46, 70, 56), 5, (2,), "A", 1, True, "reclined", "standard", "D4.1", "works"),
    ("spinneret", "Clot Spinneret", "carpet", (150, 110, 100), 4, (2,), "A", 1, True, "standing", "standard", "D4.2", "works"),
    ("thorn", "Fever Thorn", "chair", (40, 34, 30), 5, (2,), "A", 1, True, "reclined", "standard", "D4.3", "works"),
    ("bellows", "Ichor Bellows", "carpet", (60, 80, 60), 4, (2,), "A", 1, True, "lying", "row", "D4.4", "works"),
    ("bloom", "Root Bloom", "carpet", (120, 140, 110), 5, (2,), "A", 1, True, "lying", "standard", "D4.5", "works"),
    ("orchard", "Replenishment Orchard", "chair", (160, 150, 130), 4, (2,), "A", 6, False, "reclined", "hero", "D2.4", "works"),
    ("arbour", "Mending Arbour", "carpet", (200, 170, 110), 5, (2,), "A", 2, False, "lying", "standard", "D2.5", "works"),
    ("inmost", "Inmost Heart", "cube", (110, 30, 40), 6, (2,), "A", 1, True, "reclined", "hero", "D1.1", "works"),
    ("lattice", "Reckoning Lattice", "chair", (190, 184, 164), 6, (2,), "C", 6, True, "seated", "hero", "D6.1", "works"),
    ("murmur", "Murmur Conduit", "stool", (150, 120, 130), 3, (2,), "C", 1, True, "seated", "standard", "D5.3", "works"),
    ("galvanic", "Galvanic String", "stool", (40, 60, 50), 5, (3,), "A", 8, True, "seated", "hero", "D1.3", "engine"),
    ("stepmill", "Endless Stair", "cube", (50, 46, 44), 4, (3,), "A", 6, True, "walking", "hero", "D1.4", "engine"),
    ("galley", "Galley", "stool", (60, 44, 36), 4, (3,), "A", 8, True, "working", "hero", "D1.5", "engine"),
    ("yoke", "Twin Yoke", "cube", (190, 180, 160), 4, (3,), "A", 2, True, "standing", "hero", "D2.1", "engine"),
    ("palate", "Palate", "chair", (110, 90, 80), 4, (3,), "A", 1, True, "reclined", "standard", "D2.3", "engine"),
    ("somnarium", "Somnarium", "carpet", (50, 50, 70), 4, (3,), "A", 4, False, "lying", "row", "D2.2", "engine"),
    ("mindseye", "Mind's-Eye Lathe", "chair", (210, 200, 180), 5, (3,), "C", 1, True, "reclined", "standard", "D6.4", "engine"),
    ("mirrorhands", "Mirror Hands", "stool", (50, 60, 70), 4, (3,), "C", 1, True, "working", "standard", "D6.5", "engine"),
    ("throatway", "Throatway Station", "carpet", (196, 132, 44), 5, (0, 1, 2, 3), "A", 1, False, "seated", "standard", "D1.6", "every"),
    ("vigil", "Vigil Lantern", "carpet", (46, 96, 66), 6, (0, 1, 2, 3), "A", 1, True, "standing", "row", "D2.6", "every"),
    ("ganglion", "Ganglion", "stool", (200, 200, 210), 5, (1, 2, 3), "B", 1, True, "seated", "standard", "D5.4", "every"),
]

HALLS = {
    "carousel": ("hub",), "tally": ("tally_room",), "shelfward": ("shelf_s", "shelf_n"),
    "censer": ("shelf_s", "shelf_n", "pens_d1"), "carillon": ("bell_well",), "lavage": ("lavage_lane", "shelf_s"),
    "drover": ("paddock",), "consoler": ("hub", "landing_d1", "spoke1_w", "intake", "recovery"), "mimic": ("atelier",),
    "lexicon": ("atelier",), "ignition": ("flight_works",), "lung": ("landing_d1",), "orrery": ("sanguine",),
    "spinneret": ("mill_gallery", "sanguine"), "thorn": ("warm_gallery",), "bellows": ("lower_ward", "sanguine"),
    "bloom": ("root_hall", "warm_gallery"), "orchard": ("recovery",), "arbour": ("recovery",), "inmost": ("landing_d2",),
    "lattice": ("cognition_vault",), "murmur": ("choir_crown",), "galvanic": ("coil_hall",), "stepmill": ("mill_hall",),
    "galley": ("galley_hall",), "yoke": ("well_hall",), "palate": ("landing_d3",), "somnarium": ("night_ward",),
    "mindseye": ("wright_studio",), "mirrorhands": ("atelier_hands",),
    "throatway": ("courtyard", "intake", "hub", "bell_well", "landing_d2", "recovery", "sanguine", "landing_d3", "coil_hall"),
    "vigil": ("courtyard", "vestibule", "spoke1_w", "spoke1_s", "spoke_d2_n", "spoke_d2_e", "spoke_d2_s", "spoke_d2_w",
              "spoke_d3_n", "spoke_d3_e", "spoke_d3_s", "spoke_d3_w"),
    "ganglion": ("landing_d1", "shelf_s", "landing_d2", "sanguine", "landing_d3", "galley_hall", "coil_hall"),
}

# the name on the panel when it is not the block's own label
NAMES = {"shelfward": "Shelf Ward"}
NOUNS = {}

ALIEN = {
    "carousel": ("Ithaerek-Varr", "the turning that weighs"), "tally": ("Nyrouss-Esk", "the count that does not sleep"),
    "shelfward": ("Azoul-Oss", "the shelving of the stock"), "censer": ("Vohra-Iru", "the slow breath"),
    "carillon": ("Vesirn-Ohm", "the bells that move them"), "lavage": ("Sseithl-Rau", "the cleansing walk"),
    "drover": ("Zhouveth-Kael", "the round"), "consoler": ("Nyrehhl-Nai", "the soft one"),
    "mimic": ("Zheisk-Esk", "the glass that learns faces"), "lexicon": ("Ithaex-Venn", "the well of words"),
    "ignition": ("Azaesh-Kael", "the raised field"), "lung": ("Azuul-Ohm", "the lung of the choir"),
    "orrery": ("Morauveth-Ulm", "the turning red"), "spinneret": ("Thyssa-Kael", "the binding thread"),
    "thorn": ("Iraeth-Nai", "the kindling tree"), "bellows": ("Uloura-Seth", "the breathing sleeves"),
    "bloom": ("Oruiranx-Arath", "the root of the hive"), "orchard": ("Kaeul-Nai", "the refilling grove"),
    "arbour": ("Thovaul-Ulm", "the knitting lattice"), "inmost": ("Ithouveth-Ohm", "the heart within the heart"),
    "lattice": ("Kaeyrek-Tesh", "the ring that counts"), "murmur": ("Arehhl-Iru", "the soft throat"),
    "galvanic": ("Khaessa-Iru", "the strung"), "stepmill": ("Voira-Esk", "the climb without end"),
    "galley": ("Kaeirax-Rau", "the rowing dark"), "yoke": ("Eshoul-Kael", "the two who lift"),
    "palate": ("Ulehhssa-Oss", "the tasting fold"), "somnarium": ("Morahnn-Ithe", "the shut eye"),
    "mindseye": ("Vesisk-Ithe", "the slate that imagines for us"), "mirrorhands": ("Thaesk-Venn", "the kept hands"),
    "throatway": ("Kheissa-Tesh", "the swallowing ways"), "vigil": ("Ithirn-Esk", "the lamp that sees"),
    "ganglion": ("Sseitesh-Esk", "where the will passes"),
}

DESCRIBE = {
    "carousel": "A wheel of six ribbed cradle-plates turning in heavy swings past six stations: weight, blood, breath, nerve, "
                "bone, band. What it learns of a woman decides which hall she goes to.",
    "tally": "A tall drum of glass vials on a bone spindle, each the twin of a band on someone's wrist and glowing with how "
             "she fares: green well, amber hungry or cold, red hurt or drained, violet asleep, dim out of reach.",
    "shelfward": "One tier of the ward: ten niches cut into ribbed bone, each long enough to lie down in, shut by a black "
                 "grille that slides up on sap. Every step taken on the sprung floors winds the springs that hold the "
                 "grilles shut.",
    "censer": "A thurible-organ of chitin and smoked glass on a chain of vertebrae. Its bone tines quiver with the ward's "
              "unrest, and when they quiver hard enough it breathes a pale haze that dulls fear.",
    "carillon": "A peal of bone tubes on a ring of vertebrae, struck from a pinned drum. Each pattern was taught in the Hush "
                "Cradles; those who learned it too well get up and walk where it calls.",
    "lavage": "A moving floor of black scales under eight ribbed arches: five breathe a warm, dry antiseptic vapour, three "
              "breathe warm air. Four walk through at a time, just as they are, and come out clean.",
    "drover": "Six chitin arms swing from a bone hub at the foot of the only shaft of daylight in the hive; a soft cord runs "
              "from each to a wrist. Bodies kept still too long are walked here until their strength comes back.",
    "consoler": "A faceless figure of warm, clouded resin on a bench grown from the wall. It lays its hand over hers and hums "
                "in a voice she knows, taken by the Echo Cistern: the hive has measured that fear spoils its work.",
    "mimic": "A tall oval of dark glass with a Mask seated behind it. It talks with her in her own town's words while a veil "
             "of filaments, a hand's breadth from her face, records how a living face moves.",
    "lexicon": "A lectern-chair under a horn of bone. Stolen things are set before her one at a time and the horn keeps what "
               "she calls them: streets, mills, tools, the greeting at the baker's - so that a Mask can talk like her "
               "neighbours.",
    "ignition": "Four pedestals of resin round a spire of bone and glass, a globe at each. A belt hums through the columns "
                "and the charge gathers on whoever stands there; the bolt goes up the spire, never through her, and lights a "
                "harrow-ship's drive.",
    "lung": "Two huge sacs of grey membrane in a cage of black ribs, breathing in the middle of the hive. Six pacers recline "
            "round its foot, and the hive's belts and pumps keep time with their breath.",
    "orrery": "Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are kept, the "
              "rest goes back.",
    "spinneret": "Two great spindles whirl in a frame of bone, spinning a thread of clot-silk out of her blood; what they do "
                 "not need goes back to her. Wrights mend the hive's machines and walls with it.",
    "thorn": "A tree of black chitin in a warm hall. A prick through the sleeve, a mild fever, and in five days her blood has "
             "learned a town's sicknesses; the trunk presses out a serum that keeps the Hollow well above ground.",
    "bellows": "An open ribbed bed. Dark sleeves over bone hoops press her arms and lower legs in slow waves, over her "
               "clothes; a fine line draws plasma, the hive's ichor is filtered from it, and the rest goes back.",
    "bloom": "A trough-bed of bone ribs under five hanging flasks of living glass. The young cells in her blood grow white "
             "coral there, and from three ripe flasks the hive grows itself a new machine.",
    "orchard": "A tree of twisted vertebrae over six couches, hung with swollen fruit of grey broth. Each drips through a "
               "fine line into a forearm: here the drained and the starved are filled again, so that they can give again.",
    "arbour": "An arbour grown from a ribcage over a sloped board. Its jointed fingers of bone set a broken limb, close a "
              "splint of amber resin round it and dress wounds in clot-silk, while a captive with healing hands stands by to "
              "help.",
    "inmost": "The hive's great heart, beating in the middle of the deck. A woman reclines on a ribbed bone couch at the root "
              "of its chamber, and it keeps her pulse: while she is calm it pumps warmth to every hall, and when she is "
              "afraid the whole hive stirs.",
    "lattice": "Six tall thrones of bone in a ring, filaments fine as frost resting on the hair. Between them a sphere of "
               "glyphs turns through the hive's sums: which road is empty at dusk, how thin a town's watch is.",
    "murmur": "A narrow alcove with a cowl of ribbed membrane, open at the face, and a horn of bone before her mouth. The "
              "words she speaks into it run through veins in the walls to quiet the halls - the hive's script, or whatever "
              "she slips into it.",
    "galvanic": "Eight stools in eight ribbed shells, wired one to the next. Forearms on warm sealed cushions, palms on resin "
                "plates: each woman is a cell, too faint a current to feel, and one empty shell drops the whole string.",
    "stepmill": "A long drum of paddle-steps in six narrow stalls, climbed by crowned women who hear but cannot see each "
                "other. Its axle is the hive's line shaft: when they stop, every belt in the factory stops.",
    "galley": "A hull turned inside out. Crowned rowers pull eight bone oars through gaskets of flesh, and the crank between "
              "them pumps the sap that holds every door and grille in the hive shut.",
    "yoke": "A beam of black bone rocking on a pivot like a skull, with a yoke at each end. Two women who care for each other "
            "work it, one down as the other rises, and lift the hive's water from the rock.",
    "palate": "A seat grown into the wall of the hive's gut. A small bone cup is offered, a spoonful she may refuse, and her "
              "face teaches the hive what people can stomach - in time, what her own home tastes like.",
    "somnarium": "Four beds under a canopy of glass filaments pulsing at the pace of sleep. Workers off their shift lie here "
                 "and sleep naturally, and are woken gently, on the hive's own clock.",
    "mindseye": "A tall slab of clouded resin where fragments of a machine glow. The Hollow cannot imagine; whiskers resting "
                "at her temples draw what her mind completes, line by line, into plans they will build.",
    "mirrorhands": "Two long sleeves of glass lined with fine filaments. A woman good at a trade works it here on nothing, "
                   "and every motion of her hands is kept and given to the looms.",
    "throatway": "A station on the tubes that run through every deck. An opaque, ribbed, padded car carries one seated "
                 "captive or a crate of goods, swallowed along by a slow bulge of the wall; without pressure it coasts to "
                 "the nearest station and opens.",
    "vigil": "A cylinder of dark green glass at a junction, and a woman standing in it. A net of filaments over her sleeves "
             "turns her into the hall's lamp, and a ring of small lenses above shows the Cantor what she sees.",
    "ganglion": "A narrow seat of bone grown into a knot of the hive's nerve-trunk. Every order passes through the mind of "
                "the woman in it, her palms on two glowing plates: she hears the hive think, and the crowns hold by her.",
}

# what the place says when a hand opens it (each kind's release, CONTROLS 4's last release step; A4, A8)
FREE = {
    "carousel": "Lower her plate", "shelfward": "Raise the grille", "lavage": "Slip her loop", "drover": "Open her cuff",
    "consoler": "Open the cuff", "mimic": "Open the cuffs", "lexicon": "Open the cuffs", "ignition": "Lift the straps",
    "lung": "Open her cuffs", "orrery": "Open the bands", "spinneret": "Release the spars", "thorn": "Unbind her",
    "bellows": "Open the four limb latches", "bloom": "Release her", "orchard": "Open the cuffs", "arbour": "Open the cage",
    "inmost": "Lift her out of the heart", "lattice": "Open the cuffs", "murmur": "Open the cuffs", "galvanic": "Unstrap her",
    "stepmill": "Open the stall", "galley": "Slip the loops", "yoke": "Unyoke her", "palate": "Open the cuffs",
    "somnarium": "Lift the bands", "mindseye": "Open the cuffs", "mirrorhands": "Free her", "throatway": "Open the hatch",
    "vigil": "Open the glass", "ganglion": "Free her palms",
}

# integration 2.2 (and client_arch 6.0b): the published st keys and their push steps (0: any change)
ST = {
    "carousel": {"k": 0, "tq": 0.1, "act": 0, "mute": 0, "pane": 0, "jam": 0, "lock": 0},
    "tally": {"c": 0.05, "sort": 0, "tg": 0, "dimv": 0},
    "shelfward": {"g": 0, "w": 0.1, "sp": 0, "lamp": 0.25, "dq": 0.1, "bled": 0, "jam": 0, "clue": 0},
    "censer": {"dq": 0.1, "hz": 0.25, "ch": 0.1, "cap": 0, "crack": 0, "br": 0},
    "carillon": {"wedge": 0, "muf": 0, "scr": 0, "call": 0, "clue": 0},
    "lavage": {"d": 0.1, "v": 0.02, "vap": 0.25, "ht": 0.25, "jam": 0, "n": 0},
    "drover": {"a": 0.01, "w": 0.01, "sup": 0, "sat": 0, "jam": 0, "slip": 0},
    "consoler": {"hum": 0.1, "vc": 0, "hand": 0, "ph": 0},
    "mimic": {"rec": 0.05, "cov": 0, "dim": 0.25, "spoil": 0, "mask": 0, "clue": 0},
    "lexicon": {"it": 0, "rt": 0, "q": 0, "salt": 0},
    "ignition": {"ch": 0.02, "bs": 0.1, "gnd": 0, "slip": 0, "bleed": 0},
    "lung": {"ph": 0.05, "per": 0.5, "rh": 0.05, "pn": 0.05, "mask": 0, "still": 0, "ease": 0, "stut": 0},
    "orrery": {"sp": 0.05, "bowl": 0.05, "tilt": 0.1, "cw": 0, "fl": 1},
    "spinneret": {"sp": 0.1, "bob": 0.05, "drip": 0.1, "ten": 0.1, "seal": 0, "snarl": 0, "rk": 0, "rest": 0, "clue": 0},
    "thorn": {"tmp": 0.05, "fan": 0.25, "dose": 0, "press": 0, "fr": 0.05, "vi": 0, "bind": 0, "gall": 0.25, "clue": 0},
    "bellows": {"wv": 0.1, "pr": 0.1, "fl": 0.05, "punct": 0, "back": 0},
    "bloom": {"mob": 0.05, "col": 0.05, "fl": 0.1, "sep": 0.1, "chill": 0, "wth": 0},
    "orchard": {"dr": 0.25, "fr": 0.1, "tx": 0, "warm": 0.25},
    "arbour": {"lim": 0, "knit": 0.05, "cg": 0.25, "fing": 0.25, "clue": 0},
    "inmost": {"bpm": 2, "fl": 0.05, "tp": 0.05, "ho": 0, "stop": 0, "bleed": 0},
    "lattice": {"sum": 0.05, "cons": 0.05, "cnt": 0, "mind": 0, "pause": 0, "fal": 0, "clue": 0},
    "murmur": {"ph": 0, "hope": 0.25, "cut": 0},
    "galvanic": {"cur": 0.05, "cells": 0, "br": 0, "open": 0, "pile": 0.1, "q": 0.1},
    "stepmill": {"w": 0.05, "jam": 0, "stall": 0, "n": 0},
    "galley": {"sr": 1, "sap": 0.05, "ship": 0, "cpl": 0, "rel": 0.25},
    "yoke": {"sr": 1, "lock": 0, "car": 0, "cis": 0.05, "vlv": 0, "bias": 0.25},
    "palate": {"bt": 0.1, "home": 0, "cup": 0, "gel": 0.1, "sour": 0, "clue": 0},
    "somnarium": {"stage": 0, "dim": 0.25, "warm": 0.25, "sh": 0.05, "wake": 0},
    "mindseye": {"des": 0.05, "rest": 0, "smear": 0, "tools": 0, "kind": 0},
    "mirrorhands": {"sk": 0, "rec": 0.05, "scr": 0, "rest": 0},
    "throatway": {"dock": 0, "ir": 0.25, "pn": 0.1, "lock": 0, "bleed": 0, "who": 0, "clue": 0},
    "vigil": {"lt": 0.5, "fl": 0.1, "rel": 0, "perch": 0, "shade": 0, "hood": 0, "loop": 0, "open": 0, "gd": 0, "clue": 0},
    "ganglion": {"nv": 0.05, "fe": 0, "fid": 0.1, "sh": 0, "gnd": 0, "damp": 0},
}
# what each st key says (client_arch 6.0b): for the pages
STWORDS = {
    "carousel": {"k": "the wheel's step, 0..5", "tq": "torque, 0..1", "act": "the stations at work (6 bits)", "mute": "the bell muted",
                 "pane": "the lantern pane lit", "jam": "the ratchet jammed", "lock": "the ratchet locked"},
    "tally": {"c": "[green, amber, red, violet, dim]: each colour's share", "sort": "sorts (a counter)", "tg": "tangled",
              "dimv": "vials gone dim (a counter)"},
    "shelfward": {"g": "grilles open (10 bits)", "w": "the springs' wind, 0..1", "sp": "the spouts open", "lamp": "the floor lamps, 0..1",
                  "dq": "disquiet, 0..1", "bled": "the springs bled", "jam": "grilles jammed open (10 bits)", "clue": "the niche glyphs' places"},
    "censer": {"dq": "the ward's disquiet, 0..1", "hz": "the haze, 0..1", "ch": "the charge of resin, 0..1", "cap": "capped", "crack": "cracked",
               "br": "breaths (a counter)"},
    "carillon": {"wedge": "the striker wedged", "muf": "tubes muffled (16 bits)", "scr": "the drum scrambled", "call": "calls (a counter)",
                 "clue": "the pins' places"},
    "lavage": {"d": "metres the floor has moved, 0..24", "v": "the floor's speed, 0..0.6 m/s", "vap": "the vapour, 0..1", "ht": "the warm arches, 0..1",
               "jam": "the floor jammed", "n": "walkers, 0..4"},
    "drover": {"a": "the boom's angle at the push (rad)", "w": "its speed (rad/s)", "sup": "arms supported (6 bits)", "sat": "eased down (6 bits)",
               "jam": "the hub jammed", "slip": "the clutch slipping (a counter)"},
    "consoler": {"hum": "the hum, 0..1", "vc": "0 its own voice, 1 a kept one", "hand": "0 lifted, 1 resting", "ph": "phrases said through it (a counter)"},
    "mimic": {"rec": "the reel, 0..1", "cov": "the glass covered", "dim": "dimmed, 0..1", "spoil": "the reel spoiled", "mask": "a Mask sits behind it",
              "clue": "the filaments' places"},
    "lexicon": {"it": "the thing on the tray (an item key)", "rt": "where it goes, -1 or 0..4", "q": "things waiting", "salt": "wrong words salted in"},
    "ignition": {"ch": "the spire's charge, 0..1", "bs": "the belt's speed, 0..1", "gnd": "pedestals grounded (4 bits)", "slip": "the belt slipping",
                 "bleed": "the charge bled"},
    "lung": {"ph": "the breath's phase at the push", "per": "its period, 6..14 s", "rh": "the rhythm, 0..1", "pn": "pneuma, 0..1",
             "mask": "masks worn (6 bits)", "still": "stilled", "ease": "the factory's clock slowed", "stut": "stutters (a counter)"},
    "orrery": {"sp": "the rings' speed, 0..1", "bowl": "the bowl, 0..1", "tilt": "the rings' tilt, 0..1", "cw": "the counterweight shifted", "fl": "flasks full, 0..4"},
    "spinneret": {"sp": "the spindles' speed, 0..1", "bob": "the bobbin, 0..1", "drip": "the gland, 0..1", "ten": "the thread's tension, 0..1", "seal": "the gland sealed",
                  "snarl": "the spool snarled", "rk": "bobbins in the rack, 0..6", "rest": "the spars lowered", "clue": "the gland's order"},
    "thorn": {"tmp": "her fever, 0..1 = 37.0..38.5 C", "fan": "the leaves fanning, 0..1", "dose": "doses (a counter)", "press": "the root-press at work",
              "fr": "the fronds loading, 0..1", "vi": "vials in the rack, 0..6", "bind": "the thorns bound", "gall": "the gall of ease, 0..1", "clue": "the branch pins"},
    "bellows": {"wv": "the wave's pace, 0..1", "pr": "its pressure, 0..1", "fl": "the flask, 0..1", "punct": "the tank punctured", "back": "flushed back"},
    "bloom": {"mob": "the young cells in her blood, 0..1", "col": "the column, 0..1", "fl": "[5] the flasks, 0..1", "sep": "the separator, 0..1", "chill": "chilled",
              "wth": "the withered flask, -1 or 0..4"},
    "orchard": {"dr": "[6] each couch's drip, 0..1", "fr": "the fruit, 0..1", "tx": "transfusing (6 bits)", "warm": "the couches' warmth, 0..1"},
    "arbour": {"lim": "the limb in the cage, 0..4", "knit": "the knitting, 0..1", "cg": "the cage closed, 0..1", "fing": "the fingers at work, 0..1", "clue": "the fingers' order"},
    "inmost": {"bpm": "the beat, 40..140", "fl": "flow, 0..1", "tp": "temper, 0..1", "ho": "a handover", "stop": "stopped", "bleed": "the main bled"},
    "lattice": {"sum": "the sum, 0..1", "cons": "the consensus, 0..1", "cnt": "sums agreed (a counter)", "mind": "minds in the ring (6 bits)", "pause": "paused",
                "fal": "a false sum", "clue": "the rings' offsets"},
    "murmur": {"ph": "phrases (a counter)", "hope": "hope slipped into it, 0..1", "cut": "veins cut (3 bits: decks 1-3)"},
    "galvanic": {"cur": "the current, 0..1", "cells": "shells closed (8 bits)", "br": "shells bridged (8 bits)", "open": "the string open", "pile": "the pile's charge, 0..1",
                 "q": "[8] each cell's charge, 0..1"},
    "stepmill": {"w": "the drum's speed (rad/s)", "jam": "the drum jammed", "stall": "stalls stopped (6 bits)", "n": "climbers, 0..6"},
    "galley": {"sr": "strokes a minute", "sap": "the sap's pressure, 0..1", "ship": "oars shipped (8 bits)", "cpl": "the crank coupled", "rel": "the relief valve, 0..1"},
    "yoke": {"sr": "strokes a minute", "lock": "the beam locked", "car": "who carries for both, 0..2", "cis": "the cisterns, 0..1", "vlv": "the water main shut", "bias": "the pivot's bias, 0..1"},
    "palate": {"bt": "the batch, 0..1", "home": "a batch of her own home", "cup": "the cup is offered", "gel": "the gel, 0..1", "sour": "the batch soured", "clue": "the ferment's order"},
    "somnarium": {"stage": "each bed's stage of sleep, four digits 0..3", "dim": "the lamps dimmed, 0..1", "warm": "the beds' warmth, 0..1", "sh": "the shift clock, 0..1", "wake": "beds being woken (4 bits)"},
    "mindseye": {"des": "the design, 0..1", "rest": "resting", "smear": "smeared", "tools": "the fragments on the slab (item keys)", "kind": "the kind it works on"},
    "mirrorhands": {"sk": "the trade, 0..5", "rec": "the spool, 0..1", "scr": "scrambled", "rest": "resting"},
    "throatway": {"dock": "0 empty, 1 closed, 2 open", "ir": "the iris, 0..1", "pn": "pneuma, 0..1", "lock": "the station locked", "bleed": "the tube bled",
                  "who": "0 nobody, 1 a captive, 2 goods", "clue": "the bone pins"},
    "vigil": {"lt": "her light, 6..14", "fl": "its flicker, 0..1", "rel": "the relay: 0 sending, 1 averted, 2 blind", "perch": "the perch down", "shade": "shaded",
              "hood": "the hood lowered", "loop": "a kept picture looped", "open": "the glass open", "gd": "the way she guides, -1, 0, +1", "clue": "the lens rings"},
    "ganglion": {"nv": "nerve, 0..1", "fe": "what the deck feels: 0 calm, 1 fear, 2 anger, 3 hope", "fid": "fidelity, 0..1", "sh": "shunted", "gnd": "grounded", "damp": "damped"},
}

# economy_minds 2.2-2.4 (R2-R4) with integration 2.3 and the errata: draw (a place at work), idle (the device), shed
# (which band lets it go first; None: it makes the power or needs none), what it makes and eats a game hour (at one
# occupied place, or a device's for the fixtures and the paced kinds), its own buffers, heat it asks the main for, the
# multipliers of 2.7 its output is read with, the trays (parts each may hold)
ECON = {
    #            draw  idle   shed  makes                                         eats                       stores      heat  mult        tray
    "carousel": (0.01, 0.0, 2, {"ledger": 1.0, "grade": 1.0, "census": 1.0, "towndust": 0.2, "reflex": 0.04, "anatomy": 0.06}, {"torque": 0.3},
                 {}, 0.0, ("rhythm",), {"census": 12}),
    "tally": (0.0, 0.005, 2, {"census": 1.0}, {}, {}, 0.0, (), {"census": 12}),
    "shelfward": (0.001, 0.0, 4, {"mainspring": 0.004}, {"sap": 0.002}, {}, 0.002, (), {}),
    "censer": (0.0, 0.005, 2, {"calm": 0.3}, {"resin": 0.25}, {"resin": 6.0}, 0.0, (), {"resin": 4}),
    "carillon": (0.0, 0.005, 2, {}, {"sap": 0.002}, {}, 0.0, (), {}),
    "lavage": (0.004, 0.0, 2, {}, {"torque": 0.3}, {}, 0.01, (), {}),
    "drover": (0.002, 0.0, 2, {}, {"torque": 0.3}, {}, 0.0, (), {}),
    "consoler": (0.005, 0.0, 1, {"calm": 0.05}, {"voices": 0.0}, {}, 0.005, (), {"voices": 1}),
    "mimic": (0.01, 0.0, 1, {"mimic": 0.06}, {"lexicon": 0.0}, {}, 0.0, (), {"mimic": 1}),
    "lexicon": (0.01, 0.0, 1, {"lexicon": 0.08, "food": 0.0, "tools": 0.0, "medicine": 0.0, "money": 0.0}, {"hoard": 10.0}, {}, 0.0, (), {}),
    "ignition": (0.01, 0.0, 2, {"charge": 0.125}, {"torque": 0.3}, {}, 0.0, ("rhythm",), {}),
    "lung": (0.004, 0.004, 4, {"pneuma": 0.042, "rhythm": 0.1}, {"water": 0.05}, {}, 0.0, ("perfusion",), {}),
    "orrery": (0.02, 0.0, 3, {"haem": 0.58}, {"salt": 0.01}, {"haem": 6.0}, 0.01, ("rhythm", "perfusion", "calm", "anatomy"), {"haem": 3}),
    "spinneret": (0.01, 0.0, 3, {"clotsilk": 0.667}, {"ichor": 13.3}, {"clotsilk": 8.0}, 0.0, ("rhythm", "anatomy"), {"clotsilk": 6}),
    "thorn": (0.01, 0.0, 3, {"serum": 1.0, "heat": 0.05}, {"towndust": 0.25}, {"serum": 6.0}, 0.0, ("rhythm", "anatomy"), {"serum": 12}),
    "bellows": (0.005, 0.0, 3, {"ichor": 35.0, "lumen": 0.23}, {"water": 0.04}, {"ichor": 300.0}, 0.005, ("rhythm", "perfusion", "anatomy"), {"ichor": 6}),
    "bloom": (0.02, 0.0, 3, {"bloom": 1.0}, {"ichor": 60.0}, {"bloom": 3.0}, 0.02, ("perfusion", "heat", "anatomy"), {"bloom": 3}),
    "orchard": (0.005, 0.004, 5, {}, {"gel": 0.05, "salt": 0.005, "water": 0.1, "haem": 1.0}, {}, 0.004, (), {"gel": 6}),
    "arbour": (0.005, 0.0, 5, {"medicine": 0.02}, {"geodes": 1.0, "clotsilk": 1.0, "ichor": 10.0, "medicine": 1.0}, {}, 0.01, ("hands",),
               {"medicine": 2, "clotsilk": 4}),
    "inmost": (0.02, 0.0, 4, {"flow": 1.0, "temper": 0.5, "lumen": 0.125}, {}, {}, 0.0, ("perfusion", "calm"), {"lumen": 1}),
    "lattice": (0.005, 0.005, 1, {"reckon": 0.05}, {"known": 0.0, "known_places": 0.0}, {}, 0.0, ("rhythm",), {}),
    "murmur": (0.005, 0.0, 1, {"calm": 0.4}, {}, {}, 0.0, (), {}),
    "galvanic": (0.0, 0.0, None, {"power": 0.075, "heat": 0.05, "lumen": 0.0}, {"salt": 0.02, "water": 0.1, "charge": 0.2}, {"lumen": 20.0}, 0.0,
                 ("rhythm", "grip"), {}),
    "stepmill": (0.005, 0.0, 4, {"torque": 0.15, "heat": 0.04}, {"crowns": 0.0}, {}, 0.0, ("rhythm", "tone", "grip"), {}),
    "galley": (0.005, 0.0, 4, {"sap": 0.055, "heat": 0.04}, {"crowns": 0.0}, {}, 0.0, ("rhythm", "tone", "grip"), {}),
    "yoke": (0.0, 0.0, None, {"water": 8.0, "heat": 0.08}, {}, {"water": 20.0}, 0.0, ("rhythm",), {}),
    "palate": (0.005, 0.0, 2, {"gel": 0.16, "salt": 0.03, "gel_q": 0.02, "home": 0.05}, {"food": 4.0, "water": 0.05}, {"salt": 6.0, "gel": 10.0}, 0.0,
               ("heat",), {"gel": 4, "salt": 10}),
    "somnarium": (0.005, 0.0, 5, {}, {}, {}, 0.004, (), {}),
    "mindseye": (0.02, 0.0, 1, {"designs": 0.15}, {"tools": 1.0}, {"designs": 3.0}, 0.0, ("rhythm",), {"designs": 1}),
    "mirrorhands": (0.01, 0.0, 1, {"hands": 0.25}, {}, {}, 0.0, (), {"hands": 1}),
    "throatway": (0.0, 0.002, 4, {}, {"pneuma": 0.02, "sap": 0.001, "plates": 0.025}, {}, 0.0, (), {}),
    "vigil": (0.0, 0.0, None, {"light": 1.0, "seen": 0.1, "lumen": 0.125}, {"water": 0.005}, {}, 0.002, (), {"lumen": 1}),
    "ganglion": (0.01, 0.0, 3, {"nerve": 1.0}, {}, {}, 0.0, (), {}),
}

WANTS = {
    "harvest": ("orrery", "spinneret", "thorn", "bellows", "bloom"), "labor": ("galvanic", "stepmill", "galley", "yoke"),
    "archive": ("lattice", "mimic", "lexicon", "mindseye"), "transport": ("carousel", "shelfward", "ignition", "lung"),
    "choir": ("lung", "inmost", "ganglion", "murmur", "consoler"),
}
CROWNED = ("stepmill", "galley")
CARE = ("orchard", "arbour", "somnarium")
# not distressing: audit D8's five, the Shelf Ward (a niche is holding, no procedure: the allocator rests women in the holding
# kinds that are not distressing, and tests/data/registry47_model.json has it so) and the fixtures
CALM = ("lavage", "drover", "orchard", "somnarium", "consoler", "shelfward", "tally", "censer", "carillon")
POSES = {"arbour": ("arbour", "healer")}

# the sentence a kind's pose stub is posed by (client_arch 5.3, errata 5.3)
POSE_NOTE = {
    "carousel": "standing on the weighing plate, her back to the ribbed cradle-plate, the arms at the sides",
    "shelfward": "free in her niche: sitting on its floor with her knees drawn up (lying down, or standing at the grille, comes with the kind)",
    "lavage": "walking on the moving floor, a loose loop at the right wrist",
    "drover": "walking the ring, the cuffed right wrist lifted a little toward its cord",
    "consoler": "seated on the bench beside the effigy, the hands in her lap",
    "mimic": "seated upright before the glass, the forearms along the rests",
    "lexicon": "seated upright under the horn, the forearms along the rests, the head a little bowed to the tray",
    "ignition": "standing on the pedestal, both hands forward on the waist-high globe",
    "lung": "reclined in the throne, the forearms along the rests",
    "orrery": "reclined on the couch, the arms a little out on their rests",
    "spinneret": "standing, her back to the board, the arms low and a little out along the spars",
    "thorn": "reclined in the trunk-chair, the forearms along its arms",
    "bellows": "lying on her back, the knees a little raised over the bolster",
    "bloom": "lying on her back, the arms at the sides",
    "orchard": "reclined on the couch facing the tree, the forearms along the rests",
    "arbour": "the patient: lying on the sloped board, her head raised",
    "healer": "the captive healer: standing at the board, both hands forward at work",
    "inmost": "reclined on the ribbed bone couch, the arms at the sides",
    "lattice": "seated upright on the tall throne, the forearms along the rests",
    "murmur": "seated upright under the cowl, the head a little bowed to the horn",
    "galvanic": "seated on the stool, the forearms forward on the cushions, the palms down",
    "stepmill": "climbing in place in her stall, the hands forward on the rail",
    "galley": "seated on the bench facing aft, the hands forward on the oar",
    "yoke": "standing at the beam's end, the hands up on the grips of the bar across her shoulders",
    "palate": "reclined in the fold, the head back on its rest, the forearms along the troughs",
    "somnarium": "lying on her back asleep, the arms at the sides",
    "mindseye": "reclined facing the slab, the forearms along the rests",
    "mirrorhands": "seated on the bench, the forearms forward into the glass sleeves",
    "throatway": "seated upright on the car's low padded seat, the knees up, the hands on them",
    "vigil": "standing in the glass, the arms at the sides",
    "ganglion": "seated upright against the spine-plate, the palms on the plates at her sides",
}

