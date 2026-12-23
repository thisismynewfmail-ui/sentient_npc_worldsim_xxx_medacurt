# KITC: later finds (coordinator, 09:58 UTC); sources: runs/<id>/needs.md. READ by the reporters, not run: prove first.

A. **Item 2, exactly** (d1-galvanic 1): `index.js serviceTarget` turns a point about the ANCHOR cell's centre with the yaw only; `devices.js _place` draws the model at anchor + `g.ax` - the rotated `K.origin`. For every kind whose places come from
   `tile.g.sc` the unit's hand is off by `g.ax` (7 m for the Galvanic Coil, opposite signs for the two facings). Proposed there: `w.set(dev.ox + q[0]*c + q[2]*s, dev.oy + q[1], dev.oz - q[0]*s + q[2]*c)`. Check every v1 kind's table keeps its place
   (their `g.ax` is 0), and that the unit's stand is within reach of at least one point of each kind.
B. **Beacons and pick boxes** as a function of the device, read once when it is made (d5-censer 2, d1-galvanic 3): one hook for both.
C. **`fx.js` `hollow_haze`** plays the exhale also for `on: 0` (d5-censer 1).
D. **The seat height of stool blocks**: the anchor block `stool` and `hollow_socket` are drawn 0.625 m high, `SEATS.stool.h` is 0.48: a woman seated by it sits 14 cm inside the block (d1-galvanic 2; the loom uses 0.625). Fix it once in `SEATS`/the block's drawing
   if nothing else moves (tell `pads`), else say in READY.md which number every stool-shaped kind must use for `seats`, `body_at` and the pose's seat.
E. **Alcove kinds**: an alcove kind's free cells in ITS OWN frame are what a builder needs first (d5-consoler, d5-censer wrote private scripts: `runs/d5-consoler/scratch/alcoves.py`, `runs/d5-censer/columns.py`): the layout JSON of item 1 should carry the 3 x 3 x 4 cells
   round each distinct place (solid / free), and the gallery cell should draw them as faint walls (switchable), so that every builder sees his machine in its real place.

## 10:02 UTC
- **An empty place's lock** (`kits` item Q, hot): `lock_state` will answer `st: "none"` at an on-slot lock with nobody there: draw a dash, no live control (widgets.js / the lock widget); I-GUARD's browser half must agree with the offers.
- **`chips`** (`kits` item S): a widget for a verb whose argument is chosen live: value `[[value, label, on], ...]`, at most 12, keyboard reachable, the chosen value goes with the verb; dimmed when not offered; look and size like the phrase buttons.
- Service points: d1-lung, d2-orchard, d3-carousel, d4-spinneret and d4-bloom all met the anchor-frame trouble; when the model's frame (`dev.ox/oy/oz`, `g.ax`) lands, say in READY.md how a kind writes its table (one example each for a one-place kind and a kind with `sc`).

## 10:14 UTC
- **`conduits` cannot send a wave** (farm/d5-murmur/needs.md 3): CLIENT asks the Murmur's horn to send a front down its deck's conduits; `conduits.front` is only a number per deck. Proposed: `conduits.wave(deck, x, y, z, speed)`, called by a kind once per new `st.ph`; also of
  use to the Lung (its stutter), the Heart (its beat), the Junction and the Carillon. One uniform per deck is enough if several waves may replace each other; keep the light rule (<= 0.25 a frame). If it is more than an hour's work, say no in READY.md and leave it to `halls`.
- `webbing` with a membrane is drawn from one side (farm/d3-tally): `flip: true` turns it. Worth one line in the handbook's client part, no code.

## 10:20 UTC: HOT, a content matter: the belts' gullet
wp10b's re-check (runs/wp10b/postverdict.md, finding 2; pictures out/wp10b-rv/pics/gullet/gullet_day.png and gullet_hall.png) found that the gullet at a belt's end (`web/js/hollow/devices.js` ~2112-2113 and ~3326-3348: a glossy red flesh torus round a dark
throat that squeezes every 4.2 s) reads as a wet orifice. It must go. Redraw it as what it is, a machine's intake: a ring of bone and chitin set into the floor (a toothed collar, spokes), closed by an iris of overlapping chitin blades (`iris` in biomech.js) or
two counter-turning toothed rollers under a grate, dry and dark, opening mechanically only when something drops in; no flesh, no pink, no squeezing ring. Same footprint, same draws, light rule. A check in the suites that no flesh material and no pulsing scale is on it.
Do this before your next item, commit it alone, tell it in READY.md (it also concerns `throatway`'s station and `halls`).
- `fx.js _factorySound('hollow_peal')` (d3-carillon): multiply `loud` by the nearest carillon's `cfg.peal / 0.7` (its "Peal volume (what you hear)" cosmetic cannot reach the sound otherwise).
- Beacons (d5-censer 3): it proposes `K.beaconAt(dev, i, out)`, read once when the device is made (your item 4 / B).

## 10:38 UTC: the list is split. Taken off you: **the lock widget's "none" and the `chips` widget** (10:02) go to the new team **kitp** (panel engine and widgets.js, panel_ui.js; on another machine). The suites' items of your notes (N-5b, per-kind flags, G9 for registered poses) go to **kitm**. You keep everything else, first the gullet.
New for you:
- **N4** (wp30): `web/js/game.js` on('container') must ignore a `refresh` message when no window is open, and must not play the opening sound again on a refresh.
- `web/js/person.js:1132`: `holdSpeed(hold)` is called without the model: with `registerPose('x', {speed: (hold, m) => .6 + m.s * 0})` the live woman stands still while the crowd figure walks (runs/devkit/06_look.md).
- The people gallery's couch back never follows `recline` (`tools/hollow_people_gallery.mjs:342-343`).

## 10:40 UTC: HOT, right after the gullet: **the grey anchor block stands inside every new machine** (checks of the Tally: "the first thing one sees below the drum"; the Mind's-Eye Lathe: "a flat grey slab is the seat"; the Yoke's hall stools; the Galvanic's slab)
The chunk mesher draws `hdev_<kind>` (cube, chair, stool ...) and the `hollow_socket` stools under the models; every one of 33 builders hides them his own way or forgets. Cure it once: a registry flag on the 33 factory kinds' blocks (`bare`: not drawn by mesher_worker.js nor in the far view, but solid, pickable, breakable and outlined
exactly as now), and a meta bit (or a twin block) for the sockets that `hive_gen2`/the stamp place for factory kinds, so that v1's stay visible. v1's kinds unchanged (pictures before / after of one v1 hall, test_hive_v1_pin). When the model is not there (no WebGL2 batch yet, module failed), the block IS drawn: a machine must never be
invisible. Tell the builders in READY.md: a seat, a cushion or a step they took from the block must now be their own geometry (name the kinds that lose something: look at each on `wip/d*` with the devices gallery or runs/devkit/demo/look/sketch.py).
Also for you: the devices gallery never calls `initSprites` (every item picture is a blue lump there, d6-lexicon; `hand_spool` magenta, d6-mirrorhands): call it after `setReg`. `hollow_devices_gallery.mjs --help` renders for real.
wp18's re-check (runs/wp18/postverdict.md) found faults in v1 machines' models (the Memory Loom's filaments go INTO her head; the Dynamo's seats turned round; a broken device keeps drawing women who left): its own fixer has them, on `fp/wp18-r2`: keep off those hunks.

## 11:00 UTC (thanks for the first five items: merged into factory-next as 6c5fb58). Next, in this order
1. **HOT: a broken device gets no `frame()`** (`_updateDev`, found by the Tally, true for all): the lights its kind eased stay as they were while `dev.glowK` sinks: a dead machine blazes. When `dev.gBroken`, ease every `dv.uI` and `dv.uInner` of its body to about 0.1 (glowStep), and stop its beacons' source. (`fp/wp18-r2` repairs "a broken
   device keeps drawing women who left" in the same function: look at its hunk first, keep yours apart.) Say it in READY.md: three kinds have their own work-round marked "until devices.js".
2. **HOT: the bare anchor blocks and sockets** (my note of 10:40).
3. **HOT: the devices gallery places no `g`** (`tools/hollow_devices_gallery.mjs`; found by inmost, orchard, somnarium, ignition, stepmill): a model that would stand metres off or hang over the floor in a real hive looks right there. Give every tile the server's own geometry (`Devices.geometry` with the row's layout: variant, `sc`, `ax`, `h`, `con`,
   `hub`, `spire`), one picture for each layout variant the hive builds, and `initSprites` after `setReg`; draw the layout's socket blocks.
4. `conduits.wave(deck, x, y, z, speed)`: a wave of light that runs down a deck's conduits from a point (the Murmur speaks into its deck; the row asks for it), called by a kind when its vein is whole.
5. `fx.js` `hollow_peal`: loudness times the nearest Carillon's `cfg.peal / 0.7` (its panel's "Peal volume" cannot reach it from the kind's file).

# TT. (11:45) Your repair is in: factory-next edca05b = your fa8aa03. Thank you for saying it plainly.
- The three tips before it (f8acb99, b7de72e, 4d83f02) did not parse because a hunk-wise commit had put lines in the wrong places. From now on: commit whole files, and before a line in READY.md: `node --check` every changed module on the COMMITTED state (git stash nothing: a detached checkout of the commit)
  and one browser suite on it. My merge tool parses every changed file now, too.
- Next, in this order: (1) **`bare`**: anchors, sockets and stools of the factory kinds are drawn by the chunk mesher inside the models (chair backs, stool pads, the 0.63 m socket): a flag in the kind (or the block's furniture) so that a cell whose device model is up is not drawn; d1-lung, d2-somnarium, d1-galley ask for it. (2) `Devices._power` looks at `st.on` (d6-mirrorhands
  needs.md: a machine switched off keeps its body glow at 0.40, the demo kind too). (3) `tile.g.ax` in the galleries (d2-somnarium 1, d2-palate): the galleries must send the same `g` the server sends, so that a wrong origin is seen there. (4) `conduits.wave` as you planned. (5) the list in `runs/kitc/needs_routed.md` (being written now by an agent that reads all 33 needs.md).
- A new system is coming: the Ways (F/design/transport.md: overhead racks and other movers; packages ways0-ways4). ways3 adds a hub part beside conduits.js, ways4 asks conduits.js for one door for pumps. Nothing for you to do; do not be surprised.
- (12:00) **Flicker of eased flows** (LESSON 139, checked by me): devices.js 402 `v.coreDv.uFlow = sm.flow` and conduits.js 1377 `tk.dv.uFlow = ...` ease a speed that the shader multiplies by the game's clock: after ten minutes of play every point of the liquid jumps for seconds. Sum the way up and divide by the same clock, as the lesson says; one check in test_hollow_factory_client (or the shader suite)
  that no `uFlow` / `uSpeed` of any kind makes a point of its pattern move by more than its speed times dt from one frame to the next: that catches it in the 33 kinds, too.

- (12:00) **`bare` is now the most visible fault of the whole factory**: I looked at 24 kinds in the running game: on the Carousel's disc, under the Galley's benches, under many seats stand dark cubes with green sickles (sockets, 0.63 m) and pale stools. Please do it before everything else and send me the commit alone.
