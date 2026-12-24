# WP-25 doc delta (for the I-D closer)

Plan 4.6: the exact text to add or replace in the shared docs. WP-25 edits no shared doc itself. The anchors are the docs
as they stand on factory 380301b; where an earlier package's delta (WP-10, WP-18, WP-19) rewrites the same paragraph,
apply theirs first and add these after it.

## docs/hollow.md

### 1. Anchor: the client file list under "## Files" (the paragraph that begins "Browser, `web/js/hollow/`:")

Add at the end of the paragraph (after the last file it names):

```
`decks.js` (the v2 hives' plans in the browser and the deck culling every part honours: the camera's hive, deck, the
decks it sees through a stair run and the wells it sees down or up; `visible(dev)`/`deckOf`/`wellOf`/`deckSeen` for the
device manager, `hides`/`visibleAt` for the people; the pure helpers of the per-deck map layer and the doorway plaques:
`deckAtY`, `junctions`, `deckLayer`, `markerY`), `conduits.js` (the living hall: the plan's runs as grown conduits per
deck with a vein of light along each, the breath and the beat, capsules in transit, sparks, the tanks filled from the
levels, the growth buds, the doorway plaques, pending moves walking, the world's living-hall uniforms).
```

### 2. Anchor: the section on the plan message (WP-14's delta adds it: "The plan message"), at its end

```
The browser (WP-25): `hollow/index.js` hands the plan to `decks.js` (read leniently: every number finite, every box
sorted, every list bounded - 512 halls, 256 runs of at most 512 points, 64 stations, 32 tanks, 256 buds - and every
coordinate inside the hive's room: its extent grown 48 m, from 24 m under its lowest floor to 64 m over its surface; a
point outside it is dropped, a box clipped to it, a run cut at 600 m and all runs together at 20 km, a tank's bay 8 m wide
or 12 m tall refused, an extent over 1024 m or a surface past 4096 refused) and to the living hall, which builds a hive's
network in small steps (a stretch's sheath, its vein, two clamps, a tank's part, a merge's share of about 20 000
vertices - each a step; the frame gives the build 3 ms) when the camera comes within 220 m and lets it go 20 s after it
is beyond 300 m. `levels` (P-2) set each deck's power (the conduits' veins and the halls' block light
dim with it), the tanks' fluid (water for the cistern, sap, haem, gel, serum, resin; eased at most 0.08 a second; a tank
the levels have not named yet waits at three quarters) and the line shafts' turning (`tq`); a bud message moves its bud;
the `moves` message (WP-17's `background.moves_msg`) draws each woman on the player's deck walking her current leg as a
crowd figure, at the server's game clock (`env.clock`), along the deck's floor round walls (a path found on the loaded
blocks; a stair leg straight), let go when the leg is walked or when the woman herself comes into the world (her own
model drawn instead); `hollow_capsule` puts a capsule on the shortest way between its two stations along the trachea
runs (a run's end joins every other run that comes within 1.5 m of it, so branches that end on one point of the Spine
all reach it; an ease in and out over its trip, 4..25 s; a reroute - `from` null - moves it on from where it is), its
rider's own model hidden while she rides. The trachea is two blocks wide (r 1.0) wherever the plan's rooms give its run
the room, never under 0.7; the Throatway car rides inside it at its one size (as docked, never scaled down), and
the tube's own ribbed, matte cartilage swells round it as it passes, as a throat swallows: the tube's own rings, along its
bends, pushed out as far as the car needs there and drawn in again behind it, both ends inside the wall; the collars,
clamps, tendons and knots of bone that grip the tube open with it and close behind. How far the wall gives is worked out
along the trip a little ahead of the car and changes by at most 0.25 m a metre; where a corner or the tube's end cannot
hold the stiff car whole, its mesh is not drawn (the opaque tube hides it either way). A branch the plan lays along
another run's last metres ends, in a knot, where it comes to that run's line. The swell is lit as the
deck's tubes are - never a membrane, never lit from inside (the coordinator's ruling). Buds are an irregular, matte,
ridged knot of chitin fused into the alcove's floor and wall - wider than tall at every stage (about 0.37 as tall as
wide), several lumps, never a smooth dome - with a crust of small crystals grown out of the rock round and over it;
dormant small and dark, thickening with `gr`; from 0.82 light shows only along a few seams on its ridges; when the
device stands up (its cell holds a device's anchor) the knot slumps, its light goes out and it sinks back into the
floor, then is drawn no more. Nothing opens, hatches or splits. A tank is drawn from the plan in its bay (a glass vessel on a chitin
plinth, a feed up into the ceiling), whatever the blocks there: the bays' plinth blocks are not stamped yet (see "Known
limits" below).
```

### 3. Anchor: a "Known limits" list, if the closer keeps one for the factory (else the end of the plan-message section)

```
* The belts in devices.js still run at 1.5 blocks a second with the nearest device's power; the torque-driven speed of
  P-2 (`0.4 + 1.0 x tq` blocks a second) is in the levels the hub keeps (`hub.conduits.levels.get(hive).tq`) for devices.js to read.
* Effects and ropes (fx.js, tether.js) do not yet ask `hub.visibleAt(x, y, z)` / `hub.deckSteps(x, y, z)` (the -9 dB a
  deck boundary of CLIENT 3.7): WP-26 owns fx.js and audio.js.
* player.js does not yet call `game.hollow.pickDevice(ray, 7)` (CLIENT 3.12): the exact call is in WP-25's report.
* A tank's bay is walkable floor under its vessel until the server stamps the bays' plinths (WP-31's `hollow_socket`
  with the hive's tanks); the browser draws the vessel from the plan either way.
* The first network a page builds runs a few steps of 10-19 ms while the browser compiles the code (warm builds: every
  step under ~10 ms, the median 0.3-0.5 ms, on the generator's small, medium and large hives).
* The trachea's room is read from the plan's room boxes (a hall's ceiling, walls and 2.1 m of head room; a shaft's
  round hole): a dome or a cut corner the boxes do not show can bring a 1.0 m tube against the rock there.
```

## docs/client.md

### 4. Anchor: section "## The Hollow's people and machines (`web/js/hollow/`)", a new bullet after `* **Devices** ...`

```
* **Decks and the living hall** (`hollow/decks.js`, `hollow/conduits.js`; CLIENT 3.7, 3.9): every v2 hive's plan
  (`{t: 'hollow', kind: 'plan'}`) is kept per hive. Deck culling: the camera's hive is the plan whose extent, grown by
  8 m, holds it; its deck (0 the surface from 2 m under the surface's height up, 1-3 by the decks' bands; the deck it
  came from kept while the eye is within 2.5 m of that deck's band and still in the slab between two decks - never once
  it stands in another deck's own space, so a stair climb, standing or crouched, ends on the deck above); it sees its
  own deck, both decks of a stair run whose box (grown by 3 m) holds it, and the wells
  (the Vital Column, the Bell-Well, the light-shaft, the Spark spire) from inside one (grown by 2 m), from a deck the
  well lists within 9 m of it, or from the surface within 9 m of a well open to it (its top within 1 m of the
  surface's height: the light-shaft, the spire; the Vital Column ends under solid ground, so the courtyard over it draws
  nothing of the decks). A device of the camera's
  hive shows on a deck it sees or in a well it sees (its anchor within 3 m of the well's box; a device of a kind that
  spans a well - `KIND.span` - in the nearest well listing its deck whose footprint, grown 4.5 m, holds its anchor, its
  model's origin or its middle, from that deck's floor up: the Drover's Ring under the light-shaft, the Spark Gallery
  under its spire, seen from the surface at the shaft's top); a device of another planned
  hive only on that hive's surface; a device of no planned hive (a v1 hive's, a gallery stand) always; nothing is culled
  under the overseer camera. The device manager asks `D.decks` (`update`, `visible`, `deckOf` - -1 for no plan -,
  `wellOf`, `deckSeen` for its batches); entities.js asks `hub.hides(x, y, z)`: a person on a deck the camera does not
  see is neither drawn nor animated (her model keeps its state; no tag, no bubble) - unless she stands in a well seen,
  or within 4.5 m of its footprint below it down to the floors of the decks it lists - the overseer's cutaway keeping
  its own say. The living hall: each plan's runs in merged geometry per deck - grown conduits (cartilage for the tracheae and
  the blood, sap, water and nerve lines, flesh for heat and speech, chitin for the optic stalks and the power mains) with
  vertebral collars, a glowing vein along each one's belly (the vein shader: the type's colour and beads, aT in metres
  from the run's root at the column), knots of bone where runs meet, root flares where they end in the rock, clamps
  braced to the ceiling with tendons bound between, membrane webs between mains climbing the column together - at most
  3 sheath draws and 1 vein draw a deck; the trachea r 1.0 wherever the plan's rooms give its run the room (each 6 m
  stretch its own radius, eased into the next), never under 0.7; the line shafts turn with the levels' torque. The
  network is built in small steps (a stretch's sheath, its vein, two clamps, a tank's part, a merge's share of about
  20 000 vertices), the frame giving the build 3 ms. The veins' strength follows the
  deck's power and the Lung's breath (`D.sig.breath`); the Heart's beat (`D.sig.beat` rising) sends a front out along
  them at 2.5 m/s; each lumen line's beads come and go with its level. Sparks run the nerve runs from the dais end (at
  most 32 a deck, faster as the Hollow works on the deck). Capsules (the Throatway car at its one size inside the
  tube, the tube's own rings of matte cartilage swelling round it as it passes and what grips the tube opening with them -
  one swell draw a deck, made with the first trip through it, lit as that deck's tubes are, nothing lit from inside), buds (a matte ridged knot of chitin
  with a crystal crust, light only along its seams near the end, slumping and sinking into the floor when its device
  stands up), tanks, doorway plaques (a chitin plate under
  each passage's ceiling where it meets a named room, the room's word in the glyph script and its name as a translation
  line; a stair's also the deck it leads to) and pending moves as above (docs/hollow.md). The hub writes the shared
  `U.uTone` (the factory's grade, 0.4) and `U.uSheen` (0 - the cheap level - once the device manager's frame-time
  fallback has held its detail at 0.6 or below for 3 s, back to 1 after 5 s at 0.95 or above) only through bmat's
  `stepTone` / `stepSheen` (0.05 a frame). The hub's calls for others: `hides`, `visibleAt`, `deckSeen`, `deckSteps`, `riding(nid)`, `plans`,
  `pickDevice(ray, max)` (forwarded to the device manager's pick boxes).
```

### 5. Anchor: section "## Light (`env.js`, `world.js`, `person.js`)", a new paragraph at its end

```
The Hollow's living hall (world.js, written by hollow/conduits.js for the nearest v2 hive within 220 m): `uHiveBox` (its
extent), `uHiveY` (its lowest floor, its surface band, the bounds between decks 1-2 and 2-3), `uHiveLive` (the Lung's
breath, the Heart's beat, the camera's deck's power, how much of the effect is on), `uHivePw` (each deck's power) and
`uLive` (the atlas layers of the hive's flesh, lumen veins, lamps, lumen conduits, resin, glass, bars). Inside the box
and under the surface only: a deck's block light dims as its power fails (to 35 %), the flesh and vein layers' bright
texels gain a little of their own colour with each beat and swell faintly with the breath, the lamps and lumen
conduits breathe +/-5 %. Nothing moves geometrically; every value is moved at most 0.02 a frame in JS.
```

### 6. Anchor: section "## The world map and fast travel (`map.js`, `travel.js`)", a new paragraph at its end

```
The decks of a v2 hive (audit 2 #10): zoomed in (0.6 px a block or more) on a hive you have been inside - any, in
creative mode - the map offers its decks in a column of buttons at the right (the surface, the Fold, the Sanguine
Works, the Engine Deck; the deck you stand on is chosen when you open the map inside one) and draws the chosen deck from
the hive's plan over the land (`hollow/decks.js deckLayer`): a veil over the hive's extent, its halls by what they are
(quarters warmer, landings lit, a catwalk a dashed outline over the hall it runs above), their names close up (none
written over another), the passages, the Long Throat as a ring, the stair runs hatched
with the deck each leads to ("down to The Engine Deck"; a stair tower serving two runs from one footprint gets one label
of two lines, "up to" over "down to", no label is written over another or over the deck's
own title: a stair's stands over it, else under it, else beside it, wherever there is room), the Vital Column as a glowing ring, the shafts, a lit diamond
at each doorway plaque, the deck's name over the hive. A right-click while a deck is shown and inside the hive sets your
marker on that deck: `map_marker` carries `y` = the deck's feet height (sim/travel.py keeps it for a place inside a
v2 hive below its surface; a journey there still ends on the land above), and the marker is labelled with its deck
(dimmed while another deck of that hive is shown).
```

## docs/testing.md

### 7. A new row after the row of `python tests/test_hollow_people.py [--no-browser]` (or after WP-18's
`test_hollow_factory_client.py` row once its delta is applied)

```
| `python tests/test_hollow_decks.py` | ~10 s (Node.js) | (Node, the real hub on a synthetic three-deck plan: a column, a stair run, a ramp, halls, passages, runs of every type, stations, tanks, growth slots - CLIENT 11.1 #6 and #13) deck culling: nothing culled without a plan or under the overseer camera, from a deck the other decks' devices and batches hidden, the column's devices seen from a landing, a stair run showing both decks, the surface only the surface, a device of no planned hive never hidden, people hidden through hub.hides and entities.js (the overseer's cutaway keeping its say); stair climbs up and down, standing and crouched, on the synthetic plan and on a real generator plan (fixture: medium 77), ending on the deck climbed to, only the slab between decks keeping the deck left; from the surface at a shaft's top the devices of kinds that span it drawn (the Drover's Ring, the Spark Gallery), a device of no span, one on a deck the shaft does not list or 9 m off its footprint not, a woman 3 m from the shaft's foot seen and one 9 m off not; every pair of stations joined (two branches ending on one point of the Spine; all 56 pairs of the real plan's 8 stations); the network built in small steps (each step's least time of five builds: median <= 2 ms, 90th percentile <= 6 ms); the trachea 1.0 where there is room and never under 0.7, the car at its one size in transit with the tube's matte cartilage swelling past it, lit as its deck's tubes are, nothing lit; the swallow judged by the triangles drawn on the real plan: along the server's goods trip up the Spine, the surface lock's and two through the joins no point of the car shows through the swell and no end of the swell stands out, what grips the tube is never covered, nothing jumps from frame to frame or at a reroute, every opened point back to the bit where it was, a branch laid along another run cut where it meets it, a collar on every seam between decks; conduits in at most 4 draws a deck; a capsule's place monotone along its path and arriving at its station at dur (4..25 s), starting and stopping at rest, a reroute continuous, its rider hidden while it rides, junk effects ignored; sparks at most 32 a deck; tanks following the levels (eased, unknown at three quarters, junk ignored), the line shafts turning; a bud thickening, wider than tall at every stage (height under half its width), light only on seams within 0.01 m of its surface and only near the end, its crust never turning open, slumping and sinking under the floor when its device stands up, then dropped, its glow within the light rule; a pending move walking round a wall at the server's clock, let go while her deck is hidden, when the woman comes into the world and when her leg ends; the living-hall uniforms (box, heights, each deck's power, the atlas layers) moved at most 0.02 a frame; a beat's front within the light rule; uSheen and uTone only through the steppers; hub.pickDevice forwarding; the map's per-deck layer, its drawing of a visited hive's chosen deck (never an unvisited one), a stair tower's one two-line label, no label over another or the title (a small hive's towers at its edge, two side by side, nine in a row), a marker on a deck carrying its height; junk plans refused or bounded (a wild point dropped, a run cut at 600 m, a box clipped to the hive's room, a far bud and a 60 m tank bay refused, an extent a billion wide refused), nothing thrown, no NaN; the culling's frame allocation-free and the living hall's within CLIENT 0.4's budget (about 1 byte a frame measured, with a capsule in flight and a woman walking); the new files pass the word scans (and never say caul) |
```

### 8. Row `python tests/test_hollow_shaders.py` (WP-10's delta adds it) - replace its last sentence about the world shader

Old (as WP-10's delta has it):

```
the world's terrain shader with the living-hall uniforms is WP-25's (world.js): skipped here by name
```

New:

```
the world's terrain shader with the living-hall uniforms (world.js): a lit face of chunk geometry compiles on the chunk
material with them; inside the hive's box a deck's failing power darkens its block light - each deck by its own power
(deck 2's failing power darkens a face on deck 2, the others' does not) - the beat brightens the flesh layer's veins and
leaves stone alone, the lamps breathe +/-5 % with the Lung, nothing changes above the surface's band or with the effect
off, one frame's step (0.02) changes a pixel by a few levels at most
```

## Not docs: for the closer and the coordinator

* The second repair (report.md section 9) changed the swell, the wells open to the surface and the map's label rule; the texts
  above are its. The suite takes about 10 s now (five builds of a network, the swallow on a real plan).
* The repair (runs/wp25/report.md section 8) changed the shipped behaviour this delta describes: the stair hysteresis,
  wells and `KIND.span`, the trachea graph, the plan's bounds, the build steps, the buds, the trachea's width and the
  Throatway car, the stair labels. The texts above are the repaired ones.
* D1.6 (capsule riders): the car is drawn at its one size in transit; `riding(nid)` hides her own model meanwhile. The
  trachea's radius per stretch is `run.rads` / `radAt(run, s)`; a trip's path carries `rad` per point.
* WP-30: the client lets a walker go once her woman is in `game.entities.map`; the moves message should still send an
  empty list when the moves end (a stale list otherwise walks until each leg's end).

* player.js (no owner): the exact call is in runs/wp25/report.md section 5.
* devices.js `_updateBeltChunk` (WP-18's, done): for P-2's torque-driven belts read `this.hub.conduits.levels.get(hive)`
  (`tq`, and `pw` a Float64Array of the three decks' power) - `speed = (0.4 + 1.0 * tq) * powerGate`.
* fx.js / audio.js (WP-26): `hub.visibleAt(x, y, z)` before drawing an effect, `hub.deckSteps(x, y, z) * -9` dB.
