# Structures of generation 3: the cultural structure library and the megastructures

Every building of a generation-3 world - from a lean-to to a castle - is built by the structure library
(`sentient/build/structures/`). An archetype says what a building is *for* and how it is organised; its people's
design language says what it looks like. Every design is checked with the movement rules NPC navigation uses before
it is accepted, so a town never gets a building its people cannot use. Generation-1 and generation-2 worlds keep their
own engines untouched (`tests/golden_v1.py`, `tests/golden_v2.py`).

## Files

| File | What it holds |
|------|---------------|
| `structures/__init__.py` | `build_structure(spec)`: what `city_engine.plot_blueprint` calls for a spec with `"gen": 3`; retries with simpler shapes, falls back to the generation-2 engines as a last resort; `STATS` counts both (tests keep them at 0) |
| `structures/archetype.py` | The `Archetype` record: kind, role, store and stations, rooms per floor, massing kinds, floors, size, districts, technology window, cultures, labels, tags, `builder` (megastructures) |
| `structures/catalogue.py` | The catalogue: about 145 archetypes (124-130 per civilisation), `catalogue_for(culture)`, `default_for(kind, store)`, `STORE_ARCH` |
| `structures/massing.py` | The massing grammar: wings (cells, floors, height, roof, tags) - rect, L, T (front/back), U, court, cross, octagon, round, front tower, setback, podium tower, chamfer, cross-gable, aisled hall |
| `structures/engine.py` | `StructureEngine`: shell, junctions between wings, stairs (runs or a switchback well), court, windows, door, roofs, rooms, facade, features, yard, weathering; `_finish` writes the meta |
| `structures/roofs.py` | Heightfield roofs over any union of wings (gable, hip, pyramid, eave, mansard, shed, spire), domes, flat roofs with parapets or rails |
| `structures/rooms.py` | Room furnishers of the library (lobby, cells, briefing, courtroom, gym, baths, cinema, lab, server room, restaurant, ballroom, platform, nave ...) on top of the house engine's |
| `structures/features.py` | Exterior features: signs, lamps, awnings, flower boxes, porch, portico, colonnade, balconies, chimney, smokestack, banners, clock, bell, buttresses, crenellation, rooftop gardens and machinery, neon blades, lanterns, noren, glyph bands, crowns |
| `structures/style.py` | The design language of each people: massing preferences, roof families, overhangs, parapets, palette adaptation by role and technology, facades, yards, weathering by wealth |
| `structures/validate.py` | `walk(bp)`, `check(bp, stations)`, `floating(bp)` - the movement rules of `tests/walkcheck.py` |
| `structures/megas3.py` | The megastructures and their builders (below) |
| `build/city3.py` | `TownPlanner3`: quarters with names, archetypes by quarter, tier, culture and technology, civic placement, megastructures, superblocks, headroom |
| `ai/buildmind3.py` | The builders' minds for generation 3: the architect network, repertoires, consensus votes, `design3` |

## How a building is made

1. **The archetype** (`catalogue.ARCHETYPES[spec["arch"]]`, or `default_for(kind, store)` for a spec without one).
   Store archetypes carry the store id of `city_engine.STORES`, so their profession blocks, goods and workers are what
   the economy already knows; civic archetypes carry the stations that give them staff (a guard station's guard post).
2. **The massing**: the culture reorders the archetype's massing kinds (`Style.massing_order`); the first that fits the
   lot and lets the stairs fit inside its core wins (`spec["massing"]`, chosen by the architects, goes first).
3. **The shell**: foundation, floor slabs, walls of every wing, partitions where wings abut, doorways between them,
   stairs (runs, or a switchback well for tall buildings and flats), the court, windows, the main door.
4. **The roofs**: one heightfield over every group of wings with the same top (`roofs.heightfield`), domes and spires
   on the wings that want them; overhangs by culture; nothing hangs in the air (`validate.floating`).
5. **The rooms**: each floor's walkable cells are zoned into rooms (split until each is the size its kind wants), beds
   for the household first, then every room furnished, its lamps set into the ceiling (laid with the slab they replace,
   so a ceiling has no hole while the storey above goes up) or hung from it; leftover stations go anywhere they fit.
   Flats (`units=True`) get a corridor and homes of their own on every upper floor, each anchor tagged with its unit.
6. **The facade and features**, the yard, and weathering for rundown buildings.
7. **Validation**: the door can be stood at from the street; every bed, seat, counter (vendor and customer side),
   station and store is reached on foot; every station the archetype needs is placed. A design that fails is built
   again with a simpler massing, then with one floor, then by the generation-2 engines.

**Headroom.** Every spec of a generation-3 plan carries `headroom` = the blocks between the town's ground and the top of
the world less a margin; the engine keeps storeys, roofs and crowns under it (a generation-2 tower in a generation-3 town
too), and a megastructure that cannot stand under it gives way (below).

**Construction phases** follow the storey order of generation 2 (`Blueprint.ordered`): site clearing, foundation, then
storey by storey (slab, walls, the stairs to the next storey, openings), roofs, rooms and furniture last, so NPC crews
raise these buildings like any other (docs/building.md).

## Megastructures (`megas3.py`)

Raised by builders of their own (`Archetype.builder`), on the same blueprint, anchor and validation rules:

| Archetype | What it is |
|-----------|------------|
| `stadium` | An oval bowl of terraced stands (rings of an 8-neighbour distance field, so every tier is a closed walk) round a pitch: tunnels through the stands from gates on all four sides, a ring corridor under the promenade, eight aisles of steps, seats for the crowd (`audience`, `natural` anchors), a gathering point on the pitch (festivals); floodlight masts, a screen and a canopy in the modern game; sand, blind arches and a balustraded gallery in the old world's arena |
| `castle` | Curtain walls two thick with a wall walk and merlons, four corner towers with stairs up to the walk and the top, a gatehouse over the gate (portcullis, guard rooms with the guard post, the walk across), a moat and drawbridge for the great ones, and a bailey holding a keep (the lord's household), barracks and stables (or a smithy and a chapel) - buildings of the library itself, set in with `MegaEngine.paste`; kind `palace`, so a capital's castle is the seat of the realm |
| `biodome` | A geodesic dome of glass ribbed with steel (jade, gold or timber for some peoples) over a garden: paths, a fountain on its plaza, a pond with lilies and reeds, trees of the people's lands, flowers, benches and lamps; the entrance hall in front |
| `grand_arch` | A triumphal arch (piers, a great archway and two lesser ones, columns, an attic with its inscription, statues on top) on its plaza - or, in the future, twin parabolic arches over a reflecting pool |
| `sky_needle` | An observation tower: a round glass lobby, a shaft of switchback stairs (`megas3.flights`: every step held by a block beside it), and a two-storey pod - the viewing deck and a restaurant - under an antenna light |

A megastructure with no room on its lot (too small, too low under the sky) gives way to the work that serves the same end
(`MEGA_FALLBACK`: a square, a keep, a garden, an office tower).

## The town planner of generation 3 (`city3.py`)

* **Quarters.** Every block of the street grid is a quarter with a character (`civic_square`, `market_quarter`,
  `high_street`, `financial`, `neon_district`, `workers_quarter`, `residential`, `garden_suburb`, `villa_quarter`,
  `noble_hill`, `factory_district`, `farmland`, `slum`, `temple_quarter`, `civic_center`) and a name in its people's
  tongue; plots carry the quarter and its name (`qname`), the town directory and the map show them.
* **Homes** come from the quarter's weighted list (`HOMES`) - shacks only where the poor live; **stores** from their
  variants (`STORE_VARIANTS`, by culture, size and technology); **civic services** from `CIVIC` (fire station, post
  office, guard station at the gate, koban, courthouse, prison at the edge, observatory, rail station, research lab,
  embassy, chapel, the culture's own halls ...).
* **Great buildings** (`_megas`): the generation-2 list mapped onto archetypes (palace, great temple, factory, office,
  hospital, barracks or keep, warehouse, bazaar, flats), then the capitol, academy, arcology, mall, power station, media
  tower, skyscraper - and the megastructures, which go first and do not count against the share of blocks the others may
  take: a castle over a fortress town or a capital of the old world, a stadium in every city, a biodome where glass and
  green are known, an arch in every capital and metropolis, a needle over a metropolis.
* **Superblocks** (`_superblocks`): a megastructure no single block can hold gets two blocks - or four round a crossing -
  merged across the street between them, and that street is closed. Main avenues are never closed.
* A megastructure's block turns its front to the town centre, or to whichever street lets it fit.

## The builders' minds (`ai/buildmind3.py`)

`design3` tries variations of a spec (massing from what the town's architect favours, alternative archetypes of the same
use, tier, floors), builds each, and scores it: 0.34 beauty (the aesthetics critic) + 0.22 fit (the style network's
reading of the street) + 0.16 the architect's preference + 0.13 the support of the crew's repertoires (consensus votes)
+ 0.15 budget. The architect (`ArchitectNet`, an MLP of two hidden layers) learns from every finished building and its
beauty; each builder keeps a repertoire of remembered designs (mental blueprints) and votes for what resembles them.
A town's own crews raise buildings of **two storeys at most** (`max_floors=2`; `spec["crew"]` gives tall halls an
ordinary storey) - the towers of a town are its plan's.

## How to extend it

* **A new archetype**: add an `_a(...)` line to `catalogue.py` with its kind, role, rooms, massing kinds, size and
  districts; give it labels per culture; put it where the planner will use it (`HOMES`, `STORE_VARIANTS`, `CIVIC` or
  `_megas`). Run `tests/test_structures_g3.py`: every archetype of every culture is built and validated.
* **A new room kind**: a furnisher `r_<name>` in `rooms.py` registered in `ROOMS`, its privacy in `PRIVACY3`.
* **A new feature**: a function in `features.py` registered in `FEATURES`, named in archetypes' `features` or chosen by a
  culture in `style.py`.
* **A new megastructure**: an archetype with `builder="name"` and a `MegaEngine._b_<name>` method; put the main door
  anchor at the lot's front (`door_at`), keep every stand reachable, and add it to `MEGA_FALLBACK` and `city3._megas`.

## Pitfalls

* Generation 2 must not change: never edit `house_engine.py`, `mega.py` or `city_engine.py` behaviour for specs
  without `"gen": 3` - `tests/golden_v2.py` fingerprints a generation-2 world.
* Stairs: a stair block is climbed walking the way it faces; the cell two above the climber's feet must be free. Keep
  stair supports beside the steps, never under the head-room openings (see `megas3.flights`).
* A seat anchor without a seat block must carry `natural=True`, or the first person to use it drops it as broken
  furniture.
