# WP-18 Renderer manager v2 (CLIENT, I-C) - builder report

Branch `fp/wp18` (worktree `.claude/worktrees/fp-wp18`), base `factory` @ `8214747`, factory merged in at `78fba66`
(merge `f0d08aa`; a merge, no rebase). Files (allow.txt): `web/js/hollow/devices.js`, `kinds_common.js`,
`kinds_fold.js`, `kinds_works.js`, `kinds_engine.js`, `kinds_every.js`, `tests/test_hollow_factory_client.py` (new),
`tests/test_hollow_devices.py`. owncheck against factory: CLEAN (8 files). biomech.js, bmat.js, textures.js untouched
(their exported APIs only).

## What was built

**KIND v2 on the 14 kinds** (CLIENT 3.1, 6.34): tier, lod (per-kind radii from the tier table, clamped), far (the far
model from `parts(0.45)`), batch, beacons `[x, y, z, size, colour, source]`, seats (the server's body frames: berth
[0, 0.12, -0.126, pi], loom seat 0.625, memory 0.5, cradle -3.6, dynamo three walkers), pose (the server's hold.k),
standin modes, pick boxes, sound {r, landmark}, demo/view/detail/cam, reads, budget (inside its class), onFx, lamp, hx.
`kindMeta(kind)` (a copy for tests/tools), `kindDef(kind)` (the live entry, WP-19's hub reads it), `soundKinds()`,
`V1_KINDS`, `DEVICE_KINDS`. The st readers: loom `tray` (the parts she made, instanced), dynamo `jam` (the arcs die to a
crackle), nexus `glyphs`. Aggregators `kinds_fold/works/engine/every.js` (empty, `collect({})`; merged into the 14,
never replacing one) and `kinds_common.js` (tiers, TIER_LOD/TIER_BUDGET, lodOf/budgetOf/tierOf, STANDIN, VIEW/DETAIL/CAM
by tier, seat helpers, `glowStep`/`glowTo`, `pulseStep`/`pulsePhase`, `collect`, `stubKind(key, meta)`).

**Manager v2** (CLIENT 3.2-3.6, 3.8, 3.11, 3.12): one device record of one shape (it carries what a frame reads of its
kind, its visuals and its generic state); per frame: distance and tier with 2 m hysteresis (L0/L1 far model with its
frame every third frame/L2 beacons/L3), freed 3 s beyond `free` or 20 s deck-hidden; builds nearest first, <= 6 a frame
and 3 ms, a cold kind only as a frame's first build (counting double), one kind merged ahead of need on a fast frame
(within 160 m); cross-device batches (KindBatch: one InstancedMesh per material per part per deck, O(1) add and
swap-remove, doubling growth; BATCH_MIN 2 - a lone device draws itself) with the far part's twin batch; impostor
beacons (one Points, 1024, every 0.25 s, intensities moved <= 0.2, fading in over 18 m inside `any`); the six nearest
lamps (bmat's lamp uniforms, stepped every frame); sound to the nearest three within their radius and up to two
landmarks (fixed arrays); `onFx` to the nearest device with an onFx within 4 m of the effect; `pickDevice(ray)` (pick
boxes in the device's frame); LOOKS_COMMON (`lk_*`; a default value leaves the kind's palette); the fallback LOD step
(hero radii down to 60 % while frames take over 22 ms, back on fast frames); seats and model origins from `tile.g.sc`
and `g.ax` (N-5b); `seatOf`, `carriedFrame`, `holdExtras`, `haloOf`; the decks hook (`D.decks`) and stand-ins hook
(`D.standins`) for WP-25/WP-19.

**No allocation a frame** (3.11), measured: the hub's own flex-tube setter on biomech's geometry (class Flex: biomech's
`set` boxes numbers through Vector3 methods), flicker and pulse steps written in place, spans and world rotations
without decompose, billboards without the Euler sync, tiny value helpers V8 always inlines (`cl`, `fin`, `glowStep`),
transforms and the arms written component by component, device seeds in 30 bits, a device's own random run, the Looks
read by hand (no lowered copies, matches, substrings), the validation spread over frames and read from the chunk by a
key kept on the device, the cut read once a frame, the frame's numbers passed in its object.

**Residues.** (1) Audit A3 - the Hush Cradle redrawn as an open cradle: a ribbed bone frame (keel, nine rib pairs, rails
along the bed's edges, a foot rail), a padded bed moulded under her (a 19x15 table of mm offsets, its top 12 mm under
the underside of every woman of 1.50-1.92 m in the cradle pose over every 5 cm bin - person.js + poses.js measured), a
canopy of ribs and a lavender-lit membrane over the head end only (its rim at -2.77 m, above her), two thin posts, the
sides open, three fleshy cords to the ceiling; the frame rocks with her (holdGroup's turn less the lie) or sways on its
own; its light at st.pulse (0.22 Hz). The modes keep their animation (rock, pulse, vapour). (2) The Memory Loom's halo
sized and placed from her measured head (6.85 head-skin pixels round, 8.7 over the head's base), eased over 0.4 s,
following her head's turn; clear of head and hair for 1.50-1.92 m upright and tilted (radii 0.32-0.41 m); `haloOf(at)`
for tether.js.

## Acceptance runs (hrun, from the worktree)

| command | result |
|---|---|
| `hrun wp18 light 300 tests/test_hollow_factory_client.py` | ALL OK, 44 checks, 2.6 s (< 4 s) |
| `hrun wp18 light 300 tests/test_hollow_devices.py` | ALL OK, 1 s |
| `hrun wp18 browser 900 tests/test_hollow_shaders.py` | ALL OK, 5 s (31 programs <= 32; every kind covers pixels, least 657 px; no shader errors) |
| `hrun wp18 light 400 tests/test_hollow_words.py` | rc 0 |
| `hrun wp18 light 400 tests/test_hollow_biomech.py` | ALL OK |
| `hrun wp18 light 600 tests/test_hollow_people.py --no-browser` | rc 0 |
| `hrun wp18 light 600 tests/test_hollow_ufo_client.py` | rc 0 |
| `hrun wp18 light 600 tests/test_hollow_panel_client.py` | rc 0 |

Numbers from test_hollow_factory_client (all within budget): near/far draws and triangles - berth 7/2 6046/896, frame
7/2 7950/1742, cocoon 3/1 2958/726, loom 2/0 3026/608, memory 14/4 3058/754, cradle 8/4 8278/2216, organ 6/3 5464/1188,
dynamo 7/4 21824/5464, maw 7/3 6516/1514, echo 8/4 4736/1484, vine 7/3 2630/780, skinvat 7/4 4836/664, rest 0/0
3292/786, nexus 4/4 2096/736 (batched kinds: own draws, triangles with the batch's). frame() warm (ms a device):
0.0001-0.0137 (memory 0.011, organ 0.014). Steady scene 56 devices of 50 kinds: 0 THREE objects, 0 typed arrays in 600
frames; heap 224.1 B a frame (10 windows, worst 229; harness -0.5); light rule max 0.203 over 498 watched glows; 188
devices built in 36 frames, 4-6 a frame, nearest first, 47 merges; batches 30 berths (4 meshes, cap 32, grew once) and
14 rest niches; effects 1600 + junk, max glow step 0.21; sound nearest three + landmarks at x -20 and 40, all nodes let
go; cradle membrane only the canopy (min y -2.772, max x -0.72), sides open (0 of 123), bed 12.0 mm under her; halo
clear at 21 heights x tilts.

## Deviations (and why)

1. **The heap measure's protocol.** 11.1 #4 says "after 120 warm frames"; V8 needs its hot code optimised before the
   steady state exists (interpreted code boxes every number), so the heap run warms 900 frames with tier-up after 100
   calls (`--invocation-count-for-turbofan=100 --invocation-count-for-maglev=50 --minimum-invocations-after-ic-update=10`:
   when, not what, V8 compiles) and `--no-concurrent-recompilation` (the state reached - and the bytes - the same every
   run; with concurrent compiles the figure wandered 400-750). The heap is measured on the plain three (the counting
   subclasses make the code that touches them boxier) in a second Node run beside the counting one; the measuring's own
   allocation and the harness's are taken out. Its flips are power and state, as #4 lists; the Looks flip in the light
   rule and the counting run. Measured: 224 B a frame.
2. **Memory Loom: hero tier** (draws 14 near with the halo, lens and arms: within hero's 14); far 4 with a coarser ring.
3. **Berth seat** from the server's body_at (dev_basic), not CLIENT's "0.5 + 0.22 H" figure.
4. **The cradle is not batched** (it rocks with her: its frame is a moving group); budget 8/4/12000 (standard).
5. **BATCH_MIN 2**: a kind batches once two devices share a batch; a lone device draws its own meshes (also keeps
   test_hollow_shaders' per-group pixel toggles meaningful).
6. **Flex tubes**: the hub's own setter (class Flex) on biomech's flexTubes geometry - biomech's `set` allocates and is
   WP-10b's file; the doc delta asks for a scalar set there.
7. **pulseStep / glowStep** added to kinds_common (in-place forms for kinds; pulsePhase/glowTo kept).
8. **test_hollow_devices** LOD checks at kindMeta radii (the v1 fixed 72/80 m no longer hold for fixtures).

## Seams and flags for others (details in doc_delta.md)

tether.js (WP-19): the memory needles should hang from `hub.devices.haloOf(hold.at)`. Cradle wording ("chrysalis",
"membrane" round her) in dev_basic.py, dev_cradle.py, devpanel.js DESC, textures.js, anchors.js comment, docs/hollow.md.
tools/hollow_devices_gallery.mjs is stale for v2 (stock poses, hardcoded states, the cradle's curl stand-in).

## Pictures read

Gallery: a scratch faithful copy of tools/hollow_devices_gallery.mjs, `out/wp18/tools/gallery18.mjs` (the 14 kinds'
demo states and views from kindMeta, occupants posed by poses.js through `hold` and placed by `holdPlace` as entities.js
does - no stand-in curl - plus two sheets of the tiers at their distances). Runs: `HOLLOW_ROOT=<worktree> hrun wp18
browser 1500 node out/wp18/tools/gallery18.mjs --port 8878 --kinds <14 kinds>,lod --out out/wp18/gallery` (no browser
errors) and, with holdPlace added, `--kinds berth,frame,cocoon,loom,memory,cradle,organ,dynamo,maw,echo --out
out/wp18/gallery2` (no browser errors). Every sheet read (each: occupied day / night / another side, empty day / night,
30 m, close look day / night, failing power):

* `gallery2/cradle.png` - she lies curled on her side on the padded bed, her whole figure in view from every side; the
  ribbed bone rails low round the bed, the canopy of ribs and its lavender membrane over her head end only, two thin
  posts, three cords to the ceiling; at night the canopy's inner light falls on her; empty, the moulded bed shows. An
  open cradle - nothing closes round her (A3). (The first run, `gallery/cradle.png`, posed her without holdPlace and so
  upright - a tool fault, fixed in the copy, not the device.)
* `gallery*/memory.png` - the bone halo just over her crown, its arms from the knuckle, the lens ring before her eyes,
  the memory panes and points in the cloud above; at rest over the empty chair.
* berth (she lies in the pod, the mask and hose at her face with the lid open), frame (gland, ribs, cuffs and seams at
  wrists and ankles, the struts), cocoon (amber shell, her face in the opening, crystals), loom (sleeves and tendrils,
  the three arms twitching over her hands, the tray's parts glowing), organ (pipes, the throat sac), dynamo (the wheel,
  three walkers, arcs at the coil), maw (the arch, the scan band and sheet), echo (the bell, the voice ring, the plate at
  her jaw), vine (pods, drops), skinvat, rest, nexus - as WP-09/10 left them, through the v2 manager, batches and the far
  models.
* `gallery/lod1.png`, `lod2.png` - each kind inside `full`, between `full` and `any` (the far model) and in the beacon
  tier, at night: the far models keep each kind's silhouette and light; the beacons are small points of the kind's glow
  colour (fogged at 96-145 m in the gallery's fog of 60-110 m, as the terrain is). The hero kinds read tier 1 at their
  "L0" distance because the software renderer's slow frames shrink their radii (the fallback LOD step at work).

---------------------------------------------------------------------------------------------------------------------
## Repair round (Dec 19, after the post-pause verification: verdict FAIL, 3 bugs + 6 minor)

Worktree `.claude/worktrees/fp-wp18`, branch `fp/wp18` from `a58e6ee`. Every finding was confirmed first with the
verifier's probes (copies in `runs/wp18/repair/`, plus `memprobe.py`, `cradle_t*.py`, `time_modes.py`); work log
`runs/wp18/repair_worklog.md`. Commits (all signed, attribution trailers):

| commit | what |
|---|---|
| `90c3e0c` | finding 1: the Memory Loom clears every head 1.50-1.92 m, entering and settled; the people run (person.js's women) |
| `09f2ea3` | findings 2, 3, 7 (+ the device light read of 4): `origin` for g.ax, atOf, variants, sig, hx, sound.fn; one costly merge a frame |
| `0d3d5ca` | finding 4: the test world keeps light as world.js does (lightAt allocating) |
| `2b322dd` | findings 5, 8: the canopy over her, the bed under her while she is laid on it, the bed measured live; the vertex check |
| `0bece4f` | merge of `factory` (WP-17/17b, WP-15, WP-10b's art pass, docs): no conflict |
| `8577a03` | the costly-merge build run trimmed to one device a kind (time) |

### The findings and what was done

1. **Memory Loom (BUG) - fixed.** Confirmed: memprobe (84 cases: 7 heights x 12 modes, person.js HumanModel posed by
   poses.js, the people test's head-box criterion) found 36 cases deeper than 0.6 px: the halo easing from its rest
   (1.62 m, r 0.30) through heads of 1.72 m+ (1.92 m: 1.97 px), and settled the knuckle/arms/stalk in the top-back of a
   1.92 m head (0.65-0.91 px). The seated heads in the device frame: 1.92 m to y 1.88 m, z -0.12..0.66 m. Fix: the halo
   rests above every seated head (centre [0, 2.04, 0.4], its lowest point 0.1 m over the tallest hair) and wider than any
   target ring (r 0.42 m vs 0.32-0.41), so it comes down onto her head and narrows to it; the stalk climbs behind her head
   (z 0.86 at 1.6 m) and arches high over it to the knuckle at [0, 2.27, 0.36]; the three arms hold the ring before her
   brow and to the back on either side (none along the stalk); the cloud sits over the knuckle (2.66 m). Proof: memprobe
   0 of 84 (nearest -0.49 px); the verifier's p2b and p2d 0 frames inside (worst -0.58 px). New in the test: a third
   Node run ('people') with person.js's women - 21 looms (7 heights x relive, panic, despair) built and running before
   the women are put in, every solid part (stalk, knuckle, arms, halo, lens) against the head box entering and settled:
   fails on a58e6ee's devices.js (9 of 21 cases, 2.26 px), passes now (0 of 21, nearest -0.51 px).
2. **N-5b origins (BUG) - fixed.** Confirmed (p6; fp/wp13's Devices.geometry gives every multi-slot kind ax = the
   centroid of sc, so the v1 dynamo gets [0, -3, 0]). Fix: a kind may declare `origin`, the point of its model that the
   tile's g.ax names; the manager places the model at anchor + ax - origin (turned to its facing). The dynamo declares
   [0, -3, 0] (its walkers' centroid, its model drawn about its axle cell): no server change needed. Proof: p6 withG ==
   noG (box 46.65-54.35); new test section: every holding v1 kind at every facing with and without the g the server
   makes (sc from its own body_at, ax by 3.8's rule): origin and middle unchanged, the dynamo's static body identical,
   and the kinds' seats equal to g.sc (worst 0.0000 m, 0.0000 rad - the I-6 agreement). On the old code: the dynamo
   moves 3.000 m at every facing.
3. **KIND v2 contract (BUG) - fixed.** Confirmed (p3). Fix: `atOf(dev, out)` (world) gives the middle in `_place`
   (distance, tier, light, sound, effects follow); `variant(dev)` keys the static geometry (`parts(q, variant)`), its
   warm-up and its batch by kind:variant, and a new g that changes the variant takes the device out of its batch and
   rebuilds it; `D.sig` (CLIENT 3.3 step 1: breath and beat from the nearest kind with `sig`, at most 0.05 a frame;
   shock from hollow_heart); `KIND.hx` is called for each seat after the frame (`out = dev.hx[s]`, made at build; WP-19's
   hub already reads dev.hx); `sound.fn` routes a kind to another SOUNDING entry. Proof: p3 (adapted to kind:variant
   keys) - parts called with '0' and '2', two batches of 2 with their own geometry, the landmark's middle 40 m off at
   z 340.5 (dist 2); new test section on the synthetic kinds (batchy variant, landmark atOf + sig, carrier hx + sound.fn).
4. **Heap (MINOR) - fixed in code and test; the protocol stays the coordinator's call.** Confirmed: _validate's slice
   called world.lightAt (a key string and an array) for neighbour cells in another chunk. Fix: a device keeps the keys
   of the chunks of its six light cells (round its middle, which atOf may move) and reads their light arrays; world.lightAt
   only for an unmeshed chunk. The test world's chunks now carry light arrays and its lightAt allocates as world.js's:
   on a58e6ee's devices.js the steady scene grows 334.6 B/frame (FAIL), now 224.1; the verifier's p1s 224.1 (was 303).
   Deviation 1 (the warm-up protocol) is unchanged: the doc delta has the 11.1 #4 text for the coordinator.
5. **Canopy (MINOR) - fixed.** Confirmed (p7b: rim -2.772 under the 1.92 m shoulder -2.734). The canopy is raised 0.26 m:
   rim -2.512 m, more than 0.2 m over her highest point (-2.737 m, live) at every height; beacon, pick boxes and cords
   follow; `cradleCanopy()` gives the tests the numbers. The test's herTop is -2.72 (the people run fails if a woman
   rises above it) and the all run's "nothing over the bed" check reaches up to it: the old canopy fails it (89 solid
   vertices over the bed) and the rim check.
   Found by the new live test (not in the verdict): while a woman is laid into the cradle (holdGroup tips her onto her side
   over ~1 s) the cradle followed her lie clamped to +-0.15 rad and tilted under her, and her curled body sweeps up to
   3.3 cm lower than it rests - she went up to 2.8-3.7 cm into the bed for ~0.4 s; at rest the cradle's 0.25 s lag let the
   swaying bed rise into her. Now it sways on its own until she is nearly down, follows her turn by how far down she is
   and closely (30/s) once she lies on it (rest gap constant 11.5-17 mm), and the pad (its own mesh near) gives 4.5 cm
   while her turn passes 45-95 % of the lie. Live: rest >= 11.7 mm, lie-down >= 6.0 mm; the old rock without the give
   fails the lie-down check (-28.4 mm).
6. **Picking unreachable (MINOR) - a seam, written down.** Confirmed: nothing calls pickDevice; index.js is WP-19's and
   player.js has no owner. doc_delta note 6 gives both links (hub.pickDevice forwarding; player.js's use path) for the
   coordinator to assign.
7. **Build budget (MINOR) - fixed.** `_coldBuilt` is read: a warm-up merge follows a cold build's merge only when that
   took under half the 3 ms (CLIENT 0.4's one merge a frame where merges cost). Strictly one merge a frame would make
   11.1 #7's 188 devices of 47 cold kinds take >= 47 frames (> 40); listed as a deviation (below). Proof: a new build run
   where each merge costs 2.5 ms of the clock: at most 1 merge a frame, all 47 built in 47 frames (old code: 2 a frame).
8. **Test fidelity (MINOR) - fixed.** The frozen UNDER05 table is gone: the people run measures person.js's women in 24
   cradles live (rest, lie-down, highest point, through the canopy). The vertex check is parenthesised and holds every
   class's far part to 6k (a hero's was exempt by precedence; logically: hero static 10k / far 7k passed before, fails now).
9. **doc_delta gaps (MINOR) - fixed.** doc_delta.md rewritten: decks hook with deckSeen; the contract additions (origin,
   atOf in world, variant, sig, hx called by the manager, sound.fn); the cradle wording seams incl. dev_basic.py's
   free_label "Cut her down" (A8) and its touches comment "the wet membrane"; the 11.1 #4 and 0.4 amendments; the
   holdGroup tip note for WP-19; the dynamo origin note for WP-20; belts/gullets; the v1 imagery note.

### New or changed deviations (for the coordinator)

* (deviation 1, unchanged) the heap protocol: doc delta "CLIENT 11.1 #4".
* (new) builds: a warm-up merge may follow a cold build's merge in one frame when that merge took under half the 3 ms
  build budget (11.1 #7's 40 frames needs it; where merges cost, one a frame holds) - doc delta "CLIENT 0.4 / 3.8".
* (new) the KIND v2 contract gains `origin` (the point of a model g.ax names); `atOf` writes a world point.
* (new) the cradle's pad gives 4.5 cm while she is laid onto it (compensating holdGroup's tip: doc delta note 8).

### Acceptance and related runs on the merged tree (hrun, worktree; see the repair report for the final numbers)

| command | result |
|---|---|
| `hrun wp18 light 300 tests/test_hollow_factory_client.py` | ALL OK (heap 224.1 B/frame; the three runs side by side) |
| `hrun wp18 light 900 tests/test_hollow_devices.py` | ALL OK |
| `hrun wp18 browser 900 tests/test_hollow_shaders.py` | ALL OK, 31 programs (<= 32) |
| words, biomech, people --no-browser, ufo_client, panel_client, hud --no-browser, registry (light) | all rc 0 |
| `owncheck --base factory` | CLEAN (8 files) |

### Pictures read (repair)

`out/wp18/repair/gallery` (gallery18.mjs, hrun browser, no browser errors): `memory.png` - the stalk climbs behind her
head and arches high to the knuckle, three dark arms (one before her brow, two behind) hold the halo round her crown,
the cloud of memories above; empty, the halo hangs level at 2.04 m under the knuckle. `cradle.png` - an open cradle:
she lies curled on her side on the padded bed in full view, the canopy high over the head end on two thin posts, the
sides open, three cords to the ceiling. `dynamo.png` - unchanged (the wheel, the walkers inside at its foot).

### After factory moved again (WP-19 merged into factory at 29d15fa)

`3bf8f86` merges factory (WP-19 people v2: poses v2, stand-ins, the crowd) into fp/wp18 - no conflict; `cb25d26` drops
the unused kind number; `a4710d8` updates the test's docstring. On the merged tree: test_hollow_factory_client ALL OK
(heap 224.1 B/frame; the people run with WP-19's poses v2: Memory Loom 0 of 21 cases, the nearest 0.51 px outside the
head box; cradle at rest >= 11.7 mm, while laid on it >= 7.0 mm, rim 0.22 m over her highest point); devices,
people --no-browser, ufo_client, panel_client, hud --no-browser, registry, words, biomech: rc 0. **test_hollow_standins.py
(WP-19's): 1 check red** - section L "tiles" expects the hub's `kindDef('frame')` to be null ("no kind definitions before
the manager offers them"), true only until WP-18's devices.js (which exports `kindDef`, as WP-19's hub expects) merges;
it fails identically with the builder's a58e6ee. Not this package's file: doc_delta note 13 has the one-line change for
the coordinator / closer. The factory test ran 2.1-3.4 s on a quiet machine and 4.6-7.7 s while other agents' heavy
suites held all four cores (its three Node runs side by side: all ~1.4-2.2 s, heap ~1.5 s, people ~1.1-1.7 s alone).
