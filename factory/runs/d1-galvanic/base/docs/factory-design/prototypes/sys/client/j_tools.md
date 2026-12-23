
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
