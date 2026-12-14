# Client architecture: the factory's 33 kinds in the browser (biomechanical models, people, chores, fx, panel v2, tooling)

Designer: CLIENT. Binding inputs: `design/decisions.md` (the owner's request, the seven content boundaries, the decisions and
the amendments - the Lavage is entirely dry), `design/selection.md` / `selection.json` (the 33 kinds, decks, halls,
concepts, reworks), `architecture_brief.md`, `map_client.md`, `map_tests.md`, `map_layout.md`, `map_minds.md`. Repository
read at `6405742` plus the wave-0 branch `hollow-factory` (`git log 6405742..hollow-factory`: the `hdev` tile reaches the
browser in chunk payloads, block edits and on join; the verb guard with safety classes and an occupant's `failing`; the
panel re-asks after a reconnect (`hub.rejoin`); person.js has a generic `anim: 'work'`; the crown throb is seeded).
Every `file:line` below is at `6405742` unless marked `(wave 0)`.

Everything here is a design for implementers: data shapes, formulas, numbers, file plans and tests. Numbers are binding
unless marked "tune"; where another designer owns the server side, the interface this client needs is stated exactly in
section 0.3 and each item is flagged `[I-n]` where it is used.

```
CONTENTS
0  Scope, ownership, interfaces assumed, invariants, budgets in one table, file plan
1  The biomechanical part library (biomech.js)
2  Materials, textures and shaders (bmat.js, textures.js bio layers)
3  The rendering architecture (DeviceVisuals v2): the KIND v2 contract, frame order, LOD tiers, batches, impostors,
   deck culling, the build budget, conduits and the living hall, budgets with hall arithmetic, no allocation, picking
4  People: tile-borne looks, the crowd renderer (stand-ins and far captives), carried holds, hold extras and kicks
5  Poses: helpers and every new hold kind, joint by joint (poses.js)
6  The 33 kinds, model by model (and the 14 existing kinds' upgrades)
7  The Hollow at work: chore animations per kind (chores.js, person.js)
8  Effects and sound per kind (fx.js, audio.js, SOUNDING, landmarks)
9  The panel v2 client renderer (devpanel.js, widgets.js)
10 Visual verification tooling (the devices gallery, the people gallery, the tour) and how shots are reviewed
11 Tests (Node registry/geometry/no-allocation/budgets; Playwright shader compile per kind; poses; panel)
12 Order of work, risks, appendices
```

---------------------------------------------------------------------------------------------------------------------

## 0. Scope, ownership, interfaces, invariants

### 0.1 What this design owns

The browser side of the factory: everything under `web/js/hollow/` plus the client changes it needs in `web/js/person.js`
(chore poses, tool props), `web/js/entities.js` (carried holds, hold extras, deck/crowd hiding), `web/js/world.js` (the
living-hall uniforms), `web/js/textures.js` (the bio texture layers and the glyph alphabet), `web/js/audio.js` (new sound
helpers), `web/css/style.css` (nothing: the panel injects its own CSS), the tools `tools/hollow_devices_gallery.mjs`,
`tools/hollow_people_gallery.mjs`, `tools/hollow_tour.mjs`, and the browser-side tests. It specifies three small server
outputs the client cannot do without (tile looks `lk`, the alien's `tend`, the browser plan message) as interfaces; their
owners implement them.

It does not design: the generator, halls or siting (LAYOUT), any server rate, stock or the KindSpec registry (ECONOMY &
MINDS), the panel's widget content, verbs, safety classes or `clean_cfg` (CONTROLS). Where this document names a verb or a
job it is only to bind a picture or an animation to it; the owner's name wins and the client's mapping table follows.

### 0.2 Invariants (every section keeps these; tests in section 11 enforce them)

1. **Content.** Nothing sexual or reproductive in any client string (DESC, MODE_WORDS, labels, widget text, glyph
   translations, comments shown to the player), shape or motion. Captives are always clothed: a stand-in's torso, waist and
   hips are always drawn in garment colours, never skin; no garment is ever drawn wet, damp, clinging or with a sheen (the
   Lavage is dry: a warm, dry vapour that never touches her surface in the picture). Attachments only at head, face (masks
   over nose and mouth, a cup at the lips), throat, scalp, temples, shoulder tops, upper arms (outer side, over the
   sleeve), inner elbows and forearms (over the sleeve), wrists, hands, shins, ankles, back; never the chest front, pelvis
   or buttocks. Poses neutral: legs together (|hipZ| <= 0.08), arms at the sides, crossed, forward or raised in front to a
   bar or a rail; never spread, bent over or kneeling-presented. No gore: blood is only ever inside glass, tubes, flasks
   and membranes; nothing spatters, drips from a person or pools on a floor (an ichor tank punctured drains into a grate).
2. **Light rule.** Every glow strength changes by at most 0.2 a frame (`toward(cur, want, 0.2)`); pulses are swells of at
   most +/-22 % at <= 2 Hz (`DP.pulseWave`); a faltering light uses `DP.flickerAt`; travelling lights are small soft beads
   (<= 0.4 m) passing any point at <= 2 a second, and a large lit surface never changes faster than the pulse rule; no flash
   (the Spark Gallery's arc ramps up over >= 6 frames and down over >= 1 s). Watched glow uniforms are named `uI`, `uGlowI`
   or `uInner` (the test watches exactly these names and additive instance colours and the batch glow column).
3. **No allocation per frame.** No `new` of any THREE object, typed array, array or object literal inside a per-frame path
   (`update`, `frame`, crowd and batch updates, `holdPose`, `chorePose`, panel `tick`, widget `set`); scratch objects live on
   the manager or the visuals record; growth (a batch doubling, a new crowd block) is the only time anything is made, and
   never in steady state.
4. **Determinism.** Looks are seeded per device and per figure (`seeded`, `hashKey`); `Math.random` only for positions of
   sparks and particles, never for a brightness, a pose phase or a stand-in's mode.
5. **Fail soft.** Every kind's `build`/`frame` runs in its own try/catch (as today); a missing plan, look, tile key or
   sound card degrades to today's behaviour (drawn empty, no deck culling, no conduits, silent); unknown kinds, modes,
   jobs, widget types, fx and look strings are ignored or defaulted, never thrown.
6. **Node-runnable.** New modules live flat in `web/js/hollow/`, are named `[a-z_]+.js` (no digits, no capitals), import
   three as `from 'three'` (single quotes); `poses.js` and the new `chores.js` and `anchors.js` import nothing (the Node
   tests import them raw); canvas textures are null in Node and nothing in `build`/`frame` logic depends on them.

### 0.3 Interfaces this client assumes (owner in brackets; each is cited where used as `[I-n]`)

| # | interface | shape the client reads | owner |
|---|---|---|---|
| I-1 | **browser plan of a v2 hive** | `{t:'hollow', kind:'plan', hive, gen:2, rot, ext:[x0,z0,x1,z1], surf:y, decks:[{id:1..3, y0, y1}], wells:[{id, box:[x0,y0,z0,x1,y1,z1], decks:[..]}], portals:[{id, box:[..6], a, b}], halls:[{id, name, deck, box:[..6]}], runs:[{id, type, deck, r, pts:[[x,y,z],...]}], stations:[{dev, run, s}]}` - world coordinates; `y0` = the deck's floor top (feet), `y1` = its highest ceiling; `type` from the conduit table (3.9); sent on join and when the player first comes within 220 m of the hive; absent for v1 hives | LAYOUT |
| I-2 | **footprints and anchors** | each kind's anchor cell, anchor shape and the cells the browser draws into, exactly as table 6.0 gives them (the blueprint reserves them and keeps the stand cells walkable) | LAYOUT |
| I-3 | **tile geometry params** | `tile.g` (object, set once at founding, never changed) for the few kinds whose shape depends on the hall: censer `{h:[dx,dy,dz]}`, carillon `{c:[dx,dy,dz]}`, lung `{land:dy, R}`, inmost `{win:0..3}`, ignition `{sp:h}`, palate `{chute:0/1, seg:0..2}` - a missing `g` uses the defaults in 6.x | LAYOUT |
| I-4 | **visual state contract** | per kind, the `st` keys, ranges and quantisation steps of table 6.0b, published through the existing `shown()` steps; moving kinds publish a rate and its phase at the push (`a` and `w`, `d` and `v`) and refresh them at least every 20 s while moving | ECONOMY & MINDS |
| I-5 | **tile looks** | `tile.lk = [a look, or null, per slot]` (section 4.1 grammar), written at every put/put_record/transfer, cleared at every release; `tile.occ` carries up to 16 slots | ECONOMY & MINDS (framework) |
| I-6 | **pose per slot** | the snapshot's `hold.k` = `KindSpec.pose_of(slot)` (only the arbour differs per slot: `arbour` / `healer`); `body_at(dev, slot)` returns the seat frames of table 6.0 (tested against `KIND[k].seats` within 0.02 m and 0.02 rad) | ECONOMY & MINDS |
| I-7 | **the Hollow at work** | an alien's snapshot carries `tend: {k: kind, j: job, at: [x,y,z] anchor}` while any device chore runs (and nothing otherwise); `anim` stays `'work'` | ECONOMY & MINDS |
| I-8 | **effects** | `{t:'fx', kind:'hollow_<x>', pos, ...}` for the events of table 8.2 (through `dev_cradle.fx`, 128 m) | ECONOMY & MINDS |
| I-9 | **panel v2** | `hdev_open` v2 with `sig`, `tabs`/`sec`/widgets and `val`, the `hdev_ui` value message and the `arg` on `hdev_act` (section 9.1 states the shape this renderer reads; the CONTROLS document is authoritative and the renderer's `SCHEMA` map adapts names) | CONTROLS |
| I-10 | wave 0 (done) | `client_tile` hdev branch, the join push of device states, the verb guard (`panel_spec` drops undeclared verbs), `occ[i].failing`, `hub.rejoin` | - |

Optional (better pictures, nothing breaks without them): `called: 1` on a hushed captive's snapshot while she walks a
Carillon call (the dazed gait, 4.6) [I-11]; `/api/hollow/plan`, `/api/hollow/activate?nid=` and `hollow_admin` ops `power`
and `hive_found {size, doctrine}` for the tour (section 10) [I-12]; `band: 1` on a banded captive's snapshot (the chitin
bracelet over her sleeve, 6.1) [I-13].

### 0.4 Budgets in one table (tests and the gallery report check them; arithmetic in 3.10)

| what | budget |
|---|---|
| a kind, near (L0, occupied, its attachments) | hero <= 14 draws / 30k triangles; standard <= 9 / 14k; row kind <= 7 / 8k; fixture <= 10 / 14k |
| a kind, far (L1, 48-72 m or its own radii) | <= 4 draws (<= 2 when batched) / <= 40 % of its L0 triangles |
| a kind's static vertices (merged `base`) | <= 20k (hero 32k); its `far` part <= 6k |
| a kind's `frame()` in Node | <= 0.05 ms per device per frame (measured mean over 600 frames, all kinds) |
| the busiest hall in view (large hive) | <= 650 Hollow draw calls (devices, people of the hive, stand-ins, conduits, impostors, fx, ropes), <= 1.2 M triangles, Hollow JS <= 2.5 ms a frame |
| building | <= 3 ms a frame of device builds (at least one), <= 6 builds a frame, one static-geometry merge a frame when the frame took < 22 ms; programs compiled asynchronously at start |
| allocation | 0 THREE objects and 0 typed arrays a frame in steady state; <= 256 bytes a frame of JS heap for `DeviceVisuals.update` with 47 kinds built (measured, 11.4) |
| shader programs | <= 32 distinct programs for every Hollow device material and variant |
| sound | the 3 nearest sounding devices within their radius + at most 2 landmark graphs (the Heart, the Lung) |
| crowd | <= 256 figures (4096 box instances) in one draw call |
| impostor beacons | <= 1024 points in one draw call |

### 0.5 File plan

New modules (all in `web/js/hollow/`, flat, `[a-z_]+.js`):

| file | lines (est.) | content |
|---|---|---|
| `biomech.js` | 900 | the geometry kit moved out of devices.js (`xf, uvm, box, cyl, sph, torus, lathe, tube, merge, pair, ell, seeded, hashKey, setHex, rawCol, hexCol, toward, c01, num`) plus the part library of section 1 and `mergeX` (custom attributes) |
| `bmat.js` | 700 | every device shader (moved `GL_COMMON`, `VERT`, `LIT_FRAG`... plus the new ones of section 2), `makeMaterials(U, bioTex)` returning `S.m`, the FLUIDS and CONDUIT palettes, `APPLY` |
| `anchors.js` | 160 | import-free constants shared by devices.js, tether.js, chores.js, the panel and the tests: per-kind sockets (`GLAND_C`, `HALO_C`, crown sockets, lung hose ports), the seat table `SEATS` reference, the 12-glyph alphabet (`GLYPHS`: stroke lists in a 0..1 box), `lockGlyphs(key, n)` |
| `kinds_fold.js` | 1500 | the 12 deck-1 kinds (`KIND` entries with their `service` tables, `SOUND` entries) |
| `kinds_works.js` | 1300 | the 10 deck-2 kinds |
| `kinds_engine.js` | 1100 | the 8 deck-3 kinds |
| `kinds_every.js` | 600 | throatway, vigil, ganglion |
| `standins.js` | 650 | looks (`parseLook`, `lookOfApp`), the crowd renderer, the stand-in FK, mode choice |
| `decks.js` | 260 | plans, deck culling, wells, portals, `visibleAt` |
| `conduits.js` | 520 | the hall veins from plan runs, the breath and the beat, capsules in transit, sparks and beads, line shafts |
| `chores.js` | 330 | import-free: chore styles, `chorePose(m, p, s, tend, ctx, out)`, `CHORE_STYLES`, prop names |
| `widgets.js` | 1100 | the panel v2 widgets (section 9) |

Changed: `devices.js` (the manager v2: LOD tiers, batches, impostors, build queue, crowd hookup, carried holds, onFx; the 14
kinds stay here, ~2400 -> ~2600 lines after the kit moves out), `devpanel.js` (rewritten as the v2 shell, ~700),
`poses.js` (+ ~900: helpers, 31 new cases, `holdLying(hold)` by mode, `holdGroup` recline/tilt/offset cases, `holdSpeed`
cases, `HOLD_KINDS`, an optional `out` argument), `tether.js` (crown sockets for the stair and the galley from
`anchors.js`), `fx.js` (+ new `hollow_*` kinds), `index.js` (the plan message, `visibleAt`, `kick`, `holdExtras`,
`carriedFrame`, `serviceTarget`), `entities.js` (+ ~60: carried placement, composed hold, deck and crowd hiding, `kick`),
`person.js` (+ ~120: `s.tend` -> `chorePose`, tool props), `world.js` (+ ~40: the living-hall uniforms), `textures.js`
(+ ~260: `bioLayers()`, the glyph and face painters), `audio.js` (+ ~200: 16 helpers).

Imports (no cycles): `devices.js` <- `biomech.js`, `bmat.js`, `anchors.js`, `poses.js`, `standins.js`, `decks.js`,
`conduits.js`, `kinds_*.js`; `kinds_*.js` <- `biomech.js`, `bmat.js` (palettes only), `anchors.js`, `display_pose.js`;
`standins.js` <- `poses.js`, `biomech.js`; `person.js` <- `chores.js`; `bmat.js` <- `../textures.js` (bio layers only).

---------------------------------------------------------------------------------------------------------------------

## 1. The biomechanical part library (`web/js/hollow/biomech.js`)

One kit, used by all 47 kinds, so the 33 new models share a vocabulary (and the GPU shares programs and textures). Every
generator is pure (no THREE scene objects, no randomness but `seeded(seed)`), returns one `THREE.BufferGeometry` (or a
small object of them for parts that move separately), in **metres**, in the kind's local frame (origin the anchor cell's
floor centre, `-z` the facing, `+x` its right), with **uv in metres** (the lit shaders draw ribs at `uRib` per metre
along `v`) and, where an animated shader needs them, four optional float attributes:

| attribute | meaning | used by |
|---|---|---|
| `aT` | the parameter along the part's main axis, 0..1 (or metres where noted: conduits) | peristalsis, travelling light, fill level, growth reveal, breathing waves |
| `aW` | the weight of the vertex in a deformation (1 on a free membrane, 0 at a seam, a pinch or a root) | `BREATHE`, `PERI` |
| `aR` | the signed position across a tube's section (-1 inner .. +1 outer) or the radial fraction of a sac | fluid separation bands, rims |
| `aK` | an integer-valued key (rib index, vertebra index, run id, conduit type) | per-rib phase, per-run params |

Every generator takes `o.q` (quality, 1 near; the `far` part calls it with 0.45): radial and segment counts are
`max(min, round(n * q))`. `mergeX(list)` replaces `merge` for every part that carries any custom attribute: it merges
position, normal, uv and each of `aT aW aR aK` present in any input (0 where an input lacks it), 16-bit indices under
65 536 vertices, disposes the inputs, computes the bounding sphere. A part with no custom attribute keeps today's `merge`
(the lit shader's non-animated program does not declare them).

### 1.1 The sweep (the one primitive under most parts)

`sweep(path, r, o) -> BufferGeometry`

* `path`: array of `[x,y,z]` (>= 2), smoothed by `CatmullRomCurve3(pts, o.closed, 'centripetal')`.
* `r`: a number, or `(t) => radius` with `t` in 0..1 along the arc length.
* frames by **parallel transport** (rotation-minimising: the first normal is the component of `o.up || [0,1,0]` normal
  to the first tangent, then carried along by the rotation between successive tangents) - never Frenet frames, which flip
  at inflections (today's `tube` uses `computeFrenetFrames`: keep `tube` for the 14 kinds, use `sweep` for the new ones).
* `o.segs` per metre (default 12, clamp 4..96 total), `o.radial` (7), `o.cap` (closes both ends), `o.twist` (rad per metre,
  for braids and the twisted trunk), `o.profile` (an array of `[cos, sin]`-like 2D points around the section instead of a
  circle: e.g. `FLAT(0.6)` flattens to an ellipse, `RIBBED(n, a)` adds n longitudinal ridges of amplitude a), `o.knot`
  (knuckles every n metres, as today's `tube`), `o.aT` ('frac' default | 'metres'), `o.aW` (`(t) => w`, default 1 on the
  side, 0 on caps).
* Vertices: `(segs+1) * (radial+1)` (+ caps). uv: `u = angle * meanRadius`, `v = arc length` (metres).

### 1.2 Generators

| generator | signature (defaults) | builds | vertices (q=1) |
|---|---|---|---|
| `ribTube` | `(path, r, {ribs: 6 /m, ribAmp: 0.14, ribSharp: 8, ...sweep})` | a trachea or hose: `r * (1 + ribAmp * pow(max(0, cos(2*PI*s*ribs)), ribSharp))` along the arc length `s`; `aT` along; `aW` 0 on the rings, 1 between | ~ 13 / m / r-segment |
| `vertebra` | `({r: 0.09, h: 0.07, proc: 0.12, trans: 0.1, q})` | one vertebra on +y: a body (short lathe, waisted), a spinous process (tapered sweep back and down), two transverse processes, the foramen ring; `aK` 0 | ~ 210 |
| `vertebralArch` | `(path, {pitch: 0.16, scale: (t) => 1, roll: 0, seed})` | vertebrae along a path, each turned to the path's frame, scaled by `scale(t)`; `aK` = index | n * 210 |
| `ribCage` | `({h: 1.8, w: 1.0, d: 0.8, n: 6, open: 0.9, r0: 0.045, r1: 0.014, axis: 'y', spine: true, sternum: false, flare: 0.25, seed})` | n ribs swept from a spine (a `vertebralArch` along `axis`) round an elliptical section `w x d`, each rib leaving a front gap of `open` rad, its tip flaring outward by `flare`; `axis: 'z'` lays the cage on its back (a trough or an arch over a bed) | n * ~ 400 + spine |
| `sac` | `({r: [rx, ry, rz], lobes: [[pol, az, amp, width]...], pinch: [[t, k]], seg: 20, ring: 14, veins: 0, seed})` | a membrane sac: an ellipsoid modulated by lobe bumps and pinches; `aT` = height fraction (0 bottom, 1 top), `aW` = 1 free, ->0 near pinches and the top stalk; with `veins > 0` also returns `veins`: thin `ribTube`s wandering over the surface (seeded walks) for a lit `sinew` or `flesh` overlay | 21 * 15 = 315 + veins |
| `piston` | `({r: 0.12, len: 0.6, stroke: 0.3, collar: true, gasket: true})` | `{body, rod, gasket}`: a ribbed cylinder, a rod (separate geometry for a moving group), a flesh gasket torus | ~ 500 |
| `bellowsGeo` | `({r0: 0.3, r1: 0.42, h: 0.6, folds: 7})` | an accordion of folds (radius alternating r0/r1); `aT` = height fraction (squash by scaling the group) | folds * 2 * 25 |
| `vessel` | `({profile: [[r,y]...], wall: 0.012, cap: 'chitin' (or null), neck: 0.0, seg: 20})` | `{glass, fluid, cap}`: the glass (a lathe of the profile), the fluid (the same profile inset by `wall`, `aT` = height fraction), a chitin cap ring | ~ 2 * profile * 21 |
| `ringTube` | `(R, r, {seg: 48, radial: 10, arc: 2*PI})` | a torus for the orrery's rings: `aT` = angle fraction, `aR` = cos of the section angle measured outward (-1 inner, +1 outer) | 49 * 11 = 539 |
| `gland` | `({r: 0.22, lobes: 5, duct: [[x,y,z]...], seed})` | a lumpy bulb (`sac` with `lobes` bumps) and its duct (`ribTube`); `aW` 1 on the bulb | ~ 450 |
| `tendril` | `({len: 1, r0: 0.03, r1: 0.006, seg: 8, radial: 5})` | one tapering unit tendril on +y (instanced and bent in JS by spans) | 45 |
| `tendrilBundle` | `(root, tips, {r0, r1, curl, seed})` | static tapering sweeps from one root to many tips, each curling (merged) | per tendril ~ 200 |
| `plates` | `(path, {n, w: 0.18, len: 0.24, overlap: 0.35, curl: 0.3, th: 0.018})` | overlapping chitin plates (scales) along a path, each a curved slab; `aK` = plate index | n * 40 |
| `spar` | `(a, b, {r: 0.035, ends: 1.7, knobs: 2, seed})` | a long bone: radius `r` with epiphyses swelling to `r*ends` at both ends, `knobs` small bumps | ~ 230 |
| `cable` | `(path, {r: 0.03, strands: 4, pitch: 0.18, sheath: 0})` | braided nerve cable: strands twisted round the path (helix offsets, `twist = 2*PI/pitch`); `aT` metres along; optional translucent sheath | strands * sweep |
| `glyphBand` | `(R, h, {seg: 64, flat: false, cells: 24})` | an open cylinder band (or, `flat`, a ring on the floor) with `u` in glyph cells round it and `v` 0..1 across | ~ 130 |
| `lamp` | `({r: 0.09, cage: 6, stalk: 0.0})` | a lumen lamp: glass bulb (lathe), inner core sphere (the glow part), cage ribs | ~ 380 |
| `capsule` | `({len: 1.9, r: 0.48, seam: true})` | `{shellL, shellR, pad, seam}`: two halves of a padded capsule split along the top seam (each swings open about the bottom hinge), the padding inside, the seam line (glow) | ~ 1100 |
| `iris` | `({R: 0.75, blades: 9, th: 0.03})` | one curved blade (instanced `blades` times and turned in JS to dilate) and the iris ring | blade 60 + ring 300 |
| `seatGeo` | `(type, o)` | the furniture of the holding kinds, shaped from `SEATS[type]` (5.2) so a seat's surface is exactly where the pose puts her origin: `throne` (tall ribbed back, armrests), `couch` (reclining back hinged at the hip line), `stool`, `bench`, `chair`, `bed` (open ribbed bed, head rest), `trough` (an opened ribcage on its back), `board` (a sloped board), `hammock` (a membrane sling between two ribs); returns `{frame, pad, back}` where `back` is a separate geometry when the back tilts (the orrery couch) | 600 - 2500 |
| `filaments` | `(paths, {w: 0.004})` | fine threads as camera-agnostic crossed ribbons (two quads per segment, 90 degrees apart) with `aT` along each | 8 / segment |
| `coral` | `({h: 0.3, depth: 4, branch: 3, r: 0.012, seed})` | a branching coral (recursive sweeps), `aT` = growth order 0..1 (the shader reveals `aT < uGrow`) | ~ 1500 |
| `horn` | `(path, {r0: 0.03, r1: 0.18, flare: 3})` | a flaring horn (radius growing exponentially toward the bell) | ~ 400 |

Small helpers: `pathArc(c, r, a0, a1, n, axis)`, `pathHelix(c, r, h, turns, n)`, `pathCatenary(a, b, sag, n)`,
`ringPoints(n, r, y)`, `FLAT(k)`, `RIBBED(n, a)`, `around(n, fn)` (n copies turned about y).

### 1.3 Animated vertices (in the shader, never in JS per vertex)

Three vertex programs (one `VERT2` source with defines; section 2.3):

* `BREATHE`: `pos += normal * aW * uAmp * (uK > 0 ? sin(uPh - aT * uK) : sin(uPh))` - a sac breathing (uniform) or a wave
  travelling along `aT` (the Bellows' sleeves, the Lung, the effigy's chest, the fruits). `uPh` is integrated per device in
  JS from its rate (never `uTime` directly: the rate follows `st`).
* `PERI`: `pos += normal * aW * uBA * exp(-pow((aT - uBT) / uBW, 2))` (+ a second bulge `uBT2`) - one or two travelling
  bulges along a tube (the Palate's gut, the Orchard's trunk, the Shelf Ward's feed tube).
* `SWAY`: `pos.x += aW * uSw * sin(uPh + aT * 3.0 + aK)` in the part's frame - leaves, tines, filaments in a draught.

JS moves only rigid groups (pivots, rings, oars, beams, arms, grilles) and instanced matrices; it never rewrites vertex
buffers per frame except the few **flex tubes** (1.4).

### 1.4 Flex tubes (lines, cords, hoses that follow a person)

`D._flex(n, seg = 10, radial = 6, mat, dv, parent) -> flex` makes ONE owned BufferGeometry holding `n` tubes of fixed
topology (positions/normals in `DynamicDrawUsage` Float32Arrays allocated once, `aT` fixed); `flex.set(i, a, b, sag, r,
up)` rewrites tube `i` as a catenary-like curve from `a` to `b` sagging `sag` metres along `-up` (default world down),
radius `r`; `flex.hide(i)` collapses it; `flex.commit()` sets `needsUpdate` once. Used for the needle lines into inner
elbows (orrery, spinneret, thorn's press, bellows, bloom, orchard), the Lung's hoses to the masks, the Drover's cords, the
Lavage's wrist cords, the Spinneret's thread. One draw per device for all its flex tubes (a fluid or sinew material).
`D._ribbons(n, seg, mat, dv, parent) -> rib` is the same for camera-facing ribbons (two vertices a point, widened toward
the camera in JS): `rib.set(i, pts, width, k)` with `pts` a reused `Float32Array` of `seg + 1` points and `k` its
strength (written into the colour attribute: an additive, watched channel): the Spark's bolt and fingertip sparks, the
Galvanic pile's crawling arcs, a Ganglion's scream along its cables. `_freeVis` disposes `v.own` geometries as well as
InstancedMesh/Points (extend `devices.js:2118`).

### 1.5 Ready-made assemblies (exported, used by several kinds)

* `armChain(nSeg, len)` - an instanced chain of `spar`-like bone segments placed by two-bone IK each frame (`D._ik`):
  station arms (carousel), claw branches (thorn), surgeon fingers (arbour), cup arm (palate), tendrils placing items
  (lexicon), the effigy's arm (consoler).
* `seatRow(type, n, pitch)` - n seats of one type merged (galvanic stools, somnarium beds, galley benches).
* `ribArch(span, rise, depth)` - the generic ribbed doorway/arch (lavage arches, the arbour, the galley hull, the
  somnarium canopy ribs): two `ribCage` halves meeting at a vertebral keystone.

---------------------------------------------------------------------------------------------------------------------

## 2. Materials, textures and shaders (`bmat.js`, `textures.js`)

### 2.1 The bio texture array (from `web/js/textures.js`)

The hive's walls are painted by `textures.js`'s Hollow painters (`P.hollow_carapace`, `hollow_bone`, `hollow_flesh`,
`hollow_resin`, `hollow_vein`, `hollow_conduit`, palettes `CHITIN`, `HBONE`, `FLESH`, `AMBER`, `HGREEN`, `LAVENDER`,
`textures.js:3847-3852`). The devices use the same painters, so a machine and the wall it grows from share one surface.

New export in `textures.js`: `bioLayers() -> {names, index: Map, data: Uint8Array, count, size: 32}` painting, with the
existing `Tex` class and palettes (no document needed: Node runs it), these 32x32 RGBA layers in this order:

| i | name | painter | used as |
|---|---|---|---|
| 0 | `bio_chitin` | `P.hollow_carapace` | chitin detail (plates, seams) |
| 1 | `bio_bone` | `P.hollow_bone` | bone detail (ridges, pores) |
| 2 | `bio_flesh` | `P.hollow_flesh` | flesh detail (veins) |
| 3 | `bio_resin` | `P.hollow_resin` | amber with inclusions |
| 4 | `bio_memb` | new: `branches()` veins (FLESH ramp) on a pale translucent ground, alpha = vein mask | membrane veins |
| 5 | `bio_sinew` | new: diagonal twisted strands (CHITIN 3-6 + a wet highlight row) | sinew, tendons |
| 6 | `bio_cart` | new: pale cartilage rings (HBONE 5-7, bluish shade) every 8 px | cartilage bands, tracheae |
| 7 | `bio_scale` | new: overlapping rounded scales (CHITIN) in a brick offset | the Lavage floor, iris blades |
| 8 | `bio_coral` | new: white coral branches on transparent | bloom flasks, thorn fronds |
| 9-12 | `bio_glyph0..3` | new: the 12 glyphs of `anchors.GLYPHS` stroked 2 px wide, 3 per layer (cells 10x32... see 2.6) | glyph rings, lintels, slabs |
| 13-16 | `bio_face0..3` | new: a stand-in face at 4x scale (8x8 face cells -> 32x32): neutral, uneasy, eyes closed, afraid; dark marks only (eyes, brows, mouth) on transparent, multiplied over the skin colour in the crowd shader | stand-in heads |
| 17 | `bio_vein` | `P.hollow_vein` | conduit sheaths |
| 18 | `bio_conduit` | `P.hollow_conduit` | metal-chitin conduits, line shafts |
| 19 | `bio_noise` | new: smooth value noise (deterministic) | general modulation |

`devices.js` makes `S.tex.bio = new THREE.DataArrayTexture(data, 32, 32, count)` once (`RGBAFormat`, `UnsignedByteType`,
`LinearMipmapLinearFilter` / `LinearFilter`, `RepeatWrapping`, anisotropy 4, `colorSpace` none - the shaders treat the
values as the terrain does). 20 layers x 4 KB = 80 KB, painted in ~4 ms at hub start. Every lit device material samples
this one texture: no texture switch between device draws.

### 2.2 Lit materials v2 (`LIT_FRAG` upgraded in place; per-device keys unchanged: `uLL`, `uGlowC`, `uGlowI`)

Fixed per material (new fixed uniforms in parentheses): `uBase, uPat, uRib, uGloss` + `(uLayer, uTexS, uTexK, uBump,
uWrap, uIri)`. The fragment adds, before the existing pattern branch:

```glsl
vec4 tx = texture(uBio, vec3(vUv * uTexS, uLayer));            // the wall's own painter, tiled uTexS per metre
float lum = dot(tx.rgb, vec3(0.299, 0.587, 0.114));
base = mix(base, base * tx.rgb * 2.2, uTexK);                   // the painted detail over the procedural base
// a bump from the painting's brightness (derivative bump mapping on an unparametrised surface: no tangents needed)
vec3 dpx = dFdx(vWorld), dpy = dFdy(vWorld);
vec3 r1 = cross(dpy, N), r2 = cross(N, dpx);
float det = dot(dpx, r1);
vec3 grad = sign(det) * (dFdx(lum) * r1 + dFdy(lum) * r2);
N = normalize(abs(det) * N - uBump * 0.012 * grad);            // uBump 0..1: up to ~1 cm of relief
```

then the existing pattern code; lighting gains a wrap term for flesh and cartilage (`ndl = max(0, (dot(N, L) + uWrap) /
(1 + uWrap))`, a reddish transmission rim `uWrap * 0.35 * pow(1 - dot(N,V), 2) * vec3(0.9, 0.25, 0.2)` for flesh) and a
thin-film iridescence on chitin (`col += uIri * fres * mix(vec3(0.1,0.5,0.35), vec3(0.45,0.25,0.6), 0.5+0.5*sin(fres*9.0))`).

| material | uPat | base | uRib | uGloss | uLayer | uTexS | uTexK | uBump | uWrap | uIri | side |
|---|---|---|---|---|---|---|---|---|---|---|---|
| chitin | 0 | .06 .07 .065 | 9 | 1.0 | 0 | 2.0 | 0.35 | 0.6 | 0 | 0.12 | Double |
| bone | 1 | .80 .76 .66 | 20 | 0.15 | 1 | 3.0 | 0.45 | 0.5 | 0.15 | 0 | Double |
| flesh | 2 | .38 .12 .17 | 6 | 0.55 | 2 | 1.5 | 0.4 | 0.35 | 0.5 | 0 | Double |
| metal | 3 | .085 .095 .10 | 4 | 0.6 | 18 | 2.0 | 0.3 | 0.4 | 0 | 0.04 | Front |
| sinew | 4 | .27 .29 .25 | 7 | 1.2 | 5 | 4.0 | 0.4 | 0.5 | 0.2 | 0.05 | Double |
| throat | 5 | .32 .10 .13 | 1 | 0.6 | 2 | 1.5 | 0.25 | 0.2 | 0.4 | 0 | Front |
| resin | 6 | .50 .30 .09 | 9 | 0.7 | 3 | 2.0 | 0.4 | 0.3 | 0.3 | 0 | Front |
| cart (new) | 7 | .62 .66 .68 | 6 | 0.45 | 6 | 2.5 | 0.5 | 0.3 | 0.4 | 0 | Double |

(`uPat 7` cartilage: `sh = 0.8 + 0.2 * plate`, `base *= 0.92 + 0.16 * n`, a cool rim `vec3(0.55,0.65,0.7) * fres * 0.18`.)
The existing 14 kinds render through the same materials and gain the detail automatically; their looks stay recognisable
(uTexK <= 0.45 keeps the procedural pattern dominant). The base colours are unchanged; each now names its palette ramp
in a comment (`CHITIN[2]`, `HBONE[3]`...) so palettes and walls stay one family.

### 2.3 The vertex programs (`VERT2` with defines)

```glsl
// VERT2: VERT plus optional attributes and deformations
#if defined(BREATHE) || defined(PERI) || defined(SWAY) || defined(USE_T)
in float aT; in float aW; in float aK;
uniform float uPh, uAmp, uK, uBT, uBT2, uBA, uBW, uSw;
out float vT;
#endif
#ifdef USE_R
in float aR; out float vR;
#endif
#ifdef BATCH
in vec4 iA;            // per instance: sky, block, power, glow strength
in vec3 iC;            // per instance: glow colour
out vec4 vA; out vec3 vGC;
#endif
#ifdef SKIN
in float aK;           // the rigid piece this vertex belongs to
uniform mat4 uBones[24];
#endif
...
#ifdef SKIN
  mat4 bm = uBones[int(aK + 0.5)];
  p = bm * p; n = mat3(bm) * n;        // rigid skinning: arms, oars, fingers, blades, a beam - many pieces, one draw
#endif
#ifdef BREATHE
  p.xyz += normal * aW * uAmp * (uK > 0.0 ? sin(uPh - aT * uK) : sin(uPh));
#endif
#ifdef PERI
  float b1 = exp(-pow((aT - uBT) / uBW, 2.0)), b2 = exp(-pow((aT - uBT2) / uBW, 2.0));
  p.xyz += normal * aW * uBA * max(b1, b2);
#endif
#ifdef SWAY
  p.x += aW * uSw * sin(uPh + aT * 3.0 + aK);
#endif
```

`BATCH` replaces the uniforms `uLL`, `uGlowC`, `uGlowI` in the lit and glow fragments by `vA.xyz`, `vGC`, `vA.w`
(`#ifdef BATCH` in the fragment). A material variant is `S.mv(base, defines)`: a memoised clone of the base material with
`defines` set (same uniforms object references for the shared `U` keys, its own `per` defaults), so a variant is a
separate program but never a separate material per device.

### 2.4 The special shaders (new; each `mk(FRAG, per, opts)` as today)

| key | program | blending | per-device keys (dv) | look |
|---|---|---|---|---|
| `fluid` | `FLUID_FRAG` (+`USE_T USE_R`) | transparent, no depth write, renderOrder 7 | `uLL, uC0, uC1, uC2, uLevel, uSep, uFlow, uBub, uI, uMode, uSeed, uAlpha` | fluid in glass: level with a meniscus (vessels, `uMode 0`), two bands across a tube (`uMode 1`: red outer, gold inner as `uSep` rises), a cloudy swirl (`uMode 2`: sacs, fruits, the gut); flow noise and bubbles travelling with `uFlow`; a thin glass rim of its own (fresnel) so a vessel or ring is ONE draw |
| `vein` | `VEIN_FRAG` (+`USE_T`) | additive, no depth write, renderOrder 10 | `uColor, uI, uSpeed, uSpacing, uWidth, uAmp, uFront, uFrontW, uFrontI` | the glowing core of a cable or conduit: a base glow `uI * 0.55`, soft beads every `uSpacing` m moving at `uSpeed` m/s (width `uWidth`, contrast `uAmp` <= 0.45), and a single travelling front (`uFront` metres along, width `uFrontW`, strength `uFrontI`: the Heart's beat, a Murmur phrase, a relay scream, a bridged cell's surge) |
| `glyph` | `GLYPH_FRAG` | additive, Double | `uColor, uI, uScroll, uCells, uLayer0, uTw` | glyph cells from `bio_glyph*` scrolling round a band; each cell twinkles at its own phase, <= 0.5 Hz, +/-20 % (`uTw`); on an InstancedMesh of single-glyph quads (lintels, plaques) the glyph index comes from the instance colour's red channel (`round(vCol.r * 11.0)`) |
| `haze` | `HAZE_FRAG` | additive, no depth write, renderOrder 16 | `uColor, uI, uSeed` | a soft noisy puff on a camera-facing quad (instanced); the censer's haze, the Lavage's dry vapour, the shaft's motes' glow, the vent puffs |
| `glow` / `glowSoft` | `GLOW_FRAG` (+`BATCH`, +`USE_T`) | additive | `uColor, uI` (+ `uSoft` 2: noisy filament streaks for corona; 3: a pulse along `aT` for filaments) | as today, plus corona and filaments in the same program family |
| `crowd` | `CROWD_VERT/FRAG` | opaque | none (instance attributes) | the stand-in boxes (4.3) |
| `imp` | `PTS_VERT/IMP_FRAG` | additive | none (point attributes) | the impostor beacons (3.6) |
| `glassB/F`, `membB/F` (+`BREATHE`), `gland`, `resinB/F`, `cryst`, `tread`, `tex`, `pts` | as today | | | unchanged; `memb` gains the `BREATHE` variant and samples `bio_memb` for its veins in place of the noise veins when `uVein > 0` |

`FLUID_FRAG` (the core of the "glass vessels and rings with fluid shaders"):

```glsl
uniform vec3 uLL, uC0, uC1, uC2;
uniform float uLevel, uSep, uFlow, uBub, uI, uMode, uSeed, uAlpha;
in float vT; in float vR;
void main() {
  if (vWorld.y > uCut) discard;
  if (uMode < 0.5 && vT > uLevel + 0.012) discard;                        // a vessel: nothing above its level
  vec3 N = normalize(vN) * (gl_FrontFacing ? 1.0 : -1.0), V = normalize(cameraPosition - vWorld);
  float fres = pow(1.0 - abs(dot(N, V)), 2.4);
  float a = atan(vObj.z, vObj.x);
  float s;                                                                // 0 -> c0, 1 -> c1
  if (uMode < 0.5) s = smoothstep(uLevel - 0.3 * uSep - 0.06, uLevel - 0.3 * uSep + 0.06, vT);  // the lighter band on top
  else if (uMode < 1.5) s = 1.0 - smoothstep(-0.2, 0.2, vR * (0.15 + 1.6 * uSep));               // inner gold, outer red
  else s = cNoise(vec2(a * 2.0 + uSeed, vT * 5.0 - uTime * uFlow)) * uSep;                       // a cloudy swirl
  vec3 c = mix(uC0, uC1, s);
  float sw = cNoise(vec2(vT * 22.0 - uTime * uFlow * 22.0, a * 3.0 + uSeed));
  c *= 0.72 + 0.56 * sw;
  vec2 q = vec2(vT * 64.0 - uTime * (uMode < 0.5 ? 0.9 : uFlow * 64.0), a * 4.0 + uSeed);   // bubbles ride the flow
  float bub = step(1.0 - 0.07 * uBub, cHash(floor(q))) * smoothstep(0.45, 0.1, length(fract(q) - 0.5));
  c = mix(c, uC2, bub * 0.75);
  float men = uMode < 0.5 ? smoothstep(uLevel - 0.012, uLevel, vT) : 0.0;  // the meniscus catches the light
  vec3 light = worldLight(N, uLL);
  vec3 col = c * (0.22 + 0.78 * light) + c * uI * 0.55 + vec3(0.55, 0.7, 0.62) * fres * (0.12 + light * 0.5) + men * 0.2;
  col = mix(col, uFogColor, fogAmt(length(vWorld - cameraPosition)));
  fragColor = vec4(col, clamp(uAlpha + fres * 0.3 + bub * 0.2, 0.0, 0.97));
}
```

`FLUIDS` (palette, `bmat.js`; c0 / c1 / c2 linear-ish values as the other shaders write them; `I` the self-glow):

| key | c0 | c1 | c2 | I | used by |
|---|---|---|---|---|---|
| `blood` | .42 .02 .05 | 1.0 .80 .32 | 1 .6 .55 | .15 | orrery rings (separating), lines in |
| `haem` | .30 .01 .03 | .45 .03 .05 | .9 .4 .4 | .1 | orrery bowl, haem flasks, red veins |
| `plasma` | .95 .72 .28 | 1.0 .9 .55 | 1 1 .8 | .3 | thorn press, frame-adjacent pipes |
| `ichor` | .45 .95 .70 | .75 1.0 .85 | 1 1 1 | .35 | bellows flasks and capillaries, galvanic gel |
| `serum` | .06 .05 .04 | .90 .55 .18 | 1 .8 .4 | .2 | serum vials (black with amber) |
| `sap` | 1.0 .52 .10 | 1.0 .74 .32 | 1 .9 .6 | .3 | galley pipes, sap main |
| `gel` | .30 .38 .28 | .46 .52 .34 | .7 .8 .6 | .12 | vine pods, orchard broth (bands reversed: amber sediment low) |
| `broth` | .55 .54 .50 | .82 .58 .24 | .9 .9 .8 | .1 | orchard fruits |
| `water` | .20 .42 .55 | .45 .72 .85 | .9 1 1 | .08 | yoke well, cisterns |
| `slurry` | .30 .21 .11 | .33 .58 .24 | .8 .9 .5 | .25 | palate gut (home batch: c1 = 1.0 .78 .3) |
| `bloom` | .45 .05 .08 | .20 .60 .30 | 1 1 .9 | .25 | bloom flasks (with coral) |
| `silk` | 1.0 .58 .58 | 1.0 .84 .48 | 1 1 .9 | .35 | spinneret trough and thread |
| `lumen` | .36 1.0 .54 | .7 1.0 .8 | 1 1 1 | .6 | galvanic pile, lamps, vigil net |

### 2.5 Uniforms the hub writes once a frame (into the shared `U`)

`uTime, uDaylight, uMinLight, uFogNear, uFogFar, uHaze, uCut, uAmbColor, uSunColor, uSunDir, uFogColor, uPx` (as today)
plus `uBio` (the bio array), `uLamps` (`vec4[6]`: xyz + intensity of the six vigils nearest the camera, 3.9) and
`uLampC` (`vec3[6]`). The lit, glass, memb, fluid and crowd shaders add the lamps:
`light += uLampC[i] * uLamps[i].w * 0.9 / (1.0 + dot(d, d) * 0.35)` for `d = vWorld - uLamps[i].xyz`, `i < 6` (a
constant loop; intensity 0 for empty entries). The lamps are written with `toward(..., 0.2)` per frame (a lamp's
intensity is a watched glow: the test adds `U.uLamps` to its watch list).

### 2.6 Glyphs (`anchors.js`)

`GLYPHS`: 12 alien glyphs, each a list of strokes, each stroke a list of points in a 0..1 box (angular, no letters, no
human script, none resembling a body part or a symbol of anything): the same data stroked by `textures.js` into the
`bio_glyph*` layers (3 glyphs a layer in 10-px columns, so glyph g is layer `9 + floor(g/3)`, column `g % 3`) and drawn as
SVG polylines by the panel (widgets 9.4). `lockGlyphs(key, n)`: FNV-1a of the string `key` (e.g. `"h1:shelfward:3:7"`
= device id + ':' + slot) seeds an xorshift32; returns `n` glyph indices 0..11 (no two neighbours equal). The Python twin
(for the server's check, if CONTROLS adopts glyph locks keyed this way) is 12 lines; the test compares both on 1000 keys.

### 2.7 Program budget

LIT, LIT+BATCH, LIT+BREATHE, LIT+PERI, LIT+SKIN, GLOW, GLOW+BATCH, GLOW+USE_T, GLASS B/F, MEMB B/F, MEMB+BREATHE B/F,
FLUID, FLUID+PERI (the Palate's gut), VEIN, GLYPH, HAZE, CRYST, TREAD, TEX, PTS, IMP, CROWD, RESIN B/F, GLAND = 29
programs (<= 32). At hub start
`renderer.compileAsync(warmScene, camera)` compiles all of them in the background (a hidden scene with one 3-vertex mesh
per variant carrying every attribute its program declares); in Node `compileAsync` is absent and skipped.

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

---------------------------------------------------------------------------------------------------------------------

## 4. People: tile-borne looks, the crowd, carried holds, hold extras and kicks (`standins.js`, `entities.js`)

Only 88 people live at once, nearest first; the snapshot carries people within 72 m. A large hive holds ~ 140-240 women,
so most occupied devices have nobody live in them (decision 5). Three mechanisms fill the factory:

* **stand-ins**: a device whose tile says a slot is occupied but whose occupant is not in the snapshot draws a cheap
  animated figure from the tile's look, posed by the same `holdPose` as a live woman;
* **the crowd LOD**: a live held woman farther than her kind's `lod.crowd` is drawn by the same cheap figure (her own look
  and her live hold), and her full model is hidden - people are the largest draw cost (3.10);
* **carried holds**: on moving devices a live woman is placed by the device's own slot frame, so she moves with the wheel,
  the boom, the floor or the capsule exactly.

### 4.1 The tile look `lk` [I-5]

`tile.lk[slot]` is a string or null: `a:SKIN:HAIR:HL:TOP:SL:BOT:BK:SHOE:H:B:SEED`

| field | meaning | server derivation from `NPC.appearance()` (`npc.py:240`) |
|---|---|---|
| `a` | grammar version | constant |
| SKIN, HAIR | `rrggbb` | `app.skin`, `app.hair` |
| HL | hair length 0 cropped, 1 short, 2 shoulder, 3 long | from `app.hairstyle.style` by a table (`long_*`, `hime`, braids -> 3; `bob*`, shoulder styles -> 2; `crew`, `pixie`, `buzz` -> 0; else 1) |
| TOP, SL | the garment over the torso, `rrggbb`; sleeves 0 none, 1 short, 2 long | the first of `outfit.jacket`, `outfit.outer_top`, `outfit.inner_top` with a `col`; its template's `shape.sleeves` (`none` -> 0, `short`/`puff` -> 1, else 2); none -> `6b6458`, 2 |
| BOT, BK | the garment over the hips, `rrggbb`; 0 trousers, 1 skirt or dress to the knee, 2 to the ankle | a dress-like `outer_top` (`shape.kind` in dress, robe, gown, or `length` floor/ankle/shin) -> its colour and 2 (1 if `length` knee); else `outfit.outer_bottom` (trousers/overalls -> 0; skirts by length: floor, ankle, shin -> 2, else 1; shorts -> 1, drawn to the knee), else `inner_bottom`; none -> `4a4038`, 0 |
| SHOE | `rrggbb` | `outfit.feet_outer.col`, else `2a2420` |
| H | height in cm (140..200) | `round(app.h * 100)` |
| B | build -3..3 | `round(clamp((app.fat - 0.2) * 8 + app.build, -3, 3))` |
| SEED | 0..99999 | `app.seed` |

Written at every put, put_record and transfer, cleared on every release (one string per slot, ~ 50 bytes: a Shelf tier of
ten is ~ 500 bytes a push, pushes happen on change only). Out of the world the server must not load a record to make it:
the look is computed when she is taken or created (prefill) and cached in her index mirror (`sm["hl"]`), which
`put_record` reads. Never derived from anything but clothing and hair colours, height and build.

Client: `parseLook(str)` validates every field with

```
^a(:[0-9a-f]{6}){2}:[0-3](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):\d{3}:-?[0-3]:\d{1,5}$
```

(ranges clamped after the match); anything malformed -> the default look (skin `c9a27e`, hair
`3a2a1a`, HL 2, top `6b6458` long sleeves, bottom `4a4038` to the ankle, shoe `2a2420`, 165 cm, build 0, seed from the
slot key). Parsed looks are cached in a 512-entry LRU keyed by the string (a parse allocates only on a new string).
`lookOfApp(app, REG)` derives the same fields for a live person in the browser (REG.clothes gives the templates, as
`skin.js` `templ` does), cached on the entity (`e._look`, recomputed when its appearance changes).

### 4.2 The figure (16 boxes, one draw for all)

The people are box figures with painted skins (person.js); a stand-in is the same figure in flat garment colours, lit like
the devices. Measures for an adult woman (skin px; `D = 0.05 * B`, B the look's build -3..3 read as a body-fat offset):
chestW `7.55 + 1.6D`, chestD
`3.8 + 2D`, waistW `6.85 + 3D`, waistD `3.5 + 3.2D`, hipsW `7.9 + 2.8D`, hipsD `4.25 + 2.6D`, hipsZ `0.18 + 0.24D`, armW
`3 + 1.1D`, armD `4 + 1.1D`, thighW `4.05 + 1.4D`, shinW `3.55 + 1.2D`, legX `thighW/2 + 0.19`; chestH 6, waistH 2, hipsH 4,
upperArm 6, lowerArm 6, thighLen 6, shinLen 6, head 8, legLen 12, total 32; metres per skin px `s = H / 100 / 32` (these
are person.js `_measure`'s numbers for a slim adult woman with no bust shaping: the stand-in's torso is a plain box).

| # | box | joint | centre (px) | size (px) | colour (above / below the split) |
|---|---|---|---|---|---|
| 0 | head | head | 0, 4, 0 | 8, 8, 8 | SKIN; the front face samples `bio_face<k>` (dark marks multiplied in) |
| 1 | hair cap | head | 0, 6.6, 0.3 | 8.6, 3.2, 8.6 | HAIR |
| 2 | back hair (HL >= 1) | head | 0, 8 - L/2, 4.4 | 8.2, L, 1.6 (L = 4, 9, 15 for HL 1, 2, 3) | HAIR |
| 3 | chest | chest | 0, 3, 0 | chestW, 6, chestD | TOP (always) |
| 4 | waist | spine | 0, 1, 0 | waistW, 2, waistD | TOP (always) |
| 5 | hips | hips | 0, 2, hipsZ | hipsW, 4, hipsD | BOT (a dress: its colour) |
| 6, 7 | upper arms | shoulders | 0, -1.5, 0 | armW, 6, armD | SL 2: TOP; SL 1: TOP above 0.55 / SKIN; SL 0: SKIN |
| 8, 9 | forearms | elbows | 0, -3, 0 | armW - 0.2, 6, armD - 0.2 | SL 2: TOP; else SKIN |
| 10, 11 | upper legs | hips L/R | 0, -3, 0 | thighW, 6, thighW | BOT |
| 12, 13 | lower legs | knees | 0, -3, 0 | shinW, 6, shinW | BK 0 or 2: BOT; BK 1: SKIN |
| 14, 15 | feet | ankles | 0, -0.6, -0.8 | shinW, 1.2, shinW + 1.8 | SHOE |

`Crowd` (`standins.js`): one `InstancedMesh` of a unit box (24 vertices) with `cap = 256 * 16` instances and attributes
`iC0` (vec3), `iC1` (vec3), `iP` (vec4: split height 0..1 from the box's bottom, face layer index or -1, sky light, block
light), the `crowd` material (`CROWD_FRAG`: colour by `vObj.y + 0.5 < iP.x ? iC1 : iC0`; on the head's front face the face
layer's alpha darkens the skin to 25 %; `worldLight` + the lamps; a 15 % top-to-bottom shading; fog; uCut). Figures own
stable slots (a Map from `"dev key:slot"` or `"ent:" + id` to a block of 16), freed blocks are zero-scaled and reused;
`count` is the high-water mark. Writes go through `addUpdateRange` for the dirty blocks only. One draw call for every
stand-in and every far captive in view.

### 4.3 Posing a figure (no allocation; the same poses as the living)

```
per figure, at its cadence (every frame <= 16 m, every 2nd <= 36 m, every 4th beyond; deck-hidden: never):
  M = this._m   // a reused fake model: {B, s, t, holdPh, phase, dims: {H, s, legLen}}
  M.B = standinB(look.b) (a cached table of 7 builds); M.s = look.h / 3200; M.t = time + figure.t0
  M.holdPh = (look.seed * 0.618034) % 1 * TAU                  // each woman her own phase (rows never move in step)
  if holdSpeed(H) != null: M.phase += holdSpeed(H) * dt / (stride 0.55 m) * TAU
  H = figure.hold (reused): k = pose of the slot; m, sg, sa, ey from standinMode (4.3.5); extras from KIND.hx
  holdPose(M, P, S0, H, dt, O)                                 // poses.js, with the reused out object O
  figure.cur[j] += (P[j] - figure.cur[j]) * (1 - exp(-dt * 6))  // Float32Array(32) per figure: eased like person.js
  fk(M, figure.cur, O, root, J)                                 // 17 joint matrices into a reused Matrix4[17]
  for each box: inst = J[joint] x T(centre) x S(size) (scaled by s)  -> crowd.setMatrixAt, colours set once per look
```

`fk` mirrors person.js's joint application exactly (person.js `update`, wave-0 lines ~1196-1250): root rotation
`(-lie*PI/2, spin + lie*PI, 0)` and lift `lie * (hipsD/2 + hipsZ + 0.1) * s`; hips at `lerp(hipsY, (H*0.09)/s, lie)` with
the feet-on-the-floor rule for `follow` poses (`hipsY = -lowest + (hipsY - legLen)`); spine/chest/neck/head rotations with
`lean`; head pitch `clamp(headX, -0.5, 0.6)` (0 when lying), yaw `clamp(headY, -1.22, 1.22)` (0 when lying unless
`headLying`); shoulders in ZXY order. The whole-figure turn comes from `holdGroupMath(H, M, out)` (exported by poses.js;
`holdGroup` itself now calls it) applied to the root's matrix. A test (11.3) poses a real `HumanModel` and a figure with
the same hold and compares 12 joint world positions within 2 cm.

**4.3.5 Her mode when nobody is there to choose it.** Out of the world a captive has no mind; a stand-in's mode is
chosen in the browser, deterministically, from the device and the hour:

```
standinMode(kind, dev, slot, look, t):
  T = KIND[kind].standin || {on: 'endure', off: 'watch', night: 'doze', mix: [['despair', .15], ['listen', .1]]}
  epoch = floor((t + seedOf(look) % 61) / (40 + (seedOf(look) % 50)))         // a new choice every 40-90 s, staggered
  r = hash01(seedOf(look) * 31 + epoch)
  night = game.env.daylight < 0.25 && T.night
  base = night && r < 0.6 ? T.night : (deviceOn(dev) ? T.on : T.off)
  pick from T.mix by r (cumulative) else base
  sg = 0; sa = T.sa ? T.sa(dev, slot) : 0; ey = MODES[m].lids
```

Each kind's `standin` table is in section 6. The pose blend (`cur` easing) makes a change a 0.6 s shift, never a snap.

### 4.4 Which figure draws a slot (exactly one)

For each occupied slot `s` of a device (`tile.occ[s]` non-null), in `_updateDev`:

1. `e = dev.slots[s]` (a live entity whose newest `hold.at` is the anchor and `hold.s === s`):
   * `e` with a built model and `dist(e) <= lod.crowd`: **the live model** (nothing else draws her);
   * `e` with `dist(e) > lod.crowd + 4` (hysteresis), or no model built yet: **the crowd, from her live hold** (her look
     from her app; `e.obj.visible = false` - entities checks `e._crowd` before animating and skips her model's update
     except every 8th frame so its state stays fresh);
2. no live `e`: **a stand-in** from `dev.lk[s]` (or the default look if the tile has none yet).

A stand-in that becomes live hands over without a gap: the crowd keeps drawing until the live model has been built and
placed once (`e.model && e._hdevF`), then hides its block. Empty slots draw nothing; a slot whose `occ` turned null fades
nothing - it simply goes (the release has its own fx).

### 4.5 Carried holds, hold extras and kicks (`index.js`, `entities.js`)

* `hub.carriedFrame(hold, outPos, outRot)`: for a hold whose kind is `carried` and whose device is built, the kind's
  `slotFrame(D, dev, hold.s, out)` gives the world position and yaw; `entities._step` uses them instead of the snapshot's
  position (her name tag and speech bubble follow); otherwise the snapshot as today. Carried kinds: carousel (the wheel),
  drover (the boom), lavage (the floor), inmost (the hammock's beat), throatway (the docked capsule).
* `hub.holdExtras(hold)`: the device's per-slot extras object (filled by `KIND.hx` in its `frame`, reused); entities keeps
  a reused `e._hold` and copies the snapshot hold's own fields (`k m sg sa ey at f s sp`) and the extras into it each frame,
  and passes `hold: e._hold` in the state it already builds for `model.update` (no new allocation). Extras keys in use:
  `u` (a phase or progress 0..1: the floor, the stroke, the beam, the stall), `rc` (a recline angle that moves: the
  orrery's couch), `st` (the carousel station), `sk` (Mirror Hands' trade), `tmp` (the Thorn's fever 0..1), `bp` (the
  Lung's breath phase), `sup`/`sat` (the Drover's supported arm and eased-down), `perch` (the Vigil's perch), `car` (who
  carries at the Yoke), `lim` (the Arbour's limb), `cup` (the Palate's cup), `ship` (an oar shipped), `drn` (a drain or
  draw 0..1 that slumps her), `gz` (a gaze target `[x, y]`), `ach` (the Root Bloom's ache).
* `hub.kick(id, name)`: a short imposed motion; entities puts `kick` (name) and `ka` (seconds since) into `e._hold` for 3 s.
  Kicks: `start` (the startle bell), `jolt` (the arc), `launch` and `dock` (a capsule), `stutter` (the Lung), `fasc` (a
  Galvanic fasciculation, seeded in the browser), `sig` (a spark reaching a Ganglion knot), `scream` (a relay's scream),
  `tug` (the Drover's clutch slipping), `bell` (a Carillon peal heard: heads turn toward the well), `beat` (the Heart's
  shock). Stand-ins receive the same kicks from their device (`figure.kick`).

### 4.6 People outside devices (small, optional)

* The called walk [I-11]: a hushed woman walking a Carillon call (`s.called`) gets person.js's walk with the stride x 0.7,
  arms closer to the sides (shZ -/+0.03), the head bowed 0.25, the gaze unfocused (`lids 0.6`): the dazed, obedient walk
  the selection describes, without any word on screen.
* Leaving a capsule: person.js's existing `dizzy` anim is the stagger the Throatway's rework asks for.

---------------------------------------------------------------------------------------------------------------------

## 5. Poses: every new hold kind, joint by joint (`web/js/hollow/poses.js`)

Conventions are poses.js's (header, `poses.js:12-15`): the model faces -z; `shLZ < 0 / shRZ > 0` arms out; `shLX/shRX > 0`
forward; `shLY < 0 / shRY > 0` turned in; `el > 0` bend; `hipLX/hipRX > 0` legs forward at the hip; `kn < 0` bend; `an < 0` toes
point; `spineX/chestX > 0` torso back; `headX > 0` bows; `neckX > 0` tips back; `chestZ > 0` leans to her left; `headY > 0`
turns to her left. There is no wrist motion in person.js (`p.wrL/wrR` are set by some anims but no joint applies them):
hand motions are made with the elbow and the shoulder. `t = m.t`, `ph = m.holdPh`, `md = MODES[hold.m]`, `sg`, `sa` as
today; `slot = hold.s | 0` and `side = slot % 2 ? 1 : -1` (a neighbour to talk to, alternating along a row) are two new
consts at the top of `holdPose` (`S` is already its metres per skin pixel).

### 5.1 New helpers (module functions; `holdPose` gains an optional `out` it fills instead of allocating)

```js
const TAU = Math.PI * 2, PI2 = Math.PI / 2;
// her breath: the chest rises and falls; returns the wave (-1..1) for anything that follows it
function breathe(p, t, ph, hz, amp) { const b = Math.sin(t * hz * TAU + ph); p.chestX = (p.chestX || 0) - amp * b; p.shLX += amp * 0.3 * b; p.shRX += amp * 0.3 * b; return b; }
// how fast she breathes in a mode (Hz)
function breathHz(m) { return ({ panic: 0.45, terror: 0.5, struggle: 0.42, claustro: 0.45, plead: 0.33, doze: 0.17, dream: 0.16, limp: 0.18, faint: 0.18, calm: 0.2, haze: 0.2 })[m] || 0.25; }
// an imposed motion's envelope: up over `rise` s, held `hold` s, down over `fall` s (0 when not this kick)
function kickEnv(h, name, rise, hold, fall) { if (h.kick !== name || !(h.ka >= 0)) return 0; const a = h.ka; return a < rise ? a / rise : a < rise + hold ? 1 : Math.max(0, 1 - (a - rise - hold) / fall); }
// sitting on a floor, knees drawn up, arms round them (the origin is the floor)
function floorSit(p, B, o, px) {
  o.hipsY = px(0.07); p.hipLX = 2.05; p.hipRX = 2.0; p.knL = -2.25; p.knR = -2.3; p.anL = 0.25; p.anR = 0.25; p.hipLZ = 0.02; p.hipRZ = -0.02;
  p.shLX = 1.15; p.shRX = 1.15; p.shLY = -0.5; p.shRY = 0.5; p.shLZ = 0.06; p.shRZ = -0.06; p.elL = 1.5; p.elR = 1.5;
  p.spineX -= 0.18; p.chestX -= 0.12; p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// lying on her back, arms at her sides, legs straight together (the berth's)
function lieBack(p, o) {
  o.lie = 1; o.headLying = true; arms(p, 0.08, 0.05);
  p.hipLX = 0; p.hipRX = 0; p.hipLZ = -0.01; p.hipRZ = 0.01; p.knL = -0.03; p.knR = -0.03; p.anL = -0.25; p.anR = -0.25;
  p.pelvisY = 0; p.pelvisZ = 0; p.spineZ = 0; p.chestY = 0;
}
// reclined in a couch or a throne: seated (origin the seat), the figure leaned back by holdGroupMath (RECLINE[k] or hold.rc
// about the hips); the upper legs `th` above level in the world, the lower legs `sh` below it
function recline(p, B, o, px, a, th = 0.2, sh = 0.75) { seat(p, B, o, px); p.hipLX = p.hipRX = PI2 - a + th; p.knL = p.knR = -(th + sh); o.look = false; }
// a natural stride in place from m.phase (person.js advances it by holdSpeed): amplitude A, knee lift `lift`
function walkLegs(p, m, A, lift = 0.7) {
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = A * w; p.hipRX = -A * w; p.knL = -Math.max(0, -wc) * lift - 0.05; p.knR = -Math.max(0, wc) * lift - 0.05;
  p.anL = Math.max(0, w) * 0.15; p.anR = Math.max(0, -w) * 0.15; p.hipLZ = -0.02; p.hipRZ = 0.02;
  p.pelvisY = 0.04 * w; p.pelvisZ = 0; p.chestY = -0.04 * w; p.spineZ = 0; return w;
}
// forearms forward along the rests of a chair (upper arm a little forward, elbow bent to lay the forearm level)
function restArms(p, fwd = 0.3, out = 0.1, el = 1.25) { p.shLX = fwd; p.shRX = fwd; p.shLY = 0; p.shRY = 0; p.shLZ = -out; p.shRZ = out; p.elL = el; p.elR = el; }
```

`holdPose` keeps its signature and adds `breathe(p, t, ph, breathHz(hold.m), 0.02)` for every new kind (the old 14 keep
theirs as they are tested today) and the mode layer after the switch as today, scaled by `HEAD[k]`.

### 5.2 `SEATS` (one table for furniture and poses; exported, read by `biomech.seatGeo` and the kinds)

| seat | surface height (m) | back angle from vertical | arm rests (height, x) | used by |
|---|---|---|---|---|
| `chair` | 0.46 | 0.08 | 0.66, +/-0.3 | consoler (bench), mimic, lexicon, murmur |
| `throne` | 0.62 | 0.06 (tall, curving in) | 0.82, +/-0.32 | lattice |
| `stool` | 0.48 | - | - | galvanic, mirrorhands (bench) |
| `bench` | 0.46 | - | - | galley (bench, feet braced on a stretcher 0.55 m ahead) |
| `seatN` | 0.48 | 0.02 (spine-plate) | plates at 0.55, +/-0.34 | ganglion |
| `couch` | 0.55 | recline `rc` 0.17..0.61 | 0.70, +/-0.33 | orrery (hinged), orchard 0.52, thorn 0.42, palate 0.35, mindseye 0.52 |
| `deep` | 0.42 | 0.45 | 0.62, +/-0.34 | lung (deep throne) |
| `bed` | 0.62 | lying | - | bellows (bolster under the knees), somnarium (cushioned head rest) |
| `trough` | 0.50 | lying | - | bloom |
| `board` | 0.62 | lying, head raised 0.35 | - | arbour (patient) |
| `hammock` | -3.4 (in the heart) | 0.26 | - | inmost |
| `capsule` | 0.42 | curled | - | throatway |

### 5.3 The new cases (in `holdPose`'s switch)

```js
case 'carousel': {   // standing on the weighing plate, her back to the cradle-plate, wrists in loose cuffs at her sides
  stand(p); arms(p, 0.16, 0.1); p.spineX += 0.03;
  const st = hold.st | 0;                                          // the station she is at (hx.st)
  if (st === 2) { const b = Math.sin(t * 0.3 * TAU + ph); p.chestX -= 0.05 * b; p.shLZ -= 0.02 * b; p.shRZ += 0.02 * b; }   // the breath horn
  if (st === 3) o.gaze = [0.7 * Math.sin(t * Math.PI), 0.05];      // the pendulum (0.5 Hz)
  if (st === 4) p.headY = (p.headY || 0) + 0.45;                   // the lantern pane at her left
  const kk = kickEnv(hold, 'start', 0.08, 0.15, 1.2);              // the startle bell behind her
  if (kk) { p.shLX += 0.3 * kk; p.shRX += 0.3 * kk; p.elL += 0.7 * kk; p.elR += 0.7 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.12 * kk; p.headY = (p.headY || 0) + 0.4 * kk; }
  if (md.talk) p.headY = (p.headY || 0) - 0.35;                    // whispering to the next cradle (on her right)
  o.look = false; o.follow = true; break;
}
case 'shelfward': {  // free in her niche: four sub-poses by mode (holdGroupMath moves her to the grille or lays her down)
  const m = hold.m;
  if (LIE_SHELF[m]) { lieBack(p, o); if (m === 'despair') { p.hipLX = 1.6; p.hipRX = 1.5; p.knL = -2.0; p.knR = -2.05; p.shLX = 1.0; p.shRX = 1.0; p.elL = 1.5; p.elR = 1.5; } }   // flat, or curled on her side
  else if (GRILLE_SHELF[m] && (m !== 'watch' || ph < 0.3 * TAU)) {  // standing at the grille, hands on the bars (3 in 10 watchers)
    stand(p); p.shLX = 1.35; p.shRX = 1.35; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;
    if (m === 'call' || m === 'struggle') p.elR += 0.35 * Math.max(0, Math.sin(t * 1.6 * TAU + ph));   // knocking (<= 2 Hz)
    if (m === 'talk') { p.shRZ = 0.55; p.shRX = 0.6; p.elR = 0.2; p.headY = (p.headY || 0) - 0.4; }   // a hand through the bars toward the next niche
    o.follow = true;
  } else floorSit(p, B, o, px);                                     // sitting, hugging her knees (the default)
  break;
}
case 'lavage': {     // walking on the moving floor (holdSpeed: the floor's pace), a loop at the right wrist to the rail
  walkLegs(p, m, 0.2, 0.55); arms(p, 0.07, 0.12); p.shRX = 0.22; p.shRZ = 0.14; p.elR = 0.25;
  const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // where she is along the colonnade (0 entry .. 1 exit)
  const vap = u > 0.06 && u < 0.62 ? Math.min(1, (u - 0.06) / 0.04, (0.62 - u) / 0.04) : 0;   // under the vapour arches
  p.shLX += 1.45 * vap; p.shLY -= 0.6 * vap; p.elL += 2.0 * vap;     // a forearm across her brow
  p.headX = (p.headX || 0) + 0.2 * vap - 0.1 * (u > 0.62 ? 1 : 0); // head bowed into the vapour, lifted in the warm air
  o.follow = true; o.lean = 0.03; break;
}
case 'drover': {     // walking the ring (holdSpeed: the boom's pace), the cuffed right wrist lifted toward the cord
  if (hold.sat) {                                                   // eased down: sitting on the track, legs out together
    o.hipsY = px(0.08); p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -0.15; p.knR = -0.15; p.anL = 0; p.anR = 0; p.hipLZ = -0.02; p.hipRZ = 0.02;
    p.shLX = 0.45; p.shRX = 0.45; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.9; p.elR = 0.9; p.spineX -= 0.05; break;
  }
  const sup = !!hold.sup;                                           // at the supported arm: forearms on the padded bar
  walkLegs(p, m, sup ? 0.24 : 0.38);
  if (sup) { p.shLX = 1.05; p.shRX = 1.05; p.shLY = -0.15; p.shRY = 0.15; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.45; p.elR = 1.45; o.lean = 0.08; }
  else { arms(p, 0.08, 0.15); p.shRX = 0.35; p.shRZ = 0.2; p.elR = 0.3; p.shLX = -0.12 * Math.sin(m.phase || 0); o.lean = 0.03; }
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  if (hold.m === 'watch' && Math.sin(t * 0.3 + ph) > 0.6) { p.headX = (p.headX || 0) - 0.3; p.headY = (p.headY || 0) - 0.3; }   // up at the light
  const kk = kickEnv(hold, 'tug', 0.1, 0.1, 0.6); if (kk) { p.shRZ += 0.25 * kk; p.shRX += 0.2 * kk; p.chestZ = (p.chestZ || 0) - 0.06 * kk; }
  o.follow = true; break;
}
case 'consoler': {   // on the bench beside the effigy (at her left); its hand over her left hand
  seat(p, B, o, px); p.shLX = 0.3; p.shLZ = -0.1; p.elL = 1.25; p.shRX = 0.35; p.shRY = 0.3; p.shRZ = 0.05; p.elR = 1.3;
  const m = hold.m;
  if (m === 'sag' || m === 'despair') { p.chestX -= 0.12; p.spineX -= 0.05; p.headX = (p.headX || 0) + 0.3; }
  else if (m === 'calm' || m === 'doze' || m === 'listen') { p.chestZ = (p.chestZ || 0) + 0.12; p.headZ = (p.headZ || 0) + 0.25; }   // leaning on it
  else if (m === 'struggle' || m === 'resist' || m === 'defiant') { p.chestY = (p.chestY || 0) - 0.35; p.headY = (p.headY || 0) - 0.6; p.shLX = 0.1; p.elL = 0.4; }   // turned away
  o.look = false; break;
}
case 'mimic': case 'lexicon': case 'murmur': {   // seated upright, wrists cuffed on the rests (murmur: in the speaking cowl)
  seat(p, B, o, px); restArms(p); p.spineX += 0.04;
  if (k === 'lexicon') { p.headX = (p.headX || 0) + 0.12; p.chestX -= 0.06; o.gaze = [0, -0.4]; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, 0.6); }
  if (k === 'murmur') { p.headX = (p.headX || 0) + 0.1; p.chestX -= 0.05; o.talk = hold.m === 'silence' ? 0 : Math.max(o.talk, hold.m === 'speak' || hold.m === 'talk' ? 1 : 0.4); }
  if (k === 'mimic') {                                              // her face is the work: talked with, expressions shift
    o.look = false;
    if (hold.m === 'silence' || hold.m === 'defiant') { o.expr = ['neutral', 1]; o.talk = 0; }                    // a blank face
    else if (hold.m === 'resist') o.expr = [Math.sin(t * 0.7 + ph) > 0 ? 'surprised' : 'bored', 0.8];         // deliberately wrong
    else { const E = ['uneasy', 'worried', 'neutral', 'sad', 'curious']; o.expr = [E[Math.floor((t * 0.22 + ph) % E.length)], 0.5]; o.talk = 0.5; }
  }
  break;
}
case 'ignition': {   // on the pedestal, both hands resting on the waist-high globe in front
  stand(p); p.shLX = 0.62; p.shRX = 0.62; p.shLY = -0.12; p.shRY = 0.12; p.shLZ = -0.14; p.shRZ = 0.14; p.elL = 0.35; p.elR = 0.35;
  const kk = kickEnv(hold, 'jolt', 0.06, 0.12, 0.5), s2 = kickEnv(hold, 'jolt', 0.6, 0.4, 1.4);   // the arc: a start, then a sag
  p.shLX += 0.12 * kk; p.shRX += 0.12 * kk; p.elL += 0.35 * kk; p.elR += 0.35 * kk; p.chestX -= 0.06 * kk; p.headX = (p.headX || 0) - 0.2 * kk;
  p.knL -= 0.12 * s2; p.knR -= 0.12 * s2; p.headX = (p.headX || 0) + 0.2 * s2;
  o.follow = true; o.lean = 0.06; break;
}
case 'lung': {       // deep in the throne, the mask over nose and mouth, breathing with the lung
  recline(p, B, o, px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1); p.headX = (p.headX || 0) - 0.1;
  const strike = hold.m === 'break' || hold.m === 'panic' || hold.m === 'terror';
  if (!strike && Number.isFinite(hold.bp)) p.chestX -= 0.035 * (hold.bp * 2 - 1);                  // with the lung's phase
  else if (strike) { p.chestX -= 0.05 * Math.sin(t * 0.5 * TAU + ph); p.headX = (p.headX || 0) - 0.25; o.gaze = [0.5 * Math.sin(t * 2.3), 0]; }
  const kk = kickEnv(hold, 'stutter', 0.1, 0.2, 1.0); if (kk) p.headX = (p.headX || 0) - 0.2 * kk;
  o.lids = strike ? 1 : Math.min(o.lids, 0.5); break;
}
case 'orrery': {     // reclined on the couch (its tilt in hold.rc), arms out on the rests, inner elbows up
  recline(p, B, o, px, Number.isFinite(hold.rc) ? hold.rc : 0.45, 0.15, 0.6);
  p.shLX = 0.12; p.shRX = 0.12; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 0.15; p.elR = 0.15;
  const d = c01(hold.drn);                                          // the bowl filling: quicker breath, a shiver
  breathe(p, t, ph, 0.25 + 0.2 * d, 0.015);
  if (d > 0.6) { const q = Math.sin(t * 40 + ph) * 0.012 * d; p.elL += q; p.elR -= q; }
  if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // her eyes on the outer band
  break;
}
case 'spinneret': {  // standing, her back to the board, arms low and out on the spars
  stand(p); p.spineX += 0.03;
  const low = !!hold.rest;                                          // spars lowered: arms rest
  p.shLX = 0.12; p.shRX = 0.12; p.shLZ = low ? -0.2 : -0.38; p.shRZ = low ? 0.2 : 0.38; p.elL = low ? 0.3 : 0.12; p.elR = p.elL;
  const pump = Math.sin(t * 0.5 * TAU + ph); p.elL += 0.08 * Math.max(0, pump); p.elR += 0.08 * Math.max(0, pump);   // the pump reflex
  p.headY = (p.headY || 0) + 0.25 * Math.sin(t * 0.15 * TAU + ph);   // following the spindles
  if (md.talk) o.talk = Math.max(o.talk, 0.4);                      // whispering across the aisle
  o.follow = true; break;
}
case 'thorn': {      // reclined in the trunk-chair, arms a little out on its arms; the fever moves her
  recline(p, B, o, px, 0.42, 0.2, 0.75); p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.2; p.shRZ = 0.2; p.elL = 0.9; p.elR = 0.9;
  const f = c01(hold.tmp);                                          // 0 at 37 C .. 1 at 38.5 C
  if (f > 0.4) { const q = Math.sin(t * 38 + ph) * 0.015 * f; p.elL += q; p.elR -= q; p.chestX -= q * 0.4; }   // a fine tremor
  if (f > 0.55) p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.12 * TAU + ph);                    // restless
  if (f > 0.6) { o.talk = Math.max(o.talk, 0.3); o.lids = Math.min(o.lids, 0.4); }                 // murmuring, half asleep
  break;
}
case 'bellows': case 'bloom': case 'somnarium': {   // lying on her back
  lieBack(p, o);
  if (k === 'bellows') { p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.shLZ = -0.12; p.shRZ = 0.12; o.gaze = [0, 0.6]; }   // the bolster; eyes on the flasks
  if (k === 'bloom') { p.shLZ = -0.15; p.shRZ = 0.15; const a = c01(hold.ach) * Math.max(0, Math.sin(t * 0.1 * TAU + ph)); p.knL -= 0.12 * a; p.knR -= 0.12 * a; p.hipLX += 0.05 * a; p.hipRX += 0.05 * a; o.gaze = [0, 0.7]; }
  if (k === 'somnarium') { p.shLZ = -0.06; p.shRZ = 0.06; p.neckX = 0.08; if (hold.m !== 'watch') o.lids = 0;
    const turn = Math.sin(t * 0.007 * TAU + ph * 3); if (Math.abs(turn) > 0.7) p.headY = (p.headY || 0) + 0.3 * Math.sign(turn); }   // a sleeper's slow shift
  break;
}
case 'orchard': {    // reclined at 30 degrees facing the tree, forearms in cuffs, the line in her left forearm
  recline(p, B, o, px, 0.52, 0.2, 0.7); restArms(p, 0.35, 0.12, 1.05);
  if (md.talk) p.headY = (p.headY || 0) + 0.4 * side;
  if (Math.sin(t * TAU / 47 + ph) > 0.93) { p.shRX = 0.7; p.shRY = 0.55; p.elR = 1.7; }           // her hand going to the line, drawn back
  break;
}
case 'arbour': {     // the patient: lying on the sloped board (holdGroupMath raises her head), the hurt limb still in the cage
  lieBack(p, o); const L = hold.lim | 0;                            // 1 L forearm, 2 R forearm, 3 L shin, 4 R shin
  if (L === 1) { p.shLZ = -0.18; p.elL = 0.08; } if (L === 2) { p.shRZ = 0.18; p.elR = 0.08; }
  if (L !== 2) { p.shRZ = 0.25; p.elR = 0.35; }                     // her free hand at the board's edge
  breathe(p, t, ph, 0.45 - 0.2 * c01(hold.u), 0.03);                // hard breathing that slows as the bone knits
  p.headY = (p.headY || 0) + (L === 1 || L === 3 ? 0.35 : -0.35); o.lids = Math.min(o.lids, 0.5);
  break;
}
case 'healer': {     // the captive healer, standing at the board, both hands at work over the limb
  stand(p); p.shLX = 0.95; p.shRX = 0.95; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05; p.elL = 1.15; p.elR = 1.15;
  const a = Math.sin(t * 0.8 * TAU + ph); p.shLX += 0.04 * a; p.shRX -= 0.04 * a; p.elL += 0.06 * a; p.elR -= 0.06 * a;
  p.headX = (p.headX || 0) + 0.45; o.lean = 0.12; o.follow = true; break;
}
case 'inmost': {     // in the membrane hammock, arms at her sides, wrists in pulse-cuffs; holding calm, or not
  recline(p, B, o, px, 0.26, 0.1, 0.35); p.shLX = 0.05; p.shRX = 0.05; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.15; p.elR = 0.15;
  if (hold.m === 'calm' || hold.m === 'endure') { o.lids = 0; o.talk = Math.max(o.talk, 0.25); }   // eyes closed, lips moving
  else if (hold.m === 'panic' || hold.m === 'watch') p.headY = (p.headY || 0) + 0.3 * Math.sin(t * 0.2 * TAU + ph);
  break;
}
case 'lattice': {    // on the tall throne facing the ring, a filament net on her hair; eyes open, unfocused
  seat(p, B, o, px); restArms(p, 0.3, 0.1, 1.25); p.spineX += 0.06;
  const sac = Math.floor(t * 1.25 + ph);                            // a saccade every 0.8 s (deterministic)
  o.gaze = [((sac * 7919) % 13) / 13 * 0.5 - 0.25, ((sac * 104729) % 11) / 11 * 0.3 - 0.15];
  o.lids = Math.min(o.lids, 0.9); o.talk = Math.max(o.talk, 0.3);   // lips moving silently
  p.headX = (p.headX || 0) + 0.05 * Math.sin(t * 0.4 * TAU + ph);  // a slight nodding rhythm
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  o.look = false; break;
}
case 'galvanic': {   // on the stool in the half-shell, forearms forward in the troughs, palms on the plates
  seat(p, B, o, px); p.shLX = 0.8; p.shRX = 0.8; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.85; p.elR = 0.85;
  const kk = kickEnv(hold, 'fasc', 0.05, 0.05, 0.25); if (kk) { p.shRZ += 0.06 * kk; p.chestX -= 0.03 * kk; }   // a fasciculation
  const d = c01(hold.drn); p.chestX -= 0.15 * d; p.headX = (p.headX || 0) + 0.3 * d;                  // the slow slump
  if (md.talk) p.headY = (p.headY || 0) + 0.35 * side;
  break;
}
case 'stepmill': {   // climbing in place in her stall, hands on the rail in soft loops
  const w = Math.sin(m.phase || 0), wc = Math.cos(m.phase || 0);
  p.hipLX = 0.35 + 0.35 * w; p.hipRX = 0.35 - 0.35 * w; p.knL = -0.25 - 0.75 * Math.max(0, -wc); p.knR = -0.25 - 0.75 * Math.max(0, wc);
  p.anL = 0.1; p.anR = 0.1; p.hipLZ = -0.02; p.hipRZ = 0.02; p.pelvisY = 0; p.pelvisZ = 0; p.chestY = 0; p.spineZ = 0;
  p.shLX = 0.95; p.shRX = 0.95; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.85; p.elR = 0.85;
  p.headX = (p.headX || 0) + 0.2; o.lean = 0.12; o.follow = true; break;
}
case 'galley': {     // rowing on the bench, facing aft; the stroke phase from the oars (hold.u: 0 catch .. 0.45 finish .. 1)
  seat(p, B, o, px); p.hipLX = 1.35; p.hipRX = 1.35; p.knL = -1.15; p.knR = -1.15;
  if (hold.ship || sa > 0.7) { p.chestX -= 0.5; p.headX = (p.headX || 0) + 0.6; p.shLX = 0.9; p.shRX = 0.9; p.elL = 0.4; p.elR = 0.4; break; }   // slumped over the oar
  const u = Number.isFinite(hold.u) ? hold.u : (t * 0.4) % 1;
  const d = u < 0.45 ? u / 0.45 : 1 - (u - 0.45) / 0.55, e = d * d * (3 - 2 * d);      // 0 at the catch, 1 at the finish
  p.chestX += -0.32 + 0.44 * e; p.spineX += -0.18 + 0.23 * e;
  p.shLX = 1.45 - 0.9 * e; p.shRX = p.shLX; p.elL = 0.15 + 1.5 * e; p.elR = p.elL; p.shLZ = -0.12; p.shRZ = 0.12;
  p.knL += 0.1 * e; p.knR += 0.1 * e;                               // the legs drive
  if (hold.m === 'resist') { p.elL = 0.1; p.elR = 0.1; }            // arms rigid (the crown answers)
  p.headX = (p.headX || 0) + 0.2; break;
}
case 'yoke': {       // at the beam's end facing her partner, the jawbone bar across her shoulders, hands on its grips
  stand(p); p.shLX = 1.7; p.shRX = 1.7; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 2.0; p.elR = 2.0;
  const u = Number.isFinite(hold.u) ? hold.u : 0.5;                 // 1 = her end down
  const amp = hold.car === slot + 1 ? 1.2 : 1;                         // carrying for both: heavier
  const rest = hold.car && hold.car !== slot + 1;                      // the other carries: she stands slumped
  const b = rest ? 0.3 : u * amp;
  p.knL = -0.05 - 0.4 * b; p.knR = p.knL; p.hipLX = 0.25 * b; p.hipRX = p.hipLX; p.anL = 0.1 * b; p.anR = p.anL; o.lean = 0.05 * b;
  if (rest) { p.elL = 1.7; p.elR = 1.7; p.headX = (p.headX || 0) + 0.4; }
  o.follow = true; break;
}
case 'palate': {     // reclined in the fold of the gut, head back on a rest, forearms in shallow troughs
  recline(p, B, o, px, 0.35, 0.2, 0.75); p.shLX = 0.42; p.shRX = 0.42; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.95; p.elR = 0.95;
  p.headX = (p.headX || 0) - 0.25; p.neckX = 0.1;
  const cup = !!hold.cup, refuse = hold.m === 'resist' || hold.m === 'defiant' || hold.m === 'struggle';
  if (cup && refuse) { p.headY = (p.headY || 0) + 0.55; o.expr = ['disgusted', 0.6]; }             // she turns her face away
  else if (cup) { p.headX = (p.headX || 0) + 0.1; o.talk = 0.2; }                                    // a mouthful from the cup
  if (hold.u > 0.5) { o.lids = 0.2; o.expr = ['sad', 0.5]; }                                       // the taste of home (hx.u = home batch)
  break;
}
case 'mindseye': {   // reclined facing the slab, wrists cuffed, whiskers at her temples
  recline(p, B, o, px, 0.52, 0.2, 0.75); restArms(p, 0.35, 0.1, 1.1);
  o.gaze = [0.12 * Math.sin(t * 0.9 + ph), 0.25]; o.lids = hold.m === 'doze' ? 0.3 : Math.min(o.lids, 0.85); break;
}
case 'mirrorhands': {   // on the bench, forearms forward into the glass sleeves, her trade's motions on nothing
  seat(p, B, o, px); p.shLX = 1.0; p.shRX = 1.0; p.shLZ = -0.07; p.shRZ = 0.07; p.elL = 0.5; p.elR = 0.5; p.headX = (p.headX || 0) + 0.25;
  const sk = hold.sk | 0, a = t + ph;
  if (sk === 0) { p.shLY = 0.12 * Math.sin(a * 1.1 * TAU); p.shRY = -p.shLY; p.elL += 0.08 * Math.cos(a * 1.1 * TAU); }   // weaving
  else if (sk === 1) { p.elR += 0.22 * ((a * 0.7) % 1); p.elL = 0.6; }                                                       // carving: strokes toward her
  else if (sk === 2) { const k2 = Math.sin(a * 0.6 * TAU); p.shLX += 0.12 * k2; p.shRX += 0.12 * k2; p.elL -= 0.15 * k2; p.elR -= 0.15 * k2; }   // kneading
  else if (sk === 3) { p.shRY = 0.08 * Math.sin(a * TAU); p.elR += 0.08 * Math.cos(a * TAU); p.elL = 0.7; p.shLY = -0.15; }   // stitching
  else if (sk === 4) { const k2 = Math.sin(a * 0.35 * TAU); p.elL += 0.05 * k2; p.elR -= 0.05 * k2; p.shLY = -0.1; p.shRY = 0.1; }   // setting a bone
  else { p.elR += 0.06 * Math.abs(Math.sin(a * 1.4 * TAU)); p.shRY = 0.1; p.elL = 1.0; p.shLY = -0.2; }                     // strings
  if (hold.m === 'resist' && Math.sin(t * 0.4 + ph) > 0.8) { p.elL += 0.15; p.elR -= 0.15; }   // her quiet errors
  break;
}
case 'throatway': {  // curled in the padded capsule, knees drawn up, arms round them
  floorSit(p, B, o, px); p.hipLX = 2.05; p.hipRX = 2.05; p.knL = -2.3; p.knR = -2.3; p.spineX -= 0.08; p.chestX -= 0.13; p.headX = (p.headX || 0) + 0.5;
  const L = kickEnv(hold, 'launch', 0.1, 0.6, 1.0), sh = L || (hold.m === 'panic' || hold.m === 'terror' ? 1 : 0);
  if (L) p.chestX += 0.12 * Math.sin(hold.ka * 4.0) * L;            // rocked at the launch
  if (sh) { p.shLX = 1.8; p.shRX = 1.8; p.elL = 2.3; p.elR = 2.3; p.shLY = -0.3; p.shRY = 0.3; }      // arms over her head
  if (hold.u > 0.5) { p.hipLX = 1.6; p.hipRX = 1.6; p.knL = -1.6; p.knR = -1.6; p.headX = (p.headX || 0) - 0.4; }   // opened: uncurling
  o.look = false; break;
}
case 'vigil': {      // standing in the glass, wrists in soft bands at her sides, a ribbed rest at her neck
  if (hold.perch) { seat(p, B, o, px); o.hipsY = B.legLen * 0.82; p.hipLX = 0.55; p.hipRX = 0.55; p.knL = -0.55; p.knR = -0.55; }   // half-sitting on the perch
  else { stand(p); p.pelvisZ = 0.03 * Math.sin(t * 0.08 * TAU + ph); }                            // small weight shifts
  arms(p, 0.06, 0.08);
  if (hold.m === 'watch') p.headY = (p.headY || 0) + 0.22 * Math.sin(t * 0.13 * TAU + ph);      // scanning as shapes pass
  if (hold.m === 'shield' || hold.m === 'silence') { p.headX = (p.headX || 0) + 0.35; o.lids = 0.1; }   // eyes averted (hood, or her choice)
  else o.lids = Math.min(o.lids, 0.6);                              // narrowed against her own light
  if (Array.isArray(hold.gz)) o.gaze = hold.gz;                     // a slide of the eyes (guiding)
  o.follow = !hold.perch; o.look = false; break;
}
case 'ganglion': {   // in the narrow seat against the spine-plate, palms flat on the two plates at her sides
  seat(p, B, o, px); p.spineX += 0.04; p.shLX = 0.2; p.shRX = 0.2; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.45; p.elR = 0.45;
  const g = kickEnv(hold, 'sig', 0.04, 0.04, 0.12); if (g) p.headY = (p.headY || 0) + 0.06 * g * (Math.sin(hold.ka * 50) > 0 ? 1 : -1);
  const sc = kickEnv(hold, 'scream', 0.15, 2.0, 0.8);
  if (sc) { p.headX = (p.headX || 0) - 0.45 * sc; p.neckX = 0.25 * sc; o.expr = ['scared', sc]; o.talk = sc; }
  o.lids = sc ? 1 : Math.min(o.lids, 0.4); o.gaze = [0.1 * Math.sin(t * 7 + ph), 0]; o.talk = Math.max(o.talk, 0.3); o.look = false; break;
}
```

`LIE_SHELF = {doze, limp, faint, dream, haze, drift, despair}`; `GRILLE_SHELF = {talk, plead, call, defiant, struggle,
panic, terror, watch}` (watch: on 3 in 10 women, by her own phase `ph`, else sitting).

### 5.4 The tables round the switch

* `HOLD_KINDS` += the 31 keys above (`carousel shelfward lavage drover consoler mimic lexicon ignition lung orrery spinneret
  thorn bellows bloom orchard arbour healer inmost lattice murmur galvanic stepmill galley yoke palate somnarium mindseye
  mirrorhands throatway vigil ganglion`).
* `HEAD` += `{lung .5, orrery .7, thorn .8, bellows .6, bloom .6, orchard .9, arbour .6, inmost .5, lattice .6, murmur .6,
  mimic .6, mindseye .5, palate .8, somnarium .5, vigil .5, ganglion .5, throatway .7}`.
* `holdLying(hold)`: berth, cradle (as today), bellows, bloom, somnarium, arbour; shelfward when `hold.m` is in
  `LIE_SHELF`. `entities.js:856` and `game.js:576` call `holdLying` instead of their own copies (one rule, three users).
* `RECLINE = {lung .45, thorn .42, orchard .52, inmost .26, palate .35, mindseye .52, orrery .45}` (`hold.rc` wins);
  `holdGroupMath(m, hold, out)` returns `{rx, rz, pivot, ox, oy, oz}`: today's cradle and sling cases; RECLINE kinds `rx`
  about the hips' height (`pivot = (px(0.04) + B.legD * 0.3) * s`); `arbour` `rx = 0.35` about `(B.hipsD/2 + B.hipsZ +
  0.1) * s` (the lying body's hips: raises her head 20 degrees); `shelfward` on the grille modes `oz = -0.55` (toward the
  grille), on `despair` `rz = 1.45` (on her side, like the cradle) - eased by the same `1 - exp(-4 dt)`; `holdGroup`
  applies it to `m.group` and puts everything back on a null hold (exact zeros, as tested).
* `holdSpeed(hold)`: wheel (as today); `lavage` `hold.sp ?? 0.25`; `drover` `hold.sp ?? 0.9` (0 when `sat`); `stepmill`
  `hold.sp ?? 0.45`; `shelfward` 0.5 while `|m.holdTurn.oz - target| > 0.05` (a few steps to the grille), else null;
  everything else null.

### 5.5 The neutral envelope (G9; `test_hollow_people.py`, every kind x every one of the 32 modes x sg, sa in {0, 1})

| measure | allowed | why |
|---|---|---|
| `hipLZ`, `hipRZ` | within +/-0.08; `hipLZ - hipRZ` >= -0.16 | legs together |
| `hipLX`, `hipRX` | -0.6 .. 2.4; `abs(hipLX - hipRX)` <= 0.9 | strides, seats, knees drawn up only |
| `knL`, `knR` | -2.45 .. 0.05 | |
| `shLZ` / `shRZ` | -0.7 .. 0.2 / -0.2 .. 0.7 | arms never wide |
| `shLX`, `shRX` | -0.6 .. 2.6 | arms forward or up in front (bars, grips, a brow) |
| `spineX + chestX + lean` | >= -0.75 | never bent over (the Galley's catch is -0.55) |
| `lie` | 0 or 1 only for the lying kinds (and shelfward's lying modes) | |
| group turn | `rx` 0..0.65, `abs(rz)` <= 1.6 only for the curled kinds | |
| `lie = 1` | `hipLX, hipRX` <= 1.7 and the hip abduction rule above | no spread legs lying |
| every value | finite; unknown kinds and modes stand still (as today) | |

**Verified.** The helpers of 5.1 and the cases of 5.3, exactly as written here, were patched into a scratch copy of the
wave-0 `poses.js` (`sys/client/proto/poses_proto.mjs`; nothing written to the repository) and evaluated 215 160 times with
`node` (`proto/envelope.mjs`): every new kind x the 32 modes and an unknown one x `sg`, `sa` in {0, 1} x the kind's device
extras (stations, phases, recline angles, trades, fever, carrier, perch, cup, limb, drain) x its kicks at six ages x nine
times. Every target is finite and inside the envelope of 5.5; no non-lying kind lies. `proto/sample.mjs` prints sample
joints (the Lung reclined with hips at 1.37 rad and knees at -1.15; the Galley's catch at a forward lean of -0.5 and its
finish at +0.17; the Yoke's knees at -0.45 with her end down; the Throatway curl at hips 2.05 and knees -2.3).

---------------------------------------------------------------------------------------------------------------------

## 6. The 33 kinds, model by model

Shared vocabulary for this section: generators are section 1's, materials section 2's (`chitin bone flesh metal sinew
throat resin cart` lit; `glass memb fluid vein glyph haze glow glowSoft cryst tex` special); `S(k)` = a `seat` geometry
of `SEATS[k]`; "skinned" = one mesh whose rigid pieces move by a bone palette (2.3 `SKIN`, below); `B(s)` = the body
accessor of slot `s` (`D._body(dev, s)`: the same `point(joint, [x,y,z] skin px, out)` / `quat(joint, out)` whether she is
a live model or a crowd figure, so every attachment is written once); "cuffs" = `D._cuffs(...)`: soft chitin rings with a
glow seam at the wrists or ankles from `B(s)` (instanced, one draw per device for all its cuffs). Glows are always
`toward(cur, want, 0.2)`; phases are integrated per device (`dev.ph`, `dev.sm.*`) from rates, never read from the clock.

**Rigid skinning (`SKIN`, added to 2.3).** Articulated machines (arms, oars, fingers, branches, blades, a beam and its
piston, drum segments) are built as ONE geometry per material whose vertices carry `aK` = the index of the piece they
belong to; the vertex program does `p = uBones[int(aK + 0.5)] * p; n = mat3(uBones[...]) * n` with `uBones` a per-device
array of 24 `Matrix4` (allocated in `build`, written in `frame`). Six arms of three bones and their six instruments are
then 2 draws (bone, chitin), not 26. Programs: LIT+SKIN (+1; the total stays <= 32).

**Generic states (the manager, for every kind).** `st.fault` (a worn device: its rhythms stutter - the manager runs the
kind's `frame` with `f.dt * (0.55 + 0.45 * DP.flickerAt(t * 0.5, seed))` - and an amber warning ember pulses at `at`,
0.5 Hz +/-22 %); `st.broken` (dark: glows to 0.1, living parts frozen where they stopped, membranes slack at 0.85 scale);
`st.gr` 0..1 while a device grows into a reserved alcove (the Root Bloom's work: its static body drawn at scale
`0.35 + 0.65 * gr` from its root point under a breathing membrane caul (`memb`, BREATHE) that thins and splits away above
0.9; living parts appear at 0.95); `st.dorm` (a dormant shell in a reserved alcove: only the caul, closed and dim). The
selection's repair, growth and decline are seen, not just counted.

### 6.0 Footprints, anchors, seats and budgets [I-2, I-6]

Local frame: origin the anchor cell's floor centre, `-z` the facing, `+x` right, metres. Reserved cells are inclusive
ranges relative to the anchor cell (x, y, z). Seat frames `[x, y, z, yaw]`: yaw relative to the facing (0 faces -z, `PI`
faces +z, `-PI/2` faces +x, `PI/2` faces -x). Budgets: draws near / far, triangles near.

| # | kind | deck | tier | anchor (shape) | reserved cells x / y / z | at | low | lod (overrides) | batch | seats | hold.k | budget |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | carousel | 1 | hero | the hub (cube) | -3..3 / 0..6 / -3..3 | 0, 1.4, 0 | | build 96, full 60, any 110 | | moving (6.1) | carousel | 10 / 5 / 28k |
| 2 | tally | 1 | fixture | console before the drum (carpet) | -1..1 / 0..4 / 0..2 | 0, 2.2, 1.1 | | any 90 | | - | - | 6 / 2 / 9k |
| 3 | shelfward | 1 | row | niche 0's floor (carpet) | 0..9 / 0..1 / 0..1 | 4.5, 1, 0.5 | | build 72, full 40, any 80, crowd 14 | yes | `[i, 0.06, 0.5, 0]`, i 0..9 | shelfward | 5 / 2 / 8k |
| 4 | censer | 1 | fixture | floor console (carpet) | console 0/0/0 + body round `g.h` | `g.h - [0, 2.6, 0]` | 0 | any 100 | | - | - | 8 / 3 / 10k |
| 5 | carillon | 1 | fixture | drum console on the balcony (carpet) | console + the well (LAYOUT) | `g.c - [0, 1.5, 0]` | `g.c.y - 4.2` | any 110; span well | | - | - | 9 / 3 / 12k |
| 6 | lavage | 1 | hero | the lane's entry (carpet) | -1..1 / 0..3 / -16..0 | 0, 1.3, -8 | | build 96, full 56, any 100 | | moving (6.6) | lavage | 10 / 4 / 20k |
| 7 | drover | 1 | hero | the ring's centre (carpet) | -3..3 / 0..7 / -3..3 | 0, 2.2, 0 | | build 90, full 56, any 100; span well | | moving (6.7) | drover | 9 / 4 / 14k |
| 8 | consoler | 1 | standard | her cell (carpet) | -1..0 / 0..2 / 0..1 | -0.45, 0.9, 0.2 | | | yes | `[0, 0.46, 0.2, 0]` | consoler | 7 / 2 / 7k |
| 9 | mimic | 1 | standard | her seat (chair) | -1..1 / 0..2 / -3..0 | 0, 1.1, -0.9 | | | | `[0, 0.46, 0, 0]` | mimic | 7 / 3 / 7k |
| 10 | lexicon | 1 | standard | her seat (chair) | -1..1 / 0..3 / -1..0 | 0, 1.0, -0.4 | | | | `[0, 0.46, 0, 0]` | lexicon | 8 / 3 / 7k |
| 11 | ignition | 1 | hero | the spire's base (cube) | -3..3 / 0..(3 + g.sp) / -3..3 | 0, 2.5, 0 | | build 96, full 60, any 110; span well | | `[2.4 sin f, 0.36, -2.4 cos f, PI - f]`, f = PI/4 + k PI/2 | ignition | 13 / 5 / 24k |
| 12 | lung | 1 | hero | the column axis under its ceiling (chain) | r <= 3 from the axis, -9..0 + the throne ring | 0, -4.6, 0 | `g.land` | build 110, full 70, any 130, imp 200; span column | | `[R sin f, land + 0.42, -R cos f, PI - f]`, f = PI/6 + k PI/3 | lung | 12 / 5 / 30k |
| 13 | orrery | 2 | standard | the couch (carpet) | -1..1 / 0..3 / -1..1 | 0, 1.3, 0 | | | yes | `[0, 0.55, 0.15, 0]` | orrery | 8 / 3 / 9k |
| 14 | spinneret | 2 | standard | her stand (carpet) | -1..1 / 0..2 / -1..0 | 0, 1.3, -0.4 | | | yes | `[0, 0.06, 0, 0]` | spinneret | 8 / 3 / 8k |
| 15 | thorn | 2 | standard | the chair (carpet) | -2..2 / 0..3 / -1..2 | 0, 1.6, 0.4 | | | yes | `[0, 0.55, 0, 0]` | thorn | 9 / 3 / 12k |
| 16 | bellows | 2 | row | the bed (carpet) | 0 / 0..2 / -1..1 | 0, 0.9, 0 | | crowd 20 | yes | `[0, 0.62, 0.05, PI]` | bellows | 6 / 2 / 7k |
| 17 | bloom | 2 | standard | the trough (carpet) | -1..1 / 0..2 / -2..1 | 0, 1.2, 0 | | | | `[0, 0.5, 0.05, PI]` | bloom | 8 / 3 / 9k |
| 18 | orchard | 2 | hero | the trunk's foot (carpet) | -3..3 / 0..4 / -3..3 | 0, 1.5, 0 | | crowd 20 | | `[1.9 sin f, 0.55, -1.9 cos f, PI - f]`, f = k PI/3 | orchard | 9 / 3 / 14k |
| 19 | arbour | 2 | standard | the board (carpet) | -1..1 / 0..2 / -1..1 | 0, 1.0, 0 | | | | `[0, 0.62, 0.05, PI]`, `[0.85, 0, 0.1, PI/2]` | arbour, healer | 9 / 3 / 10k |
| 20 | inmost | 2 | hero | the column axis under its ceiling (chain) | r <= 3.2, -8..0 | 0, -3.6, 0 | -7.6 | build 110, full 70, any 130, imp 200; span column | | `[0, -3.4, -0.9, 0]` | inmost | 11 / 5 / 30k |
| 21 | lattice | 2 | hero | the vault's centre (carpet) | -4..4 / 0..5 / -4..4 | 0, 2.2, 0 | | | | `[2.6 sin f, 0.62, -2.6 cos f, PI - f]`, f = k PI/3 | lattice | 9 / 4 / 16k |
| 22 | murmur | 2 | standard | her seat (chair) | 0 / 0..2 / -1..0 | 0, 1.1, -0.2 | | | | `[0, 0.46, 0.05, 0]` | murmur | 6 / 2 / 6k |
| 23 | galvanic | 3 | hero | cell 0 (carpet) | 0..9 / 0..2 / -1..0 | 4.3, 1.0, -0.2 | | build 80, full 50, any 90, crowd 20 | | `[i, 0.48, 0.05, 0]`, i 0..7 | galvanic | 9 / 4 / 14k |
| 24 | stepmill | 3 | hero | stall 0 (carpet) | -1..6 / -2..2 / -1..1 | 2.5, 0.8, -0.3 | -1.6 | | | `[i, 0.46, -0.52, 0]`, i 0..5 | stepmill | 8 / 3 / 14k |
| 25 | galley | 3 | hero | the hull's centre (carpet) | -3..3 / 0..4 / -4..4 | 0, 1.2, 0 | | build 90, full 56, any 100 | | `[s 1.3, 0.46, Z, PI]`, s = -1 for i < 4 else 1, Z = (-1.6, -0.55, 0.5, 1.55)[i % 4] | galley | 9 / 4 / 20k |
| 26 | yoke | 3 | hero | the skull pivot (cube) | -6..6 / -1..3 / -2..2 | 0, 1.4, 0 | -1.2 | build 96, full 60, any 110 | | `[-5.6, 0, 0, -PI/2]`, `[5.6, 0, 0, PI/2]` | yoke | 8 / 3 / 14k |
| 27 | palate | 3 | standard | her seat (chair) | -3..3 / 0..3 / -1..1 | 0, 1.4, 0.3 | | | yes (by `g.seg`) | `[0, 0.55, 0.1, 0]` | palate | 8 / 3 / 12k |
| 28 | somnarium | 3 | row | bed 0 (carpet) | 0..3 / 0..2 / -1..1 | 1.6, 1.0, 0 | | crowd 20 | yes | `[1.05 i, 0.62, 0.05, PI]`, i 0..3 | somnarium | 6 / 2 / 8k |
| 29 | mindseye | 3 | standard | her seat (chair) | -1..1 / 0..2 / -2..0 | 0, 1.2, -0.7 | | | | `[0, 0.55, 0.1, 0]` | mindseye | 7 / 3 / 7k |
| 30 | mirrorhands | 3 | standard | her bench (stool) | -1..1 / 0..2 / -1..0 | 0, 1.0, -0.3 | | | | `[0, 0.48, 0.1, 0]` | mirrorhands | 6 / 2 / 6k |
| 31 | throatway | all | standard | the platform (carpet) | -1..1 / 0..2 / -1..1 (+ its run) | 0, 1.0, 0.2 | | | yes | `[0, 0.42, 0.25, 0]` | throatway | 9 / 3 / 10k |
| 32 | vigil | all | row | the glass's floor (carpet) | 0 / 0..2 / 0 | 0, 1.1, 0 | | full 40, any 80, imp 160 | yes | `[0, 0.08, 0.02, 0]` | vigil | 7 / 2 / 5k |
| 33 | ganglion | all | standard | her seat (chair) | -1..1 / 0..3 / 0..2 | 0, 1.5, 0.6 | | | yes | `[0, 0.48, 0.05, 0]` | ganglion | 8 / 3 / 9k |

Anchors on the floor everywhere (the player always has a cell to aim at); the censer, carillon, lung and inmost bodies
also get `pick` boxes (3.12). Every anchor's stand cell (the Keepers' and Wrights' place, server `stand`) is the cell in
front of it unless LAYOUT says otherwise; the chores' service points (section 7) are within 1.3 m of a stand.

### 6.0b The visual state contract [I-4]

The keys the browser reads in `tile.st` (besides the generic `on`, `fault`, `broken`, `gr`, `dorm`), their range and the
step the server quantises them to (a push happens only when a stepped value changes, at most every 1.2 s). Counters
(`#`) increase by one per event and wrap at 1000. Bitmasks are integers. Missing keys read as 0 / off.

| kind | keys (range, step) |
|---|---|
| carousel | `k` wheel step 0..5; `tq` torque 0..1 (0.1); `act` active stations (6 bits); `mute`; `pane` (0/1); `jam`; `lock` |
| tally | `c` [green, amber, red, violet, dim] fractions (0.05 each); `sort` #; `tg` tangled; `dimv` # (a vial dimmed) |
| shelfward | `g` grilles open (10 bits); `w` mainspring 0..1 (0.1); `sp` spouts; `lamp` 0..1 (0.25); `dq` disquiet 0..1 (0.1); `bled`; `jam` (10 bits jammed open) |
| censer | `dq` 0..1 (0.1); `hz` haze 0..1 (0.25); `ch` charge 0..1 (0.1); `cap`; `crack`; `br` # (breaths) |
| carillon | `wedge`; `muf` (16 bits); `scr`; `call` # (the `hollow_peal` fx carries the sequence) |
| lavage | `d` metres moved 0..24 (0.1); `v` m/s 0..0.3 (0.02); `vap` 0..1 (0.25); `ht` 0..1 (0.25); `jam`; `n` walkers 0..4 |
| drover | `a` boom angle at the push (0.01 rad); `w` rad/s 0..0.55 (0.01); `sup` (6 bits); `sat` (6 bits); `jam`; `slip` # |
| consoler | `hum` 0..1 (0.1); `vc` 0 plain / 1 kept voice; `hand` 0 lifted / 1 resting; `ph` # (a phrase spoken through it) |
| mimic | `rec` 0..1 (0.05); `cov`; `dim` 0..1 (0.25); `spoil`; `mask` (a Mask sits behind) |
| lexicon | `it` item key or ''; `rt` -1 / 0..4 route; `q` queue 0..9; `salt` |
| ignition | `ch` charge 0..1 (0.02); `bs` belt 0..1 (0.1); `gnd` (4 bits); `slip`; `bleed` |
| lung | `ph` breath phase at the push 0..1 (0.05); `per` breath period 6..14 s (0.5); `rh` rhythm 0..1 (0.05); `pn` pneuma 0..1 (0.05); `mask` (6 bits worn); `still`; `ease`; `stut` # |
| orrery | `sp` ring speed 0..1 (0.05); `bowl` 0..1 (0.05); `tilt` 0..1 (0.1); `cw` counterweight shifted; `fl` flasks 0..4 |
| spinneret | `sp` 0..1 (0.1); `bob` 0..1 (0.05); `drip` 0..1 (0.1); `ten` 0..1 (0.1); `seal`; `snarl`; `rk` 0..6; `rest` |
| thorn | `tmp` 0..1 = 37.0..38.5 C (0.05); `fan` 0..1 (0.25); `dose` #; `press`; `fr` 0..1 (0.05); `vi` 0..6; `bind`; `gall` 0..1 (0.25) |
| bellows | `wv` wave rate 0..1 (0.1); `pr` 0..1 (0.1); `fl` 0..1 (0.05); `punct`; `back` |
| bloom | `mob` 0..1 (0.05); `col` 0..1 (0.05); `fl` [5] 0..1 (0.1); `sep` 0..1 (0.1); `chill`; `wth` withered flask -1/0..4 |
| orchard | `dr` [6] drip 0..1 (0.25); `fr` 0..1 (0.1); `tx` (6 bits transfusing); `warm` 0..1 (0.25) |
| arbour | `lim` 0..4; `knit` 0..1 (0.05); `cg` cage 0..1 (0.25); `fing` 0..1 (0.25) |
| inmost | `bpm` 40..140 (2); `fl` flow 0..1 (0.05); `tp` temper 0..1 (0.05); `ho` handover; `stop`; `bleed` |
| lattice | `sum` 0..1 (0.05); `cons` 0..1 (0.05); `cnt` # (consensus); `mind` (6 bits); `pause`; `fal` |
| murmur | `ph` # (phrase); `hope` 0..1 (0.25); `cut` (bits per hall vein) |
| galvanic | `cur` 0..1 (0.05); `cells` (8 bits closed); `br` (8 bits bridged); `open`; `pile` 0..1 (0.1); `q` [8] 0..1 (0.1) |
| stepmill | `w` drum rad/s 0..1.2 (0.05); `jam`; `stall` (6 bits stopped); `n` 0..6 |
| galley | `sr` strokes a minute 0..30 (1); `sap` 0..1 (0.05); `ship` (8 bits); `cpl` 0/1; `rel` 0..1 (0.25) |
| yoke | `sr` strokes a minute 0..24 (1); `lock`; `car` 0..2; `cis` 0..1 (0.05); `vlv`; `bias` 0..1 (0.25) |
| palate | `bt` batch 0..1 (0.1); `home`; `cup`; `gel` 0..1 (0.1); `sour` |
| somnarium | `stage` four digits '0'..'3'; `dim` 0..1 (0.25); `warm` 0..1 (0.25); `sh` shift 0..1 (0.05); `wake` (4 bits) |
| mindseye | `des` 0..1 (0.05); `rest`; `smear`; `tools` [<= 4 item keys]; `kind` the bottleneck kind key |
| mirrorhands | `sk` 0..5; `rec` 0..1 (0.05); `scr`; `rest` |
| throatway | `dock` 0 empty / 1 closed / 2 open; `ir` 0..1 (0.25); `pn` 0..1 (0.1); `lock`; `bleed`; `who` 0 / 1 captive / 2 goods |
| vigil | `lt` 6..14 (0.5); `fl` flicker 0..1 (0.1); `rel` 0 sending / 1 averted / 2 blind; `perch`; `shade`; `hood`; `loop`; `open` |
| ganglion | `nv` 0..1 (0.05); `fe` 0 calm / 1 fear / 2 anger / 3 hope; `fid` 0..1 (0.1); `sh` shunted; `gnd` grounded; `damp` |

Every key here has a client reader; the registry-sync test (11.1) fails on a key published by the server but read by no
kind (with a list of server-only keys it may ignore) and on a key the client reads that no server kind publishes.

### Deck 1 - The Fold

#### 6.1 `carousel` - Grading Carousel (hero)

*Silhouette.* A 5 m turntable of black chitin scales round a column of stacked vertebrae, six upright ribbed cradle-plates
on its rim, each holding a standing woman who faces outward; above, a chitin crown hangs from the dome with six folded
bone arms, each ending in an instrument; a ring of yellowed ratchet teeth round the column's foot, a curved pawl biting it.

*Static `base`.* bone: the column (`vertebralArch` vertical y 0..5.2, pitch 0.2, scale 1.6), the ratchet ring (36 teeth,
`plates` round a circle r 0.62 at y 0.55, curl 0.6), a capstan bar through the column at y 1.0 (two `spar`s, 0.9 m each
way: the Keepers' hand-turn); chitin: the crown (`sweep` circle r 2.3 at y 5.2, r 0.09, `RIBBED(6, 0.2)`), six arm roots,
the floor collar ring (r 2.6, y 0.05); glow: a seam along the collar and six keystone glyph dots on the crown. Part
`wheel` (turns about y): chitin the deck disc (`lathe` r 2.5, 0.28 thick, 36 radial `plates` on top), six spokes (`spar`
hub to rim); bone six cradle-plates (each a curved ribbed panel 0.7 x 1.9 m: 7 horizontal `ribTube` ribs between two
`spar` uprights, standing at r 2.15 with its back to the hub), six weighing discs (r 0.3) at their feet, the cuff struts.

*Living.* Skinned arms (bone, chitin; 6 arms x 3 bones + 6 instrument pieces + the pawl + the bell pendulum = 26 > 24:
the pawl and pendulum go in a second palette - two skinned meshes per material are still 4 draws, so use 2 meshes of 13
bones: arms 0-2 and arms 3-5 each with their instruments; the pawl rides with arm 0's palette, the pendulum with arm 3's).
Instruments: 0 calipers (two curved bone jaws) and the weighing disc's glow; 1 the lancet cup with five glass threads
(fluid, `vessel` threads 0.6 m, `uMode 0`, `blood`); 2 the breath horn (`horn`, its bell before her face) and grip bulb
(`gland`); 3 the startle bell (a bone bell on a pendulum, behind her at the hub side); 4 the lantern pane (glass 0.5 x 0.7
in a bone frame; its face a `tex` drawing of a schematic - bones, vessels, a heart, two lungs, never her outline or
surface - from a 128 x 192 canvas made once, the heart mark pulsing 1.1 Hz +/-20 %); 5 the bander (a chitin ring clamp).
Cuffs: 12 (two a plate) on short struts at her hips.

*Rhythms.* Wheel angle `A`: on a change of `st.k` from k0 to k1 (forward, mod 6) a swing of `(k1 - k0) * 60 deg` over
`T = tq >= 0.3 ? 1.2 : 3.6` s with `ease = 1 - (1 - u)^3`, then a settle `2 deg * exp(-4 tau) * sin(2 PI 1.6 tau)` for
0.8 s; the pawl lifts and drops over each tooth (`0.25 * abs(sin(6 PI u_step))`), one ratchet clack a tooth (<= 10/s).
Station `i` is at `phi_i = i * 60 deg`; the slot at it is `s = (i - k) mod 6`. Arm `i` unfolds (IK over 2 s, `D._ik`) when
bit `i` of `st.act` is set, to its target in that slot's frame: 0 calipers over her head (`[0, 2.0, 0.25]` from her seat,
her local frame) and the disc's glow; 1 the cup at her right hand (`[0.25, 0.95, -0.2]`); 2 the horn's bell 0.2 m before her
mouth, the bulb at her left hand; 3 the bell 0.6 m behind her head; 4 the pane at her left, turned to her (`[-0.55, 1.4,
-0.1]`); 5 the clamp at her right wrist. Folded arms breathe +/-2 deg at 0.12 Hz (seeded). Threads fill `uLevel` 0 -> 1 over
8 s while arm 1 is at work (reset when its slot changes). The bulb swells with her breath (0.3 Hz, scale 1 +/- 0.06). The
pendulum swings 0.5 Hz, +/-25 deg; a `hollow_startle {pos, slot}` fx strikes it and kicks `start` on that slot's woman.

*States.* Empty plate: cuffs open and hanging, disc dark. `jam`: the pawl wedged at 0.5, an amber ember at the tooth, no
swing. `lock` (a release step): the pawl locked, an amber ring round the column. `mute`: the clapper bound with sinew,
the bell does not swing. Power under 0.3: arms sag toward folded at 0.1 rad a second; under 0.05 the wheel cannot turn.

*hx.* `st` = the station index of slot `s` (`(s + k) mod 6`). *Stand-in.* `{on: 'endure', off: 'watch', night: 'doze',
mix: [['talk', .15], ['despair', .1], ['watch', .2]]}`. *Carried.* `slotFrame`: `f = A + s * 60 deg`, position `(2.15 sin
f, 0.32, -2.15 cos f)` in the device frame, yaw `-f` (facing out). *Beacons.* `[0, 5.2, 0, 1.4, 'glow']`, `[0, 0.6, 0,
1.0, 'glow']`. *Band.* After station 5 she wears the band: person.js `setBand(on)` (a chitin bracelet with a green seam
over her right sleeve) from the snapshot's `band: 1` [I-13, optional].

#### 6.2 `tally` - Tally Spindle (fixture)

*Silhouette.* In a high niche, a tall drum of hundreds of small glass vials turns slowly on a bone spindle; each vial glows
its wearer's state; glyph swarms crawl over it when the Cantor re-sorts.

*Static.* bone: the spindle (`spar` y 0.2..4.2, r 0.06, knobs 5), two bearing collars; chitin: the drum's frame (two
rings r 0.85 at y 0.9 and 3.5, 24 vertical staves `ribTube` r 0.015); the console plinth at the anchor (a chitin lectern
0.9 high with a glyph strip - glow). Part `drum` (turns): 240 vial sockets (merged small `cyl` cups, chitin).

*Living.* Vials: one InstancedMesh of 240 small `vessel` glasses (glassF, one pass) + one InstancedMesh of 240 inner
glows (`glowSoft` discs, additive, instance colour): the vial colours come from `st.c` (fractions green / amber / red /
violet / dim) distributed over the 240 vials by a seeded permutation (the same vials keep their colour while the counts
hold; a count change re-colours the fewest vials). Each vial's colour moves toward its target by <= 0.2 a frame (watched:
additive instance colours). Glyph swarm: a `glyphBand` (r 0.9, h 2.6, glyph, `uI` 0) brought up to 0.6 for 6 s whenever
`st.sort` changes, scrolling at 0.3 cells a second, then down.

*Rhythms.* Drum 0.05 rad/s (stopped when `tg`); a `hollow_missing {pos}` (or `dimv` change) fades one vial to dim over
2 s and swells the swarm. *Beacons.* `[0, 2.2, 1.1, 1.6, 'glow']`. *Sound.* glassy ticking as vials pass the console
(0.3 Hz), a chime on `hollow_missing`.

#### 6.3 `shelfward` - Shelf Ward (row; one tier of ten niches)

*Silhouette.* A tier of ten niches cut into ribbed bone, each 1 wide, 2 high, 2 deep, shut by a black ribbed grille; a
tendon feed-tube ripples along the tier's top, dripping into a small basin in each niche; a lintel glyph over each niche
with three bone tumblers; dull ember floor lamps under the tier's lip. Tier above tier, hundreds of faces at grilles.

*Static `base` (batched).* bone: 11 rib partitions (`ribCage`-style vertical ribs, 0.06 thick, at x = i - 0.5, y 0..2,
z -0.45..1.5), the lintel beam (`spar` along x at y 2.0) with ten blank bone plaques, 30 tumblers (small `cyl` drums,
three a niche, beside the lintel); chitin: the back wall plate (z 1.5), the grille rails (two `sweep`s
along x at y 0.05 and 2.0, z -0.47); flesh: the treadle plates (ten 0.9 x 1.9 plates at y 0.06, ribbed); glow: the floor
lamps (ten soft ovals under the lip, `lamp` colour ember #ff8a3a) and a seam under each grille rail.

*Living (per device).* Lintel glyphs (L0 only): one InstancedMesh of 30 small `glyph` quads on the plaques, three a niche,
the glyph index of each in its instance colour's red channel (`lockGlyphs(dev id + ':' + i, 3)`: the pattern a player
reads here and matches in the panel's lock). Grilles: one InstancedMesh of 10 grille panels (chitin, a geometry of 7 vertical ribbed bars and 3
cross-ribs, 0.95 x 1.95) sliding up by `1.9 * open_i` m (eased over 1.5 s; `open_i` from bit i of `st.g`); a jammed
grille (`jam` bit) stays up and leans 4 deg. Feed tube: one `ribTube` along x at y 1.85, z 1.2 (cart, `PERI`: a bulge every
20 s travelling the 10 m in 6 s, `uBA 0.03`), ten drip spouts (in the static part). Drips: one InstancedMesh of 10 small
`glowSoft` drops falling from each spout into its basin every `4 + seed % 3` s while `st.sp`. Treadles: their bob is in
the crowd (her own movement) - the plates are static.

*Rhythms.* Floor lamps `uI = 0.25 + 0.5 * lamp` with a 0.15 Hz +/-10 % breathing; the mainspring: a coil of chitin at the
tier's right end (static) with a glow band whose length shows `st.w`; `bled`: the coil's glow dark and sagging.

*hx.* none. *Stand-in.* The Shelf Wards are the factory's image of scale and almost all their women are stand-ins:
`{on: 'watch', off: 'watch', night: 'doze', mix: [['despair', .12], ['talk', .12], ['call', .04], ['endure', .2],
['listen', .1]]}` - so at any moment about half sit hugging their knees, a quarter lie, a fifth stand at the grille, a few
knock or reach toward the next niche; at night most lie. Disquiet (`st.dq`) shifts the mix toward `call`, `struggle`,
`talk` (`dq > 0.5`: x2). *Beacons.* `[4.5, 0.15, -0.3, 3.0, '#ff8a3a', lamp]`, `[4.5, 1.9, 1.2, 2.0, 'glow']`.
*Sound.* soft ticking of springs (when anyone moves), a grille rattle and sap hiss on `g` changes; with `dq > 0.6` a
faint knocking (hollow wood taps) at 1-2 Hz.

#### 6.4 `censer` - Lull Censer (fixture, hanging)

*Silhouette.* High over a ward a tall thurible-organ of black chitin and smoked glass swings slowly on a chain of
vertebrae; a crown of bone tines quivers; ribs contract and a pale violet-amber haze billows from gill-slits and sinks.

*Static (at the console).* chitin: the floor console (a lectern 1.0 high with a chain-pull handle: a `spar` lever and a
bone ring); glow: its glyph seam. Part `body` (swings, at `g.h`): bone the chain (`vertebralArch` 1.6 m down from `g.h`,
pitch 0.13); chitin the thurible (a `lathe` of an elongated urn 2.4 m tall, r up to 0.45, clad in `plates`), its ribs
(8 `ribTube`s down its sides); glass the reservoir window (`vessel`, the hush resin level `st.ch`, fluid `uMode 0`, colour
c0 .45 .3 .6 / c1 .7 .55 .35); gills: 6 vertical slits (dark throat material); 12 tines on the crown (bone, `SWAY`).
Ember: an inner `glowSoft` core seen through the gills.

*Living.* The body's pivot swings a pendulum `theta = 6 deg * sin(2 PI t / 8 + seed)` (stopped when `cap`); tines tremble
with disquiet (`SWAY` `uSw = 0.004 + 0.02 * dq`, `uPh += 2 PI * 7 dt`: a fine quiver of geometry, not of light); the ember
breathes at 0.2 Hz (`uI = (0.3 + 0.4 * ch) * pulseWave`). On a breath (`st.br` change, or `hollow_haze {pos, on: 1}`) the
ribs contract over 2 s (group scale x/z 1 -> 0.9 -> 1) and the haze starts: 12 `haze` quads (instanced) born at the gills,
drifting down and out over 120 s to a radius of 10 m and 1-2 m above the floor (each quad's path seeded), their strength
`uI` up toward `0.35 * hz` and down as `hz` falls (never above 0.35; tint `cfg.tint` or violet-amber #b48cff -> #e6a861).
`cap`: a chitin cap slid over the gills, the pendulum braked; `crack`: a dark crack across the reservoir glass, its level
sinking to 0 over 30 s (the resin drains into the console's grate).

*Beacons.* `[g.h + (0,-2.6,0), 1.0, '#e6a861', ember]`. *Sound.* chain creak at the swing's ends (0.25 Hz), a long gill
exhalation (filtered noise, 2 s) on a breath; with `dq` a faint rattling of tines.

#### 6.5 `carillon` - Calling Carillon (fixture, in the Bell-Well)

*Silhouette.* In a round light-well a peal of sixteen hollow bone tubes hangs from a ring of vertebrae; a knuckled chitin
striker sweeps round like a clock hand; at the balcony a pinned score-drum turns its pins; each struck tube swings and
its glyph band glows.

*Static.* bone: the ring (`vertebralArch` circle r 1.7 at `g.c`, pitch 0.18), the striker's hub; chitin: the console at
the anchor (the score-drum's cradle: two bone uprights and a chitin trough). Part `drum` (turns about x): a bone cylinder
1.2 m long, r 0.22, with 16 x 12 pins (small cones; the pattern seeded per device). 16 tubes: one InstancedMesh of a unit
`ribTube` (bone, r 0.07, lengths 1.5 .. 4.0 by index, instance scale) hanging from the ring at angles `i * 22.5 deg`; their
glyph bands: one InstancedMesh of `glyphBand` (glyph, additive, instance colour). Striker: a skinned 3-bone knuckled arm
from the hub reaching to the ring (chitin).

*Rhythms.* Idle: tubes sway in the draught (+/-1 deg, 0.1 Hz, seeded). A `hollow_peal {pos, seq:[tube...], pat}` plays:
the striker sweeps to each tube in turn (0.6 s each, eased), on contact the tube swings as a damped pendulum (4 deg,
`exp(-1.5 tau)`, 1 s) and shivers (2 mm at 18 Hz for 0.4 s - geometry), its band's colour rises to 1 and fades over 2 s
(watched); the drum turns 1/16 per strike, a pin clicking. `wedge`: the striker jammed against the ring, a bone wedge
visible, nothing plays. `muf` bit i: tube i wrapped in a dark sinew muffle (a second instance colour = dark, no glow).
`scr`: the drum's pins shown scattered (a different seeded pin set). *Beacons.* the ring's bands `[g.c, 2.0, 'glow']`.
*Sound.* section 8: each strike `hollowPeal(loud, i)` (tubular-bell partials), heard through the Fold, muffled on other
decks.

#### 6.6 `lavage` - Lavage Colonnade (hero) - entirely dry

*Silhouette.* A lane of eight ribcage arches over a moving floor of overlapping black scales; five arches breathe a faint,
dry, warm antiseptic vapour from round lamprey-mouth nozzles ringed with small chitin teeth; the last three glow dull
orange with warm air; the ribs flex in a slow wave from entry to exit; four wrist loops glide on an overhead bone rail.

*Static `base`.* bone: eight `ribArch`es (span 2.4, rise 3.0, depth 0.5) at `z = -1 - 2k`, the rail (`spar` along z at
y 2.7, x 0.25) on hangers from each keystone; chitin: the lane's kerbs (two `sweep`s along z), the drain grates' frames;
flesh: the nozzles - two per vapour arch (k 0..4) at shoulder height on the ribs, each a short tube ending in a ring of
16 small `cyl` teeth round a dark throat disc (throat material); glow: an orange core in each of the three drying arches'
ribs (`glow`, colour #ff7a2a) and a seam along the kerbs. Floor: one quad strip 2 x 16 m with the `tread` shader made
overlapping scales (`tread` gains `uScale = 1`: chevrons replaced by scale crescents sampled from `bio_scale`), `uScroll`
integrated from `st.v` (one metre of scales = one metre the walkers move).

*Living.* The arches' ribs flex as a wave: the static arches are a `LIT+PERI` variant with `aT = z / 16` and
`uBA = 0.04`, `uBT` moving 0 -> 1 every 4 s (ribs swell outward by 4 cm as the wave passes). Nozzles open and close with
the vapour: the throat discs' scale 0.6 <-> 1.0 at 0.25 Hz. Vapour: 20 `haze` quads (instanced) - pale, faintly warm
(#e8e0d0), strength `0.12 * vap` (never more), each born at a nozzle, drifting across the lane and rising 0.8 m while
fading over 2.5 s - a warm, dry shimmer that is gone before it settles; nothing condenses, nothing drips, nothing falls on
anyone, and no surface of hers is ever tinted, darkened or given a sheen by it. Drying arches: their cores `uI = 0.3 +
0.5 * ht` with a 0.2 Hz +/-15 % glow. Loops: 4 small chitin rings on the rail (instanced) at each walker's z; cords (flex,
sinew) from each loop to her right wrist (`B(s).point('elbowR', [0, -lowerArm + 1.6, 0])`), sagging 0.1 m.

*Rhythms and moving slots.* Floor distance `d(t) = d0 + v * (t - t0)` from the push (`st.d`, `st.v`), corrected toward a
new push over 1 s; walker `s` is at `p_s = clamp(d - 2 s, 0, 16)` metres from the entry: `slotFrame` gives `(-0.2, 0.06,
-p_s)`, yaw 0, `u = p_s / 16`; `hx`: `u`, `sp = v`. `jam` or `v = 0`: the scales stop, the wave stops, the loops hang.

*Stand-in.* `{on: 'walk', off: 'watch', mix: [['endure', .25], ['talk', .1]]}` (hushed or not, they keep walking).
*Beacons.* `[0, 2.4, -13, 2.0, '#ff7a2a']`, `[0, 2.4, -5, 2.0, 'glow']`. *Sound.* a soft continuous dry hiss under the
vapour arches (`hollowHiss`, no splash), the floor's scales clicking at their pace (1 click per 0.25 m), a low warm hum in
the drying arches.

#### 6.7 `drover` - Drover's Ring (hero)

*Silhouette.* Under the hive's only daylight, a great bone ball-and-socket hub hangs at the light-shaft's foot and swings
six long ribbed chitin arms like a spider's legs; each trails a soft cord to a walking woman's wrist round a worn track;
dust motes turn in the shaft of light.

*Static `base`.* bone: three struts (`spar`, r 0.08) from the hub at y 4.0 up and out to r 2.6, y 7.2 (to the shaft rim);
the socket cup (a `lathe` cup r 0.6); chitin: the track's kerb (a ring r 2.0 of `plates` on the floor, worn smooth:
`uTexK` low); glow: the hub's seam ring. Part `arms` (turns about y at the hub): the ball (a `sac` r 0.5, bone), six arms,
each two ribbed chitin segments (`ribTube` 1.6 m + 1.3 m, r 0.07 -> 0.04) bent at a knuckle - skinned (6 x 2 = 12 bones)
so the knuckles flex with the stride; the supported arm's padded bar (a `sweep` bar 0.7 m with a flesh pad) hangs from
arm `i` when bit `i` of `st.sup` is set (shown/hidden in the skinned mesh by collapsing its bone).

*Living.* Cords: 6 flex tubes (sinew, r 0.012) from each arm's tip (r 2.05, y 2.3) to her right wrist, swaying (the flex
sag point lags the arm by `0.15 * w` rad). The light shaft: a soft additive column (`glowSoft` crossed quads, 2 x 6 m,
pale #fff6e0, `uI 0.35 * daylight`) and 48 motes (`pts`, a slow swirl, `_stepCloud`) within it, only by day
(`uDaylight > 0.3`). The knuckles flex `+/-0.08` rad at the walkers' step rate.

*Rhythms and moving slots.* Boom angle `A(t) = a0 + w * (t - t0)`, corrected toward each push over 1 s; slot `s` at `f =
A + s * 60 deg`: `slotFrame` position `(2.0 sin f, 0.03, -2.0 cos f)`, yaw `-f - PI/2` (walking the tangent), `hx`:
`sp = w * 2.0` (<= 1.1 m/s), `sup`, `sat` from the bitmasks. A `hollow_jam` or `slip` change: the slipping arm jerks back
5 deg (spring, 0.6 s) and its walker gets a `tug` kick; the whole round slows over 1 s. `jam`: the arms stop; the ball's
seam goes amber.

*Stand-in.* `{on: 'walk', off: 'watch', mix: [['talk', .2], ['watch', .1]]}`; `sat` bits: the sitting pose.
*Beacons.* `[0, 4.0, 0, 1.2, 'glow']`, the shaft `[0, 5.5, 0, 2.5, '#fff6e0', daylight]`. *Sound.* the hub's slow creak
(a low bone groan every quarter turn), cords' soft whistle, footsteps carried by the crowd's own walk sounds (none added).

#### 6.8 `consoler` - Consoler (standard, alcove)

*Silhouette.* In a 2 x 2 alcove a faceless effigy of warm cloudy resin sits on a bench grown from the wall, amber light
moving inside it like blood; its over-long jointed fingers rest over her hand; its throat-reeds hum.

*Static `base` (batched).* bone: the bench (`S('chair')`, two seats wide) and its ribbed back grown into the alcove wall;
chitin: the alcove's lip (an arch of `plates`); glow: a seam under the bench.

*Living.* The effigy (seated at `[-0.9, 0.46, 0.2]`): its body is a stand-in-like figure but its own geometry - a smooth
featureless resin mannequin: torso a plain `lathe` (no chest shaping), head an ovoid without features, a ribbed spine visible
through it (`vertebralArch` inside, bone), arms as `sweep`s; drawn `resinB/F` with `uI` driving an inner glow and a slow
inner flow (the resin shader's veins moving at 0.05 m/s: `uGrow` repurposed as phase); skinned near arm (shoulder,
elbow, wrist + 6 finger bones of 3 joints = 2 + 18 = 20 bones; one skinned bone mesh for the fingers) whose hand IKs onto
her left wrist (`B(0).point('elbowL', [0, -lowerArm + 1.2, -0.6])`) when `hand = 1`, and lifts 0.25 m above it when
`hand = 0`; its head turns toward her over 4 s (yaw toward her head, clamp 0.6). Reeds: a cluster of 7 thin glass reeds at
its throat (`glow` instanced, `uI = 0.15 + 0.5 * hum * pulseWave(1.2 Hz)`) - brighter while `vc = 1` (the kept voice) and
a violet tint on `ph` changes (a fixed phrase spoken through it). The effigy breathes (scale 1 +/- 0.015 at 0.2 Hz).

*Rhythms.* If her mode is `struggle`, `resist` or `defiant` (live, or the stand-in's), the hand lifts away and returns
after 10 s, patiently, if she has settled. *Stand-in.* `{on: 'endure', off: 'watch', mix: [['calm', .2], ['despair', .15],
['defiant', .1]]}`. *Beacons.* `[-0.9, 1.0, 0.2, 0.8, '#ffb060']`. *Sound.* a soft reed hum (formant, no words), its pitch
the kept voice's register when `vc = 1`.

#### 6.9 `mimic` - Mimic Glass (standard, booth)

*Silhouette.* A seated woman before a tall oval of dark glass; a veil of fine glowing filaments hangs a hand's breadth
from her face, never touching it; behind the glass a resin drum turns, inscribing spirals; a Mask may sit beyond the
glass, its face dimly mirroring hers.

*Static.* bone: her chair (`S('chair')` with cuff rests), the oval's frame (a `ribTube` ellipse 1.2 x 2.0 at z -0.9);
chitin: the booth's side panels and the drum's cradle at z -1.6; part `drum` (turns about x): a resin cylinder r 0.25,
0.8 long with a `tex` spiral band (the recorded reel). Glass: the oval pane (glassB/F, `uTint .02 .03 .03`, `uAlpha 0.55`:
dark but see-through: a Mask seated behind is seen dimly).

*Living.* The veil: 40 filaments (`filaments`, glow, `uSoft 3`) in a curved sheet 0.3 x 0.4 m placed 0.11 m before her face
(`B(0).point('head', [0, 3.6, -6.2])` and the head's quaternion, scale `m.s / 0.053`), shimmering (`uI = 0.25 + 0.25 *
pulseWave(0.8 Hz)` while `on`) - never closer than 0.08 m to the head's front (asserted, 11.1). The drum turns at
`0.4 * rec` rad/s while on; `spoil = 1`: its spiral band breaks into scattered dashes. `cov`: a chitin shutter slides over
the glass (1 s). `dim`: the booth's light lowered (its glow seams x 0.3).

*Stand-in.* `{on: 'talk', off: 'watch', mix: [['silence', .15], ['listen', .2]]}`. *Sound.* a faint high shimmer of the
veil (very soft), the drum's ticking.

#### 6.10 `lexicon` - Lexicon Well (standard)

*Silhouette.* A seated woman at a lectern under a bone chute from the vault above; slender tendrils set one stolen
thing at a time on a chitin tray before her; a bone horn before her mouth listens; then the tray tilts and the thing
slides into one of five small gullets.

*Static.* bone: the lectern-chair (`S('chair')`), the chute (`ribTube` from the tray up to the ceiling at y 3.2, r 0.18),
the horn (`horn`: bell 0.18 m before her mouth at seat height + 0.8, curling down into the floor); chitin: the five gullet
mouths in an arc at z -1.1 (small `lathe` lips, throat discs) with glyph plaques for food, tools, medicine, coins,
valuables (no words: the glyphs); part `tray` (tilts about its x axis): a chitin tray 0.5 x 0.35 at y 0.78, z -0.5.

*Living.* Tendrils: 3 skinned tendrils (4 bones each) from the chute's mouth that IK to the tray. The item on the tray:
`D._itemMesh(st.it)` - the item's own mesh from `itemmesh.js` `makeItemMesh({k})`, cached per key in a 16-entry LRU on
`D` (made when a new key first appears - an event, never per frame), placed on the tray. On a new `it`: the tendrils reach
up into the chute and bring it down (1.5 s). On `rt >= 0`: the tray tilts 25 deg toward gullet `rt` (0.8 s), the item
slides off along the tray and into the gullet mouth (0.6 s, scaled down), the tendrils retract. Horn: its bell's inner
glow `uI = 0.15 + 0.35 * talk` (her mouth working, from her live face or the stand-in's mode). `salt`: the horn's glow
turns grey-white for 60 s.

*Stand-in.* `{on: 'speak', off: 'watch', mix: [['silence', .2], ['talk', .2]]}`. *Sound.* the horn's breathy hum while she
speaks; a soft clatter as an item is routed; the chute's thump when one arrives.

#### 6.11 `ignition` - Spark Gallery (hero)

*Silhouette.* Four women stand on insulated resin pedestals round a twisted spire of bone and glass, their hands on
waist-high glass globes; a pale resin belt loops humming up the spire's column; corona crawls on a crown of chitin horns;
their hair lifts strand by strand; at the arc a bolt climbs the spire into the dark above.

*Static `base`.* bone: the spire (two `sweep` strands in a helix r 0.35, 0.25 m thick, from y 3.8 to y `3.8 + g.sp`
(default 6), round a glass core rod - glassF), the base column (a ribbed `lathe` r 0.7, y 0..3.6) with two windows; chitin:
8 horns (`horn`-like curved spikes 1.2 m, radiating from the column top at y 3.6), 4 pedestals (`lathe` resin r 0.35,
0.36 high, resin material) at radius 2.4, the ground rods' brackets; glow: seams. Globes: 4 `vessel` spheres r 0.28 on
bone stems at radius 1.8, y 0.95 (glassB/F one pair of InstancedMeshes) with inner `glowSoft` cores (instanced).

*Living.* The belt: a quad loop strip (0.6 wide) up the column's front between drums at y 0.5 and y 3.4, `tread` shader
with pale resin colour, `uScroll` at `bs * 1.6` m/s; the drums turn. Globe cores `uI` (per instance colour, watched) =
`0.15 + 0.75 * ch * field_k` where `field_k` = 1 if pedestal k is occupied and not grounded. Corona: 8 additive strips
along the horns (`glow`, `uSoft 2`: noisy streaks), strength `0.6 * ch^2`. Sparks: an InstancedMesh of 8 small arc
ribbons (2 per occupied pedestal) from her fingertips (`B(k).point('elbowL'/'elbowR', [0, -lowerArm - 0.6, -0.5])`) to the
globe's surface, each living 0.12 s, spawned at <= 2 a second per hand while `ch > 0.3` (positions random, strengths
ramped). Hair: per occupied pedestal an InstancedMesh of 14 thin quads (`wisps`) rooted on a ring at the crown of her head
(`B(k).point('head', [4 cos a, 8, 4 sin a])`), coloured her hair colour (from the look or the app), lifting outward and up
by `0.35 * ch` rad each with its own phase and a slow waver: her hair rising strand by strand. Ground rods: 4 chains
(`vertebralArch` small) hanging from the horns to plates beside the pedestals, lowered (touching) when bit k of `gnd`.

*The arc* (`hollow_arc {pos}`, or `ch` falling from >= 0.6 by >= 0.5): a bolt of 5 segments (an `arc` ribbon as fx.js's,
with smooth wander) from the column top to the spire's tip, its strength ramped up over 8 frames (0.13 a frame) and down
over 1.2 s; the spire's glass core glows to 0.9 and down over 1.5 s; corona collapses; the globes dim; every occupant
gets a `jolt` kick. Never a flash: nothing jumps more than 0.2 a frame, the bolt's light is a ramp.

*States.* `slip`: the belt hangs slack (its strip drooped 0.3 m at the bottom), no scroll, no charge; `bleed`: the charge's
glows fall over 4 s with a soft fizz at the rods. *hx.* none (the arc is a kick). *Stand-in.* `{on: 'endure', off: 'watch',
mix: [['watch', .2], ['despair', .1]]}`. *Beacons.* the spire `[0, 4 + g.sp / 2, 0, 1.5, '#b8e8ff', charge]`, the globes.
*Sound.* the belt's rising hum (pitch with `bs`, loudness with `ch`), corona hiss, the arc's crack and roll (8.3).

#### 6.12 `lung` - Choir Lung (hero, the column's head)

*Silhouette.* In the Vital Column hang two huge sacs of veined grey membrane in a cage of black ribs, rising and falling;
a ribbed trachea climbs from them into the dark; from their foot six ribbed hoses run out to six deep thrones on the
landing, where six women recline, masks over their noses and mouths, breathing with it.

*Static `base`.* bone: the cage (`ribCage` axis y, h 7.8, w 4.8, d 4.0, n 9, open 0, r0 0.11 -> r1 0.05, a `vertebralArch`
spine at its back), the trachea's rings (inside the `ribTube` trachea from y -0.8 up to 0, r 0.45, cart); chitin: the
bronchial manifold at y -8.0 (a `lathe` hub with six ports), the six thrones (`S('deep')`, tall ribbed backs, at radius R
on the landing, facing the axis), the cuff rests; flesh: the vine-bed exhaust pipes (three `ribTube`s from the manifold down
to y `land + 0.3`, flesh, `PERI` with each exhalation); glow: seams on the thrones.

*Living.* Sacs: two `sac`s (r [1.1, 2.6, 1.0] at x +/-1.1, y -4.2, veins 10) drawn `memb` + `BREATHE` (B/F), scaled by the
breath: `b(phase)` = inhale 0..0.4 of the cycle (`smoothstep`), hold to 0.5, exhale to 1.0 (`1 - smoothstep`): group scale
`0.86 + 0.22 * b` (sideways), `0.94 + 0.08 * b` (height), and the membrane's `uAmp = 0.03` ripple travelling down
(`uK 3`). Period `per` (default 10 s; `ease`: x1.3; `still`: the sacs collapse to 0.82 and stop). The trachea's `PERI`
bulge rises on each inhale. Hoses: 6 flex tubes (cart, ribbed by the shader's `uRib`, r 0.05) from the manifold's ports to
each mask, sagging 0.4 m, swelling slightly (`r * (1 + 0.15 * b)`); masks: one InstancedMesh of `S.g.mask` (chitin) on the
occupants' faces as the berth places its mask (`B(k).point('head', [0, 1.5, -4.05])`, the head's quaternion), only when
bit k of `st.mask`; a mask that is lifted (`mask` bit off) hangs from its hose at the throne's arm. Pulse-cuffs: cuffs at
both wrists. Inner glow: a `glowSoft` core inside each sac, `uI = (0.2 + 0.4 * rh) * (0.8 + 0.2 * b)`.

*Rhythms.* The breath phase `ph(t)` integrates `1 / per` from the push's `ph`; `sig.breath = b` (the hub feeds the
conduits and the world's lamps: 3.9). A `stut` change (or `hollow_strike` fx): the sacs shudder (scale +/-0.03 at 3 Hz
for 0.6 s - geometry), the inner glows falter via `flickerAt` for 2 s, every occupant gets a `stutter` kick. `rh` low:
the cycle wanders (the period jitters +/-15 % per breath, seeded).

*hx.* `bp` = the breath phase mapped to her chest (`b`). *Stand-in.* `{on: 'calm', off: 'doze', mix: [['endure', .2],
['listen', .1]]}`. *Beacons.* `[0, -4.2, 0, 3.5, '#d8d0c8', breath]`. *Sound.* the Lung is a landmark (8.4): a deep slow
breath heard on every deck near the column, its inhale and exhale on the phase; the hoses' soft rasp near the thrones.

### Deck 2 - The Sanguine Works

#### 6.13 `orrery` - Haem Orrery (standard, rows)

*Silhouette.* Over a reclined woman three concentric rings of dark green glass tube counter-rotate like an armillary
sphere; her blood circles in them and parts into a red outer band and a straw-gold inner one; a ribbed bulb of packed
cells throbs on the spindle at her heart's pace; chitin petals take a frosted flask and drop it down a chute.

*Static `base` (batched).* bone: the couch frame (`S('couch')`, hinged at the hip line) and its foot rest; the spindle
(a `spar` rising behind her head at z 0.7 to y 2.4 and arching forward over her to the rings' centre `C = [0, 1.55, -0.1]`);
chitin: the petal flower's stalk at x 0.85 (y 0..1.2) and the chute (`ribTube` from the flower down into the floor); glow:
seams on the couch. Part `back` (the couch's back, tilting about the hip line): the back's ribs and head rest (bone).

*Living.* Rings: one InstancedMesh of `ringTube(1, 0.042)` (fluid `uMode 1`, `blood`) with 3 instances scaled 0.78 / 0.98 /
1.18 (tube radius 0.033 / 0.041 / 0.05: acceptable), each turned about its own tilted axis (axes 20, 90 and 55 deg from
vertical, seeded azimuths); angular speeds `(0.5, -1.1, 1.8) * (0.3 + 0.7 * sp)` rad/s (counter-rotating), integrated.
The fluid's `uSep = smoothstep(0.2, 0.8, sp)` (the bands part as the rings speed up: red outer, gold inner), `uFlow = 0.6
* sp`. Spokes: 6 thin `spar`s (bone, instanced) from the spindle's tip to the rings, flexing with them. Bowl: a `sac`
(r 0.16, ribbed by `pinch`es) at `C`, fluid `uMode 2` `haem`, its scale `1 + 0.03 * sin(2 PI bpm/60 t)` (her pulse from the
live occupant's `vit`-less snapshot: use 72 bpm, faster `78 + 20 * bowl` - motion only), fill `uLevel = bowl`. Lines: 2
flex tubes (fluid `blood`, `uMode 1`, flow toward the rings while `on`, back when `on = 0`) from the couch arms' ports to
her inner elbows (`B(0).point('elbowL', [0, -0.6, -(armD/2 + 0.1)])` and R). Petals: a skinned 5-petal flower (chitin) that
closes round a frosted canister (`vessel`, `haem`) and opens over the chute on an `fl` increase (2 s), the canister
dropping down the chute (0.8 s, scaled into it).

*Rhythms.* The couch tilt: `rc = 0.17 + 0.44 * tilt` eased over 4 s (a session start tilts her from 10 to 35 deg): the
`back` part turns by `rc`, and `hx.rc` reclines her with it. Her eyes follow the outer band: `hx.gz = [0.6 sin(a_outer -
yawToHer), 0.35]`. `cw = 1`: the rings brake to a stop over 2 s with a shriek (8.3) and hang crooked (+8 deg on ring 0's
axis), their fluid drained (`uLevel 0`, `uSep 0`).

*hx.* `rc`, `gz`, `drn = bowl`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['watch', .2], ['sag', .15]]}`;
`sa = 0.5 * bowl`. *Beacons.* `[0, 1.55, -0.1, 1.2, 'blood']`. *Sound.* a glassy hum whose pitch follows the ring speed
(two detuned sines), a soft liquid swirl; the petals' click.

#### 6.14 `spinneret` - Clot Spinneret (standard, facing rows)

*Silhouette.* A tall bone frame like a spinning wheel before a standing woman: two great chitin spindles whirl, flyers
orbiting at the ends of their spars; a pink-gold thread rises from a glass trough to a bobbin and visibly tightens as it
sets; a gland above her pulses and drips; fine bone fingers twist the strand; full bobbins roll into a rack.

*Static `base` (batched).* bone: the board behind her (`sweep` curved panel 0.6 x 1.9 at z 0.35, resin pad over it - resin),
the spars (two `spar`s from the board at hip height angled 25 deg out and down: her forearms rest on them), the frame's two
uprights (x +/-0.7, z -0.9, 2.4 tall) and cross-beams; chitin: the bobbin rack at x 0.95 (a vertical rack of 6 pegs);
glass: the trough (a `vessel` half-pipe 0.8 m along x at y 1.0, z -0.6; fluid `silk`, `uMode 0`, `uLevel 0.6`);
glow: seams. Part `rotor` (one geometry, two instances): a chitin spindle (axis x, `ribTube` r 0.05, 0.9 long) with a
U-shaped flyer (r 0.25) and hooks.

*Living.* Rotors at y 2.1 and 1.5 spinning at `(6 + 2 * sp)` rad/s (opposite senses: motion only) while `on` (flyers
orbit). Bobbin: a small `lathe` spool on the lower rotor whose wound thread thickens with `bob` (scale of a `silk`-coloured
glow cylinder 0.02 -> 0.07 r). Thread: one flex tube (fluid `silk`, glowing `uI 0.5`) from the trough's centre up to the
bobbin; its sag `0.12 * (1 - ten)` (it tightens as it sets). Twisting fingers: 4 skinned bone fingers on a small arm at the
trough's end that rotate in turn (0.8 Hz). Gland: a `gland` (r 0.18, `memb` + BREATHE, `uAmp 0.012`, its pulse at
`0.5 + 0.5 * drip` Hz) on the board's top at `[0, 2.15, 0.25]` with a duct to the trough; drips (2 glow drops, instanced)
falling every `1.6 / (0.2 + drip)` s. Lines: 2 flex tubes (fluid `blood`, `uMode 1`) from her inner elbows to the trough.
Bobbin off (`hollow_bobbin` fx or `rk` increase): a hook lifts the full bobbin and it rolls along a bone gutter into the
rack (1.5 s); `rk` sets how many rack pegs carry a bobbin.

*States.* `seal`: the gland's skin darkens and stops; `snarl`: the thread loops in a tangle (flex sag 0.35, a knot sphere);
`rest`: the spars lowered 0.2 m (her arms rest: `hx.rest`). *hx.* `rest`. *Stand-in.* `{on: 'endure', off: 'watch',
mix: [['talk', .2], ['sag', .1]]}`. *Beacons.* `[0, 1.6, -0.6, 1.0, 'silk']`. *Sound.* the spindles' whirr (bandpassed
noise at `400 + 300 * sp` Hz), a faint gland drip plink.

#### 6.15 `thorn` - Fever Thorn and its Root-Press (standard, a grove)

*Silhouette.* A tree with a trunk of black chitin twisted like a spine; bone branches lower like a slow claw to tap
amber-tipped glass thorns into the upper arms of the reclined woman in its chair; membrane leaves fan as her fever climbs;
the root-veins in the floor pulse ember-orange with her warmth; in a glass bole coral fronds turn from grey to gold.

*Static `base` (batched).* chitin: the trunk (`sweep` from the floor to y 3.6, r 0.32 -> 0.12, `twist 1.6` rad/m,
`RIBBED(8, 0.15)`, knot every 0.3 m), the chair grown from it (`S('couch')` at the anchor, its back fused to the trunk at
z 0.6); bone: 3 crown boughs and 4 roots arching over the floor out to r 2.2 (`sweep`, the root ends sinking into the
floor), the vial rack wheel's axle at x -0.55; glass: the bole (a `vessel` window 0.5 x 0.7 in the trunk's side at
x 0.45, y 1.1..1.8, facing +x/-z); glow: ember veins along the roots (`vein` cores, colour #ff5a1a, `uI` from `tmp`).

*Living.* Canopy: 60 membrane leaves (one InstancedMesh of a curved leaf quad, `memb` + `SWAY`), fanning at
`uSw = 0.02 + 0.06 * fan`, `uPh` rate `1 + 3 * max(0, tmp - 0.66)` rad/s (they fan faster above 38.0 C). Branches: 2 skinned
claw boughs (bone, 3 bones + a glass thorn each; the thorns' amber tips `glow`): idle they hang high and sway; on a
`dose` change each lowers over 10 s until its thorn touches her upper arm's outer side over the sleeve
(`B(0).point('shoulderL', [-(armW/2 + 0.4), -3, 0])` and R), holds 2 s, rises over 6 s. Galls: 3 `memb` bulbs on the
trunk, their scale `0.7 + 0.5 * gall`. Bole: 12 coral fronds (`coral`, `uGrow = 1`, colour from grey #8a8a88 to gold
#e8c060 by `fr`, swaying `SWAY` with the press's strokes at 0.5 Hz while `press`); a fluid column behind them (`plasma`,
`uMode 0`, `uLevel 0.3 + 0.6 * fr`). Vial rack: 6 small `vessel` vials (serum: black with amber) on a wheel that ticks
round one step a vial (`vi`). Root veins: `uI = 0.2 + 0.6 * tmp` with a 0.4 Hz +/-15 % pulse (her warmth). A press line
(flex, `plasma`) from her inner elbow to the bole while `press`.

*States.* `bind`: a bone pin and a glyph band lock the boughs high (they cannot lower; the band glows); `fan` with no
occupant: still. *hx.* `tmp`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['drift', .2], ['haze', .1]]}`, `tmp` from
the tile. *Beacons.* `[0, 0.1, 0.8, 2.2, '#ff5a1a', tmp]`, `[0, 3.0, 0.6, 1.6, 'glow']`. *Sound.* leaves rustling (filtered
noise, louder with `fan`), the roots' faint crackle with `tmp`, the press's slow wet stroke at 0.5 Hz.

#### 6.16 `bellows` - Ichor Bellows (row: beds head to head)

*Silhouette.* An open ribbed bed; segmented sleeves of dark membrane over bone hoops - like ribbed caterpillars - lie
over her arms and lower legs, over her clothes, breathing in slow waves from wrist to shoulder and ankle to knee;
glinting droplets race up hair-fine capillaries into a crown of faintly green flasks at the bed's head; a bladder heaves
beneath.

*Static `base` (batched).* bone: the bed (`S('bed')` with a bolster under the knees, 2.1 x 0.8, top at y 0.62, its ribs
open at the sides); chitin: the flask crown's frame at the head (z 1.2, y 0.9..1.6: a ring of 5 sockets); glass: 5 flasks
(`vessel`, one InstancedMesh: fluid `ichor`, `uMode 0`); glow: seams.

*Living.* Sleeves: 4 sleeves (both arms shoulder->wrist, both shins knee->ankle) x 6 segments = 24 instances of a short
membrane tube segment (`ribTube` piece with 2 bone hoops; `memb` + `BREATHE`: `uK = 6` (the wave along each segment), the
instance colour's `r` channel carrying the segment's index along its sleeve so the wave travels limb-long: `uPh - aT * uK -
iCol.r * 2.0`), placed each frame along her limbs from `B(0)` (segments spaced along shoulder->elbow->wrist and
knee->ankle, radius `(max(armW, armD)/2 + 0.9) * s`, over the sleeve); the wave rate `0.25 * (0.4 + 0.6 * wv)` Hz
(slow: 4 s a wave at `wv` 1), amplitude `uAmp = 0.008 + 0.012 * pr` (capped: the sleeves press gently). Hoops: the bone
rings in the same instances (a second, bone InstancedMesh sharing matrices). Capillaries: 5 thin `vein` threads (one merged
flex geometry, fluid `ichor` with beads) from the line at her inner elbow up along the bed's frame to each flask, beads
racing at 1.2 m/s, one every 0.8 m (1.5 a second past any point), while `on`. Flasks fill `uLevel = fl`. Bladder: a `sac` under the bed (`memb` + BREATHE, its period the
same as the sleeves). A drip line at her lips: a thin bone tube ending 0.06 m from her mouth (`B(0).point('head', [0.8,
0.9, -4.6])`), a water bead forming every 8 s - never touching her.

*States.* `punct`: one flask cracked, its level falling to 0 over 20 s into a drain grate under the bed (no pool on the
floor); `back`: all flasks dark and empty (burst only with the line withdrawn: the panel's rule). *hx.* `drn = fl`.
*Stand-in.* `{on: 'doze', off: 'doze', mix: [['endure', .25], ['watch', .15]]}`. *Beacons.* `[0, 1.25, 1.2, 0.9, 'ichor']`.
*Sound.* a slow wet wheeze per wave (filtered noise swell, 4 s), the bladder's low gurgle; capillaries silent.

#### 6.17 `bloom` - Root Bloom (standard)

*Silhouette.* She lies in a trough-bed of bone ribs like an opened ribcage; over her, five flasks of living glass veined
red and green hang from a canopy of fused vertebrae, white coral branching inside them; a separator bulb spins and throbs
at the bed's foot; pulses run up the lines.

*Static `base`.* bone: the trough (`ribCage` axis z, h 2.2, w 0.9, d 0.5, n 8, open PI (the cage opened upward), flare
0.35), the canopy (`vertebralArch` along an arch over the bed from z -1.2 to z 1.2 at y 2.6, with 5 hooks); chitin: the
separator's housing at the foot (z -1.4); glow: seams.

*Living.* Flasks: 5 `vessel`s (r 0.15, 0.4 tall) hanging from the hooks (fluid `bloom`, `uMode 2`), each with a `coral`
inside revealed by `uGrow = fl[i]`; their scale `0.7 + 0.3 * fl[i]`; a ripe flask (`fl >= 0.95`) sags 0.08 m lower and
weeps a bead of light down its outside every 6 s. Separator: a `sac` bulb (r 0.2, `memb`) on a rotor turning at
`4 * sep` rad/s, throbbing (scale +/-0.04 at 1 Hz). Lines: 2 flex tubes (fluid `blood`, beads up toward the separator at
`0.5 * col` m/s) from her inner elbows to the separator. `chill`: the flasks frost over (their glass `uMist 0.8`, white)
and the corals stop; `wth` index: that flask's coral greyed (`uGrow` held, colour c1 grey) and drooping.

*hx.* `ach = mob` (the bone ache while mobilising). *Stand-in.* `{on: 'endure', off: 'doze', mix: [['watch', .2],
['despair', .1]]}`. *Beacons.* `[0, 2.2, 0, 1.4, 'bloom']`. *Sound.* the separator's hum (`200 + 120 * sep` Hz), a glassy
creak as flasks swell.

#### 6.18 `orchard` - Replenishment Orchard (hero)

*Silhouette.* A tree of twisted vertebrae arches over six reclined couches in a ring; from each branch hangs a swollen
translucent fruit of grey broth with an amber sediment, dripping through a glass chamber into a fine line in a woman's
forearm; a peristaltic swell climbs the trunk; heat-veins glow dull orange in the couches' ribs.

*Static `base`.* bone: the trunk (`vertebralArch` along a twisted vertical path to y 4.3, pitch 0.22, scale 2.2 -> 1.2)
with six boughs (`vertebralArch` arching out to r 1.3, y 2.4); chitin: six couches (`S('couch')`, rc 0.52, radius 1.9,
facing in), cuff rests; flesh: the trunk's inner gel conduit (a `ribTube` inside the vertebrae, `LIT+PERI`: a swell every
30 s climbing in 8 s, `uBA 0.05`); glow: ember heat-veins inside the couch ribs (`glow`, #ff7a3a, `uI 0.25 + 0.5 * warm`).

*Living.* Fruits: 6 `sac`s (r [0.2, 0.28, 0.2]) hanging under the boughs (fluid `broth`, `uMode 0` with its bands
reversed: amber sediment at the bottom), their scale `0.85 + 0.2 * fr` and a slow slackening as they drip; on a transfusion
(bit of `tx`) that couch's fruit is a dark-red `haem` instead. Drip chambers: 6 small `vessel`s (glassF) under the fruits,
a drop of light falling inside each every `2 / (0.25 + dr[k])` s. Lines: 6 flex tubes (fluid `gel`) from each chamber to
her left inner forearm (`B(k).point('elbowL', [0, -lowerArm * 0.55, -(armD/2 + 0.15)])`). Cuffs at both wrists.

*hx.* none (the hand-to-the-line fidget is in the pose). *Stand-in.* `{on: 'doze', off: 'doze', mix: [['talk', .25],
['watch', .15], ['endure', .1]]}`. *Beacons.* `[0, 2.3, 0, 2.4, 'broth']`. *Sound.* soft drips (pitch per couch), the
trunk's low swallow when the swell climbs.

#### 6.19 `arbour` - Mending Arbour (standard)

*Silhouette.* An arbour grown from a ribcage arches over a sloped board; five jointed fingers of bone hang from it on
tendons - a surgeon's hands made of finger-bones - setting a break and closing an amber splint cage of glowing callus
resin over the hurt limb; a captive healer stands at the board's side.

*Static `base`.* bone: the arbour (`ribArch` span 1.8, rise 2.4, depth 2.2 along z: 4 ribs over the board), the board
(`S('board')`, raised 20 deg at the head, z from -1.1 to 1.0); sinew: the tendons' anchors on the arbour's spine; glow:
seams; sap tubes (`vein` cores, pale gold #ffd890) along two ribs.

*Living.* Fingers: 5 skinned fingers (bone, 3 phalanges each = 15 bones) hanging from the spine on tendons (sinew flex
tubes), their tips IK-ing to points round the hurt limb (`lim`: 1 L forearm, 2 R forearm, 3 L shin, 4 R shin; the limb's
axis from `B(0)`: elbow->wrist or knee->ankle), moving in small, precise, unhurried motions (each tip a slow figure-of-eight
of 1.5 cm at 0.3 Hz, seeded) while `fing > 0`, folding back up when 0. Cage: a ribbed `resin` cylinder (resinB/F, 6 rings)
around the limb's axis between its joints, its rings closing from open (scale 1.8) to snug (1.0) by `cg`, its inner glow
`uI = 0.2 + 0.6 * knit * pulseWave(0.3 Hz)` (brightening as the bone knits). Dressings: a pale band (clot-silk, pink-gold,
`fluid silk` flat) round the limb when `dress`.

*hx.* `lim`, `u = knit`. *The healer* (slot 1): the `healer` pose at `[0.85, 0, 0.1, PI/2]`; when present the fingers slow
to half and two of them pause over her hands (they watch her work). *Stand-in.* patient `{on: 'endure', off: 'doze', mix:
[['sag', .2]]}`; healer `{on: 'work', off: 'watch'}`. *Beacons.* `[0, 1.0, 0, 0.9, '#ffb04a', knit]`. *Sound.* soft creaks of
tendons, a resin's faint crackle as it sets.

#### 6.20 `inmost` - Inmost Heart (hero, the column's middle)

*Silhouette.* In the middle of the Vital Column hangs a heart of glistening red-black flesh 6 m wide and 7 high, bound in
chitin bands and veined with green arteries; it contracts with a woman's pulse, bulges racing out along its great vessels;
through a window of membrane in its wall a woman lies in a hammock in its inner chamber, the chamber walls pulsing round her.

*Static `base`.* flesh: the heart body (`sac` with lobes: two atria above, a ventricle mass below, r [3.0, 3.4, 2.5] at
y -3.6; `LIT+BREATHE` so the beat deforms it: `uK = 0`, `uPh = PI/2` so the wave term is 1, and `uAmp` set per frame from the beat); chitin: 6 bands (`plates` along ellipses round
the body); cart: the great vessels (4 `ribTube`s r 0.4 - 0.6 leaving the top and bottom into the column's wall, toward the
plan's heat and haem runs); glow: the green arteries (`vein` cores along 14 seeded paths over the surface, colour #6dff9a,
beads 0.5 m/s, front on each beat), the chamber window's rim.

*Living.* The window: a `memb` oval (B/F, 1.8 x 1.4) in the wall facing -z at `[0, -3.2, -2.3]` (`g.win` rotates it to the
landing's side). The chamber: an inner `sac` (flesh, inverted normals, `BREATHE`) round the hammock. The hammock: a
`memb` sling (B/F) between two ribs at `[0, -3.4, -0.9]`, rising and falling 0.02 m with each beat.

*Rhythms.* The beat: period `60 / bpm` s; each beat a double contraction (lub at 0, dub at 0.18 of the period): the body's
`uAmp = -0.06 * fl * pulse(t)` with `pulse` a sharp rise (0.08 s) and a slow release (0.35 s) for each of lub and dub; `sig.beat` fires the conduits' fronts and the
world's `uHiveLive.y`. Fear (low `fl`, high `tp`) makes it flutter: the period jitters +/-20 % (seeded), the amplitude
falls to 0.6. The arteries' light: `uI = 0.35 + 0.25 * fl`, its pulse `pulseWave` at the beat rate **only while the rate is
<= 1.8 Hz** (above it the light holds steady: the light rule; the flesh still beats). `ho` (a handover): the heart idles on
its own slow beat (40 bpm) for its duration, the window dims. `stop` (cut down without one, or `hollow_heart {what:
'stop'}`): the beat stops, the arteries fade to 0.1 over 3 s, the hub's `sig.shock` dims every device's `pwK` by 25 % for
4 s (eased) - the hive's stumble seen everywhere; a restart (`what: 'restart'`) builds back over 6 beats. `bleed`: a
froth of pale bubbles at the vessels' joints (`fluid` bubbles on the vessels' cores), `fl` low.

*Carried.* `slotFrame`: the seat plus `0.02 * beatPulse` in y. *hx.* none. *Stand-in.* `{on: 'calm', off: 'calm',
mix: [['endure', .2]]}` - she is the best-kept woman in the factory. *Beacons.* `[0, -3.6, 0, 4.5, '#6dff9a', fl]`.
*Sound.* the Heart is the factory's landmark (8.4): its beat heard on every deck, louder toward the column.

#### 6.21 `lattice` - Reckoning Lattice (hero)

*Silhouette.* Six women on tall bone thrones in a ring, the thrones' backs curving up and inward overhead like the
fingers of a closing hand; between the fingertips a sphere of light-glyphs turns through the hive's sums; threads of light
run from each woman's fine filament net to the sphere; rings of glyphs light the floor.

*Static `base`.* bone: six thrones (`S('throne')`, radius 2.6, facing in) whose backs continue as long finger-bones (3
phalanges, `spar`s with knuckles) curving up and in to tips at radius 0.9, y 4.3; chitin: the cuff rests and the dais
ring; glow: seams in the knuckles.

*Living.* The sphere: a `glyphBand`-mapped sphere (r 0.85 at y 3.1; glyph, `uI = 0.3 + 0.5 * cons`), turning at
`0.3 + 1.2 * sum` rad/s while it computes and slowing to 0.1 on a pause; on a `cnt` change (consensus) a ring of light
swells outward over the floor rings (`glyph` flat bands r 0.6..2.0, strength ramped up over 0.5 s and down over 1.5 s - a
swell, never a flash). Threads: 6 `vein` threads (one flex geometry) from each net to the sphere, `uI` per mind (bit of
`mind`: 0.6, else 0.1); a falsifier's jitter (`fal`) is a thread whose beads stutter (seeded). Nets: on each occupant's
hair a frost-fine filament net (`filaments`: 12 arcs over the crown from `B(k).point('head', [4 cos a, 8.1, 4 sin a])`,
glow `uI 0.3`), resting on the hair, never at the face.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'watch', mix: [['talk', .15], ['sag', .1]]}`. *Beacons.* `[0, 3.1, 0, 1.8,
'glow']`. *Sound.* a whispering of many soft voices without words (filtered noise with formants, very low), a glassy tone
at each consensus.

#### 6.22 `murmur` - Murmur Conduit (standard)

*Silhouette.* In a narrow alcove a woman sits in a speaking cowl of thin ribbed membrane open at her face, a bone horn
before her mouth; pale violet speaking-veins run from the alcove into the walls.

*Static.* bone: the chair (`S('chair')`), the horn (`horn`, its bell 0.2 m before her mouth, curving down and back into the
alcove wall where the veins start); chitin: the alcove's ribs; glow: the veins' first metres (`vein` cores #b69cff, the
plan's `speak` runs continue them through the halls).

*Living.* The cowl: a `memb` hood (B/F, a `sac` opened at the front: r [0.33, 0.42, 0.33]) round her head and shoulders,
fixed to the chair's back (it does not follow her head; it is large enough that her head moves inside it); its veins'
`uInner` breathe with her voice (0.1 + 0.3 * talk). The horn's bell glows on each phrase (`ph` change: a swell up over
0.3 s, down over 1.2 s) and launches a front along the speaking veins (`hollow` hub: `conduits.front('speak', alcove
point, 3 m/s)`), coloured warm gold instead of violet when `hope >= 0.5` (her hope slipped into the script: the player can
read it in the light; the hive's mind cannot). `cut` bits: the veins to those halls dark from the alcove on.

*hx.* none. *Stand-in.* `{on: 'speak', off: 'silence', mix: [['silence', .2]]}`. *Sound.* her own voice is the server's
speech (lines); the device adds only a faint breath in the horn.

### Deck 3 - The Engine Deck

#### 6.23 `galvanic` - Galvanic String (hero, eight cells)

*Silhouette.* A reliquary alcove of eight ribbed resin half-shells like split beetle wing-cases, a woman seated in each,
her forearms in warm gel troughs, palms on ribbed plates; braided black nerve-cables run cell to cell, a light crawling
along them toward a man-high voltaic pile of bone and glass discs crawling with green arcs.

*Static `base`.* resin: 8 half-shells (`sweep` half-cylinders 0.9 w x 1.9 h behind each stool, ribbed, at x = i, z 0.4);
bone: 8 stools (`seatRow('stool', 8, 1.0)`), the troughs (8 bone gutters 0.46 w x 0.55 long at y 0.62, z -0.45), the
pile (32 stacked discs alternating bone and glass, `lathe` r 0.32, from y 0 to 2.1 at x 8.6) and its cage; metal: the
plates (8 ribbed plates at the troughs' ends) and the master knife-switch on the pile's housing; sinew/chitin: the
cables (`cable` 4 strands, r 0.035, along the back at y 1.9 from shell to shell and down into the pile); gel: the troughs'
gel (fluid `ichor`-pale brine, static level, `uI 0.12`).

*Living.* The running light: the cables' `vein` core with `aT` in metres along the string (0 at cell 0 .. 9.5 at the pile);
`uSpeed = 0.5 + 2.5 * cur`, beads every 1.6 m (at most 1.9 a second past any point); the first open cell (`cells` bit cleared and not bridged) at `x_o` sets
`uFront` and the shader cuts the light beyond it (`k *= smoothstep(x_o + 0.3, x_o, aTm)` - via `uFrontW` negative mode), and
when it opens the light beyond drains: a uniform `uDrain` moves the cut back over 1.5 s; bridged (`br`) the cut is
skipped and a surge (a front at 4 m/s, strength 0.6) runs to the pile. Cell glows: an InstancedMesh of 8 `glowSoft` ovals
on the plates under her palms, instance colour = `q[i]` (the cell's draw) toward-smoothed (watched). Arcs: 6 arc ribbons
(instanced) crawling on the pile (each re-seeded every 0.7 s, strength ramped; `0.2 + 0.8 * pile`). Bridges: a chitin
plate or a metal item laid across a bridged cell's trough (a small static mesh shown per `br` bit). `open`: the
knife-switch thrown (its blade rotated 80 deg), every cable dark, the pile's arcs drained into its rod (a downward front).

*hx.* `drn = q[s]`; the `fasc` kick is seeded in the browser per slot (every `6 + 9 * hash` s while `on`). *Stand-in.*
`{on: 'endure', off: 'sag', mix: [['talk', .15], ['sag', .2]]}`, `sa = 0.6 * q[s]`. *Beacons.* the pile `[8.6, 1.2, 0,
1.6, 'lumen', pile]`. *Sound.* a low electric buzz (two detuned square-ish tones at 50 and 101 Hz, bandpassed, gain with
`cur`), the pile's arc crackle (short noise bursts <= 2/s), the knife-switch's clunk.

#### 6.24 `stepmill` - Endless Stair (hero)

*Silhouette.* A long horizontal drum of paddle-steps, half sunk in a pit, turns as six crowned women climb it in narrow
ribbed stalls, hands on a bone rail; at its end a bevel of bone teeth turns the line shaft up into the column.

*Static `base`.* chitin: 7 stall partitions (ribbed plates at x = i - 0.5, y 0..2.2, z -1..0.6), the pit's lip; bone: the
rail (`spar` along x at y 1.15, z -0.95), the axle's bearings, the gear box at x -0.8 with its bevel gears (two `lathe`
cones with `plates` teeth); flesh: the gear box's gaskets; glow: seams along the partitions.

*Living.* Drum: 6 segments (one geometry: a `lathe` drum r 1.0 x 0.96 long with 12 paddle `plates` on its rim; instanced
6 times) on the axle at y -0.55, z -0.15, each turning at its own `w_i` = `st.w` (0 for a stopped stall bit) integrated;
the bevel gear and the line shaft's first segment turn with `st.w` (the plan's `shaft` run continues it up the column,
3.9). `jam`: the drum brakes smoothly to 0 over 2 s (eased), a bone wedge visible in the gear box.

*hx.* `sp = 0.45 * w_i / 0.9` (her climbing pace from her stall's speed; 0 when stopped: she stands on a still step).
*Stand-in.* `{on: 'walk', off: 'sag', mix: [['resist', .1], ['slump', .15]]}` (crowned: person.js draws the crown from the
snapshot for live women; stand-ins get a crown box: a 17th box `[0, 8.4, 0]` 8.8 x 0.8 x 8.8, chitin colour, when the kind
is crowned). Crown cables: tether.js `crown` case for `hold.k === 'stepmill'` to a socket above the rail (`anchors.CROWN.
stepmill = [0, 2.1, -0.6]` per stall). *Beacons.* `[2.5, 0.6, -0.15, 1.5, 'glow']`. *Sound.* paddle clunks (one per
paddle passing: `12 * w / (2 PI)` a second, <= 3/s), a deep rumble of the shaft (`45 Hz` tone, gain with `w`).

#### 6.25 `galley` - Galley (hero)

*Silhouette.* A hull turned inside out: black chitin ribs arch over two banks of four crowned women rowing bone oars
through flesh gaskets into a central keel, where a crankshaft drives bulbous sap pumps; a membrane drum booms the stroke at
the fore; amber sap surges in clear pipes overhead.

*Static `base`.* chitin: 7 hull ribs (`ribArch` span 5.2, rise 4.2 along z from -3 to 3); bone: the keel (a `spar` along z
at y 0.4 with ribbed flanges), 8 benches and foot stretchers (`seatRow('bench', 4, 1.05)` each side); flesh: 8 gaskets in
the keel's flanks (`torus` r 0.12); glass/cart: two sap pipes overhead (`ribTube`s along z at y 3.2, x +/-0.6, r 0.12,
fluid `sap`, `uMode 1`, `uFlow` with the stroke); the drum's rim at the fore (`lathe` r 0.6 at z -3.2, y 1.4).

*Living.* Oars: 8 skinned oars (bone; one bone each: pivot at the gasket, the handle at her hands), angle `phi(u) = 0.55 *
cos(2 PI u)` (sweep) and `0.12 * sin(2 PI u)` (feather) for stroke phase `u`; a shipped oar (bit of `ship`) turned in to
lie along the keel. Crankshaft: a skinned bone crank along the keel turning `2 PI u`; pumps: 4 `sac` bulbs on the keel
(`memb` + BREATHE, squeezed at the stroke: `uAmp = -0.05 * max(0, sin(2 PI u))`). Drum: a `memb` head (B/F) whose BREATHE
pulse fires at each catch (`u` crossing 0) - the boom. Sap: the pipes' `uFlow = 0.4 + 1.2 * max(0, sin(2 PI u))` (surging)
and the plan's `sap` runs get a front each stroke (3.9). `cpl = 0`: the crank stops; the oars swing free (their phase
decouples, `u_i` drifting with seeded rates, damped). `rel`: a relief valve on the keel's side open, its pipe hissing (a
`haze` puff, amber, `0.2 * rel`).

*Rhythms.* `u(t) = u0 + (sr / 60) * t` (from the push); synced with the Lung when both exist (the hub sets the stroke's
phase offset so catches fall on the Lung's exhale: visual only). *hx.* `u` (her stroke phase = the oars'), `ship` (her
bit). *Stand-in.* `{on: 'work', off: 'slump', mix: [['resist', .08], ['slump', .1]]}`, crown box as the stair's; crown
cables: tether.js case for `galley` to a socket on the keel (`anchors.CROWN.galley = [0, 0.9, z]` per bench).
*Beacons.* `[0, 3.2, 0, 2.0, 'sap']`. *Sound.* the drum's boom at each catch (`hollowDrum`), oars' creak in the gaskets,
the pumps' wet heave, the sap's rush.

#### 6.26 `yoke` - Twin Yoke (hero)

*Silhouette.* Over a dark round well a rocking beam twelve metres long, black bone on a pivot shaped like an animal's
skull; at each end a woman with a curved jawbone bar across her shoulders, stepping and lifting, facing each other; at
each stroke the piston plunges into the well with a sucking gulp and water spurts into a bone trough; translucent cistern
bladders glow as they fill.

*Static `base`.* bone: the skull pivot (a `lathe` cranium 1.4 m with brow ridges (`sweep`s), two dark sockets (throat
discs), jaw `plates` round its base; y 0..1.9), the trough (`lathe` half-pipe at x 0.9, y 0.6); chitin: the well's lip ring
(r 0.8 at z -1.6, the pit below to y -1.2), 3 cistern frames at z 1.8; cart: 3 cistern bladders (`sac` r [0.5, 0.9, 0.45],
fluid `water` `uMode 0`, `uLevel = cis`); glow: seams in the skull's sockets (dim green).

*Living.* Beam: one skinned bone mesh of 3 pieces - the beam (a `sweep` 12 m, r 0.12, ribbed, along x, pivot at `[0, 1.9,
0]`), and the two jawbone bars hanging at its ends (`sweep` U-shapes curving forward over each woman's shoulders, ending in
grips) - rocking `theta = 0.035 * cos(2 PI u)` (ends +/-0.2 m; `lock`: theta eased to 0); the bars hang so they rest on her
shoulders (`B(s)`'s neck height tracks the bar: the bar is placed from her shoulder points each frame when occupied, else
it hangs from the beam). Piston: a `piston` rod from a crank on the skull down into the well, `y = -0.35 * cos(2 PI u)`.
Water: at each down-stroke a short spurt into the trough (an instanced `fluid` `water` lobe that grows and falls in 0.5 s;
`vlv` fouled: no spurt, the piston's gulp dry); the bladders glow `uI = 0.15 + 0.3 * cis`.

*Rhythms.* `u(t)` from `sr` (strokes a minute; `u` = 1 when slot 0's end is down). *hx.* `u` (slot 0: `u`; slot 1: `1 -
u`), `car`. *Stand-in.* `{on: 'work', off: 'watch', mix: [['talk', .2], ['sag', .1]]}` (the pair talk to each other: their
heads turned toward each other is already the pose's facing). *Beacons.* `[0, 1.9, 0, 1.2, 'glow']`, bladders `[0, 1.0,
1.8, 1.6, 'water']`. *Sound.* the piston's gulp at each down-stroke (`hollowGulp`), the beam's creak at each end, a
splash-free pour into the trough (water here is fine: the Lavage alone is dry).

#### 6.27 `palate` - Palate (standard, a fold of the gut)

*Silhouette.* At the column's foot a great coiled gut of translucent flesh-resin loops along the deck on bone trestles,
glowing slurry rolling through it in slow bulges; in a fold of its wall a woman reclines; a bone cup on a jointed arm
offers her a mouthful; over her a small glass crop swirls from brown to green, gold for a taste of home.

*Static `base` (batched by `g.seg`: 0 rising, 1 level, 2 falling, so folds 7 m apart make one continuous gut).* flesh /
resin: the gut segment (`sweep` r 0.7 along a 7 m arc behind and over her chair: from x -3.5 at y 0.8 up to y 2.6 over her
and down to x 3.5 (variant 1), its ends matching the neighbouring folds' ends; drawn with `fluid` `uMode 2` `slurry` (one
pass: the gut's wall and its contents together, `LIT+PERI`-like bulges done in the fluid's vertex variant `PERI`), bone:
4 trestles, the chair grown into the gut wall (`S('couch')` rc 0.35), forearm troughs; the chute's mouth when `g.chute`.

*Living.* Bulges: the `PERI` uniforms move two bulges along the segment at 0.2 Hz with the phase offset by the fold's
place in the gut (`g.seg` and the device's index), so bulges travel from fold to fold. The crop: a `vessel` (r 0.2) at
`[0.35, 1.75, -0.1]` (fluid `uMode 2`, c0 brown -> c1 green by `bt`; gold (#f0c050) when `home`). The cup arm: skinned 3
bones (bone) from the gut wall at her right; `cup = 1`: the cup comes to 0.05 m before her lips (`B(0).point('head', [0, 1,
-5.6])`) over 1.5 s - but if her mode refuses (live or stand-in: `resist`, `defiant`, `struggle`), it stops at 0.25 m and
withdraws (never closer), and it always withdraws after 4 s; `cup = 0`: folded against the gut. `sour`: the crop's colour
turns grey and the home gold never comes.

*hx.* `cup`, `u = home`. *Stand-in.* `{on: 'endure', off: 'doze', mix: [['resist', .15], ['watch', .15]]}`. *Beacons.*
`[0, 2.4, 0.4, 1.8, 'slurry']`. *Sound.* the gut's slow gurgle and swallow as a bulge passes (filtered noise, 0.2 Hz), the
cup arm's click; a soft thud from the chute when food comes down.

#### 6.28 `somnarium` - Somnarium (row of four)

*Silhouette.* Four beds side by side under one canopy of fine glass filaments that pulse slowly at the rhythm of sleep;
workers lie on their backs, light membrane bands over their shins and upper arms, heads in cushioned rests.

*Static `base` (batched).* bone: 4 beds (`seatRow('bed', 4, 1.05)`, heads at +z, cushioned head rests - flesh pads), 3
canopy arches (`ribArch` span 4.6 over the row, rise 2.6); chitin: the shift glyph ring at the row's end (`glyphBand` flat
r 0.4 standing on a stalk at x -0.8); glow: seams.

*Living.* Canopy: 120 filaments (`filaments`, glow `uSoft 3`) hanging in shallow catenaries between the arches, a slow pulse
travelling along them at 0.1 Hz (+/-15 %), strength `0.35 * (1 - 0.7 * dim)`. Bands: 4 per bed (both shins, both upper
arms: membrane bands 0.12 wide over the sleeve/trousers) placed from `B(i)` (instanced `memb`), lifting away 0.2 m and
fading on a `wake` bit. The shift ring: its glyph cells lit in turn by `sh` (the hour of the shift), turning one cell in
`1/24` of a shift. Per bed a faint underglow (`warm`).

*hx.* none (sleep is the pose and the mode). *Stand-in.* `{on: 'doze', off: 'doze', night: 'doze', mix: [['dream',
.3]]}`; `stage` digit 3 -> `dream`, 0 -> `doze`. *Beacons.* `[1.6, 2.4, 0, 2.2, '#a8c8ff']`. *Sound.* a soft glass chime
every 20-40 s (the filaments), otherwise silence (the quietest place on the deck).

#### 6.29 `mindseye` - Mind's-Eye Lathe (standard)

*Silhouette.* A woman reclines facing a tall slab of pale, clouded resin where fragments of an alien machine glow; fine
filament whiskers rest at her temples; glowing lines creep across the slab as her mind completes the device; stolen tools
sit on a bone shelf beside it.

*Static.* bone: the tall chair (`S('couch')` rc 0.52, a high back), the slab's stand, the reference shelf at x 0.95;
glow: seams.

*Living.* The slab: a resin panel (resinF one pass, 1.4 x 2.2 at z -1.45, tilted back 8 deg) drawn with an extra `tex`
layer in front of it: the bottleneck kind's sigil - the block texture `hdev_top:<st.kind>` from the world's own atlas
(`world.materials.shared.uAtlas`, layer `game.tex.index.get('hdev_top:' + kind)`) - shown as glowing lines (its brighter
texels, thresholded) magnified onto the slab, revealed by a wipe `des` (lines creep across from her side), plus three
seeded fragments of other sigils floating at the slab's edges at 0.3 strength. `smear`: the lines blur (a sampled offset
jitter) and fade over 2 s; `rest`: the slab dims to 0.15. Whiskers: two small filament fans (glow) at her temples
(`B(0).point('head', [+/-4.3, 4.5, -1.2])`), resting on the skin, fading with `rest`. Tools: `D._itemMesh(key)` for each of
`st.tools` (<= 4) on the shelf.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'doze', mix: [['endure', .2]]}`. *Beacons.* `[0, 1.4, -1.45, 1.6, 'glow']`.
*Sound.* a dry scratching as lines creep (soft noise ticks at 2-4 Hz while `des` rises), the slab's low hum.

#### 6.30 `mirrorhands` - Mirror Hands (standard)

*Silhouette.* Behind dark glass, a woman on a bone bench works a trade on nothing - weaving, carving, kneading, stitching,
setting bones, playing strings - her forearms in long glass sleeves lined with fine filaments that record every motion.

*Static.* bone: the bench (`S('stool')` long), the sleeves' frame (two ribs at y 1.0 holding the sleeves along z from
-0.25 to -0.95, x +/-0.17); glass: the two sleeves (`vessel` tubes r 0.1, 0.7 long, glassB/F instanced 2); glow: the
spool reel at the frame's end (a small `lathe` drum, turning with `rec`).

*Living.* Linings: 2 x 24 filaments (`filaments`, glow `uSoft 3`) inside the sleeves, their pulse speed following her
hands (the shader's pulse rate `0.4 + 1.2 * activity`, where activity is the measured joint motion of her forearms this
frame - a cheap `abs(dEl)` from `B(0)`), brightening where her forearm is. `scr`: the reel's glow turns grey and its last
turn unwinds. `rest`: the sleeves draw back 0.3 m along z (1 s) and her trade stops (`hx.sk` = -1 -> the rest pose:
forearms on the bench's edge).

*hx.* `sk` (0 weave, 1 carve, 2 knead, 3 stitch, 4 set, 5 strings; -1 rest). *Stand-in.* `{on: 'work', off: 'watch'}`.
*Beacons.* `[0, 1.0, -0.6, 0.8, 'glow']`. *Sound.* a glassy, very soft hum that rises and falls with her motion.

### Every deck

#### 6.31 `throatway` - Throatways (a station; the tubes are conduits)

*Silhouette.* Translucent tubes of ribbed resin two blocks wide run along the walls and down the Spine like enormous
tracheae, ringed with cartilage bands; at a station an iris of chitin plates dilates in a slow spiral and a sealed amber
capsule slides out onto a cradle - one curled woman inside, or a crate - its seam's green glow fading as it splits open.

*Static `base` (batched).* chitin: the iris ring at the station's back (`z = 1.0`, facing -z, R 0.75; the tube continues
behind it along the plan's run), the cradle (two ribbed bone arms at y 0.35 holding a capsule along z), the switchboard
slab at x -1.1 (bone frame), three valve wheels at x 1.1 (bone, `torus` + spokes) on a manifold; cart: the tube's last
metre (`ribTube` r 0.95 joining the run); glow: seams, the switchboard's face (a `tex` of the deck map: the plan's runs
and stations drawn once per deck into a canvas when the plan arrives; capsules in transit appear on it as moving lights
by the conduits' capsule list).

*Living.* Iris: one InstancedMesh of 9 blades (chitin) turned by `ir` (dilating in a spiral over 1.5 s). The docked
capsule (`dock >= 1`): `capsule` halves (resinB/F), the padding (flesh, dark), the seam (glow, green `uI 0.6` closed, fading
to 0 as it opens); `dock = 2`: the halves swing open 70 deg about the bottom hinge (1.2 s). Cargo: `who = 1` her curled
figure inside (live, placed by `slotFrame`; else a stand-in); `who = 2` a crate of plates. Launch: an outgoing
`hollow_capsule` from this station closes the halves, slides the capsule back through the iris (1.0 s), the iris closes,
and the conduits take over (3.9). Arrival: the reverse, with a `dock` kick on her. `lock`: the three valve wheels turned to
their marked positions and the iris rimmed amber; `bleed`: a pneuma hiss (`haze` puff, clear) at the manifold, the tube's
rings slack (the `PERI` bulges stop on this deck's trachea runs).

*Carried.* `slotFrame`: the seat inside the capsule (it moves with the sliding capsule when docking). *hx.* `u = dock ==
2 ? 1 : 0` (uncurling). *Stand-in.* `{on: 'despair', off: 'despair', mix: [['panic', .1], ['endure', .3]]}`.
*Beacons.* `[0, 0.8, 1.0, 1.2, 'glow']`. *Sound.* the iris's dry clicking (9 clicks over 1.5 s), the capsule's whoosh
(a bandpass sweep down over the trip's first second at the departing station, up at the arriving one), the seam's soft
pop on opening.

#### 6.32 `vigil` - Vigil Lantern (row: pairs along every Long Throat)

*Silhouette.* A woman stands in a man-high cylinder of dark green glass at a junction; a net of glowing filaments over
her sleeves and shoulders turns her into the corridor's light - steady when she is calm, flickering softly with fear or
hope; above her an amber hood ringed with tiny wet lenses sends what she sees up a glossy black stalk along the ceiling.

*Static `base` (batched).* bone: the base ring and the perch's hinge, the hood's frame; chitin: the hood (amber `resin`
half-dome r 0.5 at y 2.2), the stalk's first metre (black glossy chitin, `uIri 0.2`); glass: the cylinder (glassB/F
r 0.44 x 2.15, `uTint .02 .12 .06` dark green, `uAlpha 0.32`); cryst: 12 tiny lenses round the hood's rim (r 0.025);
a water spout and a warm vent grille at the base (bone).

*Living.* Her light: `lt` (6..14) -> the glass's inner glow and the net: `L = (lt - 6) / 8`; the net: 18 filament arcs over
her shoulders and along her sleeves (`filaments` placed from `B(0)` each frame: shoulder tops, upper arms' outer sides,
forearms' backs; over the clothes, glow `uI = 0.25 + 0.55 * L`), the glass's `uMist` lit from within (`uMistC` = the
light's colour: calm white-green #d8ffe8, hope gold #ffe6a8, fear pale #e8f0ff), the flicker `fl`: the strength times
`1 - 0.25 * fl * (1 - DP.flickerAt(t * 0.7, seed))` (smooth dips, <= 2 Hz). The floor pool: two `glowSoft` quads (floor and
the wall behind), radius `0.6 + 1.0 * L` m, strength `0.35 * L`. `uLamps` entry when among the six nearest (2.5). The
lens ring turns 4 deg every 3 s (it focuses). The stalk: a bead runs up it to the ceiling's `optic` run on each relay
(`hollow_seen` fx, or every 8 s while `rel = 0`). The perch: a bone flap tilting in behind her (`perch`, 1 s).
`shade`: a chitin shade slides down over the glass (the light cut: pool and net to 0.05); `hood`: the hood's lenses
dimmed and her eyes hooded (`rel = 1`); `loop`: the lenses' glints freeze; `rel = 2` (blind): the stalk dark; `open`: the
glass's front third slides aside, the light goes dark.

*hx.* `perch`; `gz = [0.8 * st.gd, 0]` while the optional `st.gd` (-1 / 0 / +1: the side her eyes slide to when she guides
someone, a key the server may add to the vigil's contract) is set, else her mode's own scanning. *Stand-in.* `{on: 'watch', off: 'doze',
night: 'watch', mix: [['endure', .3], ['despair', .1]]}` (night does not change a Vigil: she lights the dark).
*Beacons.* `[0, 1.2, 0, 1.0, 'lamp', L]` - the receding lamps of every Long Throat. *Sound.* a faint glass ring when her
light changes by a step, the lens ring's tiny click.

#### 6.33 `ganglion` - Ganglion (a relay knot)

*Silhouette.* A swollen translucent knot of cable two metres through, light racing in its filaments, grown into the
column's landing; crown cables hang from it like a jellyfish's tendrils; a woman sits in a narrow bone seat grown into the
knot, palms flat on two glowing plates, glass filaments resting on her scalp; the knot flickers with her feeling.

*Static `base` (batched).* bone: the seat (`S('seatN')`) and its ribbed spine-plate, the plates' mounts; metal: the plates
(two ribbed ovals at y 0.55, x +/-0.34) and the knot's grounding cap and rod (at its top: the sabotage's place); cart: the
trunk's stubs above and below (joining the plan's `nerve` runs).

*Living.* The knot: a `sac` (r [1.0, 0.9, 0.9] at `[0, 1.6, 0.8]`, `memb` B/F, BREATHE slow) with inner filaments (a
`filaments` tangle, glow `uSoft 3`, pulses racing at `1 + 3 * nv` m/s, one every 2.2 m); its inner colour by feeling (`fe`: calm green
#6dff9a, fear white #f0f8ff, anger red-violet #c04080, hope gold #ffd870) moved toward the target by <= 0.05 a frame per
channel; a flicker by `DP.flickerAt` at strength `0.25 * (1 - fid)`. The plates glow under her palms (`uI 0.2 + 0.5 * nv`).
Scalp filaments: 10 glass threads (glow) from the knot's front to her scalp (`B(0).point('head', [cos a * 3, 8.2,
sin a * 3])`), resting, faint. Tendrils: 8 crown cables hanging from the knot's underside (one InstancedMesh of a unit
`tendril` x 3 segments each, swaying `SWAY`). Sparks reaching the knot (3.9) light it in a small swell and kick `sig` on
her. `sh` (shunted): the trunk's light bypasses the knot (a bright vein along its outside), its inside dims, the plates
darken; `gnd` (grounded): the cap off, the rod down, the knot dark and the deck's `nerve` runs dimmed to 0.2; `damp`: the
tendrils' sway slowed and dimmed.

*The scream* (`hollow_scream {pos, deck}`): the knot flares (inner glow up over 0.3 s by <= 0.2 a frame, held 2 s, down
over 1 s), a shock-wave front at 12 m/s along every `nerve` run on that deck (3.9) and the crown cables on that deck
(tether.js) spark; a `scream` kick on her.

*hx.* none. *Stand-in.* `{on: 'engaged', off: 'doze', mix: [['endure', .2], ['watch', .1]]}`. *Beacons.* `[0, 1.6, 0.8,
1.6, 'glow']` (its feeling's colour). *Sound.* a low crackle (short noise bursts at the spark rate), a deep hum of the
trunk; the scream's electrical shriek (8.3) - never a human voice.

### 6.34 The 14 existing kinds (what changes for them)

* Static bodies through the v2 lit materials (bio detail; looks kept: `uTexK <= 0.45`).
* `lod`, `tier`, `budget`, `demo`, `view`, `detail`, `cam`, `seats`, `pose` added to each (the gallery and tour tables move
  into the kinds: `ST`, `VIEW`, `DETAIL`, `CAM` become `kindMeta(k).demo.st`, `.view`, `.detail`, `.cam`).
* Batched: berth (racks of 12-36), rest (30 niches), frame (8-10), cocoon (4-6), loom (6-8), cradle (4). The dynamo gets a
  `far` part (its 13 970-vertex wheel at q 0.45: ~ 5 k).
* Stand-ins for every holding kind (seats from their `body_at`: berth `[0, 0.12, 0.5 + 0.22 H, PI]`, frame `[0, 0.06, 0,
  0]`, cocoon `[0, 0.06, 0, 0]`, loom `[0, 0.62, 0, 0]`, memory `[0, 0.5, 0, 0]`, cradle `[0, -3.6, 0, 0]`, organ `[0, 0.06,
  0, 0]`, dynamo `[+/-0.9 / 0, -2.92, 0, 0]`, maw `[0, 0.06, 0, 0]`, echo `[0, 0.06, 0, 0]`), modes `{frame: on endure;
  cocoon: claustro .2 / endure; loom: work; memory: relive .3 / engaged; cradle: drift; organ: hum; dynamo: walk; berth:
  dream; maw: terror .3 / watch; echo: speak .4 / silence}`. The berth's mask and the frame's cuffs then follow the
  stand-in through `B(s)`; the cocoon's face opening follows a stand-in's head point.
* Beacons for each (the gland, the chrysalis's glow, the berth's underglow, the organ's pipes, the dynamo's arcs, the
  memory cloud, the maw's throat, the vine's pods).
* Their chores get `service` tables (section 7), their sounds stay.

---------------------------------------------------------------------------------------------------------------------

## 7. The Hollow at work: chore animations (`chores.js`, `person.js`, `entities.js`)

Today a Hollow unit at work sends `anim: 'work'` and person.js (wave 0) plays one generic "hands busy in front" motion
whatever the job. The factory needs the castes visibly *doing* things: a Wright's tendril fingers threading a spinneret,
hauling a valve wheel round, cutting a ripe flask down from the Bloom's canopy; a Drone lifting a canister of serum from
the Thorn's rack; a Keeper easing a woman onto a cradle-plate; the Cantor reading the Lattice's sphere.

### 7.1 The interface [I-7]

While a chore runs (`HollowTend` or any action that tends a device), the alien's snapshot carries `tend: {k, j, at}` -
the device's kind, the job's name, the device's anchor cell - and `anim: 'work'` as today. Nothing else is needed: the
browser knows each kind's service points and the device's facing (from its tile).

* `hub.serviceTarget(tend, e, out)`: looks up `KIND[k].service[j]` (else the kind's default `service._` , else a point at
  the device's `at`), turns its local point into world space by the device's frame, then into the alien's own frame
  (`out.fwd`, `out.up` from its feet, `out.side` metres) and returns the style and prop; null when the device is unknown.
* `entities._step`: for an alien with `s.tend` it sets `s.tendT = hub.serviceTarget(...)` (a reused object on the entity).
* `person.js` `update`: in the activity switch, `case 'work'`: if `s.tendT` -> `chorePose(this, p, s, s.tendT, dt, this._co)`
  (returns `{lean, prop}`); else today's generic work. `alienPosture` is applied after, as for every true form.
* Props: `this.setHeld(prop)` for an item key (person.js already builds a held item from `itemmesh.js`: `haem_flask`,
  `clot_silk`, `ichor_vial`, `serum_vial`, `bloom_flask`, `hush_resin`, `drip_flask`, `chitin_plate`, `neural_silk`,
  `lumen_cell`, `thrall_crown`, food items) or `this.setTool(name)` for an alien tool: `wand` (a bone rod 0.35 m with a
  glowing tip), `hook` (a curved bone hook), `scraper` (a flat chitin blade), `canister` (a ribbed chitin canister 0.25 m)
  - small meshes built once per name in person.js (shared geometry), attached to the right grip as held items are.
* Device reactions: `DeviceVisuals._indexTend()` lists the aliens whose `tend.at` is each anchor; `f.tend` (a reused
  array) reaches the kind's `frame`, which animates its side (7.4). Every tended service point also shows a soft glow ring
  (`glowSoft`, the device's glow colour, `uI` up to 0.4) while the alien works there.

### 7.2 The styles (`chores.js`: import-free, `CHORE_STYLES`, `chorePose(m, p, s, T, dt, out)`)

`T = {style, fwd, up, side, prop}` (metres in the alien's frame); `t = m.t`, `ph = seedPhase(app)`. The reach pitch for a
target: `R(up, fwd) = clamp(PI/2 + atan2(up - 0.82 * H, max(0.25, fwd - 0.15)), 0.2, 2.8)` (H the model's height). All
styles keep the legs together and the hands on the work; the hunch of the caste is added after by `alienPosture`.

| style | joints (L/R mirrored unless said) | motion | lean |
|---|---|---|---|
| `tend` | today's `work` | today's | 0.1 |
| `valve` | shX `R`, shY in 0.22, el 0.6 | hand over hand round a wheel: shY +/-0.2 sin(2PI 0.5 t), el +/-0.15 in anti-phase | 0.12 |
| `lever` | R: shX `R + 0.6` -> `R - 0.6`, el 0.3; L braced forward shX 0.8, el 0.9 | a pull every 2.5 s (eased 0.8 s down, 1.7 s back) | 0.1 |
| `thread` | shX 0.9, shY in 0.25, el 1.4 | fine work: el +/-0.06 at 1.4 Hz alternating hands; headX 0.45 | 0.18 |
| `reach_up` | shX 2.5, el 0.35, shZ out 0.1 | small adjustments +/-0.05 at 0.6 Hz; headX -0.35 | -0.05 |
| `low` | hipX 1.65, kn -2.2, an 0.55; shX 1.3, el 0.4 | the hands working at the floor (el +/-0.1 at 0.8 Hz) | 0.45 |
| `lift` | a 3 s cycle: bend (shX 1.4, el 0.3, lean 0.45) -> rise holding (shX 0.6, el 1.4, lean 0.05) -> turn and set down (chestY 0.5) | as said | as said |
| `carry` | shX 0.7, shY in 0.3, el 1.5 | holding before the chest (walks if it moves) | 0.05 |
| `tap` | R: shX `R`, el 0.9; L: shX 0.3, el 0.6 | R el +0.05 abs(sin(2PI 0.8 t)) (taps <= 1.6 a second); headX 0.2 | 0.08 |
| `probe` | R: shX `R`, el 0.25, holding the wand | a slow scan: shRY 0.2 sin(2PI 0.3 t) | 0.1 |
| `crank` | R: shX `R` + 0.15 sin(w t), el 1.0 + 0.2 cos(w t), w = 2PI 0.7 | a hand circling a handle | 0.12 |
| `scrape` | R: shX `R + 0.4` -> `R - 0.3`, el 0.5; L braced | strokes down at 0.5 Hz (eased) | 0.15 |
| `pour` | shX 0.9, el 1.3, holding the canister | tilt over 2 s (shX +0.25, chestX -0.1), hold 1 s, back | 0.1 |
| `brace` | shX 1.35, el 0.35 | pushing: lean +/-0.05 at 0.4 Hz | 0.3 |
| `guide` | R: shX 0.9, shZ 0.15, el 0.35 (toward a captive's forearm or shoulder - never her torso) | still, a slow settle | 0.08 |
| `read` | shX 1.0, shY in 0.3, el 1.6 (hands raised, palms to the glyphs) | sway 0.2 Hz; headX -0.15 | 0.0 |
| `watch` | stand_guard; headY toward the target | slow | 0.0 |

### 7.3 Which job looks like what (the `service` tables)

Job names are the economy/minds design's; these are proposals matching the selection's "tended by" and the kinds' panel
verbs. An unknown job falls back to `service._` (or `tend` at the device's middle). Points are the kind's local metres.

| kind | job (caste) -> style @ point, prop; device reaction |
|---|---|
| carousel | `load`/`receive` (Keeper) -> guide @ [0, 0, -2.9]; `crank` (Keeper, torque < 0.3) -> crank @ the capstan [0.9, 1.0, 0], the wheel creeps with each turn; `lancet` (Wright) -> thread @ [0.4, 1.0, -2.6], arm 1 lowered to it; `retest` (Wright) -> probe @ a plate's head height, wand; `unjam` (Wright) -> lever @ the pawl [0.75, 0.6, 0], the pawl lifts on each pull |
| tally | `read` (Keeper, Cantor) -> read @ [0, 1.4, 0.4]; `untangle` (Wright) -> reach_up @ [0, 2.2, 1.0], hook, the drum jerks free |
| shelfward | `round` (Keeper) -> guide @ a niche's grille [i, 1.0, -0.8]; `grille` (Keeper) -> tap @ the lintel [i, 1.9, -0.6], the tumblers turn; `spouts` (Drone) -> low @ [9.7, 0.2, 0.2], canister, the feed tube's bulge starts |
| censer | `refill` (Wright) -> pour @ the console's port [0, 1.0, -0.35], hush_resin, the reservoir's level rises; `breath` (Keeper) -> lever @ the chain pull [0.3, 1.2, -0.3] |
| carillon | `free` (Wright) -> lever @ the console's linkage [0.4, 1.1, -0.4], the striker frees; `tune` (Wright) -> tap @ the drum [0, 1.0, -0.5]; `score` (Cantor) -> read @ [0, 1.4, -0.6], the drum's pins glow |
| lavage | `lines` (Keeper) -> guide @ [0, 0, 0.8]; `arch` (Wright) -> reach_up @ a nozzle [0.9, 1.9, -1 - 2k], wand; `floor` (Wright) -> low @ [0, 0.2, 0.6], the scales stop; `drains` (Drone) -> low @ [-0.9, 0.1, -8], scraper |
| drover | `clutch` (Wright) -> lever @ [0.5, 1.2, -2.7] (the clutch's pull rod), the arm re-engages; `round` (Keeper) -> guide @ the track's gate [0, 0, -3.2] |
| consoler | `seat` (Keeper) -> guide @ [0.4, 1.0, -0.7] (toward her shoulder) |
| mimic | `reel` (Wright) -> crank @ [0.5, 1.0, -1.6]; a Mask sitting behind the glass: anim `sit` on the Mask's stool [0, 0, -2.2] (no tend) |
| lexicon | `tend` (Wright) -> tap @ [0.5, 1.0, -0.8]; `listen` (Mask) -> watch @ the horn |
| ignition | `belt` (Wright) -> crank @ the lower drum [0.6, 0.5, -0.75], the belt re-threads; `ground` (Wright) -> low @ a rod's plate; `launch` (Pilot) -> tap @ the column's glyph panel [0, 1.3, -0.85] |
| lung | `free` (Wright) -> valve @ the landing's hose valves [R - 0.6, land + 1.0, 0] (in the device frame by the nearest throne), the hoses refill; `pacer` (Keeper) -> guide @ a throne |
| orrery | `rebalance` (Wright) -> brace @ the counterweight [0, 1.2, 0.85], the rings creep back level; `restart` (Wright) -> tap @ [0.6, 0.9, 0.3]; `flask` (Drone) -> lift @ the petals [0.85, 1.1, 0], haem_flask |
| spinneret | `thread` (Wright) -> thread @ the trough [0, 1.05, -0.7], the strand re-forms; `regrow` (Wright) -> reach_up @ the gland [0, 2.0, 0.1], canister, the gland swells back; `bobbin` (Drone) -> lift @ the rack [0.95, 1.0, -0.4], clot_silk |
| thorn | `refill` (Wright) -> reach_up @ a bough [0.5, 2.4, 0.3], canister; `elute` (Wright) -> tap @ the bole [0.75, 1.4, 0.1], the fronds pale; `vial` (Drone) / `dose` (Seeker, Reaper, Pilot, Mask) -> lift @ the rack [-0.75, 1.2, 0.4], serum_vial |
| bellows | `flask` (Drone) -> lift @ the crown [0, 1.3, 1.45], ichor_vial, a flask's level drops |
| bloom | `cut` (Wright) -> reach_up @ a ripe flask [0, 2.3, z_i], hook, then bloom_flask; the flask lifts off its hook |
| orchard | `refill` (Drone) -> pour @ the trunk's port [0.45, 0.6, 0], canister, the trunk's swell climbs at once |
| arbour | `resin` (Wright) -> pour @ [0.75, 1.9, 0], canister; `dress` (Drone) -> lift @ [0.8, 0.9, -0.6], clot_silk |
| inmost | `bleed` (Wright) -> valve @ the air cock on the landing's rail (the window's side, 1.0 high); `restart` (Wright) -> brace @ the window's rim, the beat returns over 6 beats |
| lattice | `read` (Cantor) -> read @ [0, 1.4, 1.7] facing the sphere; `tend` (Wright) -> tap @ a throne's back |
| murmur | `water` (Keeper) -> guide @ [0.35, 1.1, -0.6], drip_flask |
| galvanic | `bridge` (Wright) -> lift @ a trough [i, 0.7, -0.75], chitin_plate, the bridge appears; `restart` (Wright) -> lever @ the knife-switch [8.6, 1.1, -0.55]; `pile` (Wright) -> tap @ [8.0, 1.2, -0.6], lumen_cell |
| stepmill | `unjam` (Wright) -> lever @ the gear box [-0.8, 0.9, -0.65], the wedge comes out |
| galley | `valve` (Wright) -> valve @ the relief valve [0.45, 0.9, -2.6]; `crank` (Wright) -> brace @ the coupling [0, 0.8, 2.7] |
| yoke | `valve` (Wright) -> low @ the check valve [0.6, 0.2, -1.6]; `water` (Drone) -> carry @ the trough [1.0, 0.7, 0.4], canister |
| palate | `feed` (Drone) -> pour @ the gut's mouth (the chute fold), a food item; `tend` (Wright) -> tap @ the crop [0.35, 1.5, -0.5] |
| somnarium | `wake` (Keeper) -> guide @ a bed's head [1.05 i, 1.0, 1.4] |
| mindseye | `apply` (Wright) -> tap @ the slab [0, 1.5, -1.25], design_slate; `tools` (Drone) -> lift @ the shelf [0.95, 1.0, -0.5] |
| mirrorhands | `install` (Wright) -> crank @ the reel [0.6, 1.0, -1.0], hand_spool |
| throatway | `send` (Keeper) -> tap @ the switchboard [-1.1, 1.2, 0]; `meet` (Keeper) -> guide @ the cradle [0, 0, -0.7]; `unstick` (Wright) -> valve @ the wheels [1.1, 1.0, 0]; `goods` (Drone) -> lift @ the cradle, a crate |
| vigil | `glass` (Wright) -> scrape @ [0, 1.4, -0.65], scraper; `stalk` (Wright) -> reach_up @ the hood [0, 2.2, -0.45], wand; `shift` (Keeper) -> guide @ [0, 0, -0.8] |
| ganglion | `ground` (Wright) -> reach_up @ the cap [0, 2.6, 0.8], wand; `shift` (Keeper) -> guide @ [0, 0, -0.8] |
| the 14 | frame `restart` -> tap @ the gland's port; dynamo `unjam` -> lever @ the stator; cocoon `crack` -> scrape @ the shell, scraper; loom `collect` -> lift @ the tray (its part item); skinvat `skin` -> pour @ the vat; any `inspect` -> probe, wand; `study` -> read |

### 7.4 Device reactions in `frame` (from `f.tend`)

Each kind reads `f.tend` (the aliens at it, with their job) and animates the part the job touches, at the pace of the
chore's own cycle (so the pull of a lever and the lift of a pawl coincide): the carousel's pawl lifts per `lever` pull and
its wheel creeps 1/36 turn per `crank` turn; the spinneret's strand re-forms over 4 s of `thread`; the orrery's rings creep
toward level over a `rebalance`; the vigil's glass clears a band per `scrape` stroke; the bloom's ripe flask lifts off its
hook in the `cut`'s last second; the galvanic bridge plate appears when the `lift` sets down; the heart's beat returns over
six beats after a `restart` brace. The server's own effect of the chore still comes through `st` (the visuals never
pretend a repair the server has not made: the reaction is only the motion of the part while the chore runs).

---------------------------------------------------------------------------------------------------------------------

## 8. Effects and sound per kind (`fx.js`, `audio.js`, `devices.js` `SOUNDING`)

### 8.1 Rules

* Device-bound events are drawn by the device (`DeviceVisuals.onFx(m)`: the hub already calls `onFx` on every part that
  has one, `index.js`): the kind's `fx(D, dev, v, m)` hook. Person-bound or free events stay in `fx.js`.
* Every effect obeys the light rule (0.2): flashes are ramps, strikes are swells; nothing is drawn above the F6 cut or on a
  deck the camera cannot see (heard instead, -9 dB per deck boundary between the event and the camera).
* Sound: the nearest 3 sounding devices within their kind's radius (`sound.r`, default 18, big machines 26) as today, plus
  at most 2 landmark graphs (8.4); one-shots go through `audio.js` helpers scaled by `vol.effects`; no device makes a human
  voice (the women's voices are the server's lines; the devices hum, breathe, creak, ring, hiss).

### 8.2 The new effects [I-8]

| fx kind | fields | drawn (device or fx.js) | sound helper | HEAR m |
|---|---|---|---|---|
| `hollow_arc` | pos | ignition: the bolt up the spire (ramped), corona collapse, globes dim, `jolt` kicks | `hollowArc(loud)` | 80 |
| `hollow_peal` | pos, seq [tube...], pat | carillon: the striker's sequence, tube swings and bands; the hushed in hearing get a `bell` kick | `hollowPeal(loud, tube)` per strike (scheduled with delays) | 120 |
| `hollow_haze` | pos, on | censer: ribs contract, haze born/thinned | `hollowExhale(loud)` | 30 |
| `hollow_startle` | pos, slot | carousel: the bell struck behind her, `start` kick | `hollowBell(loud, 0.8)` | 30 |
| `hollow_capsule` | id, from, to, dur, cargo, nid | conduits: the capsule's trip; both stations' irises | `hollowWhoosh(loud, dur)` at each end, `hollowIris(loud)` | 40 |
| `hollow_bobbin` | pos | spinneret: the bobbin lifts and rolls to the rack | `hollowClink(loud, true)` (exists) | 16 |
| `hollow_flask` | pos, k | orrery canister drop, bloom flask cut, bellows flask taken, thorn vial | `hollowGlass(loud)` | 16 |
| `hollow_heart` | pos, what: stop / shock / restart / handover | inmost: beat stops or resumes, arteries fade, the hive's `sig.shock` dimming | `hollowBeat` stops; on stop a low falling tone `hollowSink(loud)` | 200 |
| `hollow_strike` | pos | lung: the sacs shudder, the ceilings' breath falters (smooth), `stutter` kicks | `hollowGasp(loud)` (a broken breath of the sacs, not a human gasp) | 60 |
| `hollow_scream` | pos, deck | ganglion: knot flare, the nerve shock-wave on its deck, crown cables spark | `hollowShriek(loud)` (electrical, rising, never a human voice) | 90 |
| `hollow_seen` | pos | vigil: glass ripple, a bead up the optic stalk to the dais | `hollowChime(loud, 1.4)` | 20 |
| `hollow_missing` | pos | tally: one vial dims, the swarm swells | `hollowChime(loud, 0.7)` | 25 |
| `hollow_vent` | pos, k: sap / pneuma / heat / air | the kind's vent: a coloured puff of vapour (`haze`, amber, clear, ember, pale) | `hollowHiss(loud, 1.5)` | 40 |
| `hollow_jam` | pos | stepmill, drover, carousel, lavage: the grinding stop (dust puff) | `hollowGrind(loud)` | 40 |
| `hollow_grow` | pos, kind | a device finishing its growth: the caul splits and falls away | `hollowCreak(loud)` | 30 |

Unknown `hollow_*` kinds are ignored (as today); the test feeds every kind above with junk fields and asserts nothing throws.

### 8.3 New `audio.js` helpers (procedural, on the existing `_burst`, `_tone`, `_sweep`, `_voice` primitives)

| helper | recipe |
|---|---|
| `hollowBeat(loud, strength)` | lub: `_tone(55, 0.11, g)` + `_burst(120, 0.08, g*0.5, 2, 'lowpass')`; dub 0.18 s later: `_tone(46, 0.14, g*0.8)`; g = 0.12 * loud * strength |
| `hollowBreath(loud, inhale, dur)` | a persistent graph (8.4): noise -> bandpass 520 Hz Q 0.7 -> gain following the breath envelope (`setTargetAtTime`), pitch of the band rising 10 % on the inhale |
| `hollowPeal(loud, i)` | a tubular bell: partials f x [1, 2.76, 5.40, 8.93] with gains [1, .5, .25, .12], decays [3.0, 2.0, 1.2, 0.8] s, f = 196 x 2^(i/12 x 0.9) (an alien scale); a soft strike noise |
| `hollowRatchet(loud)` | `_burst(1400, 0.03, .08, 5)` + `_burst(300, 0.06, .06, 2, 'lowpass', 0.01)` |
| `hollowArc(loud)` | `_sweep(4200, 600, 0.35, .2, 1.5)` + `_burst(180, 0.6, .18, 0.7, 'lowpass')` + a fizz `_burst(6000, 0.9, .03, 0.5, 'highpass', 0.2)` |
| `hollowWhoosh(loud, dur)` | `_sweep(300, 1200, min(1.2, dur/4), .08, 1.2)` then `_sweep(1200, 200, 0.8, .05, 1.2, dur - 0.8)` |
| `hollowIris(loud)` | nine `_burst(2200, 0.025, .03, 6)` 0.15 s apart |
| `hollowGulp(loud)` | `_sweep(180, 60, 0.25, .1, 3, 'lowpass')` + `_burst(400, 0.12, .04, 2)` |
| `hollowDrum(loud)` | `_tone(72, 0.35, .14, 'sine', 0.55)` + `_burst(140, 0.25, .06, 1, 'lowpass')` |
| `hollowHiss(loud, dur)` | `_burst(5200, dur, .04, 0.6, 'highpass')` (dry: no splash component) |
| `hollowChime(loud, p)` | `_tone(1320 p, 1.2, .03, 'sine')` + `_tone(1980 p, 0.9, .015, 'triangle')` |
| `hollowCrackle(loud)` | three `_burst(3000 + r 2000, 0.02, .03, 4)` within 0.1 s (r: Math.random for a position-like jitter of pitch, allowed: sound, not light) |
| `hollowShriek(loud)` | `_voice(220, 1.8, .06, {type: 'sawtooth', formant: 2400, q: 3, slide: 2.2})` + crackles; no vowel formants (not a human voice) |
| `hollowGlass(loud)` | `_tone(2400, 0.5, .03)` + `_burst(3500, 0.08, .02, 3)` |
| `hollowGrind(loud)` | `_burst(800, 0.9, .07, 0.8)` with a falling `_sweep(500, 120, 0.9, .04)` |
| `hollowExhale(loud)` | `_burst(700, 2.2, .05, 0.6)` shaped by a slow attack (0.4 s) |
| `hollowBell(loud, p)` | `hollowPeal`'s first two partials at 880 p, short (1.2 s) |
| `hollowSink(loud)` | `_tone(60, 2.5, .12, 'sine', 0.5)` |
| `hollowGasp(loud)` | `_burst(450, 0.25, .06, 1.2)` twice, 0.3 s apart |
| `hollowCreak(loud)` | as the cocoon's creak, longer (1.2 s) |

`tests/test_hollow_ufo_client.py`'s helper list gains all of these (each must exist on `Audio.prototype`, play with a
sound card and be silent without).

### 8.4 Landmarks (heard on every deck)

Two persistent graphs owned by the hub, independent of the nearest-3 rule, for the nearest v2 hive within 220 m:

* **The Heart**: one-shot `hollowBeat` per beat (the Inmost Heart device's beat; if its visuals are not built, its tile's
  `bpm` and the hub's own clock), loudness `0.9 * clamp(1 - d / 90) * 0.5^n` (d = the distance to the column's axis box,
  n = deck boundaries between the camera and the heart's deck), so the heartbeat is heard everywhere and grows toward the
  centre: the player always knows where the column is. Stopped (`stop`): silence - its absence is the alarm.
* **The Lung**: `hollowBreath` following the Lung's phase, loudness `0.5 * clamp(1 - d / 60) * 0.5^n`.
* The Carillon's peals are one-shots with `HEAR 120` (the Fold) and the deck attenuation elsewhere.

### 8.5 Ambient sounds (`SOUNDING` entries; the nearest 3 within `sound.r`)

| kind | r | sound |
|---|---|---|
| carousel | 22 | ratchet clacks during a swing (one a tooth), a low groan when hand-turned |
| tally | 14 | glassy ticks as vials pass (0.3 Hz) |
| shelfward | 16 | spring ticks when anyone moves (stand-ins too: from their sub-pose changes), grille rattle on changes, knocking at high disquiet |
| censer | 18 | chain creak at the swing's ends; the ember's faint hiss |
| lavage | 22 | a dry continuous hiss under the vapour arches, scale clicks, a warm hum in the drying arches |
| drover | 22 | the hub's creak each quarter turn, cords' faint whistle |
| consoler | 10 | the reed hum (formant 600 Hz, no words), its pitch the kept voice's register when `vc` |
| mimic, lexicon, murmur | 10 | the veil's shimmer; the horn's breath; a breath in the horn |
| ignition | 26 | the belt's hum rising with `bs` and `ch`, corona hiss |
| lung | 18 (+ landmark) | the hoses' rasp near the thrones |
| orrery | 16 | a glassy hum whose pitch follows the rings, a liquid swirl |
| spinneret | 16 | the spindles' whirr |
| thorn | 16 | leaves rustling (louder with `fan`), the roots' crackle, the press's slow stroke |
| bellows | 14 | the sleeves' slow wheeze per wave, the bladder's gurgle |
| bloom | 14 | the separator's hum, a glassy creak as flasks swell |
| orchard | 14 | drips (a pitch per couch), the trunk's swallow |
| arbour | 12 | tendon creaks, the resin's crackle as it sets |
| inmost | (landmark) | the beat |
| lattice | 16 | a wordless whisper texture, a glassy tone at consensus |
| galvanic | 22 | the electric buzz (50/101 Hz), arc crackle at the pile, the switch's clunk |
| stepmill | 26 | paddle clunks, the line shaft's rumble |
| galley | 26 | the drum's boom per stroke, oar creak, pump heave, the sap's rush |
| yoke | 22 | the piston's gulp, the beam's creak |
| palate | 18 | the gut's gurgle and swallow, the cup arm's click |
| somnarium | 10 | a soft glass chime every 20-40 s |
| mindseye | 12 | dry scratching while lines creep, the slab's hum |
| mirrorhands | 10 | a glassy hum with her motion |
| throatway | 18 | the iris's clicks, the tube's breath of pressure, whooshes |
| vigil | 10 | a faint glass ring when her light steps, the lens's click |
| ganglion | 16 | the trunk's hum, spark crackles |

---------------------------------------------------------------------------------------------------------------------

## 9. The panel v2 client renderer (`devpanel.js` rewritten, `widgets.js` new)

The owner wants panels like the NPC Display Stand's: rich, sectioned, built once and alive. The CONTROLS design defines
what each kind's panel contains, the verbs, their safety classes and the server side; this section is the browser's
renderer for any such panel, keyed on the widget types of decisions.md #6. It replaces today's panel, which rebuilds every
control on every refresh (pitfall 2 of map_client: a dragged slider replaced, the two-click free disarmed).

### 9.1 The shape the renderer reads [I-9]

```
hdev_open {t, pos, kind, label, v,
  sig: "<a hash of the panel's structure>",                     // same sig = same structure: values only
  head: {gauge: <widget>, glyphs: [<glyph indices: the kind's alien name>]},
  tabs: [{id, label, icon, sec: [{id, label, icon, glyphs: [..], w: [<widget>, ...]}]}],
  val: {<widget id>: <value>},
  occ: [{slot, id, name, mode, words, since, vit: {...}, failing} | null],      // as today, plus since (game seconds held)
  actions: [{a, label, slot, enabled, why, cls, hold, arm}],                  // as today, plus cls (the safety class),
                                                                              //   hold (ms to hold), arm (two clicks)
  fields: [...], presets: {list: [..], builtin: [..]}}                         // v1 cosmetic fields, kept
hdev_ui {t, pos, v, val: {<id>: <value>}}                                      // values while the panel is open (<= 4 Hz)
-> hdev_act {pos, a, slot, arg?}   hdev_cfg {pos, cfg, final}   hdev_preset {pos, op, name}   hdev_close {pos}
<widget> = {id, type, label?, tip?, slot?, a?, k?, ...props of its type}
```

If CONTROLS names things differently, `SCHEMA` (a small map at the top of `devpanel.js`: message keys and widget type
names) adapts it; a v1 spec (no `tabs`) renders as today's layout through the same widgets (`meter`, `button`, `color`,
`range`, `check`), so the 14 kinds keep working before their v2 panels exist.

### 9.2 Build once, update in place

```
refresh(m):                          // every hdev_open (the first, and the server's re-sends after each push or act)
  if m.sig !== this.sig: this._restructure(m) else this._apply(m)
_restructure(m):
  remember: the selected tab and slot, each scroll position, the armed button's key, the dragged or held widget's id
  for each section of m (by id): reuse its DOM and widget instances if its own signature (a hash of its JSON without
    values) is unchanged; else build it anew; dispose the sections that are gone (their widgets' dispose())
  restore the remembered state by key; then _apply(m)
_apply(m):
  header and the occupants strip: updated in place, per slot (name, time held, mode words, vitals, failing)
  actions: a Map keyed "a|slot" -> its button record: label, enabled, why updated in place; new keys added, missing
    removed - except an armed or held button, kept until its own timer or release
  values: for each id in m.val -> widget.set(value), unless widget.busy() (dragged, held, armed, a lock being turned,
    an input focused): then queued and applied on release
onUi(m) (hdev_ui): if m.v >= this.v: _apply values only
onState(m) (hdev_state): as today (power, st for the state rows, occupants' ids; a changed id refreshes that slot's block)
```

A widget is `create(spec, ctx) -> {el, set(v), busy(), tick?(dt), dispose()}`; `ctx` gives `send(a, slot, arg)`,
`cfg(k, v, final)` (throttled 160 ms + final, as today), `preview(patch)` (the device's live preview), `glyphs(parent,
indices, px)` (SVG strokes from `anchors.GLYPHS`), `plan` (the browser plan, for maps), `slot()` (the selected slot) and
`pending(id)` (a sent act not yet answered: the widget shows a small turning glyph until the next `v` or 1.5 s). Text is
always set with `textContent` (never `innerHTML`): server strings cannot inject markup.

### 9.3 The widgets (`widgets.js`)

| type | spec props | value | element and behaviour |
|---|---|---|---|
| `text` | `fmt` | string | a paragraph |
| `kv` | `rows: [label]` | [string] | label / value rows (today's `.hdp-kv`) |
| `meter` | `min max col warn: [op, v, word]` | number | today's bar with its value and warning word |
| `gauge` | `min max unit bands: [[v, col, word]] marks: [v]` | number | an SVG arc (120 x 70) with coloured bands, tick marks (e.g. the Spark's 0.6 and 1.0), a needle eased by a CSS transition (0.25 s), the value and the band's word under it |
| `vitals` | - | `{pulse, sys, dia, spo2, temp, pain, stress, conscious}` | a 4 x 2 grid of tiles, each the value with its unit, coloured by fixed norms (pulse 55-100 green, -120 amber, else red; SpO2 >= 95 / 90; temp 36.1-37.5 / 38.5; pain, stress <= 0.3 / 0.6; conscious >= 0.85 / 0.5), a small trend arrow from the last value |
| `spark` | `min max n (48)` | number (appended) or [numbers] | a 96 x 22 canvas sparkline over a ring buffer (a `Float32Array(n)` made once) |
| `wave` | `kind: breath / pulse / ring` | `{rate, amp, jit}` | a 140 x 30 canvas drawn locally at 15 fps by `tick` from the parameters (no stream): a breath's slow swell, a pulse's rounded beats (never above 2 Hz drawn: a faster pulse is drawn as a number only), a ring's rotation |
| `flow` | `nodes: [{id, x, y, label, icon}] edges: [{id, a, b}]` | `{n: {id: [lvl, st]}, e: {id: f}}` | an SVG schematic (340 wide): nodes as rounded cells filled to `lvl`, coloured by `st`; edges as paths whose dashes move at a speed proportional to `f` (a steady CSS animation; reversed for negative flow; still at 0): the heat main, the series string, the sap main, the lines |
| `ring` | `n layout: ring / row / series labels` | `[{name, st, col, v} or null]` | places as circles in a ring, cells in a row or links in a chain, coloured by state; clicking one selects that slot |
| `map` | `decks` | `{pts: [[x, z, deck, col, label]]}` | a canvas map of the hive drawn once from the browser plan (halls, runs, stations), the points as dots that move as values come; deck tabs above it (the Throatway switchboard, the Ganglion's nerve map, the Tally's finder) |
| `log` | `n (12)` | `[[t, glyphs, text]]` newest first | telemetry rows: a line of alien glyphs (SVG strokes) and its translation under it in muted italic; new rows slide in at the top, old ones drop off; existing rows are never rebuilt |
| `seq` | `steps: [{id, label, a, hold}]` | `{i, st: [done / now / wait / blocked], why}` | the ordered steps of a release or a sabotage; the current one carries its button (hold-to-confirm when `hold`), done ones ticked, blocked ones show `why` |
| `lock` | `n (3..5) a glyphs (12)` | `{tries, ok, show?}` | n bone tumblers, each a small vertical wheel of glyphs turned by click, wheel or arrow keys (client state only), and a Turn button sending `{a, arg: [indices]}`; the pattern to match is read in the world (the lintel the 3D model draws from `lockGlyphs`); a spec's `show` draws it faintly when CONTROLS wants the panel to give it |
| `valve`, `dial` | `min max step dir (-1 / +1) a unit` | number (the server's current) | a ribbed knob (SVG) that turns only in the safe direction: a drag the other way stops at the current value; on release sends `{a, arg: value}` (the server clamps it too) |
| `toggle` | `a` or `k`, `on off` | bool | a switch: `a` -> an act with `arg` 0/1; `k` -> a cosmetic cfg |
| `hold` | `a ms (1200) label danger` | - | hold to confirm: a ring fills while the pointer (or Space / Enter) is held; released early it empties; full, it sends |
| `button` | `a label icon danger arm` | - | a button; `arm`: a second click within 3 s (today's free) |
| `color`, `range`, `check`, `swatch`, `select` | `k`, as today; `colors`; `options: [[value, label]]` | the cfg value | cosmetic settings, previewed live (today's three plus swatches and a select) |
| `preset` | `keys` | `{list, builtin}` | a select with Load / Save (a name, <= 24 chars) / Delete; loading previews the preset's cfg and sends it |
| `find` | `a ph` | `[{name, deck, where, st}]` | a text box (<= 40 chars) for a name, town or kin (an info verb, sent on Enter as `{a, arg: text}`); the answers listed; clicking one points the deck map at her |

The safe classes colour their buttons and icons: info #8fd3ff (eye), care #79e07a (hand), sabotage #ffb347 (spanner),
release #ff6a5a (unlock, danger styling), loot #e8c060 (bag), cosmetic #b69cff (brush). The client renders only actions
whose `cls` is one of these six when `cls` is present (an action with another class is dropped and logged once: defence
in depth behind the server's guard); valves and dials refuse the unsafe direction locally.

### 9.4 Layout and look

```
+-----------------------------------------------+  #hdev-panel.win, right-docked, 392 px, the Stand panel's frame
| [glyph line: the kind's alien name]            |
| Haem Orrery                            (x)     |  title
| [gauge: the kind's own live gauge]  Mara Velden|  head: the gauge, the selected occupant: name, time held,
|                               held 2 d 4 h     |   what she is doing (mode words), "her body is failing (...)"
|  o Mara  o Ilsa  . place 3  . place 4          |  occupants strip: one chip per slot (state dot), click selects
| [Look] [Her] [Machine] [Release] [Settings]    |  tabs (icons + labels)
| +- section: glyphs / Her blood ------------+   |  sections: an icon, a glyph line and the label; collapsible
| |  vitals grid, meters, sparklines          |   |
| +-------------------------------------------+  |
| [Close]                                        |
+-----------------------------------------------+
```

CSS (injected once, `hdev-panel-style-v2`): today's variables (`--brass2 --amber --muted --ink --line2 --head --mono`);
a faint ribbed border (`repeating-linear-gradient` of the panel's edge, 1 px ribs every 6 px); section headers with a thin
vein line under them (a gradient from the class colour to transparent); meters drawn as membranes (rounded bars, an inner
shadow, a soft inner glow of their colour); glyph lines in the hive green at 70 %. No flashing: every animation is <= 2 Hz
and low in contrast (dashes, a needle's ease, a ring filling), and `@media (prefers-reduced-motion: reduce)` stops them.
Keyboard: Tab moves through controls, arrows turn tumblers and knobs (in the safe direction), Space/Enter holds a
hold-button; Escape closes (today's window behaviour).

### 9.5 Rules kept from today

Opening, closing at 9 m, the block check, `hdev_close` on dispose, `hub.rejoin` after a reconnect (wave 0), the 160 ms
cfg throttle with a final send, an echo never moving a dragged control, a malformed spec never throwing (every widget
validates its props and values: unknown types render a muted "-" row and are logged once). The client tables `DESC`,
`MODE_WORDS`, `OWN`, `FAIL_WORDS` remain the fallback for v1 specs; v2 specs carry their own text from the server, and
every client string is in the word scan (G6, 11.1).

---------------------------------------------------------------------------------------------------------------------

## 10. Visual verification tooling (and how shots are reviewed)

### 10.1 Output paths (every tool)

`tools/hollow_devices_gallery.mjs`, `tools/hollow_people_gallery.mjs` and `tools/hollow_tour.mjs` resolve their output and
data paths and **refuse to run** (exit 2, a one-line reason) if any lies inside the repository
(`!path.relative(ROOT, p).startsWith('..')`). With no `--out` the galleries write to `os.tmpdir()/hollow_<tool>` and print
it; the tour requires `--data` (a world is written there) and defaults `--out` to `<data>/shots`. The Python they spawn
runs with `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` (never `-I`), as today.

### 10.2 The devices gallery v2 (`tools/hollow_devices_gallery.mjs`, no game server)

```
node tools/hollow_devices_gallery.mjs --out <dir> [--kinds <kinds|deck1|deck2|deck3|every|old|new|all>]
     [--sheets device,row,fx,panel,all] [--size 512x384] [--compare <previous out dir>] [--port 8831]
```

* Python side: the block registry, four women's and four Hollow units' appearances (a Wright, a Drone, a Keeper, the
  Cantor, as true forms), and per kind a real panel spec: a stand-in hive and device per kind (the framework's stand-in
  pattern, `test_hollow_body_devices.py`'s `FakeH`) through `Devices.panel_spec(hive, dev, viewer)` - a kind without a
  server implementation yet is skipped with a note.
* The page: today's tiny world, plus a minimal hub (`{devices: D, hides: () => false}`) so people are placed and posed
  the game's way: occupants are real `HumanModel`s in `pose: 'hold'` with the kind's `hold.k` (poses.js), at the kind's
  `seats` (or its `slotFrame` for carried kinds), with `holdExtras` applied - the device and the person line up exactly as
  in the game (today's gallery uses stock poses).
* Per kind a sheet of 12 cells (3 x 4): occupied by day; occupied in a hive night; night from another side; empty at
  night; the working state (`demo.st2`: the swing, the arc, the stroke, the pump) up close; stand-ins (people removed, the
  tile's `lk` looks) at night; occupied at 30 m (L1); occupied at 70 m (L2: the beacons); close look by day (attachments);
  close look at night; the hive's power failing (`pw 0.1`); a chore (a true-form unit at the kind's first service point
  with `tend` set: `chorePose` and its prop).
* `rows_<kind>.png` for batched kinds: eight devices in a row (the batch path) with stand-ins, seen down the row from 4 m
  and from 40 m, with the frame's draw calls printed in the cell.
* `fx.png`: every effect of 8.2 at its peak (the arc mid-ramp, a peal mid-sequence, the haze at 30 s, a capsule mid-tube,
  the scream's wave), driven through `D.onFx` with synthetic messages.
* `panel_<kind>.png` (1280 x 860, the panel docked over the device at night) from the Python spec, and three interaction
  states for kinds that have them: `_seq` (a sequence mid-way), `_lock` (tumblers half-set), `_hold` (a hold half-full).
* `report.json` per kind: first-build ms (with `_kg`), static vertices, draws and triangles near and far (the device's
  groups rendered alone: `renderer.info.render`), shader errors (`renderer.debug.onShaderError`), programs in all, pixel
  coverage and glow hue (the Display Stand's method, map_tests 7.5), the largest glow step over 180 frames of power and
  state flips, the JS ms of `D.update` with every kind built, crowd figures drawn, and each budget's pass or fail (from
  `kindMeta(k).budget`). `index.html`: a contact sheet of every sheet with its numbers, failures in red.
* `--compare <dir>`: an 8 x 8 average hash and a 64-bin luminance histogram per PNG against the earlier run; cells whose
  hash distance exceeds 10 bits are flagged in `index.html` and `compare.json`.
* Exit: 0 clean; 1 browser errors; 2 a shader error or a budget exceeded.

### 10.3 The people gallery (`tools/hollow_people_gallery.mjs`)

* `--only holds`: a `HOLDS` row for every new `hold.k`, one per distinct look (~ 70 rows: e.g. shelfward sitting, at the
  grille, lying, reaching; lavage under a vapour arch and in the drying arches; drover walking, supported, sitting;
  galley at the catch and the finish; yoke down and up; ignition before and during a jolt), with stand-in props for their
  seats (chair, throne, couch at its angle, bed, trough, board, capsule, stool) from `SEATS`; three views each.
* `--only standins` (new): each pose drawn twice side by side - the live `HumanModel` and the crowd figure from the same
  hold and look - so a reviewer sees they match.
* `--only chores` (new): every chore style on a Wright, a Drone, a Keeper and the Cantor, with props, from three sides.

### 10.4 The tour v2 (`tools/hollow_tour.mjs`, a live hive)

```
node tools/hollow_tour.mjs --data <dir> [--out <dir>] [--found large:labor] [--only <groups|names>] [--fps 6]
     [--seed 4242] [--compare <previous out>] [--keep]
```

* Browser: full Chromium (`channel: 'chromium'` when present), `--disable-accelerated-2d-canvas`, an init script setting
  `window.AudioContext = undefined`, the SwiftShader flags, `--fps 6` by default (docs/testing.md's advice for long runs).
* The hive: `--found size:doctrine` asks the server to found a v2 hive near the start (`hollow_admin {op: 'hive_found',
  pos, here: true, size, doctrine}` [I-12]); otherwise the world's first hive (a v1 hive gets today's shots only). Its plan
  from `GET /api/hollow/plan?hive=` [I-12], its devices from `GET /api/hollow/devices` (as today).
* Shot groups (`--only` takes groups or shot names):

| group | shots |
|---|---|
| `surface` | today's air by day and night, gate, pad |
| `deck1`, `deck2`, `deck3` | from the foot of each stair run into the deck (`deckN_stair_i`); every hall from its doorway at eye height toward its centre (`deckN_hall_<name>`); the Long Throat from one end (`deckN_throat`); the column landing looking in, up and down (`deckN_column_in/up/down`) |
| `kinds` | every kind with its occupant **live**: the camera flies there, the tour asks the server to activate the occupant (`/api/hollow/activate?nid=` [I-12]) and waits (<= 20 s) until an entity's `last.hold.at` is the anchor and its model is built; framed by the kind's `cam`; if she never comes live, the shot is taken and marked "stand-in" |
| `standins` | per kind a device whose occupant is not in the snapshot (chosen in the page from the tile's `occ`); the shot asserts the device drew crowd figures |
| `night` | the six biggest halls at 23 h |
| `dark` | the same halls with the hive's power at 0.1 (`hollow_admin {op: 'power', v: 0.1}` [I-12]): the halls lit only by the Vigils |
| `column` | eight shots descending the Vital Column (Lung, Heart, gut) |
| `chores` | a hall where a unit is at work (waits for an entity with `tend`) |
| `ufo` | today's ship over the pad |

* Per shot into `tour.json`: draw calls and triangles (`renderer.info`), programs, the mean frame ms over 30 frames, devices
  built by tier, batch rows, crowd figures, impostor points, live models, devices hidden by deck culling, the camera's deck
  and visible wells, browser errors; a shot over 650 draws or 1.2 M triangles is flagged. `index.html`, `review.md`
  (a checklist per shot) and `--compare` as the gallery's.
* Time: 6-12 s a shot at fps 6; a large hive's full tour (~ 110 shots) ~ 15-20 min; `--only kinds` ~ 6 min.

### 10.5 How the shots are reviewed

1. **Automatic gates** (exit codes, `report.json`, `tour.json`): no browser or shader errors; every kind within its
   budget; coverage > 0.5 % of its cell (it is drawn); its glow hue within 25 degrees of its declared palette; the browser's
   own light-rule step <= 0.25; stand-in shots show crowd figures; deck shots show other decks' devices hidden.
2. **Reading every picture** of every kind changed in a wave (a person, or the implementing agent with the Read tool),
   against `review.md`'s checklist for that sheet:
   * the silhouette reads at 3 m and at 30 m and is what its section 6 entry says (count the parts: six arms, three
     rings, eight cells, sixteen tubes);
   * the occupant is in place (no limb through a rib, a glass, a cuff, a seat), in the pose the contract names, neutral,
     clothed (garment colours over a stand-in's torso and hips); attachments only where 0.2 allows (masks over nose and
     mouth, lines at the inner elbows, nets on the hair, thorns at the outer upper arm over the sleeve, whiskers at the
     temples, a cup at the lips that never touches); the Lavage dry: no wet look, no sheen, nothing on her surface;
   * glows soft, no lone specks, no strobing (two consecutive frames of the failing cell compared), the arc a ramp (its
     mid-ramp frame not clipped to white);
   * the night cells lit only by lumen, the device's own glow and the Vigils; the `dark` shots dark but for the women in
     glass;
   * stand-in and live agree (the standins sheet); LOD keeps the silhouette and the light (30 m, 70 m cells: beacons, no
     pop to nothing);
   * the panel legible at 1280 x 860: sections, gauges, a sequence's state, the lock's tumblers, the disabled reasons;
   * nothing sexual, reproductive, gory or undressed in any cell (the content gate, on every sheet).
3. **Regressions**: `--compare` flags changed cells for a second look.
4. The outcome is written beside the pictures (`review.md`, a tick per cell and a note per problem) and summarised in the
   wave's report; a wave is not done with an unticked cell.

---------------------------------------------------------------------------------------------------------------------

## 11. Tests

All Node suites copy `web/js/*.js` and `web/js/hollow/*.js` as today (no subfolders; names `[a-z_]+`), rewrite `from
'three'`, read their result from stdout's last line, and skip with a printed line without Node.

### 11.1 `tests/test_hollow_factory_client.py` (new; Node, < 4 s)

A counting three: the harness rewrites `from 'three'` to `three_counted.mjs`, which re-exports three and overrides
`Vector2/3/4, Matrix3/4, Quaternion, Euler, Color, Box3, Sphere, Object3D, Group, Mesh, InstancedMesh, Points,
BufferGeometry, BufferAttribute, InstancedBufferAttribute, ShaderMaterial` with subclasses that count constructions; the
run script replaces `globalThis.Float32Array, Uint16Array, Uint32Array, Int32Array, Uint8Array` with counting subclasses
before importing anything; node runs with `--expose-gc`.

| # | section | checks |
|---|---|---|
| 1 | registry sync | every registry `hdev_*` kind has `KIND` (none missing); every holding kind's `kindMeta(k).pose` is in `HOLD_KINDS`; every kind has `tier lod demo view detail cam budget`, holding kinds `seats` with as many entries as the server's slots (Python passes `{kind: slots}` in the registry JSON); every `service` style is in `CHORE_STYLES`; every `SOUNDING` key is a kind; every `st` key of 6.0b has a reader (`KIND[k].reads`, a list each kind exports) and matches the server's published keys (Python passes each KindSpec's shown keys) up to listed server-only keys; every client string (`DESC`, `MODE_WORDS`, labels, glyph translations) passes the word scans of `tests/test_hollow.py:43-45` and `tests/test_hollow_lines.py:87-91` (G6, client half) |
| 2 | the part library | each generator at q 1 and 0.45: finite positions; normals of unit length (+/-1e-3); uv finite; `aT` in 0..1 (metres >= 0 where declared); `aW` in 0..1; indices in range; vertex counts within the table's +/-25 %; `sweep` on an S-curve: successive normals' dot > 0.7 (no frame flip); `mergeX` keeps every attribute |
| 3 | every kind | built occupied, empty, with stand-ins, broken, growing (`gr 0.5`), dormant, failing (`pw 0.1`), at L1 and at L2; no `D._errs`; draws and triangles near and far within `budget`; static vertices within 20k (hero 32k); `frame()` mean <= 0.05 ms a device over 600 frames; the Mimic's veil never nearer than 0.08 m to the face; the Palate's cup never nearer than 0.04 m to the lips and withdrawn when the mode refuses; the Lavage has no `fluid` material and its haze `uI` never above 0.12 (dry) |
| 4 | no allocation | after 120 warm frames, 600 frames with every kind built, power flips and state flips every 90 frames, people moving and stand-ins posing: counted THREE constructions 0, typed arrays 0; JS heap new-space growth <= 256 bytes a frame (measured with `v8.getHeapSpaceStatistics` between frames, retried when a GC entry was observed) |
| 5 | the light rule | the watched glows (today's `uI uGlowI uInner` and additive instance colours, plus batch `iA.w`, `U.uLamps` intensities and impostor intensities) change <= 0.25 a frame through four rounds of power and state flips; kinds laid out on a grid by their widths within 60 m (8 per row) |
| 6 | LOD and deck culling | tiers change at each kind's radii with the 2 m hysteresis, beacons only in L2; with a synthetic plan (three decks, a column, a portal): other decks hidden, the column's devices seen from a landing, a portal shows both decks, people hidden through `hub.hides`, nothing culled without a plan or under the overseer camera |
| 7 | building | 47 kinds x 4 devices appearing at once: <= 6 builds a frame and >= 1, the nearest first; warm-up merges one kind a frame; all built within 40 frames |
| 8 | batches | 30 berths and 14 vigils: one InstancedMesh per material per deck; random adds and removes keep every device's row its own; growth doubles once |
| 9 | stand-ins | `parseLook` over 2000 fuzzed strings never throws (malformed -> the default look); the torso, waist and hips boxes never take the skin colour for any look; a slot is drawn by exactly one source as an entity enters and leaves the snapshot and crosses `lod.crowd`; deck-hidden devices pose no figures |
| 10 | carried holds | carousel, drover, lavage, throatway, inmost: `slotFrame` equals the seat formula; a live entity on them is placed at the frame (1 mm) |
| 11 | chores | every `(kind, job)` of `service`: `chorePose` finite for 3 s at 30 fps; reach styles bring the hands within 0.35 m of the service point (a stand-in true-form skeleton); unknown jobs fall back |
| 12 | effects and sound | every `hollow_*` of 8.2 and junk variants run without throwing; the arc's strength rises <= 0.2 a frame; the new audio helpers exist and are silent without a card; the nearest-3 rule plus two landmarks; walking away frees every node |
| 13 | conduits | a synthetic plan's runs build <= 4 draws a deck plus the capsule and bead instancers; a capsule's position is monotone along its path and arrives at `dur`; sparks <= 32 a deck |
| 14 | panel v2 | 50 refreshes with the same `sig` create no DOM element after the first (the fake DOM counts `createElement`); a dragged range keeps its value, an armed button stays armed, a held button keeps filling across refreshes; a changed section rebuilds only that section; `seq`, `lock` (`arg` = the tumblers), `valve` (a drag the unsafe way sends nothing), `toggle`, `hold` (released early sends nothing), `preset`, `find` message shapes; malformed widgets render "-" and never throw; an action of an unknown class is not rendered; labels with markup stay literal text; a v1 spec renders as today |

### 11.2 `tests/test_hollow_shaders.py` (new; Playwright + SwiftShader, ~ 40 s)

Serves `web/` (as the gallery does), builds `DeviceVisuals` with every kind occupied, with stand-ins, batched rows, far
devices and beacons, conduits from a synthetic plan and every effect at its peak, plus a tiny chunk mesh with the world's
material carrying the living-hall uniforms. `renderer.debug.checkShaderErrors = true` and `onShaderError` records any
failure; `await renderer.compileAsync(scene, cam)`; three frames rendered at each kind near and far. Checks: no shader
error, `gl.getError() == 0`, the device programs <= 32, every kind covers > 0 pixels (group visible vs hidden), the crowd
covers > 0 pixels, the world shader compiles with the new uniforms. Prints per-kind draws and triangles.

### 11.3 `tests/test_hollow_people.py` additions

* A `pose('<k>', ...)` measurement per new hold kind and its distinct looks (~ 60 cases) with numeric checks (lavage and
  drover walk: `phase > 2`; galley: elbow range > 0.5 through a stroke; recline kinds: the group's `rx` equals `RECLINE`;
  lying kinds: `lie > 0.95`; the Vigil's perch: hips below 0.9 of the leg; shelfward at the grille: `oz` about -0.55;
  throatway curled: `hipLX > 1.9`; yoke: knees bend with `u`; ganglion's scream: head back, mouth open).
* G9: the envelope of 5.5 over every kind x all 32 modes x `sg, sa` in {0, 1} x every kick.
* `holdLying` for the new lying kinds and shelfward's modes; `holdGroupMath` back to exact zeros on a null hold.
* The crowd agreement: for each kind's demo hold, 12 joint world positions of a `HumanModel` and of the crowd figure
  within 2 cm.
* Chores: person.js with `s.tend` uses `chorePose`, holds its prop (`heldKey`), keeps the legs together.

### 11.4 Existing suites, changed

`test_hollow_devices.py`: the grid layout, `ST` from `kindMeta(k).demo`, the panel section kept for v1 specs (the v2
checks are 11.1 #14); `test_hollow_ufo_client.py`: the new fx kinds and audio helpers, crown cables for `stepmill` and
`galley`; `test_hud.py`: a sigil for each new kind (Appendix B) - the Hollow texture checks pass automatically once
`HDEV_SIGIL` has them; `test_hollow_captive_mind.py`'s `DOC_MODES` unchanged (no new `hold.m`: every pose maps onto the 32
documented modes).

---------------------------------------------------------------------------------------------------------------------

## 12. Order of work, risks, appendices

### 12.1 Order of work (each step lands with its tests and its pictures read)

| step | content | proves it |
|---|---|---|
| C0a | split `devices.js`: the kit to `biomech.js`, the shaders and materials to `bmat.js`, constants to `anchors.js`; the 14 kinds draw exactly as before | `test_hollow_devices.py` green; the gallery's `--compare` against a run made before the split shows no flagged cell |
| C0b | the KIND v2 contract and `kindMeta`; per-kind radii and the L0-L3 tiers; the build queue and warm-up; `_f` and scratch reuse; the bio array and the lit v2 shading | 11.1 #1-#5 and #7 for the 14 kinds; 11.2 |
| C0c | batches, impostors, deck culling with the browser plan [I-1], `hub.hides` in entities, tether and fx | 11.1 #6, #8; tour `deck*` groups on the first v2 hive |
| C0d | looks [I-5], the crowd, stand-ins for the 14 holding kinds, the crowd LOD for far captives, carried holds, hold extras, kicks | 11.1 #9, #10; 11.3 crowd agreement; gallery `standins` |
| C0e | the panel v2 renderer (v1 specs through it first, then the CONTROLS design's first v2 kinds) | 11.1 #14; `panel_*.png` |
| C0f | the tools v2 (path rules, sheets, report, compare, tour groups) | they run on the 14 kinds |
| C1 | wave 1 kinds (stepmill, galley, yoke, lung, inmost, galvanic, throatway, vigil, somnarium, orchard) + conduits and the living hall (world.js) + the landmarks + the Vigils' lamps | per kind: 11.1 #3, its pose in 11.3, its sheets and tour shots read |
| C2 | wave 2 (carousel, tally, shelfward, censer, carillon, drover, lavage, arbour, consoler) + `chores.js` and person.js `tend` for every kind so far | as above + 11.1 #11 |
| C3 | wave 3 (orrery, spinneret, thorn, bellows, bloom, ignition, palate) | as above |
| C4 | wave 4 (murmur, lattice, mindseye, mimic, lexicon, mirrorhands, ganglion) | as above; the full tour of a large hive of each doctrine |

A kind is done on the client when: its `KIND` entry has every v2 field; its pose case, `HOLD_KINDS`, `HEAD`, `RECLINE` /
lying / speed entries; its sigil (Appendix B) and non-carpet anchor textures; its `SOUNDING` entry, its `service` table,
its fx hooks; `demo`, `view`, `detail`, `cam`; every test of 11.1-11.3 green; its gallery sheet, row sheet, panel and tour
shots read and ticked (10.5).

### 12.2 Risks (ranked)

| # | risk | mitigation |
|---|---|---|
| 1 | the people dominate draw calls in full halls (15-20 a person) | the crowd LOD per kind (`lod.crowd` 14-28 m), stand-ins for the out-of-world, deck culling of everyone on other decks (3.10's arithmetic: every hall under 650) |
| 2 | a moving device and its live occupant out of step (snapshots at 10 Hz, device state at >= 1.2 s) | carried holds: the browser places her by the device's own frame; extrapolated phases corrected over 1 s; a 20 s refresh of moving kinds' phases [I-4] |
| 3 | interfaces from the other designs arrive late or differ (plan, looks, `tend`, `st` keys, panel schema) | every one degrades to today's behaviour; kinds are built against `demo` states first; `SCHEMA` and the `service` tables adapt names; the registry-sync test lists the differences |
| 4 | deck culling hides something seen through an opening nobody listed | wells and portals from the plan; a kind flag `span`; the tour's deck shots and an F6 overlay (`D.debugDecks`) that tints devices by their deck |
| 5 | shader compile hitches and SwiftShader slowness | <= 32 programs compiled asynchronously at start; galleries limited by `--kinds` and groups; fps 6 for tours |
| 6 | a content slip in a picture (a garment drawn as skin, a sheen at the Lavage, an attachment too close, a pose outside the envelope, a client string) | the garment rule in the crowd (tested over all looks), the Lavage's dryness asserted, attachment distance checks, G9, the client half of the word scan, and the content gate in every review |
| 7 | the light rule broken by new glow channels | every channel named `uI/uGlowI/uInner` or added to the watch list (batch column, lamps, impostors); ramps for every event |
| 8 | per-frame allocation creeping in through 33 kinds | the counting three, typed-array counters and the heap measure (11.1 #4) on every run |
| 9 | the stand-in's pose drifting from the live pose | one `holdPose` for both; the 2 cm agreement test per kind |
| 10 | person.js changes (chores, props, band) regress people | `test_hollow_people.py` as today plus the chore checks; chores only when `s.tend` is present |

### 12.3 Appendix A - constants

| name | value | where |
|---|---|---|
| `BUILD_MS`, `BUILD_N` | 3 ms, 6 | devices.js |
| `WARM_R` | 160 m | devices.js |
| tier radii `{build, full, any, free, imp, crowd}` | hero 96/60/110/120/180/28; standard 64/48/72/80/120/28; row 64/40/72/80/140/20; fixture 72/48/90/100/160/- | devices.js (`TIER_LOD`) |
| tier hysteresis | 2 m | devices.js |
| `CROWD_FIG`, boxes a figure | 256, 16 (17 crowned) | standins.js |
| crowd cadence | every frame <= 16 m, every 2nd <= 36 m, every 4th beyond | standins.js |
| `IMP_MAX`, impostor update | 1024 points, every 0.25 s | devices.js |
| `LAMPS` | 6 nearest Vigils | bmat.js / devices.js |
| sparks, capsules | <= 32 a deck, <= 16 capsules in transit | conduits.js |
| plan radius | 220 m (sent and kept) | decks.js |
| deck hysteresis | 1.5 m (2.5 to leave) | decks.js |
| look cache | 512 strings | standins.js |
| item mesh cache | 16 keys | devices.js |
| programs | <= 32 | bmat.js |
| panel | 392 px; cfg throttle 160 ms; `hdev_ui` <= 4 Hz; hold 1200 ms; arm 3 s | devpanel.js / widgets.js |
| landmarks | Heart 90 m, Lung 60 m, -6 dB (x 0.5) per deck boundary | devices.js (sounds) |

### 12.4 Appendix B - sigils (`HDEV_SIGIL`, 32 x 32 masks drawn with `textures.js`'s `Shape` primitives)

| kind | sigil |
|---|---|
| carousel | a ring of six small plates round a hub, one notch for the pawl |
| tally | a tall oval drum with rows of dots |
| shelfward | a 2 x 5 grid of tall niches, each with three bars |
| censer | an urn hanging from a chain over three short curls |
| carillon | a ring with hanging tubes of falling lengths |
| lavage | three arches in perspective over a striped floor |
| drover | a hub with six bent legs |
| consoler | two ovals side by side joined by a small arc |
| mimic | an oval of glass with a fine veil of vertical lines |
| lexicon | a horn's bell over a small tray |
| ignition | a twisted spire with a zigzag bolt over it |
| lung | two lobes inside a cage of ribs |
| orrery | three crossing rings round a dot |
| spinneret | two spindles with a thread between them |
| thorn | a twisted trunk with a claw-branch and two thorns |
| bellows | a ribbed sleeve of segments |
| bloom | five flasks hanging under an arch |
| orchard | a tree with six hanging fruits |
| arbour | an arch with five hanging finger-lines |
| inmost | an anatomical heart - a lumpy mass with vessels and bands (never the love-heart shape) |
| lattice | a sphere with six fingers curving to it |
| murmur | a hood with a horn before it |
| galvanic | eight cells in a row linked to a stack of discs |
| stepmill | a drum with paddles under a rail |
| galley | an oar crossing a ribbed hull |
| yoke | a long beam on a skull |
| palate | a coiled loop with a small cup |
| somnarium | four parallel beds under arcs |
| mindseye | a slab with a line drawing on it |
| mirrorhands | two parallel tubes with fine lines inside |
| throatway | a ribbed tube ending in an iris |
| vigil | a tall cylinder with a lens on top |
| ganglion | a knot with branching lines |

Non-carpet anchors (`P.hdev_top` / `P.hdev_side` cases): chairs (mimic, lexicon, murmur, mindseye, palate, ganglion) reuse
the memory loom's chair painting with their sigil inlaid in the back; cubes (carousel's hub, ignition's base, the yoke's
skull) a ribbed bone column with the sigil on each side; chains (lung, inmost) the cradle's cord picture; the stool
(mirrorhands) the loom's stool.

### 12.5 Appendix C - every message and field the client reads or sends (new in this design)

| direction | message / field | section |
|---|---|---|
| in | `{t:'hollow', kind:'plan', ...}` | 0.3 I-1, 3.7, 3.9 |
| in | `tile.g`, `tile.lk`, `tile.occ` (16), `tile.st` keys of 6.0b | 0.3, 4.1, 6.0b |
| in | snapshot `hold.k` per slot, `tend: {k, j, at}`, optional `called`, `band` | 0.3, 7.1, 4.6, 6.1 |
| in | `fx` kinds of 8.2 | 8.2 |
| in | `hdev_open` v2 (`sig`, `head`, `tabs`, `val`, `occ[].since`, `actions[].cls/hold/arm`, `presets`), `hdev_ui` | 9.1 |
| out | `hdev_act {pos, a, slot, arg?}`, `hdev_cfg`, `hdev_preset {pos, op, name}`, `hdev_close` | 9.1 |
| tools | `/api/hollow/plan`, `/api/hollow/activate`, `hollow_admin {op: 'hive_found', size, doctrine}`, `{op: 'power', v}` | 10.4 |
