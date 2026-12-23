# WP-18 doc delta (for the closer: text to put in the shared docs; nothing here was edited in the repo)

Updated in the repair round (Dec 19) after the post-pause verification: the cradle and Memory Loom lines, the KIND v2
contract (origin, atOf, variant, sig, hx, sound.fn), the decks hook, the testing row, and the notes 1-12 below (6, 8-12
new). Items marked **(coordinator)** need a decision or an owner.

Updated again in the post-merge fix (Dec 23, branch fp/wp18-r2; what changed: the Memory Loom's numbers and `haloOf().on`,
picking, broken devices, the dynamo's seats, the suite's row, 11.1 #3; notes 1, 2, 6, 7 and 13 rewritten; 14-16 new).

## docs/client.md - replace the **Devices** bullet

* **Devices** (`hollow/devices.js` `DeviceVisuals`, the renderer manager v2, CLIENT 3; `hollow/devpanel.js`): every
  device kind from its anchor's `hdev` tile (a newer `v` wins; `hdev_state` is written back into the chunk's tile). Each
  kind is a KIND v2 entry (tier hero/standard/row/fixture, LOD radii, budget, seats, pose, stand-in modes, demo state and
  views, beacons, pick boxes, sound `{r, fn, landmark}`, `reads`, `onFx`, `lamp`, `slotFrame`, and the optional `origin`,
  `atOf`, `variant`, `sig`, `hx`), read by others through `kindMeta(kind)` (a copy) and `kindDef(kind)` (the live
  entry). The tile's static `g` places it: `sc` gives every slot's body frame, `ax` the model's origin - the model is
  drawn at anchor + `ax` less the kind's `origin` (the point of its model that `ax` names: 0 for a kind drawn about its
  origin; the v1 dynamo, drawn about its axle cell, names its walkers' centroid [0, -3, 0]); `atOf(dev, out)` may take
  the device's middle (world) from `g`, `variant(dev)` a geometry variant (its static body, warm-up and batch are per
  kind:variant; a new `g` that changes it rebuilds the device). One device record of one shape per device (what a frame
  reads of its kind, its visuals and its generic state is kept on it); every frame: the hub signals (`sig.breath`,
  `sig.beat` from the nearest kind with `sig(D, dev, out)`, moved at most 0.05 a frame; `sig.shock` from `hollow_heart`),
  distance and tier with 2 m of hysteresis (L0 near, L1 the far model at 0.45 quality, its frame every third frame, L2
  beacons only, L3 nothing; freed 3 s beyond `free` or 20 s hidden by the deck culler), builds nearest first within 6 a
  frame and 3 ms (a kind not merged yet only as a frame's first build; one kind merged ahead of need on a fast frame, but
  after a cold build's merge only when that took under half the 3 ms), cross-device batches (one InstancedMesh per
  material per part per deck once two devices share it; a lone device draws itself), the impostor beacons (one Points,
  1024 at most, every 0.25 s, coming up over 18 m inside `any`), the six nearest lamps, the nearest three sounds and two
  landmarks (a kind sounds through its own SOUNDING entry or the one `sound.fn` names), `onFx` to the kind nearest the
  effect's place, `hx(D, dev, v, s, out)` after the frame for every seat (`out = dev.hx[s]`, which `holdExtras` hands
  on), `pickDevice(ray, max)` on pick boxes in the device's frame (the ray three's `{origin, direction}` or player.js's
  `{origin, dir}`; blocks and people do not stop it: its caller holds the `dist` it returns against its own ray's hits), the
  Looks (`lk_*`), and the fallback LOD step (hero radii down to 60 % while frames take over 22 ms). A broken device, or one
  growing back, gets no frame - but the crowd still looks at who is in it, and what it hung on a live woman's joints (cuffs,
  a mask, tendrils, a lens) goes when she does. A device's light is read from its chunks' light arrays by keys kept on it.
  Nothing is made in a frame: the counting three, typed-array counters and the heap measure prove it
  (test_hollow_factory_client). The kinds of the 33 new devices come in through `kinds_fold.js`, `kinds_works.js`,
  `kinds_engine.js`, `kinds_every.js` (empty until their waves; `kinds_common.js` has `stubKind(key, meta)`, the tier
  tables and the frame helpers).

Add to **Checks**: `tests/test_hollow_factory_client.py` (Node, three runs side by side: the manager v2 on the 14 kinds,
the 33 stubs and synthetic kinds; the heap; the residues against person.js's women).

## docs/hollow.md

* Replace the **cradle** line (the "grey-green membrane chrysalis" sentence) with:
  **cradle** (Hush Cradle): an open cradle hung from the ceiling on three fleshy cords - a ribbed bone frame round a
  padded bed moulded under her (at rest 11-17 mm below every woman of 1.50-1.92 m in the cradle pose; the pad gives as
  she is laid onto it and fills again under her), a canopy of ribs and a lavender-lit membrane high over the head end
  only, on two thin posts, its rim more than 0.2 m above her highest point, the sides open: she rests curled on her side
  in full view. The cradle sways slowly on its own and, once she lies on it, turns with her (holdGroup's turn, followed
  closely). Lit from within the canopy at `pulse` (a slow 0.22 Hz swell); a faint vapour under the canopy while it
  sedates. (Audit A3: no person enclosed in a sac or pod.)
* Memory Loom: "the halo is sized and placed from her head (6.85 of her head's skin pixels round, 8.7 above its base:
  clear of the head and hair of every woman of 1.50-1.92 m, upright or tilted), eased to it over 0.4 s; nobody held, it
  rests 2.26 m up over the empty chair, wider than any ring (0.42 m) and above every head on its way in too (the browser
  sets her down standing on the chair, up to 2.15 m, before she sits). It comes down only once she is drawn in the chair,
  and the lens and its arm unfold before her eyes only once it is on her head; when she is let go it is up again within a
  fifth of a second, clear of the next one. The bone stalk climbs behind her head and arches high over it to the knuckle
  (2.5 m) its three arms hang from (before her brow and to the back on either side); the cloud of memories floats over the
  knuckle (2.88 m). `DeviceVisuals.haloOf(at)` gives the halo's world centre, radius and axis and whether it is on her
  (`on`: tether.js lets the contact filaments down only then)."
* In the files table: `kinds_common.js` (tiers, LOD/budget tables, `stubKind`, `glowStep`/`glowTo`, `pulseStep`,
  seat helpers, `collect`), `kinds_fold.js` / `kinds_works.js` / `kinds_engine.js` / `kinds_every.js` (the new kinds by
  deck, merged into the 14 of today: a v1 kind is never replaced).

## docs/testing.md

* New row: `python tests/test_hollow_factory_client.py` | ~30 s | (Node, the browser's own code, three runs side by side)
  the renderer manager v2 (CLIENT 11.1 #1, #3-#5, #7, #8, #12) on the 14 kinds, the 33 new kinds as stubs and three
  synthetic kinds: registry sync (every hdev_ block has a kind, poses and seats match KindSpec, budgets within their
  class, every published st key read and every key read published, the word scan of the renderer's files); every kind
  built and run occupied, empty, broken, growing, dormant, faulty, failing, near, far and in the beacon tier, within its
  draws and triangles near and far (far <= 40 % of near), its static vertices (base 20k, hero 32k, the far part 6k),
  frame() <= 0.05 ms a device warm (the fastest of six rounds of 100 frames: a shared machine can only add to it); what a
  kind hangs on her joints gone when she is, also when the device breaks round her; no THREE object or typed array made in
  600 frames of all kinds flipping power,
  state and Looks, and the JS heap's new space growing <= 256 bytes a frame in the steady state (measured on the plain
  three, V8 tiering early and in step, in a world whose lightAt allocates as world.js's does: 224 B); the light rule over
  every glow, batch column, lamp and beacon; tiers at each kind's radii with 2 m hysteresis and the fallback LOD step;
  188 devices appearing at once built nearest first, <= 6 a frame, in <= 40 frames, and never two costly merges in one
  frame; one InstancedMesh per material per deck through random adds and removes; every hollow_* effect and junk
  through onFx; sound to the nearest three and two landmarks; picking by the player's own ray at every facing; N-5b on
  the devices of real blueprints of both generators (every holding v1 kind at every facing with the tile g the server
  makes: origin and middle unchanged, its seats equal to g.sc) and the crowd through the real hub (the stand-in of every
  slot drawn at the server's body frame, with the tile of today (no g) and with g; in a device broken or growing back,
  drawn while her slot is occupied and no longer); the KIND v2 contract on synthetic kinds (variant, origin alone and in a
  batch's row, atOf, sig, hx, sound.fn); the Hush Cradle open (audit A3: the canopy only over the head end, the sides
  open) and, with person.js's women of 1.50-1.92 m, the bed under her at rest and while she is laid on it and the
  canopy's rim 0.2 m over her; the Memory Loom with person.js's women put into looms already built, posed by themselves
  and through the game's own path (entities.js between two snapshots, the hub's tile pushes, from either stand cell):
  nothing of it in her head on her way in, settled, let go, or in the next one's put into the same chair. Its layouts come
  from the generators, so it takes ~70-90 s on a loaded machine.
* `test_hollow_devices.py` row: add "the kinds laid on a grid by their footprints, each kind's demo state and seats from
  kindMeta, the LOD check at the kind's own radii".

## docs/factory-design (CLIENT) - amendments for the closer

* **CLIENT 3.1** (the KIND v2 contract), add: `origin: [x, y, z]` - the point of the kind's model (local metres) that
  the tile's `g.ax` names (default [0, 0, 0]: a kind drawn about its origin); `atOf(dev, out, D)` writes the WORLD point
  of the device's middle into `out` (a Vector3; left as is: `at`); `variant(dev)` returns a string ('' for the plain
  geometry) and `parts(q, variant)` receives it; `sig(D, dev, out)` writes `out.breath` / `out.beat` (0..1; left NaN:
  none) for the hub signals; `hx(D, dev, v, s, out, f)` is called by the manager after the kind's frame for each seat,
  `out` the reused object `dev.hx[s]`; `sound.fn` names the SOUNDING entry a kind sounds through.
* **CLIENT 3.12** (picking), add: `pickDevice` takes `{origin, direction}` or player.js's `{origin, dir}`; blocks and people
  do not stop the ray: the caller holds the returned `dist` against its own hits (note 6).
* **CLIENT 6.34** (the 14 kinds), the dynamo's seats: "`[+/-0.9 / 0, -2.92, 0, 0]`" becomes "`[1, -3, 0, 0], [0, -3, 0, 0],
  [-1, -3, 0, 0]`" - the wheel's walk cells in the order both generators lay them (slot 0 at local x +1), at the floor she
  walks on; the old numbers drew the first and the last walker in each other's place (1.8-1.9 m off).
* **CLIENT 11.1 #3**: "`frame()` mean <= 0.05 ms a device over 600 frames" becomes "`frame()` <= 0.05 ms a device in the
  fastest of six rounds of 100 frames": the mean of a wall clock on a machine others use too measures the others (on the
  same frames at a fifth of a core the mean was over the bound in 150 of 170 tries, the fastest round in none).
* **CLIENT 0.4 / 3.8** (builds) **(coordinator)**: "one static-geometry merge a frame when the frame took < 22 ms" is
  kept where a merge costs: a warm-up merge follows a cold build's own merge in the same frame only when that merge took
  under half the 3 ms build budget. Without that allowance 11.1 #7's 188 devices of 47 cold kinds appearing at once need
  at least 47 frames (one merge a frame), not 40; with it they are built in 36 (merges cheap) or 47 (each merge 2.5 ms).
* **CLIENT 11.1 #4** (the heap measure) **(coordinator: deviation 1, unchanged by the repair)**: replace "after 120 warm
  frames" with "after the steady scene has run 900 frames with V8 tiering after 100 calls and compiling in step
  (`--invocation-count-for-turbofan=100 --invocation-count-for-maglev=50 --minimum-invocations-after-ic-update=10
  --no-concurrent-recompilation`: when V8 optimises, not what), measured on the plain three over power and state flips,
  the measuring's and the harness's own allocation taken out". The verifier's numbers for the record: the design's
  protocol (120 frames, default V8) 50 554 B/frame (unoptimised code boxing numbers); default V8 settles at 144 B/frame
  after about 65 s of frames; with the Looks flipped in the windows 277 B/frame.

## Notes for the coordinator (seams and flags; not edited: other owners' files)

1. **tether.js (WP-19's) - a content boundary is broken until this is in** **(coordinator: route it)**: the memory
   filaments still hang from a fixed ring (`c.y + 1.62`, radius 0.3 m) and so stand 1.2-3.6 of her head's skin pixels deep
   IN her head (2-6 cm; decisions.md: nothing sharp goes into a head; audit D4). The cure is written and proven:
   `runs/wp18/fix2/tether_filaments.patch` (tether.js `_filaments` + a check in tests/test_hollow_ufo_client.py; applies to
   factory and to factory-next). It hangs them from `hub.devices.haloOf(hold.at)` - `{c, r, up, on}` (world centre, radius in
   metres, the ring's axis, whether the ring is on her) -, each from the ring's place nearest its point on her hair's crown,
   and draws none before the ring has come down onto her. It needs fp/wp18-r2 first (`on`). Measured on its loom: no point of
   any filament in any head of 1.50-1.92 m, put in, settled or let go (0.19-0.34 of a pixel clear); the new check is red on
   today's tether.js and with each of the four guards taken out.
2. **Cradle wording elsewhere** (an open cradle, no chrysalis, no membrane round her; audits A3, A8). dev_basic.py is
   clean since WP-13; what is left, on factory and on factory-next: `sentient/hollow/dev_cradle.py:1` ("a grey-green membrane
   chrysalis hanging on fleshy cords", "fed through the membrane", "the membrane keeps her warm") and `:27` ("The free action
   is "Cut her down"" - it is not any more); `web/js/hollow/devpanel.js:37` DESC ("A chrysalis that sedates and mends." - the
   player reads this one); comments in `web/js/textures.js` (the cradle's icon) and `web/js/hollow/poses.js:366` ("curled on
   her side in the chrysalis"); docs/hollow.md (above).
3. **tools/hollow_devices_gallery.mjs** is stale for v2: hardcoded ST/VIEW/DETAIL and stock poses (the cradle's "curl"
   stand-in rotates her 90 degrees by hand). It should read `kindMeta(k).demo.st / view / detail / cam`, list only
   `kindMeta(k).v1` kinds (or all, stubs included) and pose occupants with `hold` and `holdPlace` as entities.js does,
   as WP-18's scratch copy does (`out/wp18/tools/gallery18.mjs`).
4. **WP-10b (biomech.js)**: `flexTubes().set` allocates every call; devices.js lays flex tubes with its own
   allocation-free setter on biomech's geometry (class Flex). A scalar `set` in biomech would let the hub go back to
   it. `setHex` makes three substrings a call. bmat's `stepLamp` takes the lamp's place and strength as numbers (the hub
   steps lit lamps itself, `_lampStep`, the same steps).
5. **WP-25 (decks)**: the hook is `D.decks = { update(cam), visible(dev) -> bool, deckOf(dev) -> int, wellOf(dev),
   deckSeen(deck) -> bool }` - `deckSeen` decides whether a deck's batches draw (`_batchSeen`; absent: every deck is
   seen); a device's batch key includes its deck.
6. **Picking (CLIENT 3.12)**: `DeviceVisuals.pickDevice(ray, max = 7)` returns `{pos, kind, dist}` (the anchor of the
   nearest built device whose pick boxes the ray meets, and how far along it) or null. The ray may be three's
   `{origin, direction}` or player.js's own `{origin, dir}` (the first repair's note told player.js to hand over its `ray`,
   which has no `direction`: that never found anything). (a) The hub's half (`Hollow.pickDevice`, web/js/hollow/index.js) is
   on factory-next (WP-25). (b) player.js's half is on fp/wp30 (09b14b2), and agrees with this side. Blocks and people do
   not stop the ray, so the caller must: ask only when no person is under the crosshair (`!this.targetEnt`) and the block
   there is not one that answers the use key, and take the device only when it is not behind that block (`!hit ||
   pk.dist <= hit.t + 0.5`); then send `use_block` for `pk.pos` (the server's 7 m check runs from the anchor). Until fp/wp30
   is in, the big, high and hanging devices open their panel only from their anchor block.
7. **WP-19 (stand-ins)**: `D.standins = { device(D, dev, f), hide(D, dev), flush(D) }` is called per built device, on
   hide and once a frame; `kindDef(kind)` gives the live KIND entry (seats, pose, standin modes); `dev.hx[s]` is now
   filled by the manager calling `KIND.hx` after the frame (the hub's `holdExtras` already reads it). Since the post-merge
   fix it is called for a broken device and one growing back too (at the device's cadence): before, the figures of women
   already gone went on hanging in a broken machine until it was hidden. The comment over `Crowd.device` in standins.js ("a
   device the manager skips (its cadence; broken or growing, frozen) keeps its figures as they were") now holds only for
   the cadence.
8. **WP-19 (poses.js holdGroup, the cradle's tip)**: while a woman is laid into the cradle, holdGroup tips her from
   upright onto her side over about a second; her curled body then sweeps up to 3.3 cm lower than it rests (person.js's
   1.92 m woman; 1.5-2.2 cm for 1.50-1.67 m). devices.js lets the cradle's pad give 4.5 cm while her turn passes 45-95 %
   of the lie and follows her turn only once she is nearly down. A change to holdGroup's cradle tip (its pivot, its rate,
   the lie angle 1.45) should rerun test_hollow_factory_client's people run (its lie-down and rest checks).
9. **WP-20 (Devices.geometry)**: the v1 dynamo's `g.ax` is the centroid of its walkers (3.8's rule), which devices.js
   now honours through the dynamo's `origin` [0, -3, 0] - no server change needed. Every device package drawing a new
   kind about a point other than the one `ax` names declares it in its KIND entry as `origin`.
10. **WP-31 (the 33 kinds)**: add each kind to its deck's aggregator (`kinds_<deck>.js`: `collect({ key: module })`, a
    module's default export its KIND entry, its `sound` export its SOUNDING entry). In a frame: `pulseStep(dev, hz, f)`
    (hz a constant), `dv.uI += glowStep(want - dv.uI)`, vector components written one by one (`p.x = ...`, also from
    module-level arrays: a number read from an array and handed to a call that is not inlined is boxed), never a number
    handed to three's `set`/`lerp` or a helper that may not be inlined, never map/filter/spread/closures/template strings
    (CLIENT 3.11); the factory test's heap check holds every kind to it. The palate, censer, carillon and lung use
    `variant` and `atOf` as CLIENT 3.1 now has them; the Lung and the Heart give the hub signals by `sig`.
11. **Belts and gullets** (v1 code in devices.js, not in the steady scene the heap check measures): a gullet's frame
    hands numbers to three's `scale.set` and `Math.hypot` per gullet; the belts' light is now read from their chunk.
    Worth a look when the conduits (WP-25) replace the v1 belts.
12. **v1 imagery for the content gate (verifier's note)**: the v1 cocoon (an amber resin shell round her with a face
    opening, standing split open when empty) and the skin vat (a human-shaped husk in a fluid vat) are unchanged v1
    pictures worth a look against audits A3/A4 by the coordinator; WP-18 was routed only the cradle and the halo.
13. **tests/test_hollow_standins.py**: the check on `kindDef` this note asked for is in factory. Nothing to do.
14. **The wheel's fallback place on the server** (`sentient/hollow/dev_basic.py:134`, Dynamo.body_at when a device has no
    `walk` cells): `off = (-0.9, 0.0, 0.9)[slot % 3]` runs the other way than both generators lay the walk cells (slot 0 at
    the device's local x +1, slot 2 at -1) and at 0.9 m, not a cell. Every blueprint's wheel has its cells, so no wheel of
    a hive uses it; a hand-built one (the gallery's, a test's) stands its first and last walker in each other's place.
    `(1.0, 0.0, -1.0)` agrees with the blueprints, the tile's `g.sc` and `KIND.dynamo.seats`.
15. **entities.js slides her through the furniture**: between two snapshots a woman put in a device, or let go, is drawn in a
    straight line from where she stood to her place. From the stand cell (1 m) nothing of the Memory Loom is in her way; put
    in straight from another device 2-3 m off, her head passes through the loom's outer bone fingers for one frame, and let
    go while slung over a berth's edge for three (static bone beside the chair: unchanged by this fix, and the same for every
    chair with sides). The cure is a path that ends in front of the device; entities.js is WP-19's.
16. **fp/clip changes KIND.memory too** (its dd28af6: hair up to 6.36 px and 2.07 m, the fingers and the thumb opened, the
    ring's arms arched): merging it with this branch conflicts in that kind only. How the two go together, and the proof of it,
    is in `runs/wp18/fix2/memory_with_clip.patch` and the report's section "Post-merge fix".
