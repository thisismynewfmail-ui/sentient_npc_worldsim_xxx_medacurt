
---------------------------------------------------------------------------------------------------------------------

## 3. The rendering architecture (`DeviceVisuals` v2, `devices.js`)

### 3.1 The KIND v2 contract

Today's fields stay (`at, low, ownGlow, parts(), build(D, dev, v), frame(D, dev, v, f)`); all new ones are optional, so the
14 existing kinds keep working untouched and gain each feature by adding a line.

```js
KIND.<kind> = {
  at, low, ownGlow, parts(q), build(D, dev, v), frame(D, dev, v, f),        // as today (parts gets the quality q, 1 or 0.45)
  tier: 'hero' | 'standard' | 'row' | 'fixture',                            // its budget class (0.4)
  lod: { build: 64, full: 48, any: 72, free: 80, imp: 0, crowd: 28 },       // per-kind radii in metres (missing keys: its tier's, 3.4)
  far: true,                       // parts(0.45) gives a 'far' part drawn between lod.full and lod.any in place of 'base'
  batch: true,                     // its static 'base' (and 'far') are drawn by the cross-device batch of its deck (3.5)
  beacons: [[x, y, z, size, 'glow' | 'lamp' | <FLUIDS key> | '#rrggbb', src]],   // impostor points (3.6); src(dev) -> 0..1
  atOf(dev, out) {},               // the middle when it depends on tile.g (censer, carillon, lung): default `at`
  variant(dev) { return ''; },     // a geometry variant key: '_kg(kind + ':' + variant)' (sizes, the palate's segment)
  span: 'column' | 'well' | null,  // drawn from other decks when the camera can see into its well (3.7)
  seats: [[x, y, z, yaw], ...],    // slot frames in local metres (yaw relative to the device's facing): stand-ins,
                                   //   the server's body_at agreement test [I-6], the gallery's occupant spots
  slotFrame(D, dev, s, out) {},    // moving slots (carried kinds): out.p (world Vector3), out.yaw, out.u, ... (4.4)
  carried: true,                   // live occupants are placed by slotFrame, not by their snapshot position (4.4)
  pose: 'lung' | ['arbour', 'healer'],   // the hold.k a stand-in in each slot uses (the same as the server's [I-6])
  hx(D, dev, v, s, out) {},        // per-slot client extras for her pose (u, rc, sk, tmp, ...): live and stand-in (4.5)
  standin: { modes: {...}, ... },  // how a stand-in chooses her mode (4.3.5)
  service: { <job>: [style, [x, y, z], prop, reaction] },   // where and how the Hollow work at it (section 7)
  pick: [[x0, y0, z0, x1, y1, z1], ...],   // client-side pick boxes in local metres for overhead or huge devices (3.12)
  sound: { r: 18, fn: 'lung' },    // its sounding radius and SOUNDING entry (section 8)
  demo: { st: {...}, st2: {...}, occ: 1..n, g: {...} },   // the shown states tests, the gallery and the tour use
  reads: ['k', 'tq', ...],         // every tile.st key its frame reads (the registry-sync test, 11.1 #1)
  view: [up, dist, el, az, az2], detail: [x, y, z, dist, az, el], cam: [back, up, pitch],   // gallery and tour cameras
  budget: { draws: 9, drawsFar: 3, tris: 14000 },           // asserted by tests (11.1)
};
```

`kinds_*.js` export `{KIND: {...}, SOUND: {...}}`; `devices.js` does `Object.assign(KIND, FOLD.KIND, WORKS.KIND,
ENGINE.KIND, EVERY.KIND)` and `Object.assign(SOUNDING, ...)` before `DEVICE_KINDS = Object.keys(KIND)`; `SOUNDING` moves
above the kinds (it is a `const` declared after them today, `devices.js:2380`) so kinds files can contribute to it.
`export function kindMeta(kind)` returns `{tier, lod, at, seats, pose, demo, view, detail, cam, budget, carried, span}` for
tests and tools.

### 3.2 The device record v2

`_track` adds to the record (all in the one literal, so no key is ever undefined - pitfall 8 of map_client):
`dist` (to the camera, this frame), `tierN` (0 L0, 1 L1, 2 beacon only, 3 none), `deck` (plan deck id or 0), `well` (well
id or null), `see` (visible this frame by deck culling), `lod` (the kind's merged radii), `bi` ({batch, index} or null),
`slots` (`bySlot`: a fixed array of 16 entity-or-null, rebuilt each frame from `_occ`), `fig` (16 crowd figure handles or
-1), `lk` (parsed looks per slot, from `tile.lk`), `g` (`tile.g` or `{}`), and `sm` keys for every smoothed value any kind
reads (the union, initialised to 0: `rate, lvl, ph2, ang, beat, br, hz, ...`; a kind needing another initialises it in
`build`). `_fromTile` keeps `occ.slice(0, 16)` (today 8: the Shelf Ward holds 10) and copies `lk` and `g`.

### 3.3 One frame (`DeviceVisuals.update`, in this order)

1. `time`, `frameN`, camera; `_shared(cam)`; the hub signals (`sig.breath` 0..1 and `sig.beat` 0..1 from the nearest
   Lung and Heart devices' own phases, `sig.shock` from a `hollow_heart` fx), smoothed.
2. `decks.update(cam)` (3.7): the camera's hive, deck and visible wells.
3. Every 0.5 s `_validate()` (as today, plus re-sampling light for built devices and re-assigning `deck/well` when a plan
   arrived).
4. `_indexOcc()` (as today) and `_indexTend()` (aliens whose snapshot `tend.at` is an anchor: `f.tend`, section 7).
5. Per device: `dist` (one `distanceTo`), `see` (deck culling); far-free timer; the build queue (3.8) collects devices
   wanting visuals.
6. Builds within the budget (3.8).
7. Per built device `_updateDev` (3.4): tier with hysteresis, visibility, power and glow, its batch row, its beacons,
   `bySlot`, then `KIND.frame` at its cadence, then `_standins(dev)` (4.3) for slots with no live figure.
8. `batches.flush()` (one `needsUpdate` per changed attribute), `crowd.flush()`, `impostors.update()` (every 0.25 s),
   `conduits.update(f)`, belts, gullets, sounds and landmarks, the panel's `tick`.

### 3.4 LOD tiers and per-kind radii

| tier | when (distance to `atOf`) | drawn | `frame()` |
|---|---|---|---|
| L0 near | `<= lod.full` | static `base` (own meshes, or its batch row), living parts, attachments to her (`v.att`) | every frame, `f.full = true` |
| L1 far | `lod.full .. lod.any` | static `far` part (if `far`) else `base`, living parts flagged `v.keepFar` (rings, wheels, the gland), no attachments | every 3rd frame (accumulated `dt`), `f.full = false` |
| L2 beacon | `lod.any .. lod.imp` | only its impostor beacons (3.6) | none |
| L3 none | beyond `lod.imp` (or `lod.any` if no `imp`), or `!see` | nothing (visuals freed after 3 s beyond `lod.free`) | none |

Hysteresis: a tier changes only when the distance is past the edge by 2 m (going out) or inside it by 2 m (coming in).
Defaults (by tier class; each kind may override, table 6.0): hero `{build 96, full 60, any 110, free 120, imp 180}`,
standard `{64, 48, 72, 80, 120}`, row `{64, 40, 72, 80, 140}`, fixture `{72, 48, 90, 100, 160}`. The crowd radius
`lod.crowd` (default 28) is where a live occupant of this kind changes from her full model to the crowd (4.3): 14 for the
Shelf Ward (behind grilles), 20 for rows of beds and cells (bellows, somnarium, galvanic, orchard), 28 elsewhere.

### 3.5 Cross-device batches (instancing the static bodies of repeated kinds)

`KindBatch` (one per `(kind:variant, part 'base'|'far', deck)`):

* `meshes`: one `InstancedMesh` per material of the part, its geometry a thin `BufferGeometry` that **shares** the part's
  position/normal/uv/index attributes by reference (no copy) and adds two `InstancedBufferAttribute`s: `iA` (vec4: sky
  light, block light, deck power, glow strength) and `iC` (vec3: glow colour). Materials are the `BATCH` variants (2.3).
* `rows: dev[]` (index -> device), `cap` (16, doubling: on growth the meshes are remade with twice the capacity - the only
  allocation, logged in debug), `count` = rows in use (`mesh.count = count`).
* `add(dev)`: append, write the device's matrix (its anchor transform; computed once, again only if the facing changes) and
  its `iA/iC`; `remove(dev)`: swap the last row into its place (O(1)); `set(dev)`: rewrite its `iA/iC` (the glow strength
  goes through `toward(.., 0.2)` like any glow; the test watches the `iA.w` column).
* A batched device's own `_static` meshes are not built; on entering L0/L1 it is added to the deck's `base` or `far` batch,
  on leaving L1 removed (a device in L2/L3 is in no batch). Batches of a deck the camera cannot see are `visible = false`.
* `frustumCulled = false` (rows surround the camera); cost is bounded by the radii.

Batched kinds: shelfward, vigil, bellows, somnarium, orrery, spinneret, thorn, consoler, throatway (stations), ganglion,
palate (folds) and, among the 14, berth, rest, frame, cocoon, loom, cradle. A hall of 10 frames draws their ribcages in 2
calls instead of 20; a Long Throat's 6 vigils their bases in 2 instead of 12.

### 3.6 Impostor beacons (the far lights of the factory)

`Impostors`: one `THREE.Points` (capacity 1024; attributes `position`, `color`, `size` preallocated; `setDrawRange(0, n)`)
with the `imp` material (a soft disc, additive, fogged, `gl_PointSize = size * uPx / depth`, minimum 1.5 px). Every 0.25 s
it lists the beacons of devices in tier L2 and `see`: for each `[x, y, z, size, col, src]` of `KIND.beacons` the world
point, `size` in metres, the colour (`'glow'` = the device's `cfg.glow`, `'lamp'` = the vigil's light colour, a FLUIDS key
= its `c1`, or a hex), and the intensity `src(dev)` (default `dev.glowK`; a device in L2 has no visuals, so the impostor pass keeps its `pwK` and
`glowK` going from `dev.pw` exactly as `_updateDev` would) moved toward its target by at most 0.2 an update
(a watched glow). One draw call for every far light: down a Long Throat the Vigils recede as a line of green-white lamps,
across the Sanguine Hall the glands glow in rows, the column shows the Heart's arteries from the far landings.

### 3.7 Deck culling (`decks.js`)

Data per v2 hive, from the browser plan [I-1]: `decks[{id, y0, y1}]`, `wells[{id, box, decks}]` (the Vital Column, the
Bell-Well, the Paddock shaft, the Spark spire shaft, the Spine), `portals[{box, a, b}]` (stair runs), `ext`, `surf`.

```
update(cam):                                    (cost: a few comparisons per near hive)
  H = the hive whose ext (grown by 8) contains the camera's x,z; none -> cur = null (nothing is culled)
  if admin overseer camera (game.admin.camOn): cur = null (the F6 cutaway decides instead)
  y = cam.y
  deck = (y >= surf - 2) ? 'surface'
       : the deck with y0 - 1 <= y <= y1 + 1; if the previous deck still has y0 - 2.5 <= y <= y1 + 2.5, keep it
  see = {deck}; wells = {}
  for each portal whose box (grown by 3) contains the camera: see += {a, b}
  for each well: if the camera is inside its box grown by 2, or on a deck the well lists and within 9 m (x,z) of the
    well's box: wells += {id}
visible(dev):  cur == null || dev.deck == 0 (a v1 device) || dev.deck in see || (dev.well && dev.well in wells)
               || (dev.deck == 'surface' && deck != 'surface' && dev.kind in SKYLINE)        (nothing in SKYLINE today)
hides(x, y, z): cur != null && inside H.ext && !(deckOf(y) in see) && !(inside a visible well's box)
```

* Devices: `!visible(dev)` -> group, attachments, its batch rows and beacons hidden, no `frame()`, no sound.
* People (`entities.js` `_step`): `if (hub.hides(pos)) { e.obj.visible = false; return null; }` before animating (the model
  keeps its state; it is animated again when seen). A held woman's crowd figure follows her device's visibility.
* Ropes (`tether.js`), effects (`fx.js`: drawn only if not hidden; heard through decks at -9 dB per deck boundary),
  conduits (per deck groups), the crowd and impostors honour the same predicate.
* The surface: with the camera on the surface every deck is hidden (the factory under the courtyard costs nothing) except
  well devices seen down an open well (the Paddock's grate: the Drover's Ring is in `wells` when the camera stands within
  9 m of the shaft's top).
* A v1 hive has no plan: nothing is culled (today's behaviour). A plan arriving late re-assigns decks at the next
  `_validate`.

### 3.8 The build budget and warm-up

* Queue: `this._bq` (a reused array, `length = 0` each frame) gets every tracked device with `!vis`, `see`,
  `dist <= lod.build`, block present. The nearest are built first by partial selection (find the minimum `dist`, swap-pop;
  repeat), at most `BUILD_N = 6` a frame, stopping once `BUILD_MS = 3` ms have been spent (always at least one).
* A build whose kind's static geometry is not merged yet counts double: it is only taken as the frame's first build.
* Geometry warm-up: kinds (and variants) of devices tracked within `WARM_R = 160` m enter `this._warm` (a Set); each frame
  whose `dt0 < 0.022` merges one pending kind (`_kg`), largest first (by its declared `budget.tris`). A large hive's 33 new
  kinds are merged over about a second of walking toward it, long before the first is within 64 m.
* Programs: compiled asynchronously at hub start (2.7). Canvas textures (glyph strip, panes) and the bio array: made at
  start (`_makeShared`).
* Freeing: as today (3 s beyond `lod.free`), and devices hidden by deck culling for 20 s are freed too (their batch rows go
  with them).

### 3.9 Conduits and the living hall (`conduits.js`, `world.js`)

The halls must look alive: blood, sap, ichor and heat visibly moving through the walls, the nerve trunk sparking with
orders, the breath of the Lung along the ceilings, the Heart's beat felt everywhere. Two layers do it at a few draw calls.

**Conduits.** From the plan's `runs` [I-1] (`{id, type, deck, r, pts}` world polylines laid by LAYOUT along walls, ceilings
and the column), built once per plan into per-deck merged geometry: the sheath (`sweep` with the type's profile, uv in
metres, `aT` in metres from the run's root at the column, `aK` = type index) and the core (a thinner `sweep` drawn with
`vein`). Per deck: <= 3 sheath draws (grouped by material) + 1 core draw + the shafts + 1 capsule instancer + 1 bead
instancer.

| type | sheath | core colour | beads (speed m/s, spacing m, width, contrast) | front | r (default) |
|---|---|---|---|---|---|
| `haem` | `cart` translucent ribbed | #c0102a | 0.6, 3.0, 0.5, 0.35 | the Heart's beat, 2.5 m/s outward | 0.12 |
| `plasma` | `cart` | #ffc860 | 0.5, 2.6, 0.4, 0.3 | - | 0.08 |
| `ichor` | `cart` | #9effc8 | 0.3, 2.2, 0.3, 0.3 | - | 0.07 |
| `sap` | `cart` ribbed | #ff9a1e | 0.8 x stroke, 1.6, 0.6, 0.4 | each Galley stroke, 4 m/s | 0.14 |
| `heat` | `flesh` | #ff5a1a | none (amp 0.15 glow) | the Heart's beat, 2.5 m/s | 0.2 |
| `water` | `cart` | #5ac8ff | 0.4, 2.4, 0.4, 0.25 | - | 0.12 |
| `nerve` | `memb`-like `cart` pale | #e8f4ff | sparks (instanced beads, below) | a relay scream, 12 m/s | 0.5 (the trunk: 1.0) |
| `optic` | `chitin` glossy black | #c8ffd8 | beads at 3 m/s on `hollow_seen`; one every 8 s otherwise | - | 0.05 |
| `trachea` | `cart` ribbed translucent | (none) | capsules (below) | - | 1.0 |
| `speak` | `flesh` thin | #b69cff | 0.5, 3.0, 0.4, 0.3 | each Murmur phrase, 3 m/s | 0.05 |
| `power` | `metal` | #b8ff5a | 0.4, 4.0, 0.3, 0.2 | - | 0.08 |
| `shaft` | `bone` rotating rod | (none) | (rotates with the Endless Stair's drum: one mesh per run, turned in JS) | - | 0.18 |

* The core's per-type parameters come from a uniform array (`uTp[12]` vec4 colour + speed, `uTq[12]` vec4 spacing, width,
  contrast, front); the shader indexes by `aK` (no branching on type).
* **Sparks** (the Ganglion trunk's orders): up to 32 beads per deck in one InstancedMesh; spawned at the dais end of a nerve
  run at a rate of `0.4 + 1.6 * activity` a second (activity = the hive's live Hollow at work on this deck / 4, capped 1),
  each travelling a seeded path along the run tree to a branch end at 6 m/s; a spark arriving at a knot gives its relay a
  `sig` kick (4.5). They are motion, not flashes: a bead 0.3 m, its strength ramped in and out over 0.2 s.
* **Capsules in transit** (Throatways): a `hollow_capsule` fx [I-8] `{id, from, to, dur, cargo, nid}` puts a capsule on the
  path between the two stations along the plan's trachea runs (`stations[].run`, `s`); it moves with an ease-in-out
  velocity profile over `dur` (clamped 4..25 s), drawn as an instanced amber capsule plus an instanced swelling band of
  membrane (the peristaltic bulge) around the tube at its position, the band's ring contracting ahead of it. A captive
  inside: a crowd figure, curled (the `throatway` pose), from `lk` or her app (her live entity is hidden while
  `hold.k === 'throatway'` and the capsule is in transit). Goods: a crate of chitin plates with a green seam.
* **The breath and the beat**: `sig.breath` (the Lung's phase, 0 exhaled .. 1 inhaled, smoothed) multiplies every core's
  strength by `0.9 + 0.1 * breath` and sets the world's `uHiveLive.x`; `sig.beat` fires the haem and heat fronts and sets
  `uHiveLive.y`.

**The living hall (world.js).** The chunk material's shared uniforms gain (for the nearest v2 hive within 220 m):
`uHiveBox` (vec4: x0, z0, x1, z1 of its extent), `uHiveY` (vec2: lowest floor, surface), `uHiveLive` (vec4: breath, beat,
power, on), `uLive` (int[8]: the atlas layers of `hollow_flesh`, `hollow_vein`, `hollow_lamp`, `hollow_conduit`,
`hollow_resin`, `hollow_glass`, `hollow_bars`, -1). In the chunk fragment, inside the box and band only:

* flesh and vein layers: the brighter (vein) texels gain `+ 0.12 * beat` of their own colour; a faint `0.04 * breath` swell;
* lamp layers: emissive texels x `(0.9 + 0.1 * breath)` - the Lung's slow pulse along every ceiling lamp (0.1 Hz, +/-5 %);
* block light inside the box x `(0.35 + 0.65 * smoothstep(0.05, 0.6, power))` - when the hive's power fails its halls go
  dark (the Vigils' pools stay, below);
* nothing moves geometrically (no vertex offsets: neighbouring faces would open seams).

All three are smoothed in JS (`toward 0.02` a frame), so the terrain never changes faster than the light rule allows.

**The Vigils' light.** A Vigil's block keeps a static registry light (10) for the world's lighting; the device adds the
living part: the glass's glow (`lt` 6..14, flicker), a soft additive pool on the floor and the walls round it (two quads,
radius `0.6 + lt * 0.12` m) and the `uLamps` entry (2.5) that lights the devices, the stand-ins and (through `_raise`)
the people near it. The six nearest Vigils to the camera fill `uLamps`; every other Vigil shows its pool and glass only.

### 3.10 Draw-call and triangle budgets: the arithmetic

Per kind the numbers in table 6.0. The halls (a large hive, the camera at eye height in the middle, everything occupied
as the prefill allows; people at 15-20 draws a full model; "crowd" = one draw for every far captive and stand-in):

| hall (large hive) | devices in view | Hollow draws (devices + batches) | people (full models / crowd) | the hive's aliens | conduits, beacons, fx, ropes | total draws | triangles |
|---|---|---|---|---|---|---|---|
| Shelf Wards, one gallery (transport: 8 tiers, 2 censers, carillon, 2 consolers) | 4 tiers + censer + 2 consolers + carillon through the well | 4 x 4 + 3 (batch) + 8 + 2 x 7 + 8 = 49 | 8 within 14 m x 17 = 136 / 1 | 3 x 17 = 51 | 4 + 1 + 2 + 0 | ~ 243 | ~ 0.45 M |
| Sanguine Hall (harvest: 10 frames, 5 orreries) + Mill Gallery doorway | 10 frames, 5 orreries, 2 spinnerets | 10 x 6 + 2 + 5 x 5 + 3 + 2 x 8 = 106 | 10 x 17 = 170 / 1 | 4 x 17 = 68 | 4 + 1 + 1 + 20 (feed tubes) | ~ 371 | ~ 0.65 M |
| Coil Hall (labour: 2 dynamos, 3 galvanic strings) | 2 dynamos, 3 strings | 2 x 7 + 3 x 8 = 38 | 14 x 17 = 238 / 1 | 3 x 17 = 51 | 4 + 1 + 0 + 6 (crowns) | ~ 339 | ~ 0.7 M |
| Vital Column from the deck-2 landing | Heart, Lung above, gut below, 3 relays, spine | 9 + 10 + 3 x 6 + 3 x 7 = 58 | 2 x 17 / 1 | 1 x 17 | 6 + 1 + 0 + 6 (lung hoses in its flex) | ~ 118 | ~ 0.35 M |
| Galley Hall | galley, vigils 2 | 8 + 2 x 4 = 16 | 8 x 17 = 136 / 0 | 2 x 17 | 4 + 1 + 0 + 8 (crowns) | ~ 199 | ~ 0.3 M |

Every hall stays under the 650-draw budget with room for a second gallery seen through a doorway; without the crowd LOD the
Coil Hall would carry 24 full figures (~ 410 people draws) - the crowd is what keeps the people's cost bounded, and deck
culling is what keeps the other two decks' ~ 600 draws off the screen entirely.

### 3.11 No allocation per frame (rules and the scratch the manager owns)

* Scratch on `D`: `_v[0..11]` (Vector3), `_q[0..3]` (Quaternion), `_m[0..3]` (Matrix4), `_col[0..3]` (Color), `_e` (Euler),
  `_bq` (build queue), `_hs` (helper scratches of `_spanM/_ik/_face`), `_f` (the per-frame `f` object, reused: today a new
  literal per frame, `devices.js:1902`), `_near` and `_loud` for sounds (today rebuilt every 0.25 s: reuse a fixed array
  and a reused Set cleared in place).
* Per device: everything `frame()` needs is made in `build()` (dvs, pivots, instanced meshes, flex tubes, per-kind state
  arrays as `Float32Array`s).
* Kinds never call `Array.prototype.map/filter/slice`, spread, `Object.assign`, template strings or closures per frame.
* `holdPose(m, p, s, hold, dt, out)` and `chorePose(...)` fill a caller's `out` (person.js passes `this._ho`, the crowd its
  own); without `out` they allocate as today (backward compatible).
* The crowd (4.3) and the batches write only into preallocated typed arrays.
* Known allocations outside this design (left as they are, noted for the record): `entities.js` builds a new context and
  `Object.assign({}, s, ...)` per animated person per frame; fx.js allocates per effect event.

### 3.12 Picking big, high or hanging devices

Device meshes stay unpickable (as today); the anchor block remains the click target. Every new kind's anchor is on a floor
cell the player can aim at (table 6.0: consoles for the censer and the carillon, the throne or the station for the
column's organs). In addition `KIND.pick` boxes (local AABBs) let a click on the body open the panel: in `player.js`'s
use path, when the block raycast hits nothing interactive within 6 m, `hub.pickDevice(ray, 7)` tests the boxes of built
devices within 12 m (slab test, transformed by the device's yaw) and returns the anchor of the nearest hit; the client then
sends `use_block` for the anchor (the server's 7 m check runs from the anchor as today, so a pick box beyond 7 m of the
anchor still asks the player to step closer).
