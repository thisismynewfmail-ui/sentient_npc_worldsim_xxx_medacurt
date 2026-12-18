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
