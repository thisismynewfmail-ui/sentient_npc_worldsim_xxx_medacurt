"""Generator v2's parts (the public face is sentient/hollow/hive_gen2.py; docs/factory-design/design/layout.md).

    grid      the dense blueprint (array('H') ids + bytearray meta over a static box per size) and the shapes halls are cut
              from (box, disc, dome, annulus, vault, union)
    table     the doctrine x size table: which kinds a hive builds, how many, and the slots its halls are laid out for
    build     Hive2: carving, linings, rails, stair runs and switchbacks, the column, the surface's ways down, devices and
              their overlay cells, the seal pass, lights
    common    the skeleton shared by decks 2 and 3 (the Long Throat ring, the spokes, niches, the Spine's stations)
    deck1, deck2, deck3   the decks' halls, their structures and their devices
    yard      the Marshalling Yard: the hall two decks tall where every way meets, its gallery, stair and passages
    spots     the kinds spread through the factory (Vigils, Throatway stations, the Ganglion, Consolers, Censers), the
              Keepers' Hall, the seal-doors, the growth alcoves off the rings, the tanks
    walk      nav.py's own moves over a dense plan (the build's reach, the coverage pass, spawn points, the portal graph)
    people    spawn points, patrols and posts per deck
    graph     rooms -> segments, portals, links, zones, what each room sees
    tubes     the client-drawn veins and mains (polylines)
    ways      where the transport runs: rails, belts, ropes as rounded polylines with their stations, hatches and the proof
              that nothing stands in them (they change no block; ../ways_path.py is the rule of their curves)
"""

# The halls' display names for the browser's plan message (integration P-1 (b), O-7): a fixed table, word-scanned with every
# other string of the package (tests/test_hollow_words.py); a room it does not name reads as its key, title-cased.
ROOM_TITLES = {
    # the surface
    "courtyard": "The Courtyard", "maw": "The Maw", "quarters": "The Quarters", "masks_hut": "The Masks' Hut",
    "masks_stair": "The Masks' Stair", "ramp": "The Maw's Ramp",
    # deck 1, the Fold
    "landing_d1": "The Breath Hall", "flight_works": "The Flight Works", "atelier": "The Atelier of Faces",
    "vault_hall": "The Vault Hall", "intake": "The Intake Hall", "lavage_lane": "The Lavage Lane", "vestibule": "The Vestibule",
    "ramp_foot": "The Ramp's Foot", "hub": "The Intake Hub", "tally_room": "The Tally's Count-Room", "paddock": "The Paddock",
    "light_shaft": "The Light-Shaft", "shelf_n": "The North Shelf Ward", "shelf_s": "The South Shelf Ward",
    "bell_well": "The Bell-Well", "racks": "The Transport Racks", "pens_d1": "The Deep Pens", "keepers_hall": "The Keepers' Hall",
    "w_strip": "The West Passage", "lock_shaft": "The Lock Shaft", "spire_shaft": "The Spark Spire",
    # deck 2, the Sanguine Works
    "landing_d2": "The Second Landing", "sanguine": "The Sanguine Hall", "sanguine_catwalk": "The Sanguine Catwalk",
    "lower_ward": "The Lower Ward", "mending_hall": "The Mending Hall", "mill_gallery": "The Mill Gallery",
    "recovery": "The Recovery Wing", "warm_gallery": "The Warm Gallery", "root_hall": "The Root Hall",
    "choir_crown": "The Choir Crown", "cognition_vault": "The Cognition Vault", "throat_d2": "The Long Throat (second deck)",
    # deck 3, the Engine Deck
    "landing_d3": "The Third Landing", "column_core": "The Vital Column", "gut_annex": "The Gut Annex",
    "coil_hall": "The Coil Hall", "mill_hall": "The Mill Hall", "loom_hall": "The Loom Hall",
    "atelier_hands": "The Atelier of Hands", "wright_studio": "The Wrights' Studio", "galley_hall": "The Galley Hall",
    "well_hall": "The Well Hall", "night_ward": "The Night Ward", "deep_rock": "The Deep Rock",
    "yard": "The Marshalling Yard", "yard_gallery": "The Yard Gallery",
    "quarters_d3": "The Lower Quarters", "throat_d3": "The Long Throat (third deck)",
}
_SIDES = {"n": "North", "e": "East", "s": "South", "w": "West", "se": "South-East", "sw": "South-West", "ne": "North-East",
          "nw": "North-West"}


def room_title(key):
    """A room's display name: ROOM_TITLES' own, the spokes, stairs and towers by their side of the column, else the key
    title-cased ("d1_alcove3" -> "D1 Alcove3")."""
    k = str(key or "")
    t = ROOM_TITLES.get(k)
    if t:
        return t
    parts = k.split("_")
    if parts[0] in ("spoke1", "spoke") and parts[-1] in _SIDES:
        return "The %s Spoke" % _SIDES[parts[-1]]
    if parts[0] == "stair" and len(parts) == 3 and parts[-1] in _SIDES:
        return "The %s Stair" % _SIDES[parts[-1]]
    if parts[0] == "tower" and len(parts) >= 2 and parts[1] in _SIDES:
        return "The %s Tower" % _SIDES[parts[1]]
    return " ".join(p[:1].upper() + p[1:] for p in parts if p) or "A Hall"
