# Developer documentation

How the simulation is put together and how to extend it without breaking what is there. Start with
the architecture page, then read the page for the system you want to change.

| Page | What it covers |
|------|----------------|
| [architecture.md](architecture.md) | Processes and threads, the 20 Hz game tick, the lock, subsystems and their hooks, how the browser is fed |
| [npc-mind.md](npc-mind.md) | How a person thinks: senses, needs, emotions, the brain, actions, company and personal space, emotional body language; captivity, the collar, the NPC Display Stand (a person held in its field, the people who see them, its safety rules), trauma and the 18+ rating |
| [people.md](people.md) | People from their genes to their pixels: loci and ancestry, body forms, the clothes a people makes itself, hair and greetings, how they are drawn, skin files |
| [conversation.md](conversation.md) | A word with somebody while the world waits; jobs, notice boards, the telephone, bargains; True LLM Mode and its tools |
| [memory.md](memory.md) | Episodic memory (sketch vectors), the map of places, intentions; adding memory kinds and using recall |
| [society.md](society.md) | Conversations, news and gossip, trade between people, crime reporting and guards, player chat and the LLM |
| [body.md](body.md) | The body model: heat balance, hunger and thirst, wounds and bleeding, consciousness, death |
| [arsenal.md](arsenal.md) | The procedural arsenal: the weapon generator (makers, archetypes, rarities, parts, traits, elements), damage types, wounds and lasting marks, competence and taste, people arming, buying, looting and fighting, guards covering a drawn weapon, the voxel models, icons, first-person animations, holds and hit reactions in the browser |
| [navigation.md](navigation.md) | Walkable cells, the incremental path search and its budget, the mover (doors, hops, drops), rules for new block shapes |
| [worldgen.md](worldgen.md) | World generation: generation versions, the world map (rivers, biomes, sites), the history (lost age, hidden people, peoples, trade, stances, naming), chunks, buildings; the world options of the New World screen (terrain types and sliders, eras, settlements and sites, sizes up to 32768 and their dormant towns) |
| [generation4.md](generation4.md) | Generation 4: the taller land and the machine blight, towns that lie on the land, the architects and the great works, squares and mills, lanes, roads and villages that are born, the horizon; the rules for changing it |
| [kit.md](kit.md) | The kit: furniture, fittings, machines and carved pieces, one block a kind and thousands of pieces; what each is for, its model and how it moves; adding a kind and taking one out |
| [life.md](life.md) | A town round the clock: hours of trade, locking up, lamps, the night, the things in a room that people use |
| [lore.md](lore.md) | The world's lore: the myths, epics, values, gods, customs, heroes and sayings of every people, the stories between them, the legends of towns and of the lost age (built-in, and written by the language model with the New World option); lore.json; the Journal's Lore tab; what people know of it |
| [wildlife.md](wildlife.md) | The species catalogue, herds, packs and flocks, senses, hunts, rest, water, safe ground, seasons, regional populations, folding far animals away, saving |
| [explorers.md](explorers.md) | Routes over the world map, seeing the land (landmarks, ore, caves, water), the explorers' guilds and their expeditions, follow-ups |
| [travel.md](travel.md) | Fast travel between visited towns: the journey's plan and time, refusals, the world living through the hours on the road, arrival, explorers on the map |
| [content.md](content.md) | Adding blocks, items, recipes, clothing, profession stations and stores, buildings |
| [structures.md](structures.md) | Generation 3's buildings: the archetypes of the cultural structure library, the massing grammar, roofs, rooms, features and design languages, validation, the megastructures (stadium, castle, biodome, grand arch, sky needle), the town planner's quarters and superblocks, the builders' minds |
| [building.md](building.md) | How towns decide what to build, choose a design, and how their people raise it: the construction order, reach, scaffolding, materials and substitutes, crews, the debug view |
| [androids.md](androids.md) | Androids: people whose self is kept in the head, their interchangeable parts and what quality means, what pulls at one that keeps a place, what they make of the unexpected, the window that always opens, the machines heads are put in, the factory and the recycling center, how the browser draws them; adding models, duties and machines |
| [recycling.md](recycling.md) | The reclamation works: a plant of thirty-three working machines that take androids apart, how a run of a machine is told and shown, too many of them and the Drop, what a player can do, how everybody in there moves |
| [great-works.md](great-works.md) | The Descent, the reclamation works of a metropolis: four floors, 124 machines that keep nobody, the eight things they make of people, the twelve who work only there, the master desk |
| [machines.md](machines.md) | The machines that are somebody: an operation that takes its time (`ops.py`) and is seen done (`web/js/android/dev/`), how one is built |
| [hollow.md](hollow.md) | The Hollow, an alien faction (18+): hives grown near towns out of sight, now three-deck factories, their castes and disguised Masks, the registry of machine kinds, the device framework and its fourteen machines, the factory's ledger, abductions by night and by harrow-ship, captives as full people who can be found and freed, the town watch; the server-browser contract. The factory's design and its 33 further kinds: [factory-design/](factory-design/README.md) |
| [client.md](client.md) | The browser: entity interpolation, the person model and skin, faces, animations and poses, lighting, debug views; the Display Stand's field, pose and panel, the 18+ notice; the Hollow's people, machines, part library and materials |
| [weather.md](weather.md) | The weather and what it leaves on the ground (snow, wet ground, ice), its save; sky, clouds, haze, biome colours, snow cover, ambient particles and lamp glow |
| [persistence.md](persistence.md) | Save layout, the background save writer, keeping old saves loading |
| [speed.md](speed.md) | What keeps the game smooth: turns, kept answers, bodies made a piece at a time |
| [testing.md](testing.md) | The test suite, what each test proves, and how to write a new one |

## Golden rules

1. **Everything in the world goes through the game thread.** HTTP handlers and WebSocket messages either
   hold `session.lock` or post to `session.inbox`. Never touch NPCs, the world or the economy from another
   thread without the lock (see architecture.md).
2. **Nothing is scripted.** People only know what they saw, heard or were told. A guard learns of a crime by
   seeing it, being told in person, or a telephone call from someone who carries one. When you add a
   behaviour, give it a physical cause (a percept, a memory, a need) and a physical effect (an action the
   body carries out).
3. **Old saves must keep loading.** New fields get defaults on load (`d.get("x", default)`), never assume a
   key exists in saved data. See persistence.md.
4. **Keep the tick cheap.** The whole world gets 50 ms per tick. Long work (path searches) is spread over
   ticks with a budget; slow work (LLM calls, chunk generation, file writing) runs on other threads and
   reports back through the inbox. Run `tests/test_npc_life.py` and watch the tick times after big changes.
5. **Client and server agree on collision.** If you add a block shape, update both `sentient/world/blocks.py`
   and `web/js/shapes.js` and run `tests/test_collision.py`.
6. **Run the tests** in testing.md before committing; add a test when you add a system.

## Adding a new page

1. Create `docs/<topic>.md`. Start with one paragraph saying what the system is for, then the files involved,
   then "How it works", then "How to extend it" with a short checklist, then "Pitfalls".
2. Add a row for it in the table above.
3. Link to the code by path (`sentient/ai/society.py`) and name the functions and classes you describe, so the
   page can be checked against the code. Keep examples short and runnable.
4. If the page documents a rule (like the collision parity), point to the test that enforces it.
