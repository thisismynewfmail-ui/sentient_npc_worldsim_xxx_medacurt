# Sentient World: Rust & Bloom

A first-person medically accurate 18+ adult voxel world sim where every person is simulated: body, nervous system, genome,
mind, relationships, job, home and history. Towns are born, trade, build and grow on their own —
near you in full detail, far away in background processes — in a dark, mechanical world with
centuries of generated history and realistic biological and social topics and explicit mechanics.

The game is a local Python server (simulation, AI, world generation) with an HTML/WebGL client
(rendering, first-person play, UI). Utilize any 3rd party libraries or dependencies needed an include them within a "requirements.txt".

## Play

**Windows:** run `buildhere/SentientWorldSim.exe`. The console window is the world server; the game
opens in your browser. Close the console (or use *Quit* in the menu) to save and exit. Saves live in
`buildhere/SentientWorldData/`. See `buildhere/README.txt`. To rebuild the exe on Windows, run
`buildhere/build.bat` (PyInstaller). On any OS, `python3 tools/build_windows.py --reuse
buildhere/SentientWorldSim.exe` packs the current game into the existing exe's launcher and runtime.

**From source (any OS):** Python 3.10+ and a WebGL2 browser.

```bash
python main.py
```

Options: `--port 8765`, `--no-browser`, `--data <folder>`, `--host 127.0.0.1`, `--listen`.

**On your network:** nobody but this machine reaches the game - unless you start it with `--listen` (`python main.py --listen`,
or `SentientWorldSim.exe --listen`). Then it is shared with the local network on the same port: the console and the start menu
say at which address (`http://192.168.x.y:8765/`), and any device on the network opens it in its browser (to play there takes a
keyboard and a mouse, as here). Let Python (or the exe) through the firewall for private networks when Windows asks. There is one
player in a world, so one browser plays at a time, the last one to come in; the others look on through your eyes and take over with
one key. There is no password: whoever is on your network can open it and do there what you can do here - play, change the settings,
make and delete worlds -, so share it with networks you trust. Only the language model's key stays on this machine (once one is set,
it is not shown on other devices, and neither it nor the endpoint can be changed from there), and *Quit* there only leaves, saving
the world.

**For adults (18+).** The people in the world live, feel and remember, and it contains violence, injury and death;
captivity and restraint; and psychological distress. It is for adults, and adult content - including sexual content - is part of it.
The start menu says so the first time you open it in a browser and waits for you to confirm you are 18 or older
(it remembers your answer in that browser).
Settings > Gameplay > **Strong language** (on by default) lets the people held in an NPC Display Stand, and those who see
them, use rougher words and rawer distress; off, they say the plain versions.

## Controls (all rebindable, two keys per action, in Settings)

| Action | Keys | Action | Keys |
|---|---|---|---|
| Move | W A S D / arrows | Inventory + 2×2 crafting | Tab / I |
| Jump / swim up | Space | Interact (talk, open, use) | E / right mouse |
| Sprint | Left Shift | Attack / break | left mouse |
| Crouch / sneak | C / Left Alt | Use item / place block (hold to keep placing) | right mouse / F |
| Inspect NPC (inventory, mind, body) | F2 | Read thoughts (reload, with a gun in hand) | R |
| Admin top-down view | F6 | Debug overlay | F7 |
| Full NPC debug (anywhere) | F10 | Screenshot | F9 |
| Creative mode | F4 | Capsule: catch / set down a person (creative) | J |
| Choose a capsule (creative) | Page Up / Page Down | Lock / unlock a door | crouch + right mouse |
| NPC Collar (hotbar 8): on / off | right mouse on a person | Yank the collar chain | left mouse (collar in hand) |
| Hook the chain to a block / take it back | right mouse on the block | Waypoint: show marker / go back | O / L |
| Map & fast travel (click a visited town) | M | Party & reputation | P |
| Map marker: set / remove (on the map) | right mouse | Fly / land (creative) | Space twice |
| Journal & news | J | Stock exchange | K |
| NPC Display Stand: put someone in (creative) | J at the plate, a capsule chosen | Display Stand settings | right mouse / E on the plate |
| Draw / holster weapon | H | Chat / speak | T / Enter |
| Fire (hold: automatic) / strike | left mouse | Aim down the sights (a gun in hand) | right mouse |
| Hotbar | 1–9, wheel | Drop item | Q |

## The interface

The interface is a ship's instruments: black screens in gunmetal, mint on teal, an amber light on whatever is live.
Bottom left is your **bio monitor**: three bars for your health, blood and stamina with their figures, and beside them its
keys - the **test tube** (folds the vitals panel away, or brings it back), **?** (how to play) and **MAP** - your purse, and
the **mode buttons**, Live, Overseer (F6) and Creative (F4), lit for the mode you are in (with the mouse free, as in the
overseer's view, all of them can be pressed). Over it the **vitals panel**: your portrait - live: it
breathes, blinks and glances the way you turn, its face and body show how you are (hungry, cold, in pain, drunk, tired,
asleep...) and react to what happens to you (a blow, a meal, a discovery), and a sign in its corner shows what troubles you
most - your wellbeing with your mood in a word, and a key for each of your six needs - food, water, energy, warmth,
hygiene, bladder - with its name and figure, a bar under them and arrows while it rises or falls; over it,
strips for whatever you are going through (pain, bleeding, out of breath, drunk, soaked, a drawn weapon...). In the middle
the hotbar; bottom right the **kit**: your journal, the people with you, your pack, and what is in your hand - how many, how
sound, the rounds left and a RELOAD key. At the top the compass with your heading, the day wheel with the time and date,
and the weather; under them a line says what you are looking at, while four corner marks stand round it - round people and
whatever you can use; a plain block has a thin black outline instead. Top right **a plan of the ground about you** (its walls
at the height you stand at; people only once you have seen them), your town and your standing, and what people call you. Top
left the **notices** of what happens in the world; what is said near you runs up over your vitals. In **creative mode** the
needs fold away into the monitor;
**F6** flies the camera out of your eyes up to the overseer's view (the roofs peeling away beneath it) and back into
them. Every window, button, tab, notice and thing you can carry has its picture. The **world map** is your map: it shows the towns you have
been to or seen, the sites of the lost age that have been found, and the explorers out on the land (in creative mode,
everything). Its **map key** at the bottom left (towns, places, routes, life, realms) shows what each picture means and
how many of each are on your map - click an entry to show only that kind (more clicks add more, a double-click shows it
alone, "Show all" brings back the rest); hover one and those places glow. Above the key, the **address book** lists the
places you have bookmarked (the **Bookmark** toggle under a place's name in its panel - a town, a site, or your marker
kept as a spot): click one and the map takes you to it with its travel panel open.

**Creative mode (F4)** keeps your hunger, thirst, stamina, health and the rest full. In creative mode, look at
someone and press **J** to draw them into a capsule - it goes into the canister on the right of the screen (up
to six) - choose one with **Page Up / Page Down** and press J again while looking at a spot to set them down
there, like placing a block. J at an NPC Display Stand puts them in its field, and J at any of the Hollow's devices
that hold people (docs/hollow.md) puts them in a free place in it - the device takes them exactly as its own
keepers would, and gives them up the same way. They come out dazed, with no idea how they got there - and someone who finds
themselves set down somewhere strange (more so among strangers dressed exactly like them, or shut in) starts
to wonder whether they are being held.

In creative mode a quick **double-press of Space** takes off and flies (Space up, crouch down, sprint faster); another
double-press - or coming down onto the ground - lands, and a flight ended in mid-air never hurts.

**Waypoint**: you start with one. Set it down and it is your respawn point, with a beam and a marker (and the
distance) you can see through walls; O shows or hides the marker, L takes you straight back to it.

**Map marker**: right-click the world map to set a marker there (right-click again, anywhere, to take it away). It stands
in the world as a brass-and-ember beacon - a pillar of light from the ground, a turning ring, a floating compass-star with
the distance under it, readable near or far - and shows on the compass at the top of the screen; it is kept with your
save. The map remembers where it was looking and how far it was zoomed, between opening it and across saves. Escape
closes the map (or any other window) and nothing else.

**Creative palette**: in creative mode the inventory's right-hand panel is a searchable, grouped palette of every
block and item - click for a stack, right-click for one.

**Signs** carry their words: every shop, hall and café has its name (or its menu) lettered on its sign in its people's
style - ink on oak, brass, gold leaf, carved letters, chalk on slate, neon in the Neon Prefectures - and the builders word
a new building's sign when it is finished. Put a sign on a wall, on top of a block (it stands on a post) or under one (it
hangs from it), write on it in the sign editor (the sign is drawn as you type) and right-click it later to change it.

**Doors** lock: crouch and right-click one to lock it (or unlock it). A locked door won't open for you until you
unlock it, and it is a wall to anyone without the key - people still let themselves into their own home or
workplace and lock up behind them. Someone locked in a room works it out: they try the door, shout through it,
call for help, and the brave or the desperate kick a wooden door in or break through a thin wall.

**Talking** to somebody (E) stops the world: nobody moves and no blow falls until the window is shut. Whoever is coming for you can be
talked down, paid, threatened - or talked into it; what you say has its effect at once, on them, on their friends and on whoever stands
by, and the town hears of it. You can turn from one to the next, hire people (*Hire...*), sell them things, take the jobs on a notice
board or pin up your own, and ring the people you know from a telephone.

**The NPC Collar** starts in hotbar slot 8. Right-click a grown-up with it to put a steel collar on them and take
hold of its chain (it never goes on a child); right-click them again to take it off. On the chain they come along,
plead, dig their heels in, panic or turn on you, each as they are; past the chain's length they are dragged
after you (and you are slowed by how hard they pull back), and a left-click yanks the chain. The chain is
simulated link by link: it sags, swings, drags along the ground, drapes over things and snaps taut. Take the
collar off and they react in their own way. With the chain in hand, right-click a block to fix it to a hook there
(the collar goes with it; they stay within the chain's reach of the hook and live what life they can there);
right-click the hook to take the chain back. Take the - relief, flight, fury, cold contempt - then go back to what they
were doing; witnesses and they themselves treat it as a kidnapping.

**The NPC Display Stand** is a shallow alien plate; one is in your pack from the start (older saves get one once).
Place it like a block. In creative mode, catch a grown-up in a capsule (J), choose them, look at the plate and press J:
they float above it in a ghostly column of light, held at the wrists and ankles by glowing energy cuffs whose tethers run
to two rings turning round them. The field holds their body in stasis - hunger, thirst, tiredness, wounds, age and a
pregnancy all stand still - while their mind goes on: they struggle against the cuffs, panic, plead with you, call for
help, glare, endure, watch, hide their face from the stares, sag, weep, reel when spun, doze at night, each as they are;
they see the world turn past, feel the strain of the cuffs, the height and the spin, and react to every change you make.
People who see them react as to a kidnapping - kin and friends cry out, the brave shout at you, guards come for you,
some plead with you for them, the curious stare at the device - and when you are not close by, kind or brave townsfolk
and guards come to pry the plate and free them. Let go (the panel's Release, their menu, a rescuer, the stand broken),
they react as who they are - flee, rage, sink to their knees, thank or scorn - remember it, report it and carry it.
J on the floating person takes them back into a capsule. Right-click (or E) the plate for its **settings**, live for
every browser: rotation speed and direction, facing (Face me), sway, float height, bob, tilt; arm and leg spread, the
ankle cuffs' position (the hip bend they cause), cuff slack, a waist band, ring or band cuffs, a Shock interval (a jolt
of current through them every 1 to 10 seconds, Off by default); energy and field colour,
glow, veil, pulse, sparks, hum, scan lines and light; a live Comfort meter (the same strain the person feels), built-in
and your own presets, Reset and Release. A low ceiling lowers them and close walls draw their limbs in. It is a
sci-fi restraint for frightened captives: it takes adults only, the body shows as it is and clothes can be changed,
the pose keeps to a fixed envelope (the legs never far apart, drawn together as the hips bend or the body reclines),
and the ordinary feelings apply to a held person - attraction, embarrassment and shame included.

**Fast travel** is on the map (M): towns you have been inside are ringed in gold. Click one to see the journey -
the distance by road, how long it takes on foot (or riding a horse of your own), when you set off and arrive, where you
will stand (beside your bed if you sleep there, else the town's square, hall or palace), who comes along and how you
will be when you get there - and press Travel. The clock moves on by exactly that journey, nights camping included, and
the world lives through those hours: the people you left behind go on with their lives, towns trade and build, the
weather and the seasons turn, the explorers walk on, crops grow; you get hungry, thirsty and tired on the way and eat
from your pack. Your party comes with you (anyone told to wait stays), and so does someone on your collar chain. You
can't set off with something dangerous close by, a guard after you, while swimming, falling, bleeding or shut in. While
the map is open, every party of explorers away from home moves on it, live - hover one to see who they are and where
they are going. When you have arrived the world is saved.

In **creative mode** the map shows everything - every town (the hidden peoples' too) and every site of the lost age -
and every place on it is a destination: click any town, visited or not, any site, any party of explorers (you arrive
wherever they have got to, beside them and their camp, and they walk on) or your marker. The journey still takes its
time and the world lives through it, unless you tick "Arrive at once". You arrive on open ground - never in a wall, in
water, on a roof, up a tree or in a pit - with the land loaded and the people there awake.

Field of view defaults to 90°. *Bright Night*, *Skinnier bodies* (everyone one body form slimmer), seasons
(set / pause on a season), ageing (off = adults stop at 25), time speed, NPC thoughts, subtitles, your own
look (body, body form, skin, hair, eyes, or a skin file of your own), Strong language and the LLM endpoint (with its reply length, thinking level and
thinking budget - Max thinking tokens, sent as `reasoning_budget_tokens`) are in Settings.

## What is simulated

* **World** — continents drained by real rivers (waterfalls, lakes, deltas), 28 biomes from cherry groves
  and bamboo forests to volcanic ground, snowy taiga and badlands, caves and depths, ores; regions,
  continents, vast lands, huge (16384) and immense (32768 blocks across) worlds, whose far towns wake as you
  travel. The New World screen sets the terrain - Continents, Pangaea, Archipelago, Highlands, Canyonlands
  (mesas, banded canyon walls, natural arches, hoodoos), Fjords, Great Rivers, a Frozen World of ice sheets and
  sea ice, a Tropical World, Volcanic Isles with lava in their craters - and sliders for the sea, mountains,
  ruggedness, rivers, climate and biome size; the era (Ancient, Medieval, Age of Sail, Industrial, Modern,
  Future, or mixed ages), which decides the peoples, their inventions, towns, stores and building styles; how
  dense the settlements are and of which kinds, the sites of the lost age, ruins and the hidden people; and
  where you wake. A quick sketch of the land and what creating it will take are shown before you create it.
  A history simulation from the year 1500 founds,
  grows, ruins and rebuilds hundreds of towns across a dozen civilisations - wars, alliances, plagues,
  dynasties, inventions, trade roads between friendly realms - after a lost age of precursor peoples
  whose vaults, ziggurats, temples, gates and stone circles still stand in the wild, and with a hidden
  people (the Elder Remnant) off every map until someone finds them. Every place is named by the
  chronicle (after founders and mother towns). The history is told line by line while a world is made,
  and the Journal's Chronicle holds the known peoples, their stances, trade roads, legends and tales.
* **Towns** — a city engine plans districts (noble, market, residential, poor, farm, industrial…),
  streets and plots by culture, wealth and technology; a house engine builds every home and store
  room by room with navigable stairs and 3-block ceilings; megastructures (towers, halls, mines,
  docks, mills, lighthouses, cathedrals…). New worlds (generation 3) are planned in named quarters
  (market quarters, high streets, financial and neon districts, workers' quarters, garden suburbs,
  villa quarters, noble hills, factory districts, slums) and built by a cultural structure library:
  120-130 base structures for every people - shacks and cottages to manors and noble palaces, bakeries,
  noodle bars, cinemas, department stores, police stations, fire stations, courthouses, prisons, rail
  stations, data centres, embassies, skyscrapers, arcologies - each a massing of wings with roofs, rooms,
  furniture and facades in its people's own design language, poorer quarters plainer, older and worn; and
  true megastructures: stadiums and colosseums, moated castles with a keep, barracks and stables in the
  bailey, geodesic biodomes over gardens, triumphal arches and twin arches, sky needles with a viewing deck
  and a restaurant - all walkable inside, all checked with the NPC movement rules. Technology grows by
  itself (schools, libraries, laboratories and neighbours), with no ages: new buildings follow what a town
  knows now. The map names a town's quarters and landmarks. Stores exist where there is demand; a building with a
  door and a profession block *is* that kind of store. Towns collect resources, develop and decide what
  to build next with a small planner network that learns from what each finished building did for the town;
  designs are chosen by beauty, fit with the street (a style network trained on the town's own buildings) and
  cost. The townspeople raise them block by block, storey by storey: crews claim stretches of the work, fetch
  materials from the site's depot, lay only what they can reach from where they stand, put up scaffolding and
  climb it, make do with other materials when one runs out, and take the scaffolding down when the building
  stands (F10 shows each builder's plan). Owners upgrade their profession blocks with refined materials and
  word the signs over their new shops. Towns grow faster when you donate. Buy a vacant house or commission one
  from the town's builders. Any building
  with a door and a profession block is that kind of store: put a butcher's block into a house, or into
  a room you built yourself (walls, roof, door), and it opens as a butchery with someone from town hired
  to run it; take the block out and it closes. Chests, profession blocks, beds and the like are used
  standing right beside them, by you and by NPCs.
* **People** — generated into the lore at world creation, saved one JSON file each
  (`saves/<world>/npcs/`), activated in full when you come near and simulated in background
  processes until they die. They are blocky, skin-textured figures in the style of Minecraft player
  skins (64×64 layout at double resolution): a head, a chest, waist and hips that bend, upper and
  lower arms and legs, and an outer layer over every part. Three body forms come from the genes and
  are inherited: classic (4 px arms), slim (3 px arms, the "thin" skin model) and skinny; adult women
  get a waist, curved hips and a small thigh gap, children keep child proportions. Faces are layered
  and animated: eyes with iris, pupil, highlight and lashes that blink and follow what the person looks
  at, brows and mouths that show 20 expressions, talking, blush and tears. Hair is built from layers
  and 3D pieces (long curtains, side locks, ponytails, twin tails, buns, braids...) that sway, and
  shows fully when a hat comes off. Diploid genomes with linkage and mutation give inherited faces,
  eye and hair colour, height, weight, body fat, body form, build and temperament; persona tags drive
  skills, values, clothing, hair, jobs, daily schedules and how someone stands (hands on hips, arms
  crossed, hands clasped, head tilted...). Bodies have blood volume, heart rate and pressure, oxygen,
  pain, fractures, infection, alcohol (Widmark), toxins and temperature, with touch sensors on body
  parts that feed emotions with their source and context. Minds have needs, 23 emotions with reasons,
  memories, thoughts, relationships, moral weighing of drives against self-control, and a small habit
  network that learns from outcomes; an optional LLM refines decisions and writes their words, notes
  and books. In **True LLM Mode** (Settings > AI / LLM, off by default) it is the mind of the people near you: they
  plan, refuse, hire each other - to somebody's face, by a notice on the board, over the telephone - buy, sell (an
  android too, which is then the buyer's) and remember, and what they decided stays with them when it is off again.
  Sight cones, light and foliage-aware stealth, directional hearing, shame and modesty
  awareness, festivals and tavern dancing, courtship and family life (adults only, consensual),
  pregnancy and birth with inheritance of looks, persona, belongings and home.
  Feelings fit the person: temperament sets how strongly each one is felt, opposite feelings push each
  other down for as long as they last (shame keeps joy and affection low until the person changes
  something - gets dressed, gets away, is comforted), good things lose their shine when they keep
  coming, and nobody is mortified and delighted at once. Modesty answers to anyone's eyes - other people
  looking count just like the player - and someone seen underdressed hides or covers up. Furniture is
  noticed live: move or break a bed and its owner knows (a sleeper wakes up), put one in and they take it.
  People read their situation: a bounded flood fill finds when they are shut in (no way out, a locked
  door, a pit), and that, with being set down somewhere by someone, a collar, the dark, the time it goes on
  and strangers about them dressed exactly as they are, builds a belief that they are held - with fear,
  nerves, sharper senses, hope that falls with every failed try, and life put on hold. They search the
  walls, try the doors, call for help (others come to break them out), kick doors in, plead with their
  captor, cower, despair, follow whoever finds the way out, and report it once free. Held in a Display Stand's
  field, the field itself is the prison: a mind that goes on in a body held still, with lasting harm afterwards
  (nightmares, flashbacks at the sight of the one who did it, keeping away from them, unease near the device) that
  time and kindness ease. The dead stay dead
  and grey as they rot; God mode keeps an NPC on their feet, healing a point a second; pregnancy can be
  set from F6.
  Body-shape genes (bust, hips, waist, thighs, shoulders) give women hourglass, pear, athletic, slender
  and other figures (stylized and clothed); feelings show in the body as well as the face - slumped
  and head-down in sadness, trembling in fear, fists in anger, jumping for joy, crying into their hands,
  sinking to their knees and onto all fours in despair.
* **Memory and society** — every person keeps structured memories (who, what, where, how it felt, how
  important) indexed by small hashed vectors for relevant recall, strengthened by repetition and fading
  with time; a map of the places they know (wells, pantries, shops by what they sell, their work, fires,
  guards, danger) reinforced by every errand that works and weakened by those that fail; and intentions
  that new events raise or lower. A company meter (a social battery) makes loners and goths tire of
  crowds and leave, while long solitude makes people seek company, call out and eventually cry. Personal
  space keeps bodies apart. News, gossip and trades pass between people as real memories and real goods;
  witnesses walk to a guard (or telephone one) to report a crime, and guards patrol, pursue and confront -
  nothing is known unless someone saw it or was told. Talking with someone persists between visits and
  what they agree to do they actually do (follow you, wait, go home, give you something, dance, hug...),
  shown live in the conversation window.
* **Androids** — manufactured people whose whole self is kept in the head: flat Basic humanoids, Fembots painted for
  their jobs, porcelain Maid Nandroids, Labor Robots, and chassis on tracks that were never meant to have anybody in
  them - a hundred models, every unit of one different. Head, torso, arms and legs come apart and fit on any other
  android; a limb loses a grade each time it comes off, wears with the years and the town's fortunes, and at nothing is
  broken until a factory mends it. A maid may end up with a labourer's arm, and has an opinion of it. The head alone is
  somebody: carry it, kick it, set it down facing the window, fasten it into a lamp post, a terminal, a songbox, a street
  sweeper - it sees, remembers and talks. Right-click one, in any state, for its window: its six sockets, how it is, what
  it thinks of each part, what it carries, and the talk (the same sockets are in the F6 view). Given a place to keep, it
  finds its own work there out of what needs doing and who it is, puts it down when something matters more, and comes
  back to it. No two of the hundred and twenty models stand, walk or pass the time alike. Every modern or future city has an Android Factory
  (units, orders, parts, repairs). One that is yours does what it is given to do, whether you
  bought it, talked it into coming or took it; what it makes of that is its own affair, and follows from what it is used for.
* **The Reclamation Works** — where they end: a hall three storeys high over a pit, with thirty-three machines in it that run whether you
  are there or not. Hand one in at the counter and it is weighed, hung on a hook by the ring in its neck, turned out, drained, graded and peeled, and
  an arm with one eye says where it goes: to the frame that takes it apart joint by joint, to the pot of steel, to a tower of shelves with a head on each,
  through a hole in the deck into a box with three walls that move. What comes out is ingots, limbs, new arms, and cubes that can still talk. They know
  where they are and what is ahead, and say so; the robots who work there have made a craft of it. Buy an arm off the shelf, a head
  out of the vault, or have back the one you handed in, if you are quick; ride the belts; press the red button and get somebody down while it all stands still.
* **Machines with somebody in them** — 68 of them run on an android's head, and do what they do with that mind: a clock that
  says the hour, a mirror that tells the truth, a strongbox that opens to whom it likes, a newspaper that prints what it has
  noticed, a switchboard, a chess player, a hat stand. Thirty are darker, and some towns have a house for them: a still that
  draws off what somebody remembers by the bottle, a bench with six screws for who they are, a frame that makes another of
  them, a voice that calls people in, a furnace that has to read out the names. And not all of them are blocks: a head goes in
  a lantern that really lights your way and sees what is in the hedge, on a pack frame to watch your back, on a kite, in a
  man-trap, on the front of a shield, or is sewn to your shoulder, where it tells you what people are thinking. The people of
  the towns carry them too, and talk to them.
* **Small robots** — twenty of them, none like another, each with a trade that changes something: a lamplighter on stilts, a crab
  that washes windows, a snail with a mop, a samovar, a pillar box that knows everybody's hand, a town crier under a balloon, an
  umbrella stand that cannot bear to see anybody wet. Many of them have a head on that used to be taller.
* **Androids among themselves** — one looks at another and minds, or doesn't, that it has the same face, that it has knees, that
  it is dressed and I am not, that that is my arm. They give arms back, or keep them; give away a hat; promise to visit a head
  that cannot come to them, and do or do not; carry word from one machine to another; tell each other what you did; and come
  at night with a spanner. People who knew one before see what has become of it, and may want it back.
* **Explorers** — two to four in a village, about ten in a city, given the calling at world creation, gather
  in explorers' guilds: a leader recruits friends, picks a goal from rumours, leads and unexplored directions,
  packs supplies, and the party walks routes planned over the land (bridges and fords, roads preferred,
  slopes and swamps slower), camps by its fire at night, explores, and comes home to report - or phones in
  from where there is a line. People see the land: distant towns, ruins, peaks, lakes and rivers by line of
  sight, ore in a rock face, cave mouths. Finds - sites of the lost age, resources, even the hidden people's
  towns - go into the chronicle and the news, and bring work orders, new roads, trade or trouble.
* **Survival** — people drink at wells, taps, kegs, rivers and from their pantries, eat full meals, warm
  themselves by fires or under blankets, get out of the rain, bind their wounds, shoo vermin away, and
  sleep wherever is sheltered if they cannot reach a bed; the body defends its temperature (shivering,
  sweating) and harm from hunger and thirst builds over days.
* **Clothing** — nine slots (face, inner/outer top, inner/outer bottom, socks, shoes, hat, jacket);
  the base layer is a smooth, featureless body in the person's skin tone with underwear and hosiery
  painted on it, the outer layer carries shirts, trousers, dresses and jackets, and skirts, hoods,
  hats, puffed sleeves and shoes are 3D pieces. Garments are items with quality 1–5 drawn as fading,
  dirt, frayed hems and rips (a rip shows what is underneath); they are chosen by gender, age, persona,
  culture, wealth, job and weather (children only ever get age-appropriate clothes); work and
  off-duty outfits; any trade or sale lowers quality one step. Each trade has recognisable work wear
  (chef's whites, butcher's and smithing aprons, scrubs, cassocks, uniforms, hi-vis vests...), grown-ups
  have office and evening fashion, and everyone changes into pyjamas or a nightgown for bed and back into the day's
  clothes on getting up. Babies wear their people's baby clothes and grow into a child's at two; whatever reaches
  someone (lent, found, carried) goes on only if it fits their sex and age, and no garment is ever lost or doubled
  by dressing, lending or giving. The Neon
  Prefectures dress in street fashion and tradition - yukata and kimono with an obi, haori, hakama,
  hoodies, cargo trousers, tabi and geta, shrine vestments, cafe and arcade uniforms - and the Elder
  Remnant in long robes of deep blue and teal trimmed with gold, tabards, hooded cloaks and jade circlets.
* **Economy** — stores with real vendors restock from their own production at profession stations
  (which can be upgraded), dynamic prices from supply and demand, pawnshops full of what people sold
  them, a stock market of town companies traded by NPC strategies, dividends and a director that
  stages festivals, raids, plagues, booms, crashes, storms, caravans, scandals and plots (barons,
  villains, traitors, a bank CEO).
* **The arsenal** — every weapon is generated: eight makers (Ashen scrap, the Consortium's steam-age
  brass, Meridian service arms, the Neon Prefectures' glowing kit, the Elder Keepers' gilded relics, the
  Hearthwood flintlocks, the Lattice's prototypes and the alien Hollow's living chitin) times 22 archetypes
  (pistols, revolvers, SMGs, rifles, snipers, shotguns, blunderbusses, miniguns, railguns, rayguns, plasma
  repeaters, arc projectors, knives, swords, machetes, axes, spears, clubs, maces, batons, whips and shock
  sticks), with rarities, parts, finishes, traits and elements - tens of thousands of looks, each a Blockbench-
  style voxel model painted after the concept art, with its own icon, first-person animations (aim down the
  sights, kick, slide, reloads per magazine, drum, cylinder, tube, cell or battery, slashes, chops, thrusts, a
  whip's crack, a prod's arc), projectiles, beams, flashes, smoke and casings. Wounds depend on the kind of harm
  and where it lands (calibre, pellets, blades, clubs, lashes, fire, electricity, frost, toxins) and leave marks
  that heal over days into scars - and fear, memories and trauma that last. People are armed by trade, people,
  temper and purse (most carry nothing), want weapons for protection, for looks, for how they go with their
  clothes or just because they are cool, buy them over the counter with rounds to go with them, loot them off the dead -
  and may not know how to work what they find (a farm girl can't fire an alien raygun: she clubs with it). A weapon
  on somebody is understood: hands up, on their knees, behind their mother, talking it down, laughing it off, by who
  they are and whether they know what it is; those who see it stare, back off, fetch a guard. They carry rifles as
  rifles and pistols as pistols, clean them, practise, show them off, fight at a weapon's own distance with blows that
  can be seen coming - over a fence at what shows above it, and through glass not at all: then it is the glass that gets it,
  and a stone for somebody up on a wall. Animals take a blow as animals do: a hound locks rigid under the prod and learns to
  keep clear of whoever holds it, cattle are driven with it, a deer shot badly runs, limps and drops further on. Whoever has been hurt is seen to by whoever cares for them, or by a doctor: a hand on the wound, a
  bandage, a pulse felt for, and *who was it?* A weapon let fall lies where it fell until somebody gets down for it - by a body,
  where their own people will mind, or in the middle of a fight, if nobody kicks it away first. A guard has a word with anyone
  walking the streets with a weapon out, then covers them until it is put away; a thief is stopped, not shot, and known again if they
  got away. You start with a Shock Stick (hotbar 7) and two spare batteries. See
  [docs/arsenal.md](docs/arsenal.md).
* **Nature** — a living ecology: every species is data (diet, herd/pack/flock/pair or solitary, day,
  night or twilight, habitats, senses); herds graze together round a leader inside a home range, packs
  stalk, chase and bring down prey, prey see and hear people, NPCs and predators and flee as a group,
  animals rest in cover, drink at the water, never walk off cliffs or into lava, migrate or hibernate
  with the seasons, and regional populations recover after hunting (elk, mountain goats, yaks, marmots,
  red pandas, snow hares, white foxes, cranes, pheasants and ember lizards among them); distant groups
  are folded into summaries so the world stays cheap. Towns are where people are safe: packs of rad hounds and rats - and wild bees,
  bears and the like - keep out of them, hunts break off at their edge, townspeople cry the alarm, the weak get indoors and bar the
  door while guards and the brave go for the beast, and raids are announced, fought off and never take a whole town. Livestock and pets with genomes and breeding; flowers that cross-pollinate
  and blend colours; crops and saplings that grow; water that flows through floodgates; creatures of the
  night and of the depths.
* **Weather and sky** — weather from air masses, fronts and cyclones with wind, humidity, rain, sleet, storms,
  snow and blizzards; snow lies and deepens where it falls (never on desert ground), melts in the sun, ground
  gets wet and freezes into ice, all of it saved; blocky clouds drift with the wind and follow the weather,
  casting shadows; biome colours change with the seasons and blend across borders; haze, a seamless horizon,
  falling leaves and petals, chimney smoke, embers, fireflies over grass and water, halos round lamps at night,
  and optional sun shadows.

## Layout

```
main.py                 entry point (server + browser)
sentient/
  core/ world/          noise, chunks, terrain, world map, history, names, blocks
  build/                city engine, house engine, megastructures, aesthetics network
  life/                 genome, body & nervous system, persona, mind, memory (episodes, places, intentions), NPC
  ai/                   navigation, perception, brain, actions, society (company, gossip, reports),
                        social, combat, swarm, LLM client
  persist/              background save writer
  sim/                  session loop, NPC manager & background simulation, towns, weather,
                        creatures, director, player interaction
  econ/ items/          market & stocks, items, clothing, crafting, inventory
  net/                  HTTP + WebSocket server
web/                    browser client: people (person.js, skin.js, face.js), world, UI (three.js r170 in web/lib)
tools/                  Windows cross-build (C launcher + payload builder)
buildhere/              SentientWorldSim.exe, build.bat, icon
tests/                  smoke test, NPC life, awareness and creative-mode, building, store and collision tests
docs/                   developer documentation: how every system works and how to extend it
```

## Developer documentation

`docs/` explains every system and how to extend it safely - start with [docs/README.md](docs/README.md).

## Tests

```bash
python tests/smoke_server.py
```

Creates a world in a temporary folder, joins over WebSocket, streams chunks, wakes NPCs, talks to one,
uses the admin panel, trades stock, saves, quits and reloads (about 10 seconds).

```bash
python tests/test_arsenal.py
```

About 45 seconds: the weapon generator (deterministic, thousands of distinct weapons, every maker and archetype),
competence and taste, wounds and marks; then a live world: the player's Shock Stick, who is armed, a prod's burn
on a forearm with the cry, the fear, the trauma, the memory and the flinch it leaves; a guard drawing, firing and
reloading; what the shops sell, a purchase handed over, loaded and sold again; a guard covering a drawn gun in the
street; looting; saving.

```bash
python tests/test_weapon_people.py
```

A few minutes: a weapon held on people, orders, shots past them, fights at arm's length, somebody out cold let be, what
people do with a weapon in their hands, who goes to somebody hurt and what for, what becomes of a weapon by a body or in
the middle of a fight, somebody behind a fence, behind glass or up on a wall, hounds and cattle, thieves and guards.

```bash
python tests/test_weapon_client.py
```

About a minute, needs Node.js: people and weapons in the browser measured frame by frame - moves, falls, poses, holds,
blows, reloads, hands on somebody's wound - hands where they belong and nothing through anybody.

```bash
python tests/test_creative.py
```

About 20 seconds: creative mode holds your meters full, J catches a person in a capsule (out of the world, not
simulated, kept through a save and reload) and sets them down dazed where you look, the canister holds six,
and survival mode lets the meters run again.

```bash
python tests/test_buildings.py
```

Generates a world, plans every town and builds every plot (about 4,500 buildings), then walks each one
with the NPC movement rules (`tests/walkcheck.py`): doors, beds, seats, counters, chests and profession
stations must be reachable, every store must have its stations, and plots must fill their lots without
overlapping each other or the streets. Wilderness crypts, shrines, watchtowers and camps are checked too
(about 30 seconds; pass a seed and map size to try another world, and world options as JSON, e.g.
`python tests/test_buildings.py 777 2048 '{"era": "future", "terrain": "canyonlands"}'`).

```bash
python tests/test_world_options.py          # add "slow" for a 16384-block world as well
```

About three minutes: the default options make exactly the world no options make; every terrain type and era
generates and is what it says (one landmass, islands, canyons with arches and hoodoos, ice sheets, lava in the
craters; each era's peoples, inventions, technology, towns and stores, glass and neon in the future); same seed
and options, same world; the sliders and site options change what they should; worlds reload with their
options and regenerate the same chunks. `slow`: a 16384-block world is created with its far towns dormant,
walking up to one wakes and peoples it (its survey in a worker process, never on the game thread), fast travel
home leaves the sleeping towns asleep, and it survives a reload.

```bash
python tests/test_stores.py
```

Profession blocks make stores: a house with a butcher's block becomes a butchery with a worker hired and
stock in the market, it can only be used standing beside it, taking the block out closes it, a room
built from scratch with a door becomes a store, a roofless pen does not, and the store survives a reload.

```bash
python tests/test_npc_life.py
```

Runs a town for a game day without the LLM (about two minutes): nobody may die of thirst, hunger or cold,
eating and drinking errands must succeed, standing people keep their personal space, everyone learns where
water and food are, a theft seen by bystanders is remembered and reported, a stranger talked round really
follows, the chat history persists, and minds round-trip through saves.

```bash
python tests/test_npc_awareness.py
```

About 35 seconds: feelings stay balanced and fit the persona (shame keeps joy down, temperament scales
feelings, praise wears off but fear and loneliness don't), someone seen underdressed by another NPC - with
the player far away - feels it and hides, a sleeper wakes when their bed is broken and takes a new bed put
in its place, Pause meters holds hunger, thirst and tiredness without God mode or feelings, and Save & quit
returns at once with the save on disk.

```bash
python tests/test_persistence.py
python tests/test_chest_save.py
```

People keep their exact place and what they were doing through a save (asleep in bed, moved by a capsule,
mid-errand), with money, feelings, memories, clothes and pockets; towns save with their projects.

```bash
python tests/test_npc_states.py
```

About 50 seconds: the dead fall, can't be talked to, grey and are gone after eight days (through a reload);
God-mode NPCs take a beating without fainting or dropping below a point and heal a point a second; nobody
sees through a wall or behind their back; pregnancy (never for a child) slows a woman down and ends in a
birth; the no-hunger/thirst toggle holds only those two meters; someone in their underwear in the street
feels it at once and the people around take it in.

```bash
python tests/test_captivity.py
```

About 50 seconds: crouch-use locks a door and the path planner respects it; someone locked in a room finds
they are shut in, believes they are held (and by whom), grows afraid and watchful, is heard banging and
calling, and kicks the door in and gets away, meaning to report it; someone set down in a sealed stone box
searches, calls for help (heard outside), loses hope with each failure, keeps their belief through a
reload, and gets out the moment a wall opens; strangers set down together all dressed alike catch on from
each other and make off. Routine checks stay cheap.

```bash
python tests/test_androids.py
python tests/test_android_duty.py
python tests/test_android_dark.py
python tests/test_android_errands.py
python tests/test_android_rigs.py
python tests/test_android_kin.py
python tests/test_androids_client.py
python tests/test_android_ops.py
python tests/test_devices.py
python tests/test_plant.py
python tests/test_plant_motion.py
```

About eight minutes for them all: androids and their parts, minds, machines, factories and recyclers; a nandroid that keeps a
library through whatever happens in it, every android's window opening in every state, a dozen of them with anything at all
going on round them; the thirty dark machines and what they take; the twenty small robots at their trades; what one carries with a
head in it, and other people's; what androids make of one another and do about it; the browser's drawing of every part, gesture
and machine; and the reclamation works, where nobody is ever in two places, and nobody moves like anybody else (four of them need Node.js).

```bash
python tests/test_collar.py
```

About 15 seconds: the collar starts in slot 8, never goes on a child, goes on a grown-up with the chain in
hand, a yank jerks them toward you, walking away drags them (never further than the chain allows, round
corners too), onlookers see a crime, it all survives a reload, and taking it off brings a reaction of
their own, a memory and an intention to report it; a chain let go of can be picked up again.

```bash
python tests/test_display_stand.py          # [seed] [--no-browser] [--keep] [--shots=DIR]
```

About five minutes (Node.js, and Playwright for the browser part): the NPC Display Stand. The browser's pose maths
against the server's (settings cleaned identically, the same strain, the pose envelope through 20 000 random
poses, no strobe); on the server the starter kit, placing, putting someone in and every refusal (never in both the
canister and the world), stasis, the safety rules, the held person's mind, reactions and conversation, the room,
walkers, settings and presets, witnesses, guards, rescuers, release and its aftermath, every way out, the trauma it
leaves (and that the collar, the chain, being locked in and the capsule feed none of it), the background and a save
and reload; then in headless Chromium the floating, turning person, the field in its colours by day and night, the
spread, the hip bend, a real struggle moving the cuffs, the panel, J at an occupied stand and the 18+
notice - with screenshots (`--keep` or `--shots=DIR`) and no console errors.

```bash
python tests/test_fast_travel.py
```

About 90 seconds: towns are visited by walking into them (hidden ones only once found) and the set survives a reload;
fast travel is refused with clear reasons (not visited, already there, seated, falling, swimming, a dangerous animal,
a guard after you, bleeding, shut in, a journey you would not survive); you arrive on safe ground in the town's centre,
or beside your bed; the party, the dog and someone on your chain come along; the clock moves on by exactly the journey
and everything lives through it (the people left behind, towns, markets, weather and season, wildlife, expeditions,
crops, items on the ground, your body and your companions'); a save on the road finishes the journey; the explorers
away from home are listed and move.

```bash
python tests/test_placement.py
```

About 10 seconds: a block goes under your feet the moment they clear its cell, so jumping and placing below you builds
a pillar (and the browser's own code, run in Node, really does build one at 60, 20 and 8 frames a second); never into
your body or anyone else's; bridging, slabs, stairs, doors, beds and torches still go where they should; a refused
place or dig is answered so the browser never keeps drawing what isn't there; things picked up are gone for good; a block
waiting for your feet is dropped if you change what you hold (the bread is never eaten by it), a torch held down is put
once, and logs and slabs are drawn at once the way the server lays them.

```bash
python tests/test_client_state.py
python tests/test_robustness.py
```

About ten seconds: the browser's own code in Node keeps asking for the looks of the people it sees, nearest first,
and never lets people who walked off hold the queue (that is what left the people met after a long walk invisible);
the same notice again is one line with a count. On the server, an error in the game loop is printed in full once and
then only counted (and kept in `errors.log`), a person whose update keeps failing lets go of what they were doing and
goes on living, and the browser's questions about looks are always answered.

```bash
python tests/test_motion_client.py
```

A few seconds: the browser's own code in Node, on a fake clock, shows people and things moving smoothly when the
server's game time runs slower than real time (86%) and snapshots come in clumps: the render clock learns the server's
rate and stays inside the snapshots, a walker is drawn at an even speed with the walk cycle following what is drawn
(nobody slides with still legs or walks on the spot), a late snapshot is blended in rather than jumped to, a thrown item
falls without rising, hanging or stepping back, an item dropped with Q leaves the hand at once and is handed over to the
server's item without a jump, and people's models are built a few per frame, nearest first.

```bash
python tests/test_browser_play.py
```

A few minutes, in headless Chromium: breaks blocks, drops and picks up items and checks after every step that the
page draws exactly what the server holds, then pillars up eight blocks holding jump and use while looking down.

```bash
python tests/test_signs.py
```

A few minutes (Node.js, and Playwright for the browser part): the lettering's layout and every sign's lettered faces in
Node; a shop sign's words and people in the chunk payload, the player's signs and the sign editor, a crew-built shop's
sign from laying it to its owner's line, all through a reload; and in headless Chromium the words really on screen on a
generated shop's sign, the crew's and the player's, with no console errors.

```bash
python tests/test_map_creative.py
```

About a minute: in creative mode every town (an unvisited one, a hidden one), every site of the lost age, a party of
explorers far away and the map marker are destinations, survival refuses them; you arrive on standable open ground
(never in a block, water, a building, a tree or the air) with the chunks loaded; an expedition is brought into the world
once, at its place, on the ground, with its camp if it is camping, and walks on; "arrive at once" passes no time, an
ordinary journey does; the map's view and marker are saved and restored (and an older save has neither); flight is
accepted only in creative mode and a creative fall never hurts. `node tools/map_creative_check.mjs` checks the browser
side (Escape, zoom kept, the marker and its beacon, flying) and takes screenshots.

```bash
python tests/test_town_safety.py
```

About five minutes, at a wasteland town among rad hounds and scavenger rats: a game day and a half with the player in the
street costs the town nobody (before the fix, 6 of its 14 people were dead by the first morning) and the player is
never bitten; no pack lives in or by a town, none starts a hunt on someone in the town and a chase is broken off at its
edge; no bee colony or other animal that goes for whoever comes near lives in a town either, and none stings someone in
the street; a hound struck in town snaps back, set on by two it is driven off with its pack; nothing bites through a closed
door; someone who sees a raider cries out, the weak get indoors and shut the door, a guard goes for it; a raid is
announced, the bell rings and the raiders withdraw before it costs the town more than a raid may.

```bash
python tests/test_lag.py            # --quick: the made-up-world part only (a second)
```

Lag with many people about, on the server. A dropped item comes down on the top of what it hits in the tick it hits it
(no hovering above the ground and falling again in little hops) and its snapshots carry its velocity while it flies; a
body standing about (idle, looking round) that is pushed or steps along is shown walking, never someone sitting or a
teleport, someone talking, eating or at work keeps showing that while pushed, and what the person is doing is left as it was; the seat a person picks, a town's spawn point and the weather a body feels
are exactly what they were before the work was cut down; the game loop's garbage collector is settled at load.

```bash
python tests/test_collision.py
```

Needs Node.js: compares the browser's collision boxes with the server's for every block, orientation
and fence neighbour combination (about 25,000 cases), so the player collides exactly like NPCs do.
