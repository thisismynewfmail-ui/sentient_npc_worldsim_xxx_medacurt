# Generation 4: the tall world and the towns that lie on it

New worlds are made by generation 4 (`genesis.GEN_VERSION = 4`; `worldgen: 4` in the map's features). Generations 1 to 3 are
frozen: a world made with one of them is generated block for block as it always was (`tests/golden_v1.py`, `golden_v2.py`,
`golden_v3.py`). Nothing that only generation 4 uses may enter a list an older generation draws from, and block ids and kit kinds are
only ever appended.

| File | What it holds |
|------|---------------|
| `sentient/world/worldmap4.py` | the map: ranges up to 120 blocks over the sea, plateaus with broken edges, sea cliffs, stone towers |
| `sentient/world/lie.py` | the lie of the land under a town: surveyed when the world is made, eased just enough to build on |
| `sentient/world/terrain4.py` | the chunks: `ground()` (what the land is made of), the blight, towns brought to the levels of their plan |
| `sentient/world/wild4.py`, `blight4.py` | what grows wild, the titans, the reefs; the great dead things of the machine blight |
| `sentient/build/city4.py` | `TownPlanner4`: streets, lots, squares, bridges, the things in the streets |
| `sentient/build/arch4/` | the architects: fronts, roofs, rooms, great works, squares and gardens, mills, lights and mines |
| `sentient/build/growth.py` | how a place grows over the land: lanes, high roads, the lots along them (pure) |
| `sentient/sim/roadworks.py`, `founding.py` | laying them in the world; villages that are born |
| `sentient/world/farview.py`, `sentient/sim/farland.py`, `web/js/far/` | the horizon |

## The land

The world is 192 blocks high (`chunk.H`; a world saved at the old 128 is read into it: `Chunk.from_save`). The sea lies at 47, land
goes up to about 160. A chunk is a pure function of (seed, map features, town records, the towns' overrides), so any worker process
makes the same one. `terrain4.ground(ctx, x, z, h, biome, water, drop)` says what a column is made of; the horizon asks the same
function, so what one sees from afar is what one finds.

**The machine blight** (the `wasteland` biome). The ground has turned to hide, sinew and bone, with burning veins. One great dead
thing stands to every 68 blocks of it (`blight4.py`): a carcass whose ribs are a nave, the head of a colossus, breathing spires,
a throat in the ground ringed with teeth, a harvester asleep on its legs, a drying yard hung with the shells of what was taken
apart, an engine of muscle still beating, wrecks. All of them can be walked into; each hides something worth finding.

**The wild** (`wild4.py`). Small plants with models of their own by biome, kelp and reefs under water, and the titans: one to a
wide stretch of country, a tree fifty or sixty blocks high with a room in its foot or a stair nailed round it. People see them from
far off as landmarks (`ai/landscape.py`).

### What stands alone in the country (`sentient/world/wilds4.py`)

At most one to a cell of 88 blocks, each a pure function of (seed, cell): a **tomb**, a **shrine**, a **watchtower**, a **ruin** (a house of that
people's own library, fallen in and grown over; three in ten a whole hamlet of them round a dry well) or a **camp**. Each is of the people whose
country it is - the nearest town's within 620 blocks, else the land's own - and no two peoples bury, pray or keep watch alike:

| | tomb | shrine | tower |
|---|---|---|---|
| hearth | barrow, mausoleum | trilithons, runes, round temple | lookout on legs, round keep |
| iron | mausoleum over its vault | obelisk of vows | signal mast, keep |
| sun | stepped tomb, temple cut into a crag | domed sanctuary with its water | mud tower |
| frost | barrow, crag | ring of runes, trilithons | tower of staves, lookout |
| verdant | stepped tomb, barrow | tree with an altar in its roots | house in a tree |
| aurelian | crag, mausoleum | round temple | keep |
| meridian | mausoleum, ossuary | the two slabs | lookout, mast |
| ashen | ossuary: ribs over a pit | idol of scrap | stacked boxes |
| stone | crag, stepped tomb, barrow | trilithons, vows | keep |
| neo | mound behind a gate, mausoleum | way of gates up the hill | mast |
| elder | stepped tomb, mausoleum | ring for a star | leaning spire |

They are built in local coordinates on the ground as it lies there (`Site`: `pad` levels a footing and banks the land to it, `way` walks a path out
to the natural ground a step at a time, `gr` asks how high the land is), the front looking down the hill, a tower at the top of its rise.
`terrain4.laid_near` and `GenContext.alone` keep wild trees and their crowns out of the clearing; `farview._great` shows them on the
horizon. Tiles: chests with `loot` "crypt", "ancient" or "wreck", or none (a lonely chest, `sim/interact.py`), and what is written there.
`tests/test_wilds4.py` walks into every design of every people.

## Towns that lie on the land

A town has no level of its own. `lie.py` surveys the ground under each site; the planner takes every level from it, in half
blocks (`plan["sy"][(x, z)]` is `2 * y`, or `2 * y + 1` with a half step on the block at `y`):

* streets climb in half steps, avenues cross water on bridges, other streets end at a quay; banks are held by walls of the people's
  own stone, and where one could fall two blocks or more there is a rail;
* every lot has its own level, taken from the street before its door; a town of generation 4 passes `tests/test_world_g4.py`,
  which walks every street to every door and looks for places one cannot get out of;
* the middle is a **square** (`arch4/places.py`): about thirty designs, three to five to a people, laid out to the ground there is.
  A village's square is its whole middle block. Gardens, burial grounds (one grave is always open), fields and camps are laid out in
  the same way (`grounds.py`); mills, lights, market halls and mines have builders of their own (`lone.py`);
* a share of the lots is kept for homes (`HOME_SHARE`), by the size and the trade of the place;
* a house knows how much ground of its own it has before its door (`spec["apron"]`): a portico stands on that, never in the street. Whatever
  stands beside a house has something under it: over a street a pillar begins on a corbel (`_streets_clear`), where the ground lies lower than
  the floor posts and pipes go down to it (`_feet`), and no builder may leave one hanging (`arch4._grounded`);
* nothing stands in a street that has no use. There are no parked cars, and there will be none.

Houses in the denser quarters stand wall to wall (`spec["party"]`: which sides are shared; `spec["clip"]`: how far a roof may reach).

## The architects (`sentient/build/arch4`)

A building begins as a structure of the library ([structures.md](structures.md)): an archetype, a massing, storeys, stairs and rooms
in which every stand point is proven reachable. Then it is dressed: `facade.py` cuts bays of framed windows and builds pilasters,
courses, cornices, balconies and shopfronts in the block of air every lot leaves free; `roofs4.py` turns the roof's stairs at hips
and valleys and sets dormers, chimneys and crestings on it; `interior.py` furnishes each room with the people's own furniture for the
class of house, finishes its walls and lays out what a life leaves lying about. Every people has at least 80 base structures, no two of
one shape (`tests/test_structures_g4.py`). Rooms are three blocks high.

`build_structure(spec)` answers for a spec with `"gen": 4`. Whatever it returns has been walked by `structures/validate.py`; if a
builder cannot do a lot justice, another seed is tried, then the older builder (`arch4.STATS` counts; the tests allow none).

**Great works** (`great.py`, `great_builders.py`): towers of thirty storeys, twin towers with a bridge in the sky, a turning spire, a
basilica, a cathedral, a terminus (its departures board opens the map to choose a journey on), a ziggurat of gardens, a tree with a
town in it, a gate cut for giants, a wrecked landship, a colossus with a stair inside, the Works, where the androids come from, and the Reclamation Works, where they end ([recycling.md](recycling.md):
`reclaim.py`, 57 by 51, laid out by `sentient/androids/plant/layout.py`). Cities get one or more by their people, size and wealth; every city, metropolis and
industrial town that has androids gets the last, if it was planned since there was one (`rev >= 1`); a metropolis, since `rev >= 2`, one of three times the size
instead, [the great works](great-works.md) (`reclaim2.py`, 101 by 89), for which it digs itself a level bench when the world is made (`city4.make_room`). Since `rev 3` every metropolis has it:
it is given the room (`worldmap4.make_space`: lesser towns settle a little further off), and the works' ground is chosen before a street is laid.

## A world that goes on

* The council of a town stakes a **lane** where it judges best (`growth.stake`, weighed by the town's own `SiteNet`); its builders go out
  and lay it a pace at a time (`ai/roadgang.py`), and houses follow on its lots. High roads are laid between places in the same way.
* When a town has more people than beds, or its explorers bring word of good ground, **settlers** set out and found a village
  (`sim/founding.py`). A camp becomes a hamlet, a village, a town, by what stands there and who lives there; there are no ages.
* In the overlay (F10) a builder shows its plan: the next blocks, who is with it, and why they came ([building.md](building.md)).

### Enough people for it, and people who know their way

* A town has as many people as it takes (`sim/towns.TownRegistry.people_for`): somebody for its counters and benches, at least half the
  beds of its homes slept in, never more people than nine in ten of the beds. About 25 to 35 in a village, 45 to 85 in a town, 105 to 130
  in a city, 160 to 180 in a metropolis (generations 1 to 3 keep the table `history.SIM_NPCS`). Whoever is not near the player costs next
  to nothing; at most `npcs.MAX_ACTIVE` are awake round them.
* A long walk across a town is taken from corner to corner along its streets (`ai/streetwise.py`): [navigation.md](navigation.md).
* The step from a new house to its lane crosses the front of its own lot (`roadworks.doorstep`, `_cell(own=)`): the ground there is cut to
  the level of the door and a tree before it comes down, or nobody could get in on a hillside.
* The New World screen's sketch is this generation's own land (`world/preview.py`, `WorldMap4`).

## The horizon

The browser holds a few chunks round the player. Beyond them it draws the land itself (`web/js/far/`), out to 2600 blocks
(Settings, Graphics, "Distant land"):

| | made from | ground | what stands on it |
|--|--|--|--|
| level 0 | `/api/far/tile?lv=0` | 128 blocks, a corner every 4 | every tree where the chunk will have it, titans, the dead things of the blight, lone houses |
| level 1 | `/api/far/tile?lv=1` | 256 blocks, a corner every 8 | of a dense wood a part of its trees, each wider |
| level 2 | `/api/far/grid` | the grid the world was planned on | woods as a raised, leaf-coloured land |
| towns | `/api/far/town?id=` | their streets as strips | every building as some boxes with the colours of its walls and roof, its share of windows; lamps |

`world/farview.py` makes the tiles and outlines, as pure functions of the generator's context, in the same processes that make the
chunks and only while no chunk is waited for (`sim/farland.py`). A town's outline follows the town: `/api/far/base` gives every
known town a version that changes when something is built or falls; a hidden town is not told of until it is found. What has been made is put
by in the save's folder `horizon/` (`persist/larder.py`), sealed with a digest of the game's code, of the world and of whatever the piece was made
from, so the next start finds it and makes only what is no longer true.

In the browser a small texture (`uMask`) says which chunks are drawn and which tiles are there; every fragment of the horizon asks it
and gives way to anything finer. The chunks dissolve at their edge in a pattern of pixels (`EDGE_GLSL`, `uFarOn` in `world.js`) and the
horizon shows through in the complementary pattern, so there is neither a seam nor a wall of fog, and land is seen even where chunks
are still on their way. Light, seasons, snow, haze and cloud shadows use the same uniforms and the same sums as the near world; ground is
drawn as the terraces it is. Boxes are sorted by size, and those too small to be seen from where one stands are not drawn. Windows are lit
by night by the same share as those of the near town. `tests/test_farland.py` holds all of this to its word.

## Rules for changing it

* The generator of generation 4 may change until a release freezes it; then it gets a golden test like the others.
* A new block or kit kind goes at the end of its table. One that is taken out keeps its number: `kit.gone()` leaves an empty place,
  and `Chunk.from_save` reads air where one stood.
* A new builder of buildings or squares must leave every anchor reachable; run `tests/test_structures_g4.py`, `test_buildings.py`,
  `test_places.py`, `test_great_works.py` and `test_world_g4.py`.
