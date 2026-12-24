"""The species catalogue: every animal of the world described by data.

An entry gives the body (half width `w`, height `h`, `mass`), the running speed and the bite, the temper the rest
of the game knows an animal by (prey / neutral / predator / hostile / undead / pet), the body plan the browser draws
(`model`), the base colour and the drops - and how the animal lives:

  diet      grazer, browser, carnivore or omnivore (grazers and browsers forage; hunters chase their `prey`)
  social    herd, pack, solitary, flock or pair, with the group sizes a group is born with (`group`)
  activity  diurnal, nocturnal or crepuscular (awake around dawn and dusk); asleep in cover the rest of the time
  habitat   the biomes it lives in (the generation-2 chunk generator's FAUNA table places it; see terrain2.py)
  aware     how far it sees in full daylight; `hear` scales how far it hears footsteps and noises; `fov` is its field
            of view in degrees (prey see nearly all round, hunters look ahead)
  flee      how close a person may come before it bolts (0: never); predators that hunt it are fled from further off
  fight     never (always runs), defend (fights back when hurt), territorial (warns, then charges anyone within
            `territory`), predator (hunts its prey; people only when starving - `man_eater` - or, for
            `night_hunter`s, when hungry in the dark) or hostile (attacks people on sight)
  hunt_at   how hungry (0..1) a hunter gets before it goes after its prey; `appetite` how fast hunger grows per game
            hour
  tame      None, "pet", "livestock" or "mount": whether animal feed tames it and it can be kept
  move      walk, swim (stays in water), fly (walks, takes to the air when startled; `soar`ing birds circle the sky by
            day at `alt` blocks, `hover`ing ones never land) or amphibious (at home in water and on land)
  seasons   season -> "hibernate" (asleep in a den all season) or "away" (gone, migrated, until it turns)
  rate      how fast its numbers grow back (logistic growth per game day, in the seasons listed in `breed`), with
            `litter` young at a birth
  range     the radius of a group's home range; `drop` the deepest drop it will step down; `climb` the speed of its
            hop up a block (0: it never hops); `endurance` seconds of flat-out running before it tires; `thirst` how
            fast it gets thirsty (1 = normal, 0 = never drinks)
  coat      season -> colour (snow hares and white foxes turn white in winter); `tint` how much a coat varies from
            one animal to the next; `spots` True (always spotted), False (never) or None (the genome decides)
  glow      the browser draws glowing markings (ember lizards)
  wild      False for kept animals and the things of the night: they are not part of the ecology

This module is pure data and pure functions (no game state), so the chunk generator's worker processes can import
it.  sentient/sim/creatures.py builds the legacy SPECIES tuples from it; every species id that ever existed stays.
"""

_BASE = dict(w=0.4, h=1.0, speed=4.0, mass=50.0, dmg=3, temper="neutral", model="quadruped", color=(128, 110, 90), drops=(),
             diet="grazer", social="solitary", group=(1, 1), activity="diurnal", habitat=(), aware=16.0, hear=1.0, fov=None,
             flee=10.0, fight="never", territory=0.0, prey=(), man_eater=None, night_hunter=False, hunt_at=0.45, appetite=0.02,
             tame=None, move="walk", soar=False, hover=False, alt=22.0, seasons=None, cover=True, rate=0.1, litter=(1, 2),
             breed=("spring", "summer"), range=None, drop=3, climb=8.1, endurance=10.0, thirst=1.0, coat=None, tint=0.3,
             spots=False, glow=False, wild=True)

_RANGE = {"herd": 30.0, "pack": 46.0, "solitary": 24.0, "flock": 30.0, "pair": 20.0}

SPECIES = {
    # ------------------------------------------------------------------ grazers and browsers of the wild
    "deer": dict(w=0.45, h=1.4, speed=4.2, mass=70, dmg=3, temper="prey", color=(150, 110, 70), drops=[("raw_venison", 2), ("hide", 1)],
                 diet="browser", social="herd", group=(3, 6), activity="crepuscular", aware=24, hear=1.3, flee=15, rate=0.12,
                 habitat=("plains", "meadow", "forest", "birch_forest", "taiga", "autumn_forest", "cherry_grove", "giant_taiga", "highlands"),
                 endurance=9),
    "elk": dict(w=0.55, h=1.8, speed=4.8, mass=320, dmg=7, temper="neutral", color=(122, 86, 54), drops=[("raw_venison", 3), ("hide", 2)],
                diet="browser", social="herd", group=(3, 7), activity="crepuscular", aware=26, hear=1.2, flee=16, fight="defend",
                habitat=("taiga", "snowy_taiga", "giant_taiga"), range=40, rate=0.08, litter=(1, 1), drop=2, endurance=11, tint=0.18),
    "rabbit": dict(w=0.2, h=0.45, speed=4.8, mass=3, dmg=0, temper="prey", model="small", color=(170, 150, 120), drops=[("raw_rabbit", 1)],
                   social="herd", group=(2, 4), activity="crepuscular", aware=14, hear=1.4, flee=8, tame="livestock", range=16,
                   habitat=("plains", "meadow", "birch_forest", "autumn_forest", "cherry_grove"), rate=0.4, litter=(2, 4), endurance=6),
    "snow_hare": dict(w=0.2, h=0.5, speed=5.2, mass=4, dmg=0, temper="prey", model="small", color=(150, 122, 92),
                      drops=[("raw_rabbit", 1), ("fur", 1)], social="pair", group=(1, 2), activity="crepuscular", aware=16, hear=1.4,
                      flee=9, habitat=("tundra", "snowy_taiga"), range=18, rate=0.4, litter=(2, 3), endurance=7,
                      coat={"winter": (244, 244, 248)}, tint=0.12),
    "horse": dict(w=0.55, h=1.7, speed=5.5, mass=400, dmg=4, temper="neutral", color=(110, 80, 50), drops=[("hide", 2)],
                  social="herd", group=(3, 6), aware=22, flee=11, fight="defend", tame="mount", habitat=("plains", "savanna", "highlands"),
                  range=40, rate=0.07, litter=(1, 1), drop=2, endurance=14, spots=None),
    "boar": dict(w=0.45, h=0.95, speed=3.8, mass=90, dmg=6, temper="neutral", color=(90, 70, 60), drops=[("raw_pork", 2), ("hide", 1)],
                 diet="omnivore", social="herd", group=(2, 5), activity="crepuscular", aware=14, flee=8, fight="defend", rate=0.15,
                 habitat=("plains", "forest", "dark_forest", "savanna", "autumn_forest", "bamboo_forest"), litter=(2, 4), endurance=8),
    "goat": dict(w=0.35, h=0.9, speed=4.0, mass=40, dmg=3, temper="neutral", color=(210, 200, 180), drops=[("raw_mutton", 1), ("milk", 1)],
                 social="herd", group=(2, 5), aware=18, flee=8, fight="defend", tame="livestock", habitat=("mountains", "snowy_peaks"),
                 range=26, rate=0.12, drop=4, climb=8.6, endurance=10, spots=None),
    "mountain_goat": dict(w=0.38, h=1.0, speed=4.4, mass=70, dmg=4, temper="neutral", color=(238, 236, 228),
                          drops=[("raw_mutton", 2), ("fur", 1)], social="herd", group=(3, 6), aware=24, flee=12, fight="defend",
                          habitat=("mountains", "snowy_peaks", "alpine_meadow", "highlands"), range=26, rate=0.1, drop=4, climb=8.8,
                          endurance=10, tint=0.08),
    "yak": dict(w=0.6, h=1.7, speed=3.4, mass=450, dmg=5, temper="neutral", color=(58, 44, 34), drops=[("raw_beef", 3), ("hide", 1), ("wool", 2)],
                social="herd", group=(3, 6), aware=18, flee=7, fight="defend", tame="livestock", habitat=("alpine_meadow", "highlands"),
                rate=0.06, litter=(1, 1), drop=2, endurance=8, tint=0.15),
    "camel": dict(w=0.55, h=2.0, speed=3.5, mass=450, dmg=3, temper="neutral", color=(200, 170, 110), drops=[("hide", 2)],
                  diet="browser", social="herd", group=(2, 4), aware=16, flee=7, fight="defend", tame="mount", habitat=("desert", "badlands"),
                  range=44, rate=0.05, litter=(1, 1), drop=2, endurance=20, thirst=0.25),
    "marmot": dict(w=0.25, h=0.45, speed=3.6, mass=5, dmg=1, temper="prey", model="small", color=(150, 115, 70),
                   drops=[("raw_rabbit", 1), ("fur", 1)], social="herd", group=(3, 5), aware=18, hear=1.2, flee=11,
                   habitat=("mountains", "alpine_meadow", "highlands"), range=14, seasons={"winter": "hibernate"}, rate=0.25,
                   litter=(2, 4), drop=4, endurance=5, tint=0.2),
    "red_panda": dict(w=0.25, h=0.55, speed=3.6, mass=5, dmg=2, temper="prey", model="small", color=(188, 78, 38), drops=[("fur", 1)],
                      diet="browser", social="pair", group=(1, 2), activity="crepuscular", aware=14, flee=8, habitat=("bamboo_forest",),
                      range=18, rate=0.08, endurance=6, tint=0.1),
    # ------------------------------------------------------------------ birds
    "parrot": dict(w=0.15, h=0.4, speed=4.0, mass=1, dmg=0, temper="prey", model="bird", color=(40, 180, 60), drops=[("feather", 2)],
                   diet="browser", social="flock", group=(3, 6), aware=18, hear=0.9, flee=8, move="fly", habitat=("jungle", "tropical_beach"),
                   rate=0.15, climb=0, endurance=30, tint=0.45),
    "crane": dict(w=0.3, h=1.5, speed=4.2, mass=6, dmg=2, temper="prey", model="bird", color=(226, 228, 230),
                  drops=[("feather", 2), ("raw_chicken", 1)], diet="omnivore", social="flock", group=(2, 5), aware=26, hear=0.9, flee=14,
                  prey=("frog",), hunt_at=0.5, move="fly", habitat=("swamp", "cherry_grove"), range=24, seasons={"winter": "away"},
                  rate=0.08, climb=0, endurance=30, tint=0.06),
    "pheasant": dict(w=0.2, h=0.55, speed=4.2, mass=2, dmg=0, temper="prey", model="bird", color=(190, 108, 40),
                     drops=[("raw_chicken", 1), ("feather", 2)], diet="omnivore", social="flock", group=(2, 4), aware=14, flee=6, move="fly",
                     habitat=("meadow", "autumn_forest", "cherry_grove", "bamboo_forest"), range=20, rate=0.25, litter=(2, 4), climb=0,
                     endurance=20, tint=0.12),
    "vulture": dict(w=0.3, h=0.7, speed=4.5, mass=8, dmg=2, temper="neutral", model="bird", color=(60, 50, 50), drops=[("feather", 2)],
                    diet="carnivore", social="flock", group=(1, 3), aware=40, hear=0.8, flee=10, move="fly", soar=True, alt=24,
                    habitat=("desert", "savanna", "badlands"), range=48, seasons={"winter": "away"}, rate=0.05, climb=0, endurance=60,
                    thirst=0.6),
    "chicken": dict(w=0.2, h=0.5, speed=3.0, mass=2, dmg=0, temper="prey", model="bird", color=(240, 240, 230),
                    drops=[("raw_chicken", 1), ("feather", 1), ("egg", 1)], diet="omnivore", social="flock", group=(3, 6), aware=10, flee=4,
                    tame="livestock", range=12, rate=0.25, litter=(1, 3), climb=0, wild=False),
    # ------------------------------------------------------------------ small things, water and shore
    "frog": dict(w=0.15, h=0.25, speed=3.0, mass=1, dmg=0, temper="prey", model="small", color=(60, 140, 60), drops=[],
                 diet="carnivore", social="herd", group=(2, 4), activity="nocturnal", aware=8, flee=4, move="amphibious",
                 habitat=("jungle", "swamp", "bamboo_forest"), range=10, seasons={"winter": "hibernate"}, rate=0.35, litter=(2, 4),
                 endurance=4, tint=0.25),
    "fish": dict(w=0.25, h=0.3, speed=3.0, mass=2, dmg=0, temper="prey", model="fish", color=(120, 150, 170), drops=[("raw_trout", 1)],
                 diet="omnivore", social="flock", group=(3, 6), aware=8, hear=0.5, flee=4, move="swim", habitat=("river", "ocean", "deep_ocean"),
                 range=16, cover=False, rate=0.35, litter=(2, 4), climb=0, endurance=8, thirst=0.0),
    "crab": dict(w=0.25, h=0.3, speed=2.5, mass=2, dmg=2, temper="neutral", model="insect", color=(200, 90, 50), drops=[("shell", 1)],
                 diet="omnivore", social="herd", group=(2, 4), activity="nocturnal", aware=8, flee=3, fight="territorial", territory=2.0,
                 habitat=("beach", "tropical_beach"), range=12, cover=False, rate=0.25, climb=0, endurance=4, thirst=0.0),
    "bee": dict(w=0.1, h=0.15, speed=3.0, mass=0.1, dmg=1, temper="neutral", model="insect", color=(230, 190, 40), drops=[],
                diet="browser", social="flock", group=(2, 4), aware=6, flee=0, fight="territorial", territory=2.5, move="fly", hover=True,
                habitat=("meadow", "cherry_grove"), range=12, cover=False, seasons={"winter": "away"}, rate=0.3, climb=0, endurance=60,
                thirst=0.0),
    "ember_lizard": dict(w=0.3, h=0.35, speed=3.8, mass=6, dmg=4, temper="neutral", model="reptile", color=(52, 40, 38),
                         drops=[("leather", 1), ("sulfur", 1)], diet="carnivore", social="solitary", group=(1, 2), aware=12, flee=5,
                         fight="territorial", territory=2.0, habitat=("volcanic",), range=14, cover=False, rate=0.12, climb=0, endurance=6,
                         thirst=0.4, tint=0.1, glow=True),
    "scorpion": dict(w=0.3, h=0.35, speed=3.0, mass=2, dmg=5, temper="predator", model="insect", color=(40, 30, 20), drops=[("snake_venom", 1)],
                     diet="carnivore", activity="nocturnal", aware=8, flee=0, fight="territorial", territory=2.5,
                     habitat=("desert", "badlands", "volcanic"), range=14, cover=False, rate=0.12, climb=0, endurance=4, thirst=0.3),
    # ------------------------------------------------------------------ hunters
    "wolf": dict(w=0.35, h=0.9, speed=5.0, mass=40, dmg=7, temper="predator", color=(120, 120, 120), drops=[("fur", 1), ("bone", 1)],
                 diet="carnivore", social="pack", group=(3, 5), activity="nocturnal", aware=28, flee=12, fight="predator",
                 prey=("deer", "elk", "rabbit", "snow_hare", "goat", "mountain_goat", "sheep", "marmot", "boar", "pheasant", "chicken"),
                 man_eater=0.85, night_hunter=True, hunt_at=0.4, habitat=("forest", "dark_forest", "taiga", "tundra", "mountains",
                                                                          "snowy_taiga", "giant_taiga"),
                 range=56, rate=0.07, litter=(2, 3), endurance=30),
    "fox": dict(w=0.25, h=0.6, speed=5.0, mass=8, dmg=3, temper="prey", color=(200, 110, 50), drops=[("fur", 1)], diet="omnivore",
                social="pair", group=(1, 2), activity="nocturnal", aware=18, flee=10, prey=("rabbit", "snow_hare", "marmot", "pheasant", "chicken", "frog"),
                habitat=("forest", "birch_forest", "taiga", "autumn_forest"), range=28, rate=0.12, litter=(1, 3), endurance=15),
    "white_fox": dict(w=0.25, h=0.6, speed=5.2, mass=7, dmg=3, temper="prey", color=(176, 158, 138), drops=[("fur", 2)], diet="carnivore",
                      social="pair", group=(1, 2), activity="crepuscular", aware=20, flee=11, prey=("snow_hare", "rabbit", "marmot", "pheasant"),
                      habitat=("tundra", "snowy_taiga"), range=30, rate=0.12, litter=(1, 3), endurance=15, coat={"winter": (240, 240, 244)},
                      tint=0.1),
    "bear": dict(w=0.6, h=1.5, speed=4.0, mass=250, dmg=14, temper="predator", color=(80, 60, 40), drops=[("fur", 2), ("raw_beef", 2)],
                 diet="omnivore", aware=18, flee=0, fight="territorial", territory=6.0, prey=("deer", "boar", "rabbit", "marmot"), hunt_at=0.6,
                 habitat=("dark_forest", "taiga", "giant_taiga"), range=32, seasons={"winter": "hibernate"}, rate=0.04, drop=2, endurance=8),
    "polar_bear": dict(w=0.65, h=1.6, speed=4.0, mass=300, dmg=16, temper="predator", color=(235, 235, 230), drops=[("fur", 3)],
                       diet="carnivore", aware=26, flee=0, fight="predator", prey=("snow_hare", "elk", "deer", "white_fox", "fox"),
                       man_eater=0.6, hunt_at=0.4, habitat=("tundra",), range=48, rate=0.04, drop=2, endurance=10, tint=0.08),
    "lion": dict(w=0.5, h=1.2, speed=5.5, mass=180, dmg=15, temper="predator", color=(200, 160, 90), drops=[("fur", 2)], diet="carnivore",
                 social="pack", group=(2, 4), activity="crepuscular", aware=26, flee=8, fight="predator", prey=("horse", "boar", "deer", "camel"),
                 man_eater=0.75, hunt_at=0.4, habitat=("savanna",), range=50, rate=0.05, litter=(1, 3), endurance=8),
    "jaguar": dict(w=0.45, h=0.9, speed=6.0, mass=90, dmg=12, temper="predator", color=(190, 150, 60), drops=[("fur", 2)], diet="carnivore",
                   activity="nocturnal", aware=22, flee=10, fight="predator", prey=("boar", "deer", "pheasant", "frog"), man_eater=0.8,
                   habitat=("jungle",), range=36, rate=0.05, endurance=7, spots=True),
    "crocodile": dict(w=0.6, h=0.6, speed=3.0, mass=300, dmg=16, temper="predator", model="reptile", color=(70, 90, 50), drops=[("leather", 2)],
                      diet="carnivore", activity="crepuscular", aware=14, flee=0, fight="territorial", territory=4.0,
                      prey=("deer", "boar", "crane", "frog", "horse"), hunt_at=0.5, move="amphibious", habitat=("swamp",), range=18,
                      cover=False, rate=0.03, drop=2, climb=0, endurance=5),
    "spider": dict(w=0.5, h=0.7, speed=4.5, mass=25, dmg=6, temper="predator", model="insect", color=(40, 40, 50), drops=[("thread", 3)],
                   diet="carnivore", activity="nocturnal", aware=12, flee=0, fight="predator", prey=("rabbit", "frog", "pheasant"),
                   night_hunter=True, hunt_at=0.4, habitat=("dark_forest",), range=20, rate=0.1, climb=0, endurance=8),
    "rad_hound": dict(w=0.4, h=0.9, speed=5.5, mass=45, dmg=9, temper="hostile", color=(120, 90, 80), drops=[("bone", 2), ("scrap_metal", 1)],
                      diet="carnivore", social="pack", group=(2, 4), activity="nocturnal", aware=22, flee=0, fight="hostile",
                      prey=("scavenger_rat",), habitat=("wasteland",), range=44, rate=0.08, litter=(1, 3), endurance=20),
    "scavenger_rat": dict(w=0.25, h=0.4, speed=4.5, mass=3, dmg=3, temper="hostile", model="small", color=(90, 80, 70), drops=[],
                          diet="omnivore", social="pack", group=(3, 6), activity="nocturnal", aware=14, flee=0, fight="hostile",
                          habitat=("wasteland",), range=20, rate=0.4, litter=(2, 4), endurance=10),
    # ------------------------------------------------------------------ kept animals (farms, the player's own)
    "cow": dict(w=0.55, h=1.4, speed=2.5, mass=500, dmg=3, temper="neutral", color=(120, 100, 90), drops=[("raw_beef", 3), ("hide", 1)],
                social="herd", group=(3, 6), aware=10, flee=3, fight="defend", tame="livestock", range=16, rate=0.06, litter=(1, 1), drop=2,
                spots=None, wild=False),
    "sheep": dict(w=0.45, h=1.1, speed=2.8, mass=70, dmg=1, temper="prey", color=(235, 235, 225), drops=[("raw_mutton", 2), ("wool", 2)],
                  social="herd", group=(3, 7), aware=12, flee=5, tame="livestock", range=16, rate=0.1, wild=False),
    "pig": dict(w=0.45, h=0.9, speed=2.8, mass=100, dmg=2, temper="neutral", color=(230, 160, 160), drops=[("raw_pork", 2)], diet="omnivore",
                social="herd", group=(2, 4), aware=10, flee=3, fight="defend", tame="livestock", range=14, rate=0.12, litter=(2, 4),
                spots=None, wild=False),
    "dog": dict(w=0.3, h=0.75, speed=5.5, mass=25, dmg=6, temper="pet", color=(150, 110, 70), drops=[], diet="carnivore", aware=20, flee=0,
                fight="defend", tame="pet", spots=None, wild=False),
    "cat": dict(w=0.2, h=0.45, speed=5.0, mass=4, dmg=3, temper="pet", color=(120, 120, 120), drops=[], diet="carnivore", aware=16, flee=0,
                fight="defend", tame="pet", spots=None, wild=False),
    # ------------------------------------------------------------------ the dead and the things of the night and the depths
    "risen_dead": dict(w=0.3, h=1.8, speed=2.4, mass=60, dmg=7, temper="undead", model="biped", color=(110, 130, 100), drops=[("bone", 2)],
                       diet="carnivore", activity="nocturnal", aware=24, flee=0, fight="hostile", cover=False, wild=False),
    "skeleton": dict(w=0.3, h=1.8, speed=3.0, mass=40, dmg=6, temper="undead", model="biped", color=(220, 220, 210),
                     drops=[("bone", 3), ("arrow", 2)], diet="carnivore", activity="nocturnal", aware=24, flee=0, fight="hostile", cover=False,
                     wild=False),
    "ghoul": dict(w=0.35, h=1.7, speed=4.2, mass=70, dmg=10, temper="undead", model="biped", color=(90, 100, 110), drops=[("bone", 2)],
                  diet="carnivore", activity="nocturnal", aware=24, flee=0, fight="hostile", cover=False, wild=False),
    "night_stalker": dict(w=0.4, h=2.1, speed=5.2, mass=90, dmg=13, temper="hostile", model="biped", color=(30, 30, 40), drops=[("fur", 1)],
                          diet="carnivore", activity="nocturnal", aware=24, flee=0, fight="hostile", cover=False, wild=False),
    "cave_crawler": dict(w=0.5, h=0.8, speed=4.6, mass=60, dmg=9, temper="hostile", model="insect", color=(70, 60, 80),
                         drops=[("glowcap", 1), ("thread", 2)], diet="carnivore", aware=24, flee=0, fight="hostile", cover=False, wild=False),
    # ------------------------------------------------------------------ of generation 4 (world/wild4.py FAUNA4 says who lives where):
    # the great herds of the plains
    "bison": dict(w=0.7, h=1.8, speed=4.4, mass=750, dmg=12, temper="neutral", color=(84, 58, 38), drops=[("raw_beef", 4), ("hide", 2), ("wool", 1)], social="herd", group=(5, 9), aware=18, flee=8, fight="defend",
                  habitat=("plains", "highlands"), range=56, rate=0.06, litter=(1, 1), drop=2, endurance=16, tint=0.14),
    "zebra": dict(w=0.5, h=1.5, speed=5.6, mass=320, dmg=6, temper="prey", color=(232, 228, 218), drops=[("raw_beef", 2), ("hide", 2)], social="herd", group=(4, 8), aware=26, hear=1.2, flee=13, fight="defend",
                  habitat=("savanna",), range=50, rate=0.08, litter=(1, 1), drop=2, endurance=14, tint=0.04),
    "giraffe": dict(w=0.75, h=4.3, speed=4.8, mass=1100, dmg=14, temper="neutral", color=(206, 160, 92), drops=[("raw_beef", 5), ("hide", 3)], diet="browser", social="herd", group=(2, 5), aware=40, flee=10, fight="defend",
                    habitat=("savanna",), range=50, rate=0.04, litter=(1, 1), drop=2, climb=8.6, endurance=12, tint=0.1),
    "elephant": dict(w=1.15, h=3.1, speed=3.8, mass=5000, dmg=26, temper="neutral", color=(122, 116, 112), drops=[("raw_beef", 8), ("hide", 5), ("bone", 4)], diet="browser", social="herd", group=(3, 6), aware=24, hear=1.6,
                     flee=0, fight="territorial", territory=5.0, habitat=("savanna", "jungle"), range=64, rate=0.02, litter=(1, 1), drop=2, climb=8.6, endurance=20, tint=0.08),
    # of the woods and the heights
    "squirrel": dict(w=0.14, h=0.35, speed=5.4, mass=0.6, dmg=0, temper="prey", model="small", color=(164, 88, 40), drops=[("fur", 1)], diet="browser", social="pair", group=(1, 3), aware=14, hear=1.3, flee=7,
                     habitat=("forest", "birch_forest", "autumn_forest", "giant_taiga"), range=16, seasons={"winter": "hibernate"}, rate=0.35, litter=(2, 4), drop=5, endurance=6, tint=0.3),
    "owl": dict(w=0.2, h=0.6, speed=5.0, mass=2, dmg=3, temper="prey", model="bird", color=(128, 98, 66), drops=[("feather", 2)], diet="carnivore", activity="nocturnal", aware=30, hear=2.0, flee=9, move="fly", alt=14.0,
                prey=("rabbit", "snow_hare", "marmot", "squirrel", "frog"), hunt_at=0.5, habitat=("forest", "dark_forest", "taiga", "giant_taiga"), range=40, rate=0.08, climb=0, endurance=60, tint=0.2),
    "eagle": dict(w=0.35, h=0.95, speed=6.5, mass=6, dmg=6, temper="prey", model="bird", color=(74, 52, 36), drops=[("feather", 3)], diet="carnivore", social="pair", group=(1, 2), aware=60, hear=0.9, flee=16, move="fly",
                  soar=True, alt=34.0, prey=("rabbit", "snow_hare", "marmot", "squirrel", "pheasant"), hunt_at=0.45, habitat=("mountains", "alpine_meadow", "highlands", "snowy_peaks"), range=80, rate=0.05, climb=0, endurance=90, tint=0.12),
    # of the shores and the water
    "gull": dict(w=0.2, h=0.5, speed=5.0, mass=1.2, dmg=1, temper="prey", model="bird", color=(240, 242, 244), drops=[("feather", 1)], diet="omnivore", social="flock", group=(3, 7), aware=20, flee=5, move="fly", soar=True, alt=16.0,
                 prey=("crab",), hunt_at=0.6, habitat=("beach", "tropical_beach"), range=50, rate=0.2, climb=0, endurance=60, tint=0.03),
    "duck": dict(w=0.22, h=0.5, speed=3.4, mass=1.3, dmg=0, temper="prey", model="bird", color=(120, 96, 70), drops=[("raw_chicken", 1), ("feather", 2)], diet="omnivore", social="flock", group=(3, 6), aware=16, flee=8, move="amphibious",
                 habitat=("river", "swamp", "plains", "meadow"), range=18, seasons={"winter": "away"}, rate=0.25, litter=(2, 5), climb=0, endurance=14, tint=0.1),
    "otter": dict(w=0.22, h=0.45, speed=4.6, mass=9, dmg=4, temper="prey", model="small", color=(96, 66, 44), drops=[("fur", 2)], diet="carnivore", social="pair", group=(2, 3), activity="crepuscular", aware=16, flee=8, move="amphibious",
                  prey=("fish", "frog"), hunt_at=0.45, habitat=("river", "forest", "taiga"), range=26, rate=0.12, litter=(1, 3), endurance=14, tint=0.12),
    "seal": dict(w=0.5, h=0.7, speed=3.0, mass=110, dmg=6, temper="neutral", model="reptile", color=(108, 110, 116), drops=[("hide", 2), ("raw_beef", 1)], diet="carnivore", social="herd", group=(3, 7), aware=16, flee=7, fight="defend",
                 move="amphibious", prey=("fish",), hunt_at=0.5, habitat=("beach", "tundra"), range=24, cover=False, rate=0.1, litter=(1, 1), drop=2, climb=0, endurance=10, tint=0.22),
    "sea_turtle": dict(w=0.5, h=0.5, speed=1.8, mass=90, dmg=2, temper="prey", model="reptile", color=(96, 116, 72), drops=[("bone", 1)], diet="grazer", social="solitary", group=(1, 2), aware=10, flee=3, move="amphibious",
                       habitat=("tropical_beach",), range=22, cover=False, rate=0.05, drop=2, climb=0, endurance=20, tint=0.14),
    "dolphin": dict(w=0.4, h=0.7, speed=7.0, mass=150, dmg=5, temper="neutral", model="fish", color=(110, 126, 142), drops=[("raw_trout", 4)], diet="carnivore", social="pack", group=(3, 6), aware=30, hear=2.0, flee=0, move="swim",
                    prey=("fish",), hunt_at=0.4, habitat=("ocean", "deep_ocean"), range=60, cover=False, rate=0.05, litter=(1, 1), climb=0, endurance=60, thirst=0.0, tint=0.08),
    "shark": dict(w=0.6, h=1.0, speed=6.0, mass=500, dmg=18, temper="predator", model="fish", color=(92, 104, 114), drops=[("raw_trout", 5), ("bone", 2)], diet="carnivore", aware=28, hear=1.4, flee=0, fight="predator", move="swim",
                  prey=("fish", "seal", "sea_turtle"), man_eater=0.55, hunt_at=0.35, habitat=("ocean", "deep_ocean"), range=70, cover=False, rate=0.03, litter=(1, 2), climb=0, endurance=60, thirst=0.0, tint=0.06),
    "whale": dict(w=1.9, h=3.4, speed=3.6, mass=30000, dmg=20, temper="neutral", model="fish", color=(62, 72, 88), drops=[("raw_beef", 12), ("bone", 8)], social="pair", group=(1, 2), aware=20, hear=2.4, flee=0, fight="defend", move="swim",
                  habitat=("deep_ocean",), range=110, cover=False, rate=0.01, litter=(1, 1), climb=0, endurance=120, thirst=0.0, tint=0.05),
    "jellyfish": dict(w=0.3, h=0.9, speed=0.7, mass=4, dmg=4, temper="neutral", model="jelly", color=(214, 150, 200), drops=[], social="flock", group=(4, 9), aware=3, hear=0.0, flee=0, fight="territorial", territory=0.9, move="swim",
                      habitat=("ocean", "deep_ocean"), range=20, cover=False, rate=0.3, litter=(2, 5), climb=0, endurance=60, thirst=0.0, tint=0.4, glow=True),
    # of the machine blight: what was animal once, and what never was
    "husk_stag": dict(w=0.5, h=1.95, speed=4.6, mass=260, dmg=11, temper="neutral", color=(54, 50, 50), drops=[("scrap_metal", 3), ("wire", 2), ("bone", 2)], diet="omnivore", social="herd", group=(2, 5), activity="nocturnal", aware=26,
                      hear=1.4, flee=6, fight="defend", habitat=("wasteland",), range=54, rate=0.05, litter=(1, 1), drop=2, endurance=24, thirst=0.2, tint=0.12, glow=True),
    "wire_crane": dict(w=0.4, h=2.6, speed=4.4, mass=40, dmg=9, temper="neutral", model="bird", color=(118, 106, 92), drops=[("wire", 3), ("scrap_metal", 1)], diet="carnivore", social="pair", group=(1, 3), aware=34, hear=1.2, flee=5,
                       fight="territorial", territory=2.4, prey=("scavenger_rat", "seam_tick"), hunt_at=0.4, habitat=("wasteland",), range=60, cover=False, rate=0.05, climb=8.6, endurance=30, thirst=0.0, tint=0.1, glow=True),
    "plate_tortoise": dict(w=0.95, h=1.35, speed=1.3, mass=1600, dmg=10, temper="neutral", color=(82, 74, 66), drops=[("scrap_metal", 6), ("gear", 2)], diet="omnivore", social="solitary", group=(1, 2), aware=9, hear=0.6, flee=0, fight="defend",
                           habitat=("wasteland",), range=30, cover=False, rate=0.02, litter=(1, 1), drop=2, endurance=90, thirst=0.0, tint=0.16, glow=True),
    "seam_tick": dict(w=0.35, h=0.45, speed=4.2, mass=8, dmg=5, temper="hostile", model="insect", color=(58, 34, 32), drops=[("wire", 1)], diet="carnivore", social="pack", group=(3, 6), activity="nocturnal", aware=16, hear=1.5, flee=0,
                      fight="hostile", prey=("husk_stag", "scavenger_rat"), habitat=("wasteland",), range=30, rate=0.25, litter=(2, 5), climb=8.2, endurance=14, thirst=0.0, tint=0.1, glow=True),
    "lamp_moth": dict(w=0.25, h=0.3, speed=2.6, mass=0.3, dmg=0, temper="prey", model="insect", color=(150, 132, 104), drops=[("glowcap", 1)], diet="omnivore", social="flock", group=(4, 8), activity="nocturnal", aware=8, flee=3, move="fly",
                      hover=True, habitat=("wasteland", "swamp"), range=22, cover=False, rate=0.4, litter=(2, 5), climb=0, endurance=60, thirst=0.0, tint=0.2, glow=True),
}
# the order of the legacy tuple (sentient/sim/creatures.py SPECIES, the client registry, NPC code)
LEGACY_FIELDS = ("w", "h", "speed", "mass", "dmg", "temper", "model", "color", "drops")
SEASONS = ("spring", "summer", "autumn", "winter")

_FULL = {}


def get(sp):
    """The full entry of a species (defaults filled in), or None for an unknown id."""
    d = _FULL.get(sp)
    if d is None:
        raw = SPECIES.get(sp)
        if raw is None:
            return None
        d = dict(_BASE)
        d.update(raw)
        d["id"] = sp
        d["drops"] = [tuple(x) for x in d["drops"]]
        d["prey"] = tuple(d["prey"])
        d["seasons"] = dict(d["seasons"] or {})
        d["coat"] = dict(d["coat"] or {})
        if d["range"] is None:
            d["range"] = _RANGE.get(d["social"], 24.0)
        if d["fov"] is None:
            d["fov"] = 210.0 if d["fight"] in ("predator", "hostile") else 300.0
        d.setdefault("walk", round(d["speed"] * 0.42, 2))
        # how well it sees in the dark, by when it is about
        d["night_eye"] = {"nocturnal": 1.0, "crepuscular": 0.8}.get(d["activity"], 0.45)
        d["hunter"] = bool(d["prey"]) and d["diet"] in ("carnivore", "omnivore")
        _FULL[sp] = d
    return d


def legacy(sp):
    d = get(sp)
    return tuple(d[k] if k != "drops" else list(d[k]) for k in LEGACY_FIELDS)


def legacy_table():
    return {sp: legacy(sp) for sp in SPECIES}


def group_range(sp):
    d = get(sp)
    return tuple(d["group"]) if d else (1, 1)


def lives_in_water(sp):
    d = get(sp)
    return bool(d and d["move"] == "swim")


def active_at(sp, hour):
    """Is this species awake and about at this hour of the day (0..24)?"""
    d = get(sp)
    act = d["activity"] if d else "diurnal"
    if act == "nocturnal":
        return hour >= 19.0 or hour < 6.0
    if act == "crepuscular":
        return 4.5 <= hour < 11.0 or 15.0 <= hour < 23.0
    return 6.0 <= hour < 19.5


def season_mode(sp, season):
    """What the species does in this season: None (lives as usual), "hibernate" or "away"."""
    d = get(sp)
    return (d["seasons"] or {}).get(season) if d else None


def coat_for(sp, season):
    """The seasonal coat colour of a species (None: its own colour all year)."""
    d = get(sp)
    return (d["coat"] or {}).get(season) if d else None


def breeds_in(sp, season):
    d = get(sp)
    return bool(d and season in d["breed"])


def predator_of(hunter, prey):
    d = get(hunter)
    return bool(d and prey in d["prey"])


def dangerous_to(a, b):
    """Does an animal of species `a` frighten one of species `b`?  Its hunters do, and so do the hostile things and
    big territorial beasts (a bear, a crocodile) - but nothing frightens its own kind."""
    if a == b:
        return False
    da, db = get(a), get(b)
    if da is None or db is None:
        return False
    if b in da["prey"]:
        return True
    if da["temper"] in ("hostile", "undead") and db["mass"] < da["mass"] * 4:
        return True
    return da["fight"] == "territorial" and da["mass"] >= 100 and db["mass"] < da["mass"]


def kill_wounds(sp, size=1.0):
    """How much biting it takes to bring an animal of this species down (hunting between animals)."""
    d = get(sp)
    m = (d["mass"] if d else 50.0) * size * size * size
    return 4.0 + max(0.1, m) ** 0.6 * 1.6
