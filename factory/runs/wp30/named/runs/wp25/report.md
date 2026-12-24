# WP-25 Decks, the plan message, conduits, levels, tanks, buds, the map (CLIENT, I-D) - builder's report

**Repaired after the verifier's FAIL (runs/wp25/verdict.md): see section 8.** **Repaired again after the re-verification (reverdict.md): see section 9, which replaces what section 8 says of the swell.** Sections 1-7 are the builder's report;
where the repair changed what they describe (the buds, the trachea's width and the car, the stair hysteresis, the wells,
the plan's bounds, the build steps, the stair labels), the text below says so and section 8 has the detail.

Base: factory 380301b. Branch fp/wp25, worktree .claude/worktrees/fp-wp25 (restart after the owner's pause; the first
builder committed nothing). allow.txt: the seven files of plan.md's WP-25 section + tests/test_hollow_shaders.py (the
coordinator routed the world-shader skip there: "make it real"). owncheck: CLEAN (8 files). Worktree clean, no .pyc
touched. Every commit signed (checked with `git cat-file -p <c> | grep gpgsig` for all six).

## 1. Commits (fp/wp25, oldest first)

| sha | subject |
|---|---|
| 67f0d64 | decks.js: the v2 hives' plans in the browser and deck culling (CLIENT 3.7, integration P-1/3.3, N-1) |
| ffb42e8 | The living hall: conduits, capsules, sparks, live tanks, buds, plaques, pending moves; the hub's four messages; deck hiding; the per-deck map |
| 76a20b5 | tests/test_hollow_decks.py (CLIENT 11.1 #6, #13): deck culling, conduits, capsules, sparks, tanks, buds, moves, the living hall, the map layer; fixes it found |
| e7cbe86 | test_hollow_shaders.py: the world's terrain shader with the living-hall uniforms, checked for real |
| 1b413fb | The living hall's frame makes nothing; the map's hall names never overlap |
| a573885 | conduits.js: the capsule's passage seen as the tube swelling round it; joint collars the runs' own size |
| 65e0a88 | (repair) Decks and the trachea on real plans: stair climbs, wells that span, branches meeting the Spine at one point |
| 8843755 | (repair) Buds as matte knots that sink away, the car at its one size, the plan's numbers bounded, finer build steps, one stair label a tower |
| 7cf595e | (repair) test_hollow_decks.py: the network's build timed a step at a time |
| b2248b6 | (repair) test_hollow_shaders.py: each deck's own power, the surface band and the lamps' breath |
| 526f82c | (repair) The trachea's swell lit as the tube it swells out of, not by the camera's light |
| 8b7ae75 | (repair) conduits.js: the sparks' comments say "set off", not "spawned" |
| ce5b75e | (repair 2) map.js: a stair's label keeps out of the deck's title and moves before it is dropped |
| 474e44d | (repair 2) decks.js: only a well whose top is at the surface is open to it |
| 53ca950 | (repair 2) conduits.js: the tube's own rings swallow the car; what grips the tube opens with it |
| e192bfe | (repair 2) conduits.js: a collar holds the seam where a run passes from deck to deck |
| 8150797 | (repair 2) conduits.js: an unused name gone |

## 2. What was built

* **web/js/hollow/decks.js** (new, import-free, Node-runnable). The plan message read leniently (`cleanPlan`: every number
  finite, boxes sorted, lists bounded - 512 halls, 256 runs x 512 points, 64 stations, 32 tanks, 256 buds, 16 wells, 64
  portals; decks integers 0-3, N-1). `Decks`: plans per hive; `update(cam)` (the camera's hive = extent grown 8 m; its
  deck with 2.5 m hysteresis; `see[]`: its deck, both decks of a stair-run portal whose box grown 3 holds the camera, the
  wells seen from inside (box + 2), from a deck they list within 9 m, or from the surface when their top reaches it;
  free under the overseer camera or with no plan). The WP-18 hook `D.decks = {update, visible, deckOf, wellOf,
  deckSeen}` (-1 for a device of no plan, never culled; another planned hive shows only its surface); `hides(x, y, z)` /
  `hidesV(v)` (people, feet + 0.9), `visibleAt`, `deckSteps`, `seenIn(P, deck)`. Map/plaque helpers: `deckAtY`,
  `markerY`, `junctions` (a plaque where a passage meets a named room, a stair's naming the deck it leads to),
  `deckLayer`, `DECK_NAMES`.
* **web/js/hollow/conduits.js** (new). Per planned hive within 220 m, a `HiveNet` built by a generator in steps under a
  3 ms budget (let go 20 s after > 300 m): every run as a grown conduit (biomech `conduit` sheath + vertebral collars;
  trachea r >= 0.7), split at deck bounds and into <= 12 m stretches with a joint collar, a belly vein (`m.vein`,
  `uTyped`, aT metres from the run's root at the column, aK the type), knots of bone where runs meet (`boneKnot`), root
  flares where they end in rock (`rootFlare`), clamps braced to the ceiling (`boneClamp`) with tendons between
  (`tendonWrap`), webbing between mains climbing the column together (`webbing`) - the coordinator's "one organism";
  merged per deck: cart, flesh, chitin + one vein draw (<= 4), line shafts as turning bone rods. Tanks (flask on a chitin
  plinth, feed to the ceiling, fluid with its own uLevel), doorway plaques (chitin plate, glyph word in the `glyph`
  material, a canvas translation line), buds (A5: a chitin burl + six crystalline shards + a seams' glow; never a
  membrane; repair: now a matte ridged knot with a crystal crust, section 8 F1), sparks (nerve runs, <= 32 a deck, 0.3 m), capsules (`tripPath` Dijkstra over the trachea graph, smootherstep
  ease, 4..25 s, reroute continuous, rider hidden via `riding(nid)`), pending moves (crowd figures on WP-19's Crowd with
  the 'wheel' walk hold, a BFS path on the loaded deck floor round walls, at the server's game clock). The world's
  living-hall uniforms (`_live`). Breath and beat come only from `devices.sig` (no Lung/Heart device yet: the halls are
  still - emergence, nothing faked).
* **web/js/hollow/index.js**: the hub makes `Decks` (handed to the device manager's `decks` slot) and `Conduits`; routes
  plan / levels / bud / moves (and `hollow_capsule` fx); `_surfaces` writes `U.uTone` (0.4) and `U.uSheen` (cheap level
  when `lodScale <= 0.61` for 3 s, back at >= 0.95 for 5 s) only through bmat's `stepTone` / `stepSheen`; new calls
  `hides`, `visibleAt`, `deckSeen`, `deckSteps`, `plans`, `riding`, `pickDevice(ray, 7)` (forwarded to devices.js).
* **web/js/entities.js**: a person on a deck the camera does not see (`hub.hides`) or riding a capsule is neither drawn nor
  animated (ufos excepted); shown again once seen unless the overseer's cutaway hides her.
* **web/js/world.js**: chunk shader uniforms `uHiveBox`, `uHiveY`, `uHiveLive`, `uHivePw`, `uLive[8]`; inside the box and
  under the surface: block light dims with the deck's power (to 35 %), the flesh/vein layers' bright texels gain a little
  with the beat and the breath, lamps/lumen conduits breathe +/-5 %.
* **web/js/map.js**: the per-deck layer (audit 2 #10) for a visited hive (any in creative) at scale >= 0.6: deck buttons,
  veil, halls by kind (catwalks dashed over their hall), the Long Throat ring, hatched stairs with "up to / down to
  <deck>", the column ring, shafts, plaque diamonds, names (no overlaps), title; a right-click on a shown deck sends
  `map_marker` with `y` = `markerY` (travel.py keeps it); the marker labelled with its deck.
* **tests/test_hollow_decks.py** (new, Node, ~2 s) and **tests/test_hollow_shaders.py** (world-shader section).

## 3. Commands and results (all through hrun from the worktree root; logs in runs/wp25/logs)

| command | result |
|---|---|
| `hrun wp25 light 300 tests/test_hollow_decks.py` | ALL OK, 66 checks in 2-3 s (last run 072741; green on every run since the heap fixes: 072224, 072227, 072229, 072231, 072418, 072741) |
| `hrun wp25 light 600 tests/test_hollow_factory_client.py` | green (072818, 072825); one red at 072744: `frame() at most 0.05 ms a device` with memory 0.0649 ms under load (load avg 4.8; the two reruns measured memory 0.0132 / 0.0115) - a timing check of WP-18's kinds, not touched here |
| `hrun wp25 light 300 tests/test_hud.py --no-browser` | 29 ok, 0 failures |
| `hrun wp25 browser 900 tests/test_hollow_shaders.py` | ALL OK, 141 s; new: world shader compiles with the living-hall uniforms; failing power darkens block light (sums 271596/478504 -> 95648/167700); effect off changes nothing (0); the beat brightens flesh veins 271596 -> 279876, stone unchanged; one 0.02 step changes a pixel by 1/255; device programs still 31 <= 32 |
| related: test_hollow_standins, test_hollow_devices, test_hollow_people --no-browser, test_hollow_ufo_client, test_hollow_biomech, test_hollow_panel_client | all rc=0 (0727xx-0728xx) |
| `owncheck.py --base 380301b --head fp/wp25 --allow runs/wp25/allow.txt` | CLEAN (8 files) |

Key numbers from test_hollow_decks.py: from deck 2 `see` [0,0,1,0]; batches drawn [F,F,T,F,T(-1)]; landing column seen;
portal [0,1,1,0]; overseer: nothing culled. Draws per deck [0,4,4,4] (cart, flesh, chitin, core); 3 shaft meshes.
Capsule: path 84.242 m, monotone, ends exactly at its station at dur, end velocities 1e-5, reroute jump 0, clamp [4, 25],
rider hidden then shown; junk capsules 0. Sparks max 32 a deck. Tanks: unknown 0.75, levels -> [0.2, 0.9], uLevel 0.868,
eased max 0.0026667 a frame at 1/30 s (0.08 a second). Bud scale 0.11 -> 0.275 -> 0.4301, crack 0.926, glow 0.787, gone
scale 0 / glow 0, glow step <= 0.04. Walker: 27.33 m round the wall vs 18 m straight, on her path at the server's clock,
let go on a hidden deck and after her leg. Living hall: off 0 / on 1, box [0,0,81,81], heights [63, 98, 85.5, 74.5],
pw [0.2, 1, 0.9], step <= 0.02; front peak 1, inner step 0.2, uI step 0.036; sheen 0 then back 1 (step 0.05), tone
repaired to 0.4; pick max 7. Map: layers, plaques, markerY [86, 75, 64, None], drawing of a visited hive, none for an
unvisited one, marker y 75 on deck 2, none outside. Heap: the culling's frame 0.77 B a round; the living hall's frame
(network, levels, sparks, a capsule, a woman walking) 0.81 / 0.86 B a round.

Build on real plans (scratch probe, out/wp25/tools/probe_conduits.mjs on the generator's plans): medium 1234 harvest
(165 halls, 23 runs, 6 tanks, 48 buds): triangles d1 ~28k, d2 ~105k (tanks included), d3 ~78k; build steps <= 8-11 ms
warm (~20 ms the first, cold), the whole network in 250-600 ms over 55-90 frames; no errors on small/medium/large.

## 4. Pictures read (scratch tool out/wp25/tools/decks_shots.mjs: the client's own World meshing generator chunks of a
real medium hive - out/wp25/world_m, 169 chunks, 108 devices - plus the real hub; PNGs in out/wp25/shots1..3)

* shots1: every picture black but for the hall's things - my tool never called shapes.js `setup(reg.blocks)`, so World
  failed to ingest chunks. Fixed in the tool (not a client bug: main.js calls it).
* shots2 (terrain): landing2_column - the column's core with the trachea, the bone line shaft, nerve (lime vein) and haem
  (red vein) rising through the cage bars of the landing, knots where they meet: reads as one organism. column_up -
  runs climbing the core, collars, webbing. sanguine_hall - conduits hung under the ceiling on clamps, a drop to a
  device, the hall's devices and lamps: good. tank_cistern/haem/gel/serum/sap/resin - glass vessels on chitin plinths
  in their bays, each fluid its colour, three-quarters full until named: fluid only, nobody inside (content gate).
  plaque_choir_crown - a chitin plate under the doorway's lintel, glyph word lit, "The Choir Crown" beneath: right.
  buds - a black chitin burl in six pale crystalline shards, seams glowing at gr 0.97, smaller at 0.45, the dormant one
  barely visible: mineral, never a sac or membrane (A5). surface - only the surface's devices; nothing of the decks
  below. deck3_galley_hall - an empty hall with a resin tank at its end. map_deck1..3 - each deck's halls, ring,
  stairs, plaques; deck 2 showed "Sanguine Hall" and its catwalk's name written over each other, and the capsule shot
  showed no capsule (the car inside its opaque trachea, the membrane band hidden in the sheath's own bulges), and the
  joint collars looked like wide black tyres.
* Fixes (1b413fb, a573885) and shots3: map_deck2 - the catwalk dashed over the Sanguine Hall, one name, nothing
  overlapping. capsule_spine (the camera put beside the car at 45 % of a 25 s trip) - the trachea's smooth swollen band at
  the car, lit as the tube is (no travelling light larger than a bead), reads as a bulge passing up the tube. Seams'
  collars now the runs' own size. landing2_column and the rest unchanged.
* Content gate over all: machines and scale; no person in any vessel, no sac, pod or membrane round anyone, no gore, no
  flash; tanks hold fluid; buds are chitin and crystal.

## 5. For the coordinator (files this package does not own)

* **player.js (no owner) - the exact call for CLIENT 3.12.** In `_target(playing)`, after `this.target = ...` (player.js
  ~line 318), keep the device a ray meets when no interactive block is targeted:
  ```js
  this.devPick = null;
  if (!this.targetEnt && !(this.target && this._interactive(this.target)) && g.hollow && g.hollow.pickDevice) {
    const pk = g.hollow.pickDevice({ origin, direction: dir }, 7);       // {pos, kind, dist} or null
    if (pk && (!hit || pk.dist <= hit.t + 0.5)) this.devPick = pk;
  }
  ```
  and in the use path, just before `if (t && (!sneaking || onlyInteract) && this._interactive(t))` (~line 450):
  ```js
  if (this.devPick && (!t || !this._interactive(t)) && (!sneaking || onlyInteract)) {
    const p = this.devPick.pos;
    g.link.send({ t: 'use_block', x: p[0], y: p[1], z: p[2], face: 1 });   // the anchor's cell; the server checks 7 m
    this.swing = 0.5;
    return;
  }
  ```
  (note the player's ray object is `{origin, dir}`: pickDevice reads `ray.direction`.)
* devices.js (WP-18's): the belts still run at 1.5 blocks/s on `powerNear`; P-2's torque speed can read
  `hub.conduits.levels.get(hive)` (`tq`, `pw` Float64Array, `st`/`kn` typed stocks) in `_updateBeltChunk`.
* fx.js / audio.js (WP-26): `hub.visibleAt(x, y, z)` before drawing an effect, `hub.deckSteps(x, y, z) * -9` dB.
* WP-30: `background.moves_msg` is not sent by anyone yet, and levels flow only once a hive has its ledger; the client
  handles both whenever they come.
* WP-31: the tank bays' plinth blocks (`hollow_socket`) are not stamped; the browser draws each tank from the plan.
* D1.6 (capsule riders): `_capsule`, `tripPath`, `riding(nid)` and `capPos` are the hooks. Repair (the coordinator's
  ruling): the car is drawn at its one size (biomech CAR, as docked) in transit; the trachea r 1.0 where its run has the
  room, never under 0.7 (`run.rads`, `radAt(run, s)`, a trip's `path.rad`); where the tube is narrower than the car the
  tube's own ribbed matte cartilage swells round it.
* WP-30 (repair, finding 9): the client lets a pending-move walker go once her woman is in `game.entities.map`; the moves
  message should still send an empty list when the moves end.

## 6. Deviations

* allow.txt has an 8th file, tests/test_hollow_shaders.py, by the coordinator's routing (world-shader check made real).
* "The tour's deck* groups on a v2 hive read (WP-27's tool)": WP-27's tool does not exist (fp/wp27 is at the base; the
  base's tools/hollow_tour.mjs has no deck groups). I read pictures from my own scratch tool instead: the client's World
  on chunks written from a real generator hive (hive_gen2.build_hive2 + its plan message), the real hub, levels, buds and a
  capsule.
* The trachea is drawn at r >= 0.7 (the plan sends 0.45; CLIENT 3.9 says 1.0; biomech's car is sized for 0.85).
  Superseded by the repair: r 1.0 where the plan's rooms give the run room, never under 0.7, the car at its one size.
* Veins run as a belly vessel outside the opaque sheath (a vein inside could not be seen); one front per deck's vein
  mesh, sent by the Heart's beat for every type.
* Bead contrast per type follows the levels through the shared `uTq` table (speeds fixed, so beads never jump).
* Pending moves: legs merged per deck by WP-17, so the client finds the walk on the loaded floor (BFS within the leg's box
  + 24 m, at most 160 x 160 cells; a stair leg or no blocks: straight); figures use WP-19's 'wheel' hold with m 'walk'.
* The capsule's bulge is the tube's own cartilage, not a lit membrane (the light rule: a lit travelling band would be
  larger than a 0.4 m bead).
* test_hollow_decks.py's heap bound for the living hall is CLIENT 0.4's budget (<= 96 of the 256 bytes a frame); it
  measures ~0.8 B. Node runs with --no-concurrent-recompilation (as the factory client's heap run does) so the state
  measured is the same every run.

## 7. Known reds, not this package's

Listed by the coordinator and not run here (no world suite in this package's acceptance): test_hollow_aliens.py seed 777
sections 2, 5 and seed 4242 section 8; test_hollow_captive_mind.py 30 s mode check; test_hollow_plan_msg.py sec_place
(intermittent); test_display_stand.py under load; test_hollow_capsule_place.py. Seen here: one load-dependent red of
test_hollow_factory_client.py's frame-time check (section 3), green on both reruns.

## 8. Repair (after the verifier's FAIL)

Worktree .claude/worktrees/fp-wp25, branch fp/wp25 (from factory 380301b); six signed commits after a573885: 65e0a88,
8843755, 7cf595e, b2248b6, 526f82c, 8b7ae75 (each checked with `git cat-file -p <c> | grep gpgsig`; the two attribution lines on
each). owncheck CLEAN (8 files); no .pyc staged; worktree clean. Each finding was confirmed first, with the verifier's own
probes (runs/wp25/verify/p1-p9) on the generator's real plans (out/wp25-v/plans: small 11, medium 4321, medium 77,
large 909) and by reading the code and the pictures; all ten were real. The proof of the fixes as a whole: the repaired
tests/test_hollow_decks.py run on the old code (an export of a573885 with the new test, out/wp25/old_a573885) gives
**16 FAILED** (log 111328_9331: stairs x3, wells/span x3, routes x2, the conduits section and the buds section crash on
the missing API, a tank side effect, the walker, the tower label, junk x2, the heap) and on the repaired code **ALL OK**.

### 8.1 The findings, what was done, before and after

* **F1 (boundary) - the bud read as an egg in a nest that opens.** Confirmed from the code (biomech `sac` ellipsoid
  0.55/0.62/0.55 in glossy chitin, six shards tilting out by 0.55 x crack, a glow quad inside it) and shots3 of the
  builder. Fixed in conduits.js as the coordinator ruled: `budGeo(seed)` is an irregular knot - a low polar mound of 5
  big and 10 small lobes, meandering ridges (faded at the crown so no meridians meet in a dome), growth rings, gnarls at
  three scales, its foot spread 1.3x and sunk into the floor - about 0.37 as tall as wide at every stage (0.29-0.43 over
  seeds), drawn on the lit program's matte bone branch in a horn-dark colour (`matte('knot')`: uGloss 0.1, rough 0.88, no
  glow), set toward the back of its cell; a crust of small crystals (4 clumps on its faces, 3 patches out of the floor
  round it, uneven) grown from inside the knot to its surface with `gr`; its only light 5 short seams on its crests,
  projected onto the knot's own triangles (within 0.01 m of the surface), eased in from `gr` 0.82; when its device's
  anchor appears it slumps (wider, lower) and sinks under the floor in ~2.4 s, its light out, then is drawn no more.
  Nothing tilts, opens, hatches or splits. Checks (fail on the old code - its buds section cannot run): the knot's height
  under half its width at dormant/half/near (0.386), no light dormant or half grown, seams within 0.01 m of the surface,
  the crust's turn never changing with the crack (0 rad), the sink (a 0.4 of the way: 1.057 x as wide, height/width
  0.301; at its end the top 0.219 m under the floor), then gone. Pictures read (8.3).
* **F2 (bug) - the trachea graph split where two branches meet the Spine at one point.** Confirmed with p6 on large 909:
  `branch_hub_blood last -> branch_hub_works#80 (0.00 m)`, neither joined the Spine (24 of 56 station pairs unrouted).
  Fixed in `graphOf`: a run's end joins the nearest point of every other run within 1.5 m. After: p6 shows
  `branch_hub_blood last -> spine#67 (0.23 m), branch_hub_works#80`; the test's synthetic plan has a second branch ending
  on the Spine's point and joins all 12 pairs, the real-plan fixture (medium 77, 8 stations) all 56 (old code: 4/12 and
  32/56); Dijkstra <= 12 ms a trip.
* **F3 (bug) - a crouched stair climb kept the deck below.** Confirmed with p1 on medium 4321 and large 909: all four
  crouched climbs (eye 1.27) ended on the deck below (deck 2 seen after 2 -> 1, deck 3 after 3 -> 2). Fixed in
  `Decks.update`: the deck left is kept only within [y0 - 2.5, y1 + 2.5] of its band and never once the eye stands at or
  above the floor of the deck above it or below the ceiling of the deck below (each deck knows its neighbours: `up`,
  `lo`): only the slab between two decks keeps it. After: p1 right on all 16 climbs of small 11, medium 4321, medium 77,
  large 909 (both directions, both eye heights); the test climbs the synthetic and the real plan (old code fails 3
  checks: `['2>1@1.27', 2, '0010', ...]`, slab rule `[2, 2, 2, 2, 2]`).
* **F4 (bug) - wells hid what CLIENT 3.7 says is seen through them; KIND.span never read.** Confirmed with p8/p9: the
  drover and ignition anchors (y 58) had no well (`its well null, visible false`) while the light and spire wells were
  seen from the surface. Fixed in decks.js: `spanWell(P, deck, dev, x, y, z)` - for a device of a kind that declares
  `span`, the nearest well listing its deck whose footprint grown by 4.5 m (WELL_REACH) holds its anchor, its model's
  origin (dev.ox/oz) or its middle (dev.mid), between that deck's floor and the box's top (+2); re-read when the device's
  tile or frame changes. People below a seen well's box, down to the floors of the decks it lists, within 4.5 m of its
  footprint, are seen through it. After (test, on the real fixture's anchors): from the surface at the Paddock's grate
  the Drover's Ring drawn (well `light`), a device of no span at the same anchor not, a span device on deck 2 (not listed)
  not, one 9 m off the footprint not; a woman 3 m from the shaft's foot seen, one 9 m off not; at the spire shaft's top the
  Spark Gallery drawn (well `spire`) and the Drover's Ring not (old code: 3 FAILs). (p9 itself passes a record without
  `K`, so it cannot see a span; the test's records carry `K.span` as a kind's KIND does.)
* **F5 (minor) - two stair labels on top of each other on deck 2.** Confirmed with p7 (`up to The Fold | down to The
  Engine Deck @ 2013.5,2984`) and shots3/map_deck2. Fixed in map.js: stair runs are grouped by footprint and a tower gets
  one label of two lines ("up to" over "down to", 12 px apart); stair labels and hall names share one no-overlap list.
  After: the test records map.js's own fillText positions - `['45,-153', '45,-141']`, two distinct points (old code:
  both at `45,-141`). (p7 computes each label's place itself from the old rule, so it still prints the clash; it does not
  read map.js's drawing.)
* **F6 (minor) - build steps broke the 3 ms budget.** Confirmed (verifier: small 11 first build 52 of 108 steps over
  3 ms, max 20.8 ms; large 909 37-58 of 171 over 3 ms, max 13.4-25.5 ms). Fixed: every piece of work a generator step -
  a 6 m stretch's sheath (SUB 6), its collar, its vein; two clamps; webs; a tank in three parts; each deck's finish; the
  merge copying ~20 000 vertices a step into buffers made once at full size (bounds kept as it goes) - and the bud's
  shape made once per page when the hub is made. After (out/wp25/rep/steps.mjs, log 105339): small 11 324 steps, warm
  3 over 3 ms, none over 10 ms, max 3.6 ms; medium 4321 395 steps, 3 over 3 ms, max 4.9-9.7 ms; large 909 453 steps, 8-11
  over 3 ms, none over 10 ms, max 5.3-5.5 ms; medians 0.3-0.5 ms; draws per deck still [0, 4, 4, 4]. The test builds the
  synthetic network again a step at a time: 219 steps, median 0.52 ms, p90 2.14 ms (asks >= 60, <= 2, <= 6). Known limit:
  the first network a page builds (cold, the code not yet compiled) still has a few 10-19 ms steps (small 11: 3 of 324).
* **F7 (minor) - wild coordinates froze the page.** Confirmed with p4: a point 1e6 m off kept, 2,000,001 dense points in
  0.89 s. Fixed in `cleanPlan`: an extent over 1024 m or a surface past 4096 refused; decks outside the surface's band
  dropped; every box clipped to the hive's room (`P.room`: the extent grown 48 m, 24 m under the lowest floor to 64 m over
  the surface), tanks of a bay >= 8 m wide or >= 12 m tall refused, run points outside the room dropped, a run cut at
  600 m and all runs at 20 km, buds outside dropped, stations' s clamped. After: p4's junk run dropped (kept 0, no dense
  points); the test: a wild point dropped (`far:2:1`), a run wholly outside dropped, a zigzag cut to 566 m, at most 1133
  dense points in a run, a box a million wide clipped to [-48, 75, -48, 128, 80, 128], a far bud and a 60 m tank bay
  refused, an extent of 1e9 refused (old code: `dense 3999980`, the box kept at +/-1e6).
* **F8 (minor) - the car in transit too small for an adult.** The coordinator decided (decisions.md): one car size,
  docked or in transit, never scaled down; the trachea r 1.0 wherever its run has the clearance, never below 0.7; where
  the tube is narrower than the car, the tube's own ribbed matte cartilage swells round it, never glossy membrane, never
  lit from inside, never a sac; the rider never seen. Done: `clearanceAt(P, x, y, z)` (the most room any hall holding the
  point gives: ceiling, walls, 2.1 m head room; a shaft's inscribed circle less 0.25; rock 0) and `trachR(P, pts)` give
  each 6 m trachea stretch its radius in [0.7, 1.0] (`run.rads`, eased over 1.5 m into the next with a joint collar);
  the car at scale 1 (biomech CAR, 1.73 x 1.74 x 2.3 m); round it a ribbed lathe swell (3.1 m long, rib every 0.3 m,
  ends drawn in to 0.62 so they stay inside any tube) at max(1.1 r, 0.98) in `matte('swell')` (cartilage without its
  pearl, uGloss 0.1, rough 0.8, no glow); and, after reading the capsule pictures (8.3), the swell drawn per deck and lit
  by the uLL of the car's deck - as that deck's tubes are - not by the camera's light (526f82c: the check failed before,
  `{'deck': 1, 'swellDeck': 0, 'tubes': False}`). Real plans: per-stretch radii 0.70-1.00 (spine 0.70, 1.00, 0.96, 0.70,
  0.78, 0.93, 0.90, 0.75, 0.75; the chute 1.00). Test: stretches min 0.7 max 1 (9 wide, 11 narrow); room 4.04 in the
  column, 2.4 in a hall, 0 in rock; car scale [1, 1, 1], swell 0.988 where the tube is 0.7, ends 0.621, glow [0, 0].
* **F9 (minor) - a walker drawn twice when her woman comes into the world mid-leg.** Confirmed in `_walk` (the last moves
  list kept until replaced; background.moves_msg sends nothing once no move is left). Fixed: a walker whose nid is in
  `game.entities.map` (snapshot ids are npc ids) is skipped, and taken again if she leaves it. Test: `{'walkers': False,
  'drawn': 17}` then taken again (old code: walkers True). For WP-30: send an empty moves list when moves end.
* **F10 (minor) - stale comments and test gaps.** The comments now say what is drawn (conduits.js header and the capsule
  code: "the tube's own ribbed, matte cartilage ... no membrane, never a sac"; the buds per the ruling). Tests added with
  the fixes: stair climbs (synthetic and real, both eye heights), the real plan's routes, a two-branch junction, devices
  under a shaft, the build steps, buds, car and swell, junk bounds, the walker, the tower label; test_hollow_shaders.py's
  world section now checks each deck's own power (deck 2's failing power darkens a face on deck 2 - [95648, 167700] -
  and decks 1 and 3's does not - [271596, 478504], as full), nothing above the surface's band (0), and the lamps' breath
  (inhaled/exhaled 822016/743600 = 1.105, unchanged with the effect off).

### 8.2 Commands and results (through hrun from the worktree root; logs in runs/wp25/logs)

| command | result |
|---|---|
| `hrun wp25 light 300 tests/test_hollow_decks.py` (repaired code) | ALL OK, 89 checks, ~3 s (logs 105558, 111017, 111918_12320; at HEAD 8b7ae75 112332_14214) |
| the same test on the old code (out/wp25/old_a573885) | 16 FAILED of the 64 it reaches (two sections crash on the missing API; 111328_9331) |
| `hrun wp25 browser 900 tests/test_hollow_shaders.py` | ALL OK, 200 s under the browser lock (110549_5314); world2: per-deck power, surface band, lamps |
| `hrun wp25 light 600 tests/test_hollow_factory_client.py` | ALL OK, 59 checks, 3.9 s at HEAD (111920_12365); one earlier red of WP-18's frame-time check under load (111106_7745, below) |
| `hrun wp25 light 300 tests/test_hud.py --no-browser` | 0 failures (111111_7810) |
| standins, devices, people --no-browser, ufo_client, biomech, panel_client | all rc 0 (111111-111125) |
| p1 / p6 / p4 / p7 (verifier's probes) after | p1 16/16 climbs right (103604_19599); p6 hub branches on the Spine (103604_19632); p4 junk run dropped (111210_8458); p7 see F5 |
| out/wp25/rep/steps.mjs on 3 real plans | see F6 (105339_29925) |
| `owncheck.py --base 380301b --head fp/wp25` | CLEAN (8 files) |

### 8.3 Pictures read (tool out/wp25/rep/tools/bud_shots.mjs: the client's World on the real medium hive's chunks, the real hub)

* Buds, shots3 (after the rebuild; the bud code has not changed since): bud_A_dormant/half - a low dark lump on the
  alcove's floor against its back wall, barely seen; bud_A_near/cracked/cracked_low, bud_B_cracked(_side), bud_C_mid - a
  low, lumpy, ridged knot of dark matte chitin, wider than tall, pale crystal points in clumps on it and on the floor round
  it, a few thin seams of green light on its ridges near the end; no dome, no egg or ovoid at any stage, no ring of
  petals, nothing open, no light from inside, no pool of glow. bud_A_sinking/gone - the device standing in the alcove,
  the knot sunk out of sight.
* The car, shots4 (before 526f82c): the car hidden in the tube, the swell a band round the tube where it is 0.75 wide -
  matte and unlit, but much darker than the pale tube round it (lit by the camera's light, which had not followed the
  camera onto that deck, while the tube kept its deck's). Fixed (526f82c); shots5 after (the camera set in the air beside
  the car 1.5 s before each shot, so the deck's light has settled): capsule_a (deck 3, tube 0.75) - the swell the same
  grey-green cartilage as the tube above and below it, its faint ribs, a little wider, its ends drawn into the tube, the
  dark chitin joint collar across it; it reads as the tube itself bulging, matte, nothing lit (out/wp25/rep/
  swell_before_after.png: shots4 left, shots5 right); capsule_b (deck 1, 0.93) - close and dark, the tube and its swell
  one tone; capsule_c (deck 1, 0.96) - the tool's spot fell inside the tube's run 6 m above the floor (no player stands
  there): the tube's ribbed inside and, far down it, the car's dark nose with its amber rim; no one seen, no light from
  inside. Swell draws per deck at each shot: [0,0,0,1], [0,1,0,0], [0,1,0,0] - the car's own deck.
* Content gate over all: machines and scale; no person seen in any car or vessel; no sac, pod or membrane round anyone;
  nothing hatches or opens; no gore, no flash.

### 8.4 Deviations, known limits, notes for the coordinator

* The cold first build (above): a few 10-19 ms steps the first time a page builds a network; warm builds stay under ~10 ms.
* The trachea's room comes from the plan's room boxes; a dome or a cut corner the boxes do not show can bring a 1.0 m
  tube against the rock there.
* The bud's shape is made once per page when the hub is made (~35-50 ms, at load), shared by every hive.
* test_hollow_factory_client.py's `frame() at most 0.05 ms a device` (WP-18's timing check, memory kind) read 0.0531 ms
  once at load average 4.3 while a browser render ran (111106_7745); green on the rerun at HEAD (111920_12365).
* The factory moved to 1a6ce4f meanwhile (economy, background, decisions.md, words_allow.txt): none of the 8 files
  changed there; `git merge-tree --write-tree factory fp/wp25` merges clean. Its Dec 19 decisions are the rulings applied
  here (the car and trachea, the buds) and one this package now honours in its text too: nothing refers to pregnancy,
  birth or offspring (the sparks' comments said "spawned": 8b7ae75). The other two (a unit's hand; WP-21a's holds) do
  not touch these files.
* For the coordinator: player.js's pickDevice call (section 5) still stands; WP-30 should send an empty moves list when
  moves end; D1.6 has the car at its one size and the trachea per the ruling; a held woman in a device of a kind that spans
  a well is seen by the same reach as a person (4.5 m of its footprint).

## 9. Repair 2 (after the re-verification's FAIL, reverdict.md)

All five findings were confirmed (the new suite on the code before, 8b7ae75: 20 FAILED, log 125938_4442) and fixed.

1. **The swell (F8), bug - fixed at the root (53ca950).** The stiff sleeve is gone. `swallowRows` takes the sheath's own
   rings as drawn (`skinOf`) along the trip's bends; `_swallow` pushes them out round the car and draws them in again
   behind it, both ends at 0.82 of the wall's radius. `_giving` works out, every 0.05 m of the trip and a little ahead of
   the car, how far the wall must give to clear every ring of the car (at most 1.12 m); its envelope changes by 0.25 m a
   metre at most, so nothing jumps where a bend begins or the tube's radius changes. At a corner or a tube's end that
   cannot hold the stiff car whole its mesh is not drawn (the opaque tube hides it either way). What grips the tube -
   collars, clamps, tendons, knots, flares - opens with it and closes to the bit. A branch the plan lays along another
   run's last metres ends where it comes to it (`ownWay`), so no trip doubles back (hub to hub 28.8 m, was 79.3).
   A turn is taken from the chord of the car's own length: 4.8 degrees a frame at most.
   Before -> after on the suite's fixture, up the Spine: the car shows at 72 of 108 places -> 0; rim points out 279 -> 0.
   27 real plans (repair2/allplans.py, log 125937_4411): the server's goods trips 8,172 places and half the ordered
   station pairs 25,463 places: the car shows at 0, rim points out 0, no error; the car's mesh drawn at 94 % and 93 %.
   Cost, best of six: a trip set off <= 1.9 ms, its first frame <= 1.1 ms, a frame <= 0.09 ms; nothing allocated a frame.
2. **The map (F5) - fixed (ce5b75e).** The title's box first in `taken`; a stair's label over it, under it, right, left.
   27 plans x 3 decks x 11 scales (repair2/mapcourt.py, 891 drawings, 6 px a letter): overlaps 12 -> 0, unnamed runs
   62-82 at scales 0.9-1.1 -> 0 at every scale.
3. **The Vital Column - fixed (474e44d).** `WELL_OPEN` 1 m. Cells of the surface (every 2 m) from which the column counts
   as seen: 127-179 a hive -> 0; the light-shaft's 83 cells the same before and after.
4. **Leftovers (F10) - fixed.** Comments and docstring corrected, `shardGeo` gone, the five missed cases added.
   repair2/mutate4.py, 24 guards broken one at a time (log 130007_4551): 22 noticed, among them all eight the verifier
   named. The two not noticed (a smaller SW_R, a shorter SW_FULL) change nothing that can be seen: `_giving` widens the
   wall by what the car then needs.
5. **Clock checks - fixed.** Each trip's least of three, each build step's least of five builds. Green beside 14 busy
   loops on the 4 cores, where the suite took 89 s instead of 10 (log 130544_7547: median 0.42, p90 1.3 ms at worst).

Found by the pictures: where a run passes from one deck's mesh to the next's there was no collar on the seam, so the tube
showed a ragged step and its corners stood through the passing swell. Fixed (e192bfe), with a check that is red without it.

**Pictures read** (repair2/shots.mjs: the real hub in Chromium, plan medium 285, bare tubes, no rock; repair2/sheet0.png and
sheet1.png: the code before, now, at rest): no black lines, no cut cylinders; ribs swell along the bend, the collars open.

**Suites** at 8150797 or one commit before it (an unused name): test_hollow_decks ALL OK (130942_8777);
test_hollow_shaders in Chromium ALL OK (130518_7309); factory_client, standins, devices, ufo_client, biomech, panel_client,
hud --no-browser, people --no-browser rc 0 (130453-130510). Merged with factory 3756b6c and with factory-next 90af7d5:
clean, and words, decks, factory_client and devices rc 0 on both (130724-130821). owncheck CLEAN (8 files).

**Known limits.** On small hives neighbouring mains run so close to the Spine that the swell covers parts of their collars as
it passes (578-647 of about 22,000 points looked at, none of them the trachea's own): the generator's routes, which the
re-verification also noted. The earlier rep2 probes and pictures of this repair were lost with the machine; the ones in
repair2/ were written anew. The first half of allplans.py's run read the code before e192bfe (it adds collars only).
