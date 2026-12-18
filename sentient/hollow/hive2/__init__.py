"""Generator v2's parts (the public face is sentient/hollow/hive_gen2.py; docs/factory-design/design/layout.md).

    grid      the dense blueprint (array('H') ids + bytearray meta over a static box per size) and the shapes halls are cut
              from (box, disc, dome, annulus, vault, union)
    table     the doctrine x size table: which kinds a hive builds, how many, and the slots its halls are laid out for
    build     Hive2: carving, linings, rails, stair runs and switchbacks, the column, the surface's ways down, devices and
              their overlay cells, the seal pass, lights
    common    the skeleton shared by decks 2 and 3 (the Long Throat ring, the spokes, niches, the Spine's stations)
    deck1, deck2, deck3   the decks' halls, their structures and their devices
    spots     the kinds spread through the factory (Vigils, Throatway stations, the Ganglion, Consolers, Censers), the
              Keepers' Hall, the seal-doors, the growth alcoves off the rings, the tanks
    walk      nav.py's own moves over a dense plan (the build's reach, the coverage pass, spawn points, the portal graph)
    people    spawn points, patrols and posts per deck
    graph     rooms -> segments, portals, links, zones, what each room sees
    tubes     the client-drawn veins and mains (polylines)
"""
