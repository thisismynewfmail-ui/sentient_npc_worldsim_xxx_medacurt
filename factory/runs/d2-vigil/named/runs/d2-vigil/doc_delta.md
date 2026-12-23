# Documentation delta: WP-D2.6 `vigil` (for the closer)

- The kind's page: `docs/hollow-kinds/vigil.md` (live). The kinds' index: `vigil`, block 516, Vigil Lantern, decks 0-3, one place, tier A, no power.
- Gameplay text: "The Vigil Lantern lights a hall by what the woman in it feels, and shows the Cantor whom she sees 3-6 s later - unless she looks away. In a power failure the Vigils are the only light. Hood her, lower the shade, loop the junction's frame (catch the ring where it is dimmest) or blind the relay to pass unseen; a hood and a loop last one and two game hours."
- State: `hive["eco"]["seen"]` (at most 16 sightings, 60 s each: id, pos, deck, dev, nid, t); effect `hollow_seen`; alarm word "seen". Real-time floors: a sighting of one person 30 s, her startle 60 s.
- API: `dev_vigil.light_at(H, pos, r=16)` -> 0..1.
- Verbs differ in name from controls.md 4.3.10: `close`, `latch1`, `latch2` for `seal`, `seal1`, `seal2` (`seal` is a harm word of the registry).
