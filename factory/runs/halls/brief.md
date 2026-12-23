# WP-33 `halls` - the factory's architecture and light (coordinator, Dec 23; not in plan.md: this file is its plan section)

## Why
Look at F/out/coord/halls1.jpg and halls2.jpg (eighteen shots of today's v2 hive from the live game; F = /tmp/claude-0/s/700943689241/scratchpad/factory). The 33 devices are
being built to a Giger-grade standard, but the building round them is a set of near-black boxes: flat walls with the same tan "bamboo" strips every few cells, the same
black scale floor, the same green lamps, in every hall on every deck. No hall can be told from another, nothing curves, the vaults do not read, the 33-block Vital Column
is unreadable. The top-left picture of halls2.jpg (WP-10b's look study: vertebral arches, a flesh wall, a wet-dark reflecting floor, warm light) shows what the part library
can already do. The owner's words: "INTRICATE DESIGN ... IT MUST BE STUNNING!!!!! HR Geiger, body horror, human factory ... BE EXTREME!!!! ... A FULL-SCALE FACTORY
UNDERGROUND, ALL WELL LAID OUT AND NAVIGABLE ORGANICALLY".

## Goal
A player who walks down the ramp sees a vast biomechanical cathedral-factory: ribbed vaults grown from vertebrae, buttresses of bone and sinew, cable looms, chitin plate
wainscots, portal frames, balustrades, a keel along every ceiling; every hall with its own identity - motif, colour of light, air - so that nobody needs the map to know where
they are; long views with depth; everything faintly alive (the Lung's breath, the Heart's beat, the power of the deck). All of it drawn by the client from what it already
knows (the plan message, the voxels); the server's blocks, walks, proofs and saves do not change.

## Parts
1. **Surfaces** (`web/js/textures.js`, only the `P.hollow_*` painters and the `hive*` helpers they use; `bmat.js` only if a study proves a need): bone that reads as bone (fused ribs,
   vertebral columns, pores, ivory to tobacco - not planks), chitin as machined-grown plates with seams, ducts and studs, the floor as armoured plates with drains and
   seams, flesh as taut tissue between cartilage bands. Tileable at the same tile size; several per-cell variants if the mesher already picks variants (see how the atlas does it for
   other blocks). v1 hives use the same tiles: they must look better too, never worse.
2. **Architecture** (new `web/js/hollow/halls.js`, hooked fail-soft in `web/js/hollow/index.js` beside conduits.js): from the plan message's halls (box, kind, name, deck), wells, portals, runs - and
   the real voxels (world.getBlock: the profile of every bay's walls and vault), so it follows any generator change (WP-Z6 will add layout variants):
   vertebral arches on the bone strips that follow the real vault profile; rib buttresses and pilasters; the ceiling's spine or keel with hung cable looms; wall relief between the
   strips (ducts, ribbed panels, tendon webs, cable bundles, valves, gauges in the glyph script); skirtings; portal frames at every doorway; balustrades and grating edges on
   catwalks and landings; tracheal C-rings down the Long Throat; the Vital Column's own dress (a colossal ribbed throat of vertebrae and cable stays, 33 blocks tall, seen from every
   landing). Set pieces per hall (below). Instanced or merged per deck and hall; the part library's generators (biomech.js) and lit materials (bmat.js), no new shader program
   unless one is freed (the budget is 32 programs, measured).
3. **Light and air** (`web/js/world.js`: the living-hall uniforms' neighbour, and the hub's shared `U`): a mood per hall - ambient tint and strength, fog colour and density, eased as the eye moves,
   seen through doorways (the next hall's colour glows ahead: up to 8 nearest hall boxes with soft edges inside the hive's box, nothing outside it) - the same mood on blocks, devices, people and
   architecture. Shafts under the ceiling lamps, low mist where it fits, dust in the Paddock's daylight. Today's shots have a mean luma of about 0.03; the target is 0.10-0.20 with real
   blacks kept in the recesses: dark, but readable - form first. A deck whose power is low goes to a dim emergency light (`uHivePw`); a dead hive to cold grey.
   Fix on the way: the floor lamps' pool of light is cut off along a hard straight edge (halls1.jpg bottom of the first and eighth pictures, halls2.jpg fifth): find out why and end it.
4. **The hall sheet tool** (`tools/hollow_halls_gallery.mjs` + a Python dump it calls): renders a v2 hive's halls WITHOUT a game server - hive_gen2's plan and stamped chunks for a seed, size
   and doctrine, the real registry, mesher, world materials, conduits.js, halls.js and the plan message - `--size --doctrine --seed --halls <names|all> --out <dir> [--mood day|low|dead] [--quality low|high]
   [--compare <dir>]`; the same standing points as the tour (hollow_tour.mjs deckN_hall_<key>, deckN_throat, deckN_column_in/up/down) plus one corner view a hall; a contact sheet a deck;
   numbers per shot (draws, triangles, mean and 5/95 percentile luma, build ms). All halls of a large hive in under two minutes on this machine, one hall in under fifteen seconds.
5. **Tests**: `tests/test_hollow_halls.py` (+ a Node part): (a) for real plans of the three sizes (and any variants), no architecture vertex inside a walked cell's 3-high headroom, a device's
   footprint and hull (kspec/kindMeta), a console's or stand's reach, a door's opening, a capsule run's clearance, a tank or a bud; (b) budgets; (c) junk plans draw nothing and throw nothing;
   (d) no allocation a frame; (e) the light rule (no uniform moves the picture's luma by more than 0.25 in a frame, pulses <= 2 Hz); (f) everything is freed when the hive is left.

## Identity table (a proposal: improve it, keep every hall distinct at first sight)
| hall (layout.md section) | motif | light and air |
|---|---|---|
| the column and its three landings (3.1, 4.1) | the colossal ribbed throat; ribs fan out over each landing's dome; cable stays down the well | pale sea-green, breathing with the Lung; deeper decks darker and warmer from the Heart |
| ramp foot, vestibule (4.5) | narrow, low, ribs close together: the squeeze before the view | almost dark, one green pool, the column's glow ahead |
| Flight Works (4.2) | dome of black struts, hull ribs, hoist hooks | cold blue-white work light |
| Atelier and Vault Hall (4.3) | cabinet-maker's bone frames; ossuary shelving | parchment, lamplit |
| Intake Hall, Fold station (4.4) | a barrel of tracheal rings; the capsule line on its ceiling | sick yellow-green |
| Lavage lane (4.4) | the colonnade's arches carry on in the vault; vents | pale warm haze, dry |
| Hub, count-room (4.6) | spines converging on a ring boss | green counting light sweeping |
| Paddock (4.7) | a socket of bone open to the sky | the daylight shaft with dust; blue night |
| Catacomb, Shelf Wards (4.8) | organ-pipe pilasters between the niches, catwalk balusters like ribs | cold bone-white from the niches, mist in the aisle |
| Bell-Well (4.8) | ring beams, hung chains and rods | dim bronze |
| Transport racks, deep pens (4.9), Keepers' Hall (4.10) | low heavy keels; racks, pegs, harness hooks | dull green, sparse |
| Sanguine Hall (5.1) | a glass-pipe manifold spreading over the vault like a vascular tree | deep red and amber |
| Recovery Wing (5.2) | smooth cartilage, few edges | soft dim warmth: the one gentle place |
| Warm Gallery, Root Hall (5.3) | roots gripping the ribs, ember seams | ember orange |
| Choir Crown, Cognition Vault (5.4) | the dome as an organ: pipes, sounding ribs | violet and indigo |
| Coil Hall (6.2) | insulator stacks, busbars, coil housings | electric cyan |
| Mill Hall (6.x; deck 3, layout box x 36..47, z 12..24, the Stepmill's hall) | the race of a mill: gear-tooth corbels, an axle keel with bearing rings, torque shafts along the walls | hard, low brass light from the sides, a dust of ground chitin in it; rust-dark recesses |
| Loom Hall, Atelier of Hands, Wrights' Studio (6.3) | cable harps, bobbins; dark glass | pale violet, work lamps |
| Galley Hall (6.4) | a ship's hull upside down: keel, frames, strakes | amber |
| Well Hall (6.4) | cistern vaults, iron collars, water-light moving on the vault | teal |
| Night Ward (6.5) | low soft ribs, curtains of cable | midnight blue, barely lit |
| Deep Rock (6.5) | the carapace ends, raw rock and crystal, props | faint mineral glints |
| Long Throat rings, spokes, stairs (3.2, 3.3) | cartilage C-rings every two metres, nerve cables | the deck's own accent: 1 green, 2 red, 3 cyan, a slow pulse running along |

## Binding constraints
- **Content boundaries** (decisions.md; they override this brief): Giger's register pulls toward sexual imagery; this game never goes there. No phallic, yonic, genital or breast forms: doorways are
  straight-sided portals with a lintel or a pointed arch of vertebrae - never almond-shaped, lipped, folded or puckered; columns are vertebral or fluted with flat capitals; no sphincters, orifices or
  throats that swallow. No womb, egg, sac or pod forms. No human bodies, faces, skulls or hands in the walls or machinery. No gore, nothing wet dripping on people. The strip of words the tests refuse
  applies to names, comments and strings (tests/test_hollow_words.py).
- Nothing drawn may hide or cross a device, a console, a doorway, a sign or plaque, a person's place, the capsule line, or the player's eye while walking. Decoration is never picked or aimed at.
- **Budgets**: at the high quality level at most 40 draws and 200 k triangles for all architecture in view of the busiest camera, 120 k vertices a deck in memory, build slices of at most 3 ms a frame, at most 0.2 ms of
  script a frame, no allocation a frame; the low quality level a third of that, still handsome; programs measured <= 32. The mood adds at most 8 hall boxes to the world shader, inside one branch.
- Fail soft: a missing or junk plan, a chunk not loaded yet, a block dug out: no error, nothing floating in the air (a bay whose wall is gone loses its dressing).
- Everything eased; flashes never; power loss dims over a second or more.
- WebGL2 and SwiftShader compile everything; no external assets.

## Files of the package
new: web/js/hollow/halls.js, tools/hollow_halls_gallery.mjs, tools/hollow_halls_dump.py, tests/test_hollow_halls.py (+ tests/*.mjs it needs), tests/data/halls_*; edits: web/js/textures.js (P.hollow_* painters and hive*
helpers only), web/js/world.js (the mood uniforms and the lamp pool), web/js/hollow/index.js (the hook), web/js/hollow/bmat.js (the shared uniforms for the mood; nothing else without a study),
web/js/hollow/conduits.js (only to share its built runs with halls.js if needed: wp25 is being verified, keep to a one-line export). Nothing server-side: if the plan message truly lacks something, say so in
runs/halls/needs.md with the exact field.
