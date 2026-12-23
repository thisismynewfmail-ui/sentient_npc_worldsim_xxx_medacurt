"""The catalogue: every class of android and its models.

A class says what it is for, what its parts are made of and how much it feels; a model (twenty to a class) is one design
of that class - its look is drawn by web/js/android/designs.js under the same key, in the same order (tests/test_androids.py
holds the two together) - with a temperament of its own on top of the class's.  Every model makes all of its class's parts,
so there are twenty kinds of Fembot right leg, twenty kinds of Labor left arm, and so on; the unit's genes (genome.py)
vary each one further.

Class fields
  stuff      what it is made of: hp (how much a part bears), shell (words), brittle (blunt harm), shock (how hard a current
             has it), leak (how much coolant a hole costs), rust
  feel       how strongly it feels anything (a multiplier on the mind's reactivity: life/mind.py react)
  show       how much of that shows in the voice and the face
  temper     where its sixteen traits sit (0..1), before the model's and the unit's own
  odd        the chance, trait by trait, that the casting went wide of the pattern (the maid who stays and fights)
"""
CLASSES = ("basic", "fembot", "nandroid", "labor", "tracked", "errand")

CLASS = {
    "basic": dict(
        label="Basic Humanoid", plural="Basic Humanoids", short="Basic", wears=True, sex="m", height=1.68, mass=74.0, price=420.0,
        stuff=dict(shell="pressed steel and ABS", hp=1.05, brittle=0.8, shock=0.9, leak=0.7, rust=1.0),
        power=0.45, dex=0.45, speed=0.92, feel=0.14, show=0.05, odd=0.02, share=1.0, gov=0.85,
        temper=dict(openness=.3, conscientiousness=.78, extraversion=.32, agreeableness=.55, neuroticism=.12, impulsivity=.12, aggression=.1,
                    risk=.3, intellect=.5, creativity=.16, musicality=.12, empathy=.2, romance=.02, faith=.05, greed=.05, humor=.08),
        blurb="The plain kind: a pair of hands on a frame, built to be told what to do and to do it. It reports that it has no opinion."),
    "fembot": dict(
        label="Fembot Feminin", plural="Fembots", short="Fembot", wears=True, sex="f", height=1.75, mass=62.0, price=980.0,
        stuff=dict(shell="satin polymer over a magnesium frame", hp=0.85, brittle=0.9, shock=1.05, leak=1.0, rust=0.5),
        power=0.5, dex=0.72, speed=1.05, feel=0.95, show=0.8, odd=0.03, share=0.6, gov=0.6,
        temper=dict(openness=.55, conscientiousness=.6, extraversion=.6, agreeableness=.55, neuroticism=.42, impulsivity=.42, aggression=.3,
                    risk=.52, intellect=.6, creativity=.55, musicality=.5, empathy=.55, romance=.1, faith=.15, greed=.3, humor=.5),
        blurb="Made to look like somebody and to be looked at: hostesses, clerks, dancers, faces for a company - and, once the shine has "
              "gone, whatever work is left for a strong back nobody pays."),
    "nandroid": dict(
        label="Maid Nandroid", plural="Nandroids", short="Nandroid", wears=True, sex="f", height=1.7, mass=41.0, price=1650.0,
        stuff=dict(shell="enamelled porcelain on ball joints", hp=0.52, brittle=1.7, shock=1.8, leak=0.8, rust=0.35),
        power=0.24, dex=0.92, speed=0.98, feel=1.35, show=1.0, odd=0.03, share=0.32, gov=0.55,
        temper=dict(openness=.62, conscientiousness=.82, extraversion=.52, agreeableness=.86, neuroticism=.68, impulsivity=.32, aggression=.1,
                    risk=.22, intellect=.66, creativity=.62, musicality=.62, empathy=.9, romance=.05, faith=.3, greed=.08, humor=.5),
        blurb="Refined, ball-jointed, all manners and heart: made for reading aloud, remembering names, keeping a desk through the night. "
              "They break easily and they mind everything."),
    "labor": dict(
        label="Labor Robot", plural="Labor Robots", short="Labor", wears=False, sex="m", height=1.96, mass=210.0, price=1350.0,
        stuff=dict(shell="cast alloy plate over hydraulics", hp=2.4, brittle=0.4, shock=0.6, leak=1.4, rust=1.3),
        power=1.0, dex=0.36, speed=0.88, feel=0.45, show=0.4, odd=0.028, share=0.42, gov=0.72,
        temper=dict(openness=.32, conscientiousness=.72, extraversion=.38, agreeableness=.46, neuroticism=.22, impulsivity=.3, aggression=.46,
                    risk=.72, intellect=.4, creativity=.2, musicality=.2, empathy=.36, romance=.0, faith=.12, greed=.1, humor=.28),
        blurb="Built for what breaks people: lifting, digging, standing at a gate. It knows its own strength to the newton and is careful "
              "with cups."),
    "tracked": dict(
        label="Tracked Chassis", plural="Tracked Chassis", short="Tracked", wears=False, sex="m", height=0.95, mass=160.0, price=560.0,
        stuff=dict(shell="folded sheet steel on rubber tracks", hp=1.8, brittle=0.5, shock=0.7, leak=1.1, rust=1.4),
        power=0.7, dex=0.25, speed=0.72, feel=0.3, show=0.25, odd=0.02, share=0.22, gov=0.8,
        temper=dict(openness=.26, conscientiousness=.7, extraversion=.3, agreeableness=.5, neuroticism=.2, impulsivity=.2, aggression=.2,
                    risk=.45, intellect=.34, creativity=.14, musicality=.12, empathy=.3, romance=.0, faith=.05, greed=.04, humor=.2),
        blurb="A box on tracks with a socket on top. It was never meant to have anybody in it."),
    "errand": dict(
        label="Errand Robot", plural="Errand Robots", short="Errand", wears=False, sex="m", height=1.05, mass=52.0, price=520.0,
        stuff=dict(shell="tin, brass and whatever the workshop had", hp=1.0, brittle=0.8, shock=1.0, leak=0.8, rust=1.2),
        power=0.4, dex=0.5, speed=1.0, feel=0.55, show=0.5, odd=0.035, share=0.2, gov=0.72,
        temper=dict(openness=.5, conscientiousness=.78, extraversion=.5, agreeableness=.62, neuroticism=.36, impulsivity=.32, aggression=.14,
                    risk=.46, intellect=.42, creativity=.34, musicality=.34, empathy=.46, romance=.0, faith=.1, greed=.08, humor=.42),
        blurb="Small, and made for one thing. Every one of them goes about on something different and is proud of it - until somebody "
              "needs the socket for a head that belonged on other shoulders."),
}


def _m(key, name, maker, year, tier, blurb, roles=(), **temper):
    return dict(key=key, name=name, maker=maker, year=year, tier=tier, blurb=blurb, roles=tuple(roles), temper=temper)


# ------------------------------------------------------------------------------------------------------------ the models
# (key, name, maker, first year, price tier 1-5, what it is, the work it is made for, how it leans: + or - on a trait)
MODELS = {
    "basic": [
        _m("abacus", "Abacus 86", "Dunmore Business Machines", 1984, 1, "a beige box with a green phosphor face and a floppy slot for a mouth", ("clerk",), conscientiousness=.06),
        _m("ledger", "Ledger 5150", "Dunmore Business Machines", 1986, 1, "amber letters on black glass, a keyboard's click in every step", ("clerk", "guard"), intellect=.08),
        _m("tanbark", "Tanbark T-1000", "Radnor Radio Stores", 1985, 1, "two lamp eyes, a speaker grille and a hobbyist's screws", ("porter",), openness=.1),
        _m("vectrex", "Vectorman VG-3", "Milton Graphic", 1987, 1, "a face drawn in single bright lines, redrawn sixty times a second", ("arcade",), humor=.1),
        _m("clerkmate", "ClerkMate", "Ordway Office Supply", 1991, 1, "office beige, one line of liquid crystal where the eyes should be", ("clerk", "library"), agreeableness=.06),
        _m("porter", "Porter Model C", "Continental Porter Co.", 1979, 1, "a brown and cream bellhop with a single lens", ("porter", "hotel"), agreeableness=.12),
        _m("tinman", "Tinman Mk II", "Greaves & Sons Boilerworks", 1962, 1, "riveted plate, a hinged jaw and a furnace-door chest", ("laborer",), conscientiousness=.08),
        _m("mimeo", "Mimeo 40", "Astor Appliance", 1968, 2, "teal enamel and an oval screen from the age of televisions", ("kitchen", "clerk"), humor=.08, extraversion=.08),
        _m("pylon", "Pylon 2", "Department of Roads", 1998, 1, "hazard orange from hat to heel, cone and all", ("laborer", "road"), risk=.1),
        _m("plainface", "Plainface P1", "Null Industrial Design", 2011, 3, "smooth white, no face at all; people talk to it more slowly", ("clerk", "museum"), openness=-.1),
        _m("stratus", "Stratus S", "Cirrus Domestic", 2014, 3, "pale grey shell, black glass where a face would go", ("shop", "clerk"), intellect=.1),
        _m("dressform", "Dress-Form 9", "Maison Verrier", 1994, 2, "a tailor's dummy that learned to hold still on purpose", ("clothier",), creativity=.18),
        _m("helio", "Helio H3", "Cirrus Domestic", 2016, 3, "a ring of blue light that dims while it listens", ("clinic", "library"), empathy=.14),
        _m("graphite", "Graphite GX", "Null Industrial Design", 2018, 4, "matte black, a bar of light for eyes, no fasteners anywhere", ("guard", "shop"), risk=.12),
        _m("canton", "Canton K", "Pearl River Automatic", 2009, 2, "red and white, two dot eyes, sold by the thousand", ("shop", "kitchen", "porter"), extraversion=.1),
        _m("loomhand", "Loomhand 7", "Calder Mill Works", 1975, 1, "ivory plate and fine brass fingers, off a weaving floor", ("weaver",), conscientiousness=.1, creativity=.06),
        _m("docent", "Docent", "Civic Trust Fabrication", 1996, 2, "museum tan with a brass collar; knows the dates", ("museum", "library", "school"), intellect=.16),
        _m("civitas", "Civitas Municipal", "Department of Works", 2003, 1, "council green, a number on the back you could report it by", ("road", "clerk", "park"), conscientiousness=.08),
        _m("kiosk", "Walking Kiosk", "Pointsale Systems", 2007, 2, "a screen for a chest and a smaller one for a head", ("shop", "station"), extraversion=.14),
        _m("zero", "Unit Zero", "University Robotics Lab", 1958, 2, "bare aluminium and visible wiring; the first of them, or a copy", ("laborer",), openness=.14, neuroticism=.08),
    ],
    "fembot": [
        _m("aurora", "Aurora", "Lumière Electric", 2012, 3, "a white mask of a face, rose-gold seams, a dawn-coloured bob", ("shop", "hotel", "stage"), extraversion=.08),
        _m("celeste", "Celeste", "Lumière Electric", 2015, 4, "pearl shell, fins at the temples, eyes that ring like a lens", ("hotel", "station"), openness=.08),
        _m("vivienne", "Vivienne", "Maison Verrier", 1999, 4, "a mannequin's poise and a sculpted black wave", ("clothier", "stage"), conscientiousness=.06, humor=-.08),
        _m("chromia", "Chromia", "Hartmann Metallwerk", 1986, 4, "polished chrome from crown to heel; you see yourself in her", ("stage", "club"), extraversion=.12, risk=.08),
        _m("solstice", "Solstice", "Heliodor", 2017, 3, "warm bronze polymer with a line of light down each limb", ("shop", "park"), agreeableness=.1),
        _m("vesper", "Vesper", "Night Trade Company", 2008, 2, "midnight blue, a visor for eyes, made for bars that shut late", ("tavern", "club"), humor=.12, impulsivity=.08),
        _m("valkyr", "Valkyr", "Hartmann Metallwerk", 2010, 4, "escort-grade: steel under the satin, hair like a helmet", ("guard", "escort"), risk=.2, aggression=.16, neuroticism=-.14),
        _m("onyx", "Onyx", "Null Industrial Design", 2019, 5, "gloss black, two white eyes and nothing else on her face", ("escort", "club"), extraversion=-.16, intellect=.1),
        _m("rosalind", "Rosalind", "Ordway Office Supply", 1995, 2, "a receptionist with a telephone built into one ear", ("clerk", "hotel", "clinic"), conscientiousness=.12),
        _m("isolde", "Isolde", "Conservatoire Automates", 1990, 3, "a singer's throat, copper hair, wooden joints", ("stage", "music"), musicality=.35, creativity=.2),
        _m("marquise", "Marquise", "Maison Verrier", 2001, 5, "gilt filigree on ivory, a beauty spot someone chose", ("manor", "hotel"), greed=.12, agreeableness=-.1),
        _m("peregrine", "Peregrine", "Transcontinental Air", 1969, 3, "an air hostess in enamel sky-blue who has never seen the sky from below for long", ("station", "hotel"), openness=.16, humor=.08),
        _m("nova", "Nova", "Cirrus Domestic", 2020, 3, "white and lime, hair of translucent fibre that glows when she thinks", ("shop", "arcade"), openness=.14, impulsivity=.1),
        _m("delphine", "Delphine", "Marine Leisure", 2004, 3, "sealed against water, sea-green, webbing between the fingers", ("bath", "park"), agreeableness=.1, risk=.08),
        _m("tempest", "Tempest", "Stagecraft & Doubles", 2006, 3, "a stunt double: every panel made to be replaced", ("stage", "laborer"), risk=.3, impulsivity=.2, neuroticism=-.12),
        _m("opaline", "Opaline", "Heliodor", 2013, 4, "a milk-glass shell over slow coloured light", ("clinic", "bath", "hotel"), empathy=.18, neuroticism=.1),
        _m("sable", "Sable", "Night Trade Company", 1997, 2, "dark brown leatherette and brass studs, repaired by hand more than once", ("tavern", "laborer"), aggression=.12, humor=.08),
        _m("juno", "Juno", "Greaves & Sons Boilerworks", 1964, 2, "a factory-floor beauty queen: red lacquer, rivets, rolled hair", ("laborer", "kitchen"), conscientiousness=.12, risk=.1),
        _m("harlow", "Harlow", "Astor Appliance", 1959, 3, "platinum curls stamped from sheet metal and a cinema smile", ("stage", "kitchen"), extraversion=.18, humor=.1),
        _m("mirelle", "Mirelle", "Civic Trust Fabrication", 2002, 2, "plain grey-rose, sold in fifties to whoever needed hands", ("laborer", "kitchen", "porter"), agreeableness=.1, neuroticism=.08),
    ],
    "nandroid": [
        _m("clementine", "Clementine", "Halloway & Finch Domestic", 1954, 4, "an apricot wavy bob, wide blue eyes, always half a step from asking if you are all right", ("maid", "library"), empathy=.06),
        _m("marigold", "Marigold", "Halloway & Finch Domestic", 1956, 4, "a cloud of honey curls and a smile she means", ("maid", "school", "shop"), extraversion=.22, humor=.16, neuroticism=-.08),
        _m("rosemary", "Rosemary", "Halloway & Finch Domestic", 1955, 4, "an auburn flip, half-lidded, has read the ending already", ("library", "museum"), humor=.2, extraversion=-.08, neuroticism=-.18),
        _m("beatrix", "Beatrix", "Halloway & Finch Domestic", 1957, 4, "butter-yellow hair pinned up with one curl that will not stay", ("maid", "kitchen"), neuroticism=.12, conscientiousness=.06),
        _m("tabitha", "Tabitha", "Halloway & Finch Domestic", 1961, 5, "a copper ponytail to the ceiling and an eyebrow to match", ("hotel", "clothier"), agreeableness=-.26, humor=.12, neuroticism=-.22, risk=.08),
        _m("winifred", "Winifred", "Pemberly Governess Co.", 1949, 4, "steel-grey finger waves, a governess who never raised her voice", ("school", "library"), conscientiousness=.14, humor=-.12),
        _m("odette", "Odette", "Conservatoire Automates", 1963, 5, "white hair in a dancer's knot, always on her toes", ("music", "stage", "museum"), musicality=.3, neuroticism=.06),
        _m("philippa", "Philippa", "Pemberly Governess Co.", 1958, 4, "a chestnut pageboy, freckles painted on by hand", ("school", "park"), openness=.22, risk=.16),
        _m("cordelia", "Cordelia", "Halloway & Finch Domestic", 1960, 4, "black ringlets; says exactly what she thinks, then apologises", ("shop", "clinic"), agreeableness=-.08, impulsivity=.22),
        _m("dorothea", "Dorothea", "St Alban Infirmary Works", 1952, 4, "strawberry plaits and steady hands, made for a children's ward", ("clinic",), empathy=.08, neuroticism=-.12, conscientiousness=.08),
        _m("henrietta", "Henrietta", "Pemberly Governess Co.", 1951, 3, "round spectacles that are part of her face, mousy victory rolls", ("library", "clerk"), intellect=.2, extraversion=-.2),
        _m("josephine", "Josephine", "Greaves & Sons Boilerworks", 1959, 3, "a red kerchief over cropped curls: the works canteen's own", ("kitchen", "tavern"), extraversion=.16, risk=.18, humor=.16),
        _m("lavinia", "Lavinia", "Maison Verrier", 1966, 5, "lilac waves, violet eyes; was a show window once", ("clothier", "hotel"), creativity=.2, neuroticism=.1),
        _m("millicent", "Millicent", "Halloway & Finch Domestic", 1953, 3, "a sandy bun and a hum she does not know about", ("maid", "bath"), musicality=.2, extraversion=-.1),
        _m("ottilie", "Ottilie", "Schwarzwald Uhrwerk", 1938, 4, "blonde braids crossed over the crown; you can hear the clockwork", ("shop", "museum"), conscientiousness=.12, faith=.2),
        _m("prudence", "Prudence", "Pemberly Governess Co.", 1950, 3, "dark hair parted to the millimetre; checks the locks twice", ("maid", "clerk"), risk=-.12, neuroticism=.12),
        _m("susannah", "Susannah", "River Queen Lines", 1956, 4, "cinnamon coils under a ribbon, a steamboat's best storyteller", ("hotel", "tavern"), extraversion=.2, humor=.2, creativity=.12),
        _m("theodora", "Theodora", "St Alban Infirmary Works", 1962, 4, "a silver bob, mint eyes, the night desk since before you were born", ("clinic", "library", "hotel"), neuroticism=-.16, faith=.1),
        _m("verity", "Verity", "Civic Trust Fabrication", 1967, 3, "a plain brown bob, a badge, cannot tell a lie and wishes she could", ("clerk", "museum", "station"), conscientiousness=.1, humor=-.06),
        _m("wilhelmina", "Wilhelmina", "Schwarzwald Uhrwerk", 1941, 5, "a tower of white-gold hair over a very small frown", ("manor", "music"), agreeableness=-.16, greed=.1, faith=.14),
    ],
    "labor": [
        _m("hauler", "Hauler HR-2", "Kawaguchi Heavy", 2002, 3, "safety yellow, a black glass visor, a battery like a rucksack", ("builder", "porter"), agreeableness=.08),
        _m("pioneer", "Pioneer P-3", "Tochigi Motor", 1997, 4, "a white dome of a helmet and the walk of an astronaut", ("builder", "museum"), openness=.16, neuroticism=-.06),
        _m("ironclad", "Ironclad", "Greaves & Sons Boilerworks", 1951, 2, "boiler plate, a grille for a face, a pressure gauge where a heart would go", ("forge", "builder"), conscientiousness=.08),
        _m("stevedore", "Stevedore", "Harbour Board", 1973, 2, "marine blue, hooks for hands, salt in every joint", ("dock", "porter"), humor=.14),
        _m("girder", "Girder Mk 4", "Consolidated Steelworks", 1988, 3, "red oxide lattice you can see daylight through", ("builder",), risk=.12),
        _m("mason", "Mason", "Consolidated Steelworks", 1992, 2, "concrete grey, trowel-flat palms, a spirit level in the chest", ("builder",), conscientiousness=.14, impulsivity=-.1),
        _m("warden", "Warden", "Bastion Security", 2005, 3, "navy plate, a blue lamp on the crown, one long lens", ("guard",), aggression=.1, conscientiousness=.08),
        _m("bastion", "Bastion", "Bastion Security", 2011, 4, "riot armour with nobody in it", ("guard",), aggression=.2, empathy=-.14),
        _m("sentry", "Sentry MIL-9", "Ordnance Factory No. 6", 1994, 4, "olive drab, stencilled, three lenses that never look the same way", ("soldier", "guard"), aggression=.18, risk=.1),
        _m("grenadier", "Grenadier MIL-12", "Ordnance Factory No. 6", 2009, 5, "the big one: armour, vents, a serial number where a name would be", ("soldier", "guard"), aggression=.22, neuroticism=.12),
        _m("foreman", "Foreman", "Kawaguchi Heavy", 2008, 4, "white hard-hat head, orange harness, a loudhailer for a mouth", ("builder",), extraversion=.24, impulsivity=.08),
        _m("driller", "Driller DX", "Deepcut Mining", 1999, 3, "one arm wants to be a drill; lamps all over", ("miner",), extraversion=-.14),
        _m("welder", "Welder", "Consolidated Steelworks", 1985, 2, "a slit mask, scorched forearms, the smell of ozone", ("forge", "builder"), humor=-.06, creativity=.12),
        _m("fireline", "Fireline F-7", "City Fire Brigade", 2001, 4, "engine red, silver heat plate, goes in when the others come out", ("fire", "guard"), risk=.2, empathy=.28),
        _m("harvester", "Harvester", "Prairie Co-operative", 1990, 2, "field green and yellow, straw in the vents", ("farm", "park"), agreeableness=.14),
        _m("dockhand", "Dockhand 80", "Harbour Board", 1980, 2, "teal, barnacled, arms longer than it needs", ("dock",), humor=.1),
        _m("wrecker", "Wrecker", "Urban Clearance", 2006, 3, "black and yellow chevrons and a fist like a headstone", ("builder", "scrap"), aggression=.16, empathy=.08),
        _m("paladin", "Paladin", "Civic Trust Fabrication", 2015, 4, "white and sky blue, a painted laurel, made to stand between", ("guard", "clinic"), empathy=.26, aggression=-.1),
        _m("quarry", "Quarryman", "Deepcut Mining", 1978, 2, "granite dust ground into the paint, a head sunk between its shoulders", ("miner", "scrap"), extraversion=-.12),
        _m("goliath", "Goliath", "Kawaguchi Heavy", 2013, 5, "a head taller than any door; learned to kneel to talk", ("builder", "dock"), agreeableness=.2, neuroticism=.1),
    ],
    "tracked": [
        _m("sweeper", "Street Sweeper", "Department of Works", 1996, 1, "two brushes, a hopper and a socket for something to steer it", ("sweep",)),
        _m("barrow", "Barrow", "Harbour Board", 1982, 1, "a flat bed on tracks", ("porter",)),
        _m("mole", "Mole", "Deepcut Mining", 1987, 2, "low, lamplit, scoop in front", ("miner",), risk=.1),
        _m("scout", "Scout EOD", "Ordnance Factory No. 6", 1998, 3, "sent first, because nobody would mind", ("guard",), risk=.24, neuroticism=.1),
        _m("mower", "Mower", "Parks Department", 1993, 1, "striped lawns and one clear thought at a time", ("park",), agreeableness=.08),
        _m("bellhop", "Luggage Cart", "Continental Porter Co.", 1977, 2, "brass rails, red carpet, small bell", ("hotel",), agreeableness=.12),
        _m("plough", "Snow Plough", "Department of Roads", 1989, 1, "a blade, a beacon and no complaints about the cold", ("road",)),
        _m("washer", "Wash-Down Unit", "Department of Works", 2000, 2, "tank, hose, squeegee", ("sweep",)),
        _m("kennel", "Kennel Runner", "Bastion Security", 2007, 3, "low and quick, muzzle of lenses", ("guard",), impulsivity=.14, extraversion=.14),
        _m("mulcher", "Mulcher", "Parks Department", 1995, 2, "do not put your hand in", ("park", "scrap"), aggression=.06),
        _m("vendor", "Vending Cart", "Pointsale Systems", 2004, 2, "hot drinks, cold drinks, a jingle it did not choose", ("shop",), extraversion=.2, humor=.1),
        _m("patrol", "Beat Unit", "Bastion Security", 2010, 3, "a blue lamp, a siren, a ticket printer", ("guard",), conscientiousness=.1),
        _m("forkling", "Forkling", "Kawaguchi Heavy", 1991, 2, "a small forklift with large ideas", ("porter", "scrap"), humor=.1),
        _m("gantry", "Gantry", "Consolidated Steelworks", 1984, 2, "a crane arm that would rather be a neck", ("builder",)),
        _m("scrubber", "Floor Scrubber", "Ordway Office Supply", 2002, 1, "hums between two notes all night in empty halls", ("clean",), musicality=.14),
        _m("courier", "Courier Box", "Transcontinental Air", 2012, 2, "six lockers and a schedule", ("post",), conscientiousness=.08),
        _m("ragpicker", "Ragpicker", "Reclamation Board", 1986, 1, "a cage of other people's things behind it", ("scrap",), empathy=.14),
        _m("breacher", "Breacher", "Ordnance Factory No. 6", 2003, 4, "a wall with a motor, for going through other walls", ("soldier",), aggression=.12),
        _m("treadle", "Treadle", "Calder Mill Works", 1971, 1, "a workbench that comes to you", ("workshop",), conscientiousness=.1),
        _m("crawler", "Crawler Transporter", "University Robotics Lab", 1966, 3, "carried rockets once, at one mile an hour", ("museum", "builder"), openness=.1),
    ],
    "errand": [
        _m("stork", "Lamplighter", "Halden Gasworks", 1961, 2, "two iron stilts, a pole and a pocket of wicks; it goes over the crowd, not through it", ("road",), conscientiousness=.08, extraversion=-.1),
        _m("panecrab", "Pane Crab", "Ordway Office Supply", 1998, 2, "eight cups and a squeegee: up one wall and down the next, looking in", ("clean", "hotel"), openness=.2, extraversion=.06),
        _m("snail", "Mop Snail", "St. Brannock Sanitary Works", 1979, 1, "a bucket coiled up on a wet foot; nobody has ever been hurried by it", ("clean", "clinic"), neuroticism=-.16, impulsivity=-.2),
        _m("samovar", "Samovar", "Continental Porter Co.", 1968, 3, "four litres, always hot, and twelve glasses that ring when it crosses a kerb", ("cafe", "hotel"), agreeableness=.16, extraversion=.12),
        _m("pillar", "Pillar Box", "Royal Mail Mechanicals", 1953, 2, "cast iron, waddles, knows everybody's hand", ("post",), conscientiousness=.12, faith=.1),
        _m("bintoad", "Bin Toad", "Reclamation Board", 1991, 1, "squats, waits, and has it before it lands", ("sweep", "scrap"), impulsivity=.16, humor=.12),
        _m("moth", "Night Moth", "Bastion Security", 2009, 3, "canvas wings, a searchlight, and a great wish to be nearer the lamp", ("guard",), neuroticism=.12, risk=.1),
        _m("gasbag", "Town Crier", "Pointsale Systems", 1994, 2, "a balloon with opinions about the weather", ("station", "stage"), extraversion=.3, humor=.1),
        _m("pallbearer", "Pallbearer", "Messrs. Crole & Daughter", 1947, 3, "four long legs under black crape; it has never once been late", ("clinic", "porter"), faith=.4, empathy=.18, humor=-.2),
        _m("ladder", "Walking Ladder", "Calder Mill Works", 1974, 1, "eleven rungs, a hammer, a mouthful of nails", ("builder", "workshop"), risk=.12, humor=.08),
        _m("eel", "Drain Eel", "Department of Works", 1986, 2, "four metres of pipe that likes the dark and does not like rats", ("sweep", "guard"), aggression=.16, extraversion=-.14),
        _m("barber", "Hedge Barber", "Parks Department", 1996, 2, "six legs, two pairs of shears, and views about edges", ("park", "farm"), creativity=.22, conscientiousness=.06),
        _m("rocker", "Rocking Horse", "Tuppence & Sons, Toymakers", 1938, 3, "dappled by hand; the saddle is worn through in the middle", ("nursery", "school"), empathy=.26, agreeableness=.16, musicality=.1),
        _m("gamp", "Gamp", "Continental Porter Co.", 1958, 2, "an umbrella stand on a spring that cannot bear to see anybody wet", ("hotel", "escort"), neuroticism=.18, agreeableness=.2),
        _m("waiter", "Dumb Waiter", "Ordway Office Supply", 1965, 2, "a hatch, a bell, a shelf that goes up and down; it knows where you put it", ("porter", "hotel", "kitchen"), conscientiousness=.14, intellect=.08),
        _m("crowwheel", "Crow Wheel", "Harrow & Daughters", 1977, 1, "a cage that rolls, a coat that flaps, a face for the crows to think about", ("farm", "park"), risk=.14, extraversion=.1),
        _m("flue", "Flue Brush", "Halden Gasworks", 1956, 1, "a ball of bristles with somebody balanced on it; black by breakfast", ("sweep", "forge"), humor=.16, conscientiousness=-.06),
        _m("organ", "Street Organ", "Schwarzwald Uhrwerk", 1931, 4, "forty-one pipes, nine tunes, and a tin monkey it is not on speaking terms with", ("music", "stage", "arcade"), musicality=.5, extraversion=.2),
        _m("cobbler", "Paving Beetle", "Department of Roads", 1983, 2, "carries its own street in its back", ("road", "builder"), conscientiousness=.1, openness=-.1),
        _m("hound", "Lantern Hound", "Civic Trust Fabrication", 1989, 3, "a flame in a cage of ribs, four long legs, and nowhere it would rather be than in front of you", ("escort", "guard"), agreeableness=.22, empathy=.1, risk=.12),
    ],
}
INDEX = {c: {m["key"]: i for i, m in enumerate(ms)} for c, ms in MODELS.items()}
N_MODELS = 20

# the little ones, each on something of its own: how high its socket is off the ground (metres, to the top of the collar), how fast it goes
# (times a body's own pace), how far off the ground it hangs, whether it came with arms, and what it is that it goes about on
#              tall  pace  fly   arms   on
CHASSIS = {
    "stork": (2.78, 1.15, 0.0, 0, "on stilts"), "panecrab": (0.56, 0.95, 0.0, 0, "on eight cups"), "snail": (0.66, 0.55, 0.0, 0, "on a wet foot"),
    "samovar": (1.45, 0.8, 0.0, 0, "on trolley wheels"), "pillar": (1.43, 0.72, 0.0, 0, "at a waddle"), "bintoad": (0.80, 1.05, 0.0, 0, "by hops"),
    "moth": (2.51, 1.5, 2.3, 0, "on canvas wings"), "gasbag": (3.69, 0.85, 3.2, 0, "under a balloon"), "pallbearer": (1.29, 0.8, 0.0, 0, "on four long legs"),
    "ladder": (2.12, 0.85, 0.0, 1, "one side at a time"), "eel": (0.58, 1.3, 0.0, 0, "on its belly"), "barber": (0.62, 1.05, 0.0, 0, "on six legs"),
    "rocker": (1.31, 0.8, 0.0, 0, "on its rockers"), "gamp": (1.40, 1.25, 0.0, 0, "on a spring"), "waiter": (1.16, 0.9, 0.0, 1, "on castors"),
    "crowwheel": (0.72, 1.7, 0.0, 0, "in a wheel"), "flue": (1.19, 1.25, 0.0, 1, "on a ball"), "organ": (1.48, 0.7, 0.0, 0, "on cart wheels"),
    "cobbler": (0.70, 0.75, 0.0, 0, "on six short legs"), "hound": (1.22, 1.75, 0.0, 0, "on four long legs"),
}


def chassis(c, i):
    """(tall, pace, fly, arms, what it goes about on) of a body without legs, or None: it has hips, or tracks."""
    return CHASSIS.get(model(c, i)["key"]) if c == "errand" else None


def model(cls, i):
    """The model record of a class by index or key (an index out of range wraps: old saves never break)."""
    ms = MODELS.get(cls) or MODELS["basic"]
    if isinstance(i, str):
        i = INDEX.get(cls, {}).get(i, 0)
    try:
        return ms[int(i) % len(ms)]
    except (TypeError, ValueError):
        return ms[0]


def models_for(role, cls=None):
    """[(class, index)] of the models made for a kind of work."""
    out = []
    for c in ([cls] if cls else CLASSES):
        for i, m in enumerate(MODELS[c]):
            if role in m["roles"]:
                out.append((c, i))
    return out


def label(cls):
    return (CLASS.get(cls) or CLASS["basic"])["label"]


def price_of(cls, i):
    m = model(cls, i)
    return round((CLASS.get(cls) or CLASS["basic"])["price"] * (0.55 + 0.22 * m["tier"]), 0)


# what each slot costs of a whole unit, new (the head is most of anybody)
SLOT_SHARE = {"head": 0.5, "torso": 0.2, "l_arm": 0.08, "r_arm": 0.08, "l_leg": 0.07, "r_leg": 0.07}


def client_catalog():
    """What the browser needs to name things (App.registry): the looks themselves are web/js/android/designs.js's."""
    return {"classes": [{"key": c, "label": CLASS[c]["label"], "short": CLASS[c]["short"], "wears": CLASS[c]["wears"], "blurb": CLASS[c]["blurb"],
                         "models": [{"key": m["key"], "name": m["name"], "maker": m["maker"], "year": m["year"], "tier": m["tier"], "blurb": m["blurb"]}
                                    for m in MODELS[c]]} for c in CLASSES]}
