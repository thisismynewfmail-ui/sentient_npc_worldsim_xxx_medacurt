# The Ways: the factory's transport (binding design, v1, Dec 23)

The owner, Dec 23: **"MAKE SURE YOU'RE NOT JUST BUILDING SEATS!!!!!! A FACTORY MEANS FACTORY!!!!!!! MASS AMOUNTS OF
"RESOURCES" MOVED IN RACKS ON UPPER RAILINGS THROUGHOUT THE FACILITY, EXTREME COMPLEXITY AND MULTIPLE METHODS OF
TRANSPORTING THE PRODUCT/RESOURCES!!!!!"**

What it means here: wherever the player stands below ground, product moves. Hundreds of loaded racks glide on overhead rails
through every hall and through the rock between the halls; a hoist lifts them from deck to deck; cranes take them off and
stack them into store walls that climb out of sight; bottling and pressing machines work without anybody in them; tubes
shoot canisters along the walls; screws lift salt; walking haulers cross the ring. And none of it is decoration: what hangs
on a rack is what the hive has, where it goes is where it is needed, and when the power sinks the whole river slows.

Read with: `layout.md` (halls, frames, cells), `economy_minds.md` 2.8 (logistics), `controls.md` (panel rules),
`client_arch.md` 3 (budgets, light rule, fail soft), `decisions.md` (content boundaries: they override everything here).
"Ways" is the name in code (the economy already calls torque, sap ... "lines").

---------------------------------------------------------------------------------------------------------------------
## 1. Three truths (nothing is faked)

1. **Motion is real.** Every way has one number, the metres it has travelled (`S`), kept by the server, integrated from the
   line shaft's torque, the Lung's rhythm and the state of the way (running, slowed, halted, jammed, cut). A rack is at
   `(k * pitch + S) mod length`. Server and browser agree on where every rack is without a message per rack.
2. **Contents are real.** The racks ARE part of the hive's store: each slot of a way belongs to a resource (a fixed rule,
   3.3) and shows as many vessels as the stock of that resource fills (stock / cap). A rich hive's rails glow with full
   flasks and cells; a looted, starved or jammed one carries dark, empty glass. A machine's own product rides on a named slot
   from the machine's station to the gullet as goods in transit (3.4), and what the player takes from a rack is debited from
   exactly that.
3. **Work is real.** Racks are loaded and emptied at stations by the machines' own arms or by Drones; a jam stands until a
   Wright has walked to it; a halted way makes trays fill, needs rise and the Cantor send somebody. The women under the
   rails hear it, count it, and notice when it stops.

---------------------------------------------------------------------------------------------------------------------
## 2. The methods (each one built, each one doing a job of its own)

| id | way (`m`) | what it is | what it carries | driven by |
|---|---|---|---|---|
| W1 | `rack` **the Rackway** | the overhead rail: a double bone beam like a spine hung from the vault, black chitin trolleys clamped to it, a tendon chain running along it, rib-cage racks hanging from the trolleys with 6-12 vessels each | everything solid or bottled | torque x rhythm |
| W2 | `hoist` **the Marrow Hoist** | an endless vertical chain of rack-buckets between deck 3, deck 2 and the Fold (a paternoster), full ones up, empties down | the decks' goods to the Vault Hall | torque |
| W3 | `bridge` **the Reachers** | bridge cranes: a girder on two high rails, a trolley, a telescoping spine with a four-clawed grab | cassettes between racks, stacks and the harrow-ship | torque + nerve |
| W4 | `stack` **the Ossuary Stacks** | store walls up to 14 m high, honeycomb bays, a stacker climbing on a mast | the solid stocks and the hoard | torque |
| W5 | `belt` **the belts** | today's floor belts, plus raised belts on bone brackets at 2.6-3.2 m carrying cassettes along walls and through hatches | parts, bobbins, gems | torque |
| W6 | `post` **the small throats** | finger-thick cartilage tubes with glass windows, canisters shot through at 6 m/s | slates, vials, crystals, orders | pneuma |
| W7 | - goods capsules (exist: Throatway's trachea) | the big car in the Spine | care goods first, then crates | pneuma |
| W8 | `rope` **the bucket rope** | a drooping cable over bone pylons, tipping buckets | salt, resin lumps, geodes | torque |
| W9 | `auger` **the screws** | a slow screw in a ribbed glass throat, lifting loose matter | salt, resin | torque |
| W10 | `lane` **the Packers** | six-legged headless walking racks that go round the ring and up to the places no rail reaches; they stop for anybody in their way | mixed crates | their own cell (lumen) |
| W11 | - the mains (exist: conduits.js) + **pumps** | peristaltic ring pumps on the mains at the hall walls, squeezing in the beat of the flow | fluids | flow, sap |
| W12 | - Drones (exist) | the haul and collect chores, now with a rack on the back that shows the real load | a crate a trip | - |
| W13 | on W1 **the Litters** | every eighth hanger of some ways is an open carrier for one person: a woman the hive moves rides overhead instead of walking (section 7) | people, awake, clothed, upright | the way itself |

---------------------------------------------------------------------------------------------------------------------
## 3. The server's model

### 3.1 Geometry: `plan["ways"]` (written by `sentient/hollow/hive2/ways.py`, called after `tubes.place(h)`)

Local coordinates (layout.md 2.1), metres; a pure function of (seed, doctrine, size, grown). A way:

```
{"id": "d2.ring.out", "m": "rack", "deck": 2, "decks": [2], "loop": True,
 "pts": [[x, y, z, rc], ...],      # the polygon of the rail (the line the trolley runs on); every corner rounded by an arc
                                   # of radius rc (0 = sharp; clipped to half the shorter side)
 "len": 170.59,                    # its length with the rounded corners (server and browser compute the same: 3.2)
 "pitch": 2.0, "slots": 85,        # slots = floor(len / pitch); pitch is then len / slots exactly
 "rock": [[s0, s1], ...],          # stretches inside solid rock (never drawn; a hatch at each end)
 "mix": [["haem", 5], ["gel", 2]], # resources it carries, integer weights (from who makes and who eats along it)
 "st": [{"id", "s", "dev": "orrery:3" | None, "do": "load" | "drop" | "both", "res": [...], "p": [x, y, z],
         "stand": [x, y, z] | None, "arm": "claw" | "hook" | "chute" | "pump" | "hand"}, ...],
 "k": 0.9}                         # its speed factor (quiet halls 0.35, the hoist 0.6 ...)
```
A ring is four points of a square with rc = the radius (a perfect circle). A path may climb (y changes along a side: at most
30 degrees for `rack`, upright for `hoist` and `auger`). Racks stay upright: they hang.

**Rails run through the rock.** A way leaves a hall through a **hatch** (a dark, ribbed frame in the wall with a curtain of
baleen strips, drawn by the browser on the wall's face, no block changed) and comes out of another. So halls can be joined
freely, nothing the player walks on changes, no light changes, and a rack that has gone into the wall really comes out where
the way says. Everything outside `rock` runs in cells that are air.

Rules the placer proves for every size x doctrine (test_hollow_ways.py):
* **The rack's size** (v1.1, 12:15): 0.80 m across the rail, 1.0 m along it, 1.65 m high, hung 0.4 m under it.
* **Clearance**: the swept volume of a `rack` way (0.50 m each side of the rail's line, from 2.15 m under it to 0.45 m over
  it; `rope` 0.4 / 1.6; raised `belt` 0.45 / 0.5) touches no solid cell outside `rock`, no device's `fp` nor its body above it
  (the kind's hull; take the greater of the row's `fp` and the table HULL in the halls' mask), no tube of `plan["tubes"]`
  (radius + 0.1; the trachea with the car's 0.95), no plaque and no door leaf.
* **Headroom**: its underside stays 2.5 m or more over every cell somebody can stand in (catwalks and stairs included), 3.0 m in
  the halls over 7 high. Raised belts 2.4 m, small throats 2.2 m.
* **Hatches** open on a wall face at least 1.6 wide x 2.4 high of solid cells, not over a doorway's plaque, not in a device's
  back wall, and at least 1.2 m from a corner.
* **Quiet places**: no way in or through the Night Ward, the Choir Crown, the Bell-Well, the Mending Hall and the Keepers'
  Hall; in the Recovery Wing and the Shelf Wards only `k` <= 0.4 (the Hollow keeps its sleepers asleep: it is good stock
  keeping, and it is the only kindness a factory knows).
* The number of racks: small >= 250, medium >= 500, large >= 800 over all ways. At any standing place in a hall with a way
  at least two different methods are in sight; in the ring always the rails.

### 3.2 One path rule for server and browser
`fillet(pts, loop)` -> a list of straight stretches and arcs with their lengths; `at(s)` -> point, unit tangent; `speed(...)`,
`metres(...)`, `mix32(i, k)`, `slot(...)`. Python in `sentient/hollow/ways_path.py` (package ways1: pure, no imports of the game; the
placer, the living server and the tests use it), JavaScript in `web/js/hollow/ways_math.js` (ways3): same formula, same order of
operations, a table of test vectors (`tests/ways_vectors.json`, written by ways1) that both suites read; they agree within 1 mm and
`len` within 1e-6.

Speed: `v(t) = v1 + (v0 - v1) * exp(-(t - t0) / tau)`; `S(t) = S0 + v1 * dt + (v0 - v1) * tau * (1 - exp(-dt / tau))`. Target
`v1 = k * (0.35 + 0.9 * torque) * (0.9 + 0.1 * rhythm)` metres a clock second while torque >= 0.3 and the way runs, x0.4 when
"slowed", else 0. tau: 2.5 s to gain speed, 1.2 s to lose it, 0.25 s in a jam (it jerks to a stand). Closed form: a long absence,
a save, a skipped night cost one evaluation.

### 3.3 What hangs on a slot (the moving store)
Slot k of way i (its index in `plan["ways"]`): `h = mix32(i, k)` (a named 32-bit integer mix, the same in both languages, in the
vectors file); its resource by `h`'s low bits over the way's weights; its threshold `u` in 0..1 by the high bits. With `q` =
stock / cap of the resource in 1/20 steps: vessels shown = `round(N * clamp((q * 1.15 - u) * 3 + 0.5))` of the N the rack holds.
So a third of the racks are full at a third of the stock, more fill as it grows, neighbours differ. One slot in nine is a gap (no
rack: `h % 9 == 0`), one in seven an "empties" rack of dark vessels whatever the stock (what goes back must go somewhere).
The browser changes a rack's load only while it is inside rock or out of sight: nothing pops.

### 3.4 Goods in transit on named slots
`Logistics.beat` step 3 (trays): a device with a `load` station on a running way whose tray has whole units: the goods are put on
the next free slot at the station - `{"w": way id, "k": slot, "S1": S at which it reaches the drop station, "goods": bundle}` in
`hive["ways"]["ride"]` - and `gullet_put` (or `arrive` at the Vault Hall) when `S >= S1`. A watched belt beside the device keeps
its goods (as today). Counted by `pipeline()`; kept in a save; a way that halts holds its goods; a way cut or broken for good hands
them to the gullet's floor (a Drone's `collect`). Out of the player's watch radius: today's closed form, in the same beat, only
gated by the way's state instead of torque alone. At most 64 rides a hive; the rest wait in the tray.
A machine with no station keeps today's path. Fluids stay in their mains, except what a Decanter bottles (section 6).

### 3.5 State, save, message
`hive["ways"] = {"w": {id: {"S", "v0", "v1", "t0", "tau", "st": "run|slow|halt|jam|cut", "why", "wear", "by", "t"}}, "ride": [...],
"seq"}` - junk-proof (like logistics._clean), healed at load, kept small; a hive without a plan yet keeps its last S.
The plan message gains `ways` (world coordinates; only the fields the browser needs). New message `{"t": "hollow", "kind":
"ways", "hive", "w": {id: [S, v0, v1, tau, st]}, "q": {res: 0..20}, "ride": [[way, slot, res, n], ...]}`: sent when a speed target
moves by more than 0.05, when a state, a step of `q` or a ride changes, at most 2 a second, and every 15 s near the player as a
resync; `S` is the value at the moment of sending (the browser runs on from there and eases a difference away; no clock needed).
At most 1.5 KB. Never for a v1 hive. A hive out of the player's extent + 120 m is sent nothing.

### 3.6 What it means for the hive (coupling, all through doors that exist)
* A deck's trays need a running way or belt: `runs` in logistics becomes `ways.serves(hive, dev)`; trays that wait fill and spill,
  as today, so a jammed way is a shortage a few game hours later, and the Cantor's `pipeline` sees it.
* **Two ways up**: bulk crates ride the Marrow Hoist while torque >= 0.3 and it runs (a crate every 6 s), care goods (haem,
  serum, medicine, gel, clotsilk) and anything while the hoist stands ride the goods capsules (pneuma); neither: Drones on the
  stairs. One failing never stops the factory; two failing do.
* **Wear**: metres x load wear a way (about 1.0 in 6 game days); from 0.6 on a jam may come (at most 1 a way a game day), chosen by
  the hive's seeded rng at a real station or curve. A Wright greases it (chore `grease`, resin 0.2) or clears it (chore `unjam`:
  he walks there, reaches up, it takes 6-10 s, the whole way shudders and starts). Keepers and Drones never repair.
* **Drones** at stations: with a player near, chore `rack`: takes the tray's units, hangs them on the passing slot (the same ride).
* **The women**: in the world, `ways.near(pos)` -> speed and state of the nearest visible way: the modes `count` and `listen` may
  take it up ("Forty-one. Forty-two. The thirtieth was empty again."), a halt within her hearing is an event of her mind (surprise,
  a little hope: calm +0.02 for the resisting, unease for the conditioned who live by its beat); short, in her own voice, at
  most once in two game hours a woman; the words in `klines/ways.py` through the ambient engine. She may tell the player which
  way comes from where: true facts out of the plan.
* **The Cantor**: a new need line `ways` (0..1: goods waiting because a way stands), served by Wrights.

### 3.7 The player's hand
Only what the shared rules allow: look, care, sabotage, release, loot, cosmetics. Everything goes through the Shunt's panel (6.1) or
the other machines' own; the kinds of effect: halt, slow, start again what the player halted, wedge the points (a jam), take
vessels from a rack, put a parcel on a rack for a ward (care), tip a rack (its load is lost, loud), mis-sort. No verb speeds a way
over what the hive runs it at. The alarm door is `alarm.raise_alarm`; creative mode: never noticed, never counted.

---------------------------------------------------------------------------------------------------------------------
## 4. The lines through the factory (medium; small and large by the same rules)

Feet: deck 1 -14, deck 2 -25, deck 3 -36. The ring is an annulus r 26..30 round (30, 30), 5 high at its walls, 7 in its middle.

**Decks 2 and 3, the ring** (v1.1, 12:15, measured in the cells of three real hives by the halls team; it replaces r 28.85 / 27.15 at feet + 5.75, which
stood in rock along most of the ring): **one long loop a deck**: out on r 28.55 (clockwise), round a return wheel, back on r 27.45, round a second return
wheel; rail at feet + 5.5, the load's underside 3.35 m over the floor; free of rock from r 27.45 to 28.55 with 0.50 m each side. The gap between the two
return wheels (4 to 6 m) lies where the capsules' branch crosses the ring at 3.65-5.45 m: deck 2 (medium, large) `branch_recovery` at local x 29.5, z 57-59.5;
deck 3 (large) `branch_coil` at x 57-60.5, z 29.5; elsewhere at a stair tower. A return wheel is a toothed wheel of bone, r 0.55, in a claw of the vault: a sight
of its own. The thin mains that cross the ring (speaking tube, deck 2, 271 degrees; conduit, deck 3, 353-355; water, deck 3, 156-158) go over it through the
rock (feet + 6.7 and higher: the one change to `tubes.py` this package may make; its suite moves with it) or pass in the gap. Pitch 2.0: about 170 racks a deck,
two streams passing each other over everybody's head. The spokes keep their mains and capsules; the ring is the racks'. A Packer lane r 28 on the floor.
**Deck 2**: `sanguine` loop (over the frames' lane and the belt, clear of the orrery catwalk's walkers; stations at every orrery,
the frames' belt end, the spinnerets' door), a raised belt from the Mill Gallery (bobbins) through its wall, small throats along
the west wall to the Heart; `recovery` loop, k 0.35, along the north side over the wing's door (gel, medicine, haem flasks in; empties
out); `warm` loop through the Warm Gallery and the Root Hall (serum combs, bloom flasks, resin); a small throat to the Cantor's
dais from the ring (orders out, counts in) - the only thing that enters the Choir Crown, and it is silent.
**Deck 3**: `loom` loop over the loom row (plates, silk, cells, crowns) with the parts belt below; the bridge crane's rails along
both long walls; `coil` loop (cells, salt) + bucket rope down the hall's length with salt from the wells; `well` loop through the
Galley and Well Halls (salt, gel, water casks, resin) + two screws in the Well Hall; a gel line of canisters from the gut annex; the
Deep Rock's bucket rope (geodes).
**Deck 1**: `fold` loop: Vault Hall -> Flight Works -> Intake -> Hub -> back through the rock (goods, tools, crates for the ships),
hatches high in each hall's end walls; `wards` loop, k 0.35: Vault Hall -> the two Shelf Wards (food, medicine, clean covers);
`racks` spur over the Transport Racks. The bell-well stays silent.
**The Marshalling Yard** joins them all (section 5).

---------------------------------------------------------------------------------------------------------------------
## 5. A new hall: the Marshalling Yard (`sentient/hollow/hive2/yard.py`)

Two decks tall, in the free rock of the south-east quadrant: about x 57..81, z 62..80 (measure: it must miss every other room of
every size and doctrine, the South-East Tower [58, 48 .. 64, 59] and the Deep Rock), feet -36, top -18: the tallest room below
ground (medium, large: about 24 x 18 x 19; small: 18 x 14 x 19 if the extent allows, else one deck high). It must not enlarge
the siting extent; `plan["radius"]` may grow by at most 8 m.

* **The floor** (deck 3): entered by a corridor from the South-East Tower's deck-3 corridor round the tower's east side, 4 wide, and a
  second door toward the ring or the Deep Rock (no dead end: two ways in and out).
* **The gallery** (deck 2, feet -25): a grated catwalk 3 wide round all four walls and two bridges across, 2-high rails, entered from the
  deck-2 corridor of the tower; an inner stair (one more way between decks 2 and 3). From here the player stands among the racks: the
  rails pass at eye level and above, 2.6 m clear of the walkway.
* **In it**: the Sorting Crown in the middle of the floor; Ossuary Stacks along the south wall (and the north one in large); the head and
  foot of the Marrow Hoist against the west wall, its chain going up through a slot in the ceiling to the Vault Hall; the Reachers'
  girder under the vault; six or more rack ways on four levels crossing between hatches in all four walls; the Packers' crib; a
  Decanter; the master Shunt on the gallery with the whole hive's ways on its board.
* Material: older and rougher than the halls: carapace and black bone, resin-black floor with grooves worn by the Packers, ember
  light low, cold cell light above moving with the racks. Lamps so that the walk stays lit by the generator's own rule (no
  monster spawn, no dark reached cell).
* Nav: segments, portals, zones, spawn, patrol and posts like every room (graph.py, people.py): Wrights and Drones have posts here.
* All existing rooms, devices and tubes stay byte-identical (the pins of the plan change only by what is added; say it in the test).

---------------------------------------------------------------------------------------------------------------------
## 6. The Works: eight machines without a seat (wave 7, kinds after `ganglion`, blocks 519-526)

Device kinds like all others (seven files less the pose: `slots 0`), each with a vast, intricate, live panel, sabotage, loot, chores,
sounds, near and far models, broken / dark / jammed states, its own gate. They hold nobody and touch nobody: a **warm-body stop**
halts every moving part within 1.2 m of a person (the player, a woman, a unit), visibly (the parts flinch back), and is part of
its rows and tests.

| key | name | where (medium count) | what it does in the hive | the panel's heart |
|---|---|---|---|---|
| `shunt` | the Shunt | one a way: a waist-high post of vertebrae with a lever crown, rail points overhead (8) | halts, slows, starts its way; points; lowering hook | a live map of the way with every rack on it, the next rack's load, the hook that brings one rack down to the hand, parcels |
| `hoist` | the Marrow Hoist | the yard (1) | lifts bulk crates to the Fold: a second way up beside the capsules | the shaft in section with every bucket, load cell, brake and pawl, the counterweight |
| `reacher` | the Reacher | the yard, the Loom Hall, the Flight Works (3) | carries cassettes between racks, stacks and ship: how fast the stacks give and take; loads the harrow-ship (its raid leaves better supplied) | the hall from above with the girder and trolley to steer, the grab's camera eye, its order list |
| `stacks` | the Ossuary Stacks | the yard (4) | every built one raises the caps of the solid stocks by 15 % and keeps the hoard's things in bays by their owner | the wall as a grid: every bay, what is in it and **whose** it was; the stacker to send; take a thing, find a woman's own things and take them back to her |
| `decanter` | the Decanter | the yard, the Sanguine Hall, the gut annex (3) | fills haem, ichor, serum and gel out of the mains into flasks for the racks: bottled fluid does not spoil (+20 % cap of that fluid), and care halls are served from flasks when their main fails | a turning wheel of 24 flasks: level, seal, tag; valves; a flask to set aside for a hall of the player's choice |
| `sorter` | the Sorting Crown | the yard (1) | a ring of thirty jointed limbs round a turning crown taking vessels from the incoming racks and hanging them on the outgoing: with the nerve line up it sorts right, under 0.3 it errs (goods come late or to the wrong hall) | the sorting table: which goods go first to which hall; the player may put care first, or confuse it |
| `packer` | the Packer | its crib in the yard, its lane round the ring (2) | walks crates to places without a rail (the racks' hall, pens, the ship) and carries for the Drones when a way stands | its load, its road, its gait; call it to stop, unload it, turn it round |
| `press` | the Husk Press | the Loom Hall or the Wrights' side (1) | presses resin and spoiled plates into new cassettes and plates (resin 0.3 -> plates 0.2 a game hour), in the Lung's rhythm: one slow blow a breath | die, pressure, stroke; put something hard into the die (jam), ease the pressure |

Their numbers stay small (each at most 5 % of the hive's balance); the kits' economy suite and WP-28's long runs judge them.
Growth slots: stacks, decanter, shunt (the hive builds more as it grows).

---------------------------------------------------------------------------------------------------------------------
## 7. The Litters: people on the rails (`litter`, after the goods run)

Every eighth hanger of the `fold`, `wards`, ring and `recovery` ways may be a litter. When the hive moves a woman between two halls
that both have a litter step, and the way runs, she rides: she steps up at a **litter step** (a low footboard under the hatch side,
a Keeper beside her), stands in an open frame of bone ribs - footboard, back brace, a padded bar across the waist outside her
clothes, both hands free to hold the side ribs - and is carried at walking pace over the heads of the others to the next step,
where the bar lifts and she steps down. She is awake, she sees the whole factory from above, she calls to the ones she knows,
she looks for the player. Built on the Throatway's ride engine (session kind `transit`, a second vehicle), the same guards:
adults, never a pregnant woman, never an unconscious, injured, sedated or bleeding one (they go by the soft car), no fall
possible (a halted way lowers the litter on its line at once: she is never left hanging; a jam with somebody on it is a Wright's
first job and the player can lower her: release verb), never faster than 1.2 m/s, never through rock without light (the litter
has its own lamp) and at most 20 s in rock. Never two on one hanger, never lying, never slung or hooked, never head down.
Drawn as the crowd's figure (or her own model near the camera) in the frame, moving with it; her mind works on the ride like in any
session (words of her own: `klines/litter.py`).

---------------------------------------------------------------------------------------------------------------------
## 8. The browser

New files: `web/js/hollow/ways_math.js` (path, speed, slots: pure), `vessels.js` (racks and vessels: geometry), `ways.js` (class
`Ways`, a hub part beside conduits.js: rails, racks, hatches, hoist chain), `ways_movers.js` (raised belts, small throats, ropes,
screws, pumps, loading arms). One hub part, one frame function, each method failing soft on its own.

**The look** (the bar: the owner's "STUNNING", H. R. Giger): the rail is grown, not laid: twin bone beams fused by ribs like a rib
cage opened flat, sinew binding it to the vault, vertebral joints at every bend; under it a tendon chain runs, link by link, in
the way's real speed. A trolley is a black glossy carapace with four hooked legs over the beam and one dim eye-slit of light that
is a lamp, not an eye. A rack hangs from it on two sinews: six to eight thin ribs down each side, three shelves of cartilage,
vessels held in finger-thin claws. Loads by resource, each unmistakable from 15 m: blood-dark flasks with a slow swirl (haem),
gold-green flasks (ichor), pale vials in combs (serum), rust and ivory bobbins (clotsilk), violet-black reels (silk), stacks of
glossy plates, cells of blue-white light (lumen), trays of cut gems, crates of geodes, cones of salt, blocks of amber (resin), milky
canisters (gel), dark flasks with a red thread (bloom), slates in rows (designs), lidded cases (tools, medicine, food), crowns on
pegs, and for the hoard nets of bags, coats, instruments and books that belonged to people. **Never a body, a limb, a face, a skull
or a skin on a rack; never a sac.** Hatches: a ribbed ring of black bone in the wall, a curtain of baleen that parts for each rack
and falls back. The hoist: a chain as thick as an arm over a toothed wheel of bone.
**Living motion**: every rack swings on its sinews (a damped pendulum driven by the way's acceleration, the bends and a little
noise of its own), vessels tremble, a halt makes a wave run through the whole line, a jam jerks and groans, a start creaks. Bends squeal
once a rack, joints click, the ring hums; sounds only from the nearest few, by distance and deck (hub.deckSteps).
**Light**: full racks carry their own glow (they are the only light in the dark vaults: rivers of light overhead); the rail has a
thin dim seam; everything through the light rule (at most 0.05 a frame, no flicker over 0.5 Hz... the swirl and the swing are
motion, not light). Power failing: the seam dies with the deck; the cells keep glowing.
**Budgets** (medium hive, busiest view, high quality): racks and loads together at most 14 draws and 160 k triangles; rails and hatches
4 draws a deck; 1.2 ms of script a frame at the 95th percentile with 220 racks in view; no allocation a frame; instanced racks
(matrix, load kind, count, glow), a rack's vessels one geometry whose vertices past the count fold away; three levels of detail
(12 m, 28 m, then a two-quad ghost with the right glow); only what the camera's deck and the halls' `Sight` show (halls_core.js;
fail soft to decks.js); `low` quality halves the vessels. No shader program beyond the existing families of bmat.js.
**Fail soft**: no `ways` in the plan, junk points, an unknown resource: nothing drawn, nothing thrown.

**Loading arms** (`ways_movers.js`): at every station with a device: a jointed limb on the rail (claw), a drop chute, a hook on a
line or a pump nozzle, by the station's `arm`; when a `ride` message names its slot, the arm takes the product at the device's own tray
(`OUT` table: where each kind's product comes out, in the model's frame, read from the finished models), lifts it and hangs
it on that slot as it passes: the whole move 2-3 s, timed so that the slot is there. Supply stations do the same the other way.
So every machine that makes or eats something solid is visibly part of the line.

---------------------------------------------------------------------------------------------------------------------
## 9. Boundaries (beside decisions.md)

Goods only on racks. Personal things of captives are shown with respect: whole, clean, in nets or bays with a tag; clothing only what
was taken off nobody (coats, bags, scarves found in the houses: the rule "clothing is never taken" stands: no rack shows underwear or a
person's outfit). Litters as in section 7. No machine of the Works touches a person; no verb of the player's harms one. No
eggs, no sacs, no genital or breast forms, no shaft with a free round end; flasks are flasks: angular shoulders, stoppers, ribs of bone round them.

---------------------------------------------------------------------------------------------------------------------
## 10. Packages

| id | what | files (own) | needs |
|---|---|---|---|
| `ways0` | the eight works kinds and `litter` as stubs: rows, blocks 519-527, client and docs stubs, sigils, registry and count tests, table counts | kspec, blocks, kinds_yard.js, stubs | factory-next |
| `ways1` | geometry: `ways_path.py` (pure maths + the vectors), `hive2/ways.py`, `hive2/yard.py`, `table.py` / `spots.py` rows and placements of the works, the plan message's `ways`; first of all a fixture `F/runs/ways1/fixture_<size>.json` (the plan message as the browser gets it, with `ways`) | hive2/*, ways_path.py, manager.plan_msg hunk, map/nav/graph rows | - |
| `ways2` | the living server: `ways.py`, the coupling in logistics, messages, chores, the women's notice, Cantor's need | ways.py, hunks in logistics, chores, cantor, ambient | the shapes of 3 |
| `ways3` | the browser's racks: `ways_math.js`, `vessels.js`, `ways.js`, gallery and judge | those | the shapes of 3 |
| `ways4` | the browser's other movers and the loading arms: `ways_movers.js` | that | ways3's ways_math, vessels |
| `d7-*` | the eight machines | seven files each | ways0; live effects through `ways.py`'s doors |
| `d7-litter` | the riders | dev_litter.py, klines, client part | ways2, Throatway |

Doors other packages may call (`sentient/hollow/ways.py`; exact names):
`state(hive, way_id)`, `pos(hive, way_id, slot, now=None) -> (x, y, z, tx, tz)` (world), `slot_at(hive, way_id, s)`, `load_of(hive, way_id,
slot) -> {"res", "n", "N", "ride": goods | None}`, `take(H, hive, way_id, slot, n, by) -> items` (debits, tags, alarm), `halt(H, hive,
way_id, by, why)`, `slow(...)`, `start(...)`, `jam(H, hive, way_id, s, by)`, `clear(H, hive, way_id, by)`, `serves(hive, dev) -> bool`,
`station_of(hive, dev) -> (way_id, station) | None`, `send(H, hive, way_id, slot, items, to_hall, by)` (a parcel), `near(H, pos, r) -> [...]`,
`mult(hive, what) -> float` (what the works give: caps, sort quality), `msg(hive)`. All closed form, all junk-proof, none raises.

Definition of done: the package template's (plan 2.0) where it is a kind; for ways1-4: their suites green on every size x
doctrine, a gallery sheet and a film strip of a running hall read by eyes, budgets measured, `docs/hollow.md` and
`docs/hollow-kinds/ways.md` written, fail-soft proved with junk, creative mode proved, saves from before (no `ways`) load and run.
