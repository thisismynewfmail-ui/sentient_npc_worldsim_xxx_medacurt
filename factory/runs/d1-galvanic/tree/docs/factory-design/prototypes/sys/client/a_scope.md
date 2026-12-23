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
