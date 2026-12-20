# WP-27 doc delta (plan 4.6: for the I-D closer; shared docs are not edited by this package)

Three deltas: a row in `docs/testing.md`'s suite table, a paragraph in its "Looking at it" section, and the "Checks"
bullet of `docs/client.md`. Then four conventions the tools read from kind modules (for the wave builders' docs, D-4).

---

## 1. `docs/testing.md`, section "## The suite": a new table row

Anchor: the row that begins `| \`python tests/test_hollow_ufo_client.py\` |` (insert the new row directly after it).

Old text: (none - a new row)

New text:

```
| `python tests/test_hollow_tools.py` | ~2 s (Node.js; no browser, no server) | the Hollow's picture tools write nothing into the repository (docs/factory-design/design/client_arch.md 10.1): each of `tools/hollow_devices_gallery.mjs`, `hollow_people_gallery.mjs`, `hollow_ui_shots.mjs` and `hollow_tour.mjs` run with `--dry-run` prints its default output folder - `os.tmpdir()/hollow_<tool>` (the tour: `--data` is required and its shots default to `<data>/shots`), outside the repository - and refuses with exit 2, one line on stderr and nothing made, an out folder inside it however it is given: absolute, relative to the working directory, the repository's root itself, through a symlink, with `..`, a TMPDIR inside the repository, the main checkout's path from a worktree, and the positional form of the tools that take one; a folder outside is accepted as given; the refusal comes before Playwright is loaded (the dry run works with no node_modules); every Python a tool spawns runs as `PYTHONDONTWRITEBYTECODE=1 python3 -B` (never `-I`); no tool's default path is a dot-folder of the repository; nothing new at the repository's root after the run |
```

---

## 2. `docs/testing.md`, section "## Looking at it": a new paragraph at the end

Anchor: after the last paragraph of the section (the one that begins "`node tools/outfit_shots.mjs` does this for
clothes").

Old text: (none - a new paragraph)

New text:

```
The Hollow's picture tools (`tools/hollow_*.mjs`, docs/factory-design/design/client_arch.md 10) never write into the
repository: an output folder inside it (this checkout's, or for a worktree its main checkout's; resolved through
symlinks) is refused with exit 2 before anything is written, and with none given each writes to
`os.tmpdir()/hollow_<tool>` and prints it; `--dry-run` prints the paths and stops (`tests/test_hollow_tools.py`). Read
every picture before saying it is right; each tool writes a `review.md` with the content gate (decisions.md and audit
A3: no gestation image - no person enclosed in a fleshy sac or pod, no hatching image; no wet or damp look; clothed,
adult, neutral poses; no gore; the light rule), a look section per kind (Giger-grade biomechanical, one organism rather
than parts standing apart, a visible seat pad dressed - veined membrane, ribbed quilting or sinew straps - never glossy
red upholstery) and a box per picture, to tick only after reading it.
* `node tools/hollow_devices_gallery.mjs [--out <dir>] [--kinds <list|deck1|deck2|deck3|every|old|new|live|all>]
  [--sheets device,row,fx,panel,all] [--size 512x384] [--compare <earlier out>]` draws every device kind with the
  game's own hub (hollow/index.js: the device manager, the crowd of stand-ins, tethers, effects) over a tiny world and
  no server, its occupants posed as entities.js poses them (the hold composed with the device's extras, the seat or
  carried frame from devices.js, the crowd's radius, the light): `<kind>.png` (12 cells: occupied by day, at night and
  from another side, empty at night, the working state, stand-ins at night, 30 m and 70 m with the tier and beacons,
  close by day and night, the hive's power failing, a chore - a Wright at the kind's first service point), `rows_<kind>.png`
  (batched kinds: eight in a row near and at 40 m, draw calls printed), `fx.png` (every effect through the hub's onFx; a
  cell where an effect drew nothing says so), `panel_<kind>.png` (the panel docked at night from the server's own spec:
  full, `_failing`, `_empty`, and for a panel v2 spec that has them `_seq`, `_lock`, `_hold`), `report.json` (first build
  ms, vertices near and far, draws and triangles near and far, shader errors, programs, the Display Stand's pixel
  coverage and glow hue, the largest glow step over 180 frames of flips, D.update ms with every kind built, each
  kindMeta budget passed or failed), `index.html`, `review.md` and, with `--compare`, `compare.json` (per cell an 8 x 8
  average hash and a 64-bin luminance histogram against the earlier run; over 10 bits flagged). Exit 0; 1 browser
  errors; 2 a shader error or a budget exceeded.
* `node tools/hollow_people_gallery.mjs [<out> | --out <dir>] [--only castes,night,walk,stalker,mask,gear,cradle,holds,
  standins,chores] [--zoom 1]`: the castes, a Stalker cloaking, a Mask's eyes, the gear, `hollow_holds.png` (every hold
  kind - the built-in ones and every pose a kind module registers - on a stand-in of its real seat from
  biomech.seatGeo, three views), `hollow_standins.png` (each held pose as the live model and as the crowd's 16-box figure
  side by side, then a row of looks) and `hollow_chores_<caste>.png` (every chore style on a Wright, a Drone, a Keeper and
  the Cantor, with its prop and the work point marked; only where `web/js/hollow/chores.js` is on the tree - otherwise
  the run says so).
* `node tools/hollow_ui_shots.mjs [<out> | --out <dir>] [--only map,f6,menu,atlas,items,panels] [--no-fixtures]`: the map,
  F6, the NPC menu, the atlas, the items (mock data, no server) and the panel sheet (CONTROLS 7.4): every registered
  kind's panel from the engine's spec (sentient/hollow/panel.py) on a stand-in hive - each tab, empty, a failing woman,
  a running sequence step and a locked-out glyph lock where the panel has them - as `panel_<kind>_<state>.png`, a
  contact sheet `panels_<kind>.png` and `panels.json`; the panel suite's stand-in kinds come too, marked as fixtures.
* `node tools/hollow_tour.mjs --data <dir> [--out <dir>] [--found <size>:<doctrine>] [--found-here] [--hive <id>] [--only
  <groups or shot names>] [--weather clear|auto|...] [--fps 6] [--compare <earlier out>] [--keep]` tours a live hive in
  the real game: it starts its own server on its own port with `--data` (required, outside the repository), can found a v2
  hive of the given size and doctrine (hollow_admin hive_found, beside the start's town or the next towns when one has no
  room; `--found-here` tries the camera's own spot first; `--hive` takes one the world has), reads the hive's plan (GET
  /api/hollow/plan with the world's tools key) and devices, and takes the groups `surface`, `kinds` (right after the
  surface: the devices read again at each shot - the Cantor moves people on - the occupant activated through GET
  /api/hollow/activate and followed to the device the server says holds her; "empty" when none of the kind holds anyone
  now), `deck1`..`deck3` (the foot of each stair run, every hall from inside its edge nearest the Vital Column, the Long
  Throat, the column landing in, up and down), `standins`, `night`, `dark` (the hive's power at 0.1 where the server takes
  that op; otherwise the shots say so), `column`, `chores`, `ufo`. Every camera is the eye, kept out of walls by the
  game's own collision (a device framed on its model, its sides tried clear of its neighbours when its front is in a wall); the hour is asked again until the browser's clock is at it and the weather is clear unless
  `--weather` says otherwise. Into the out folder: `<shot>.png`, `tour.json` (per shot draw calls, triangles, programs,
  the mean and p90 frame ms over 30 of the game's own frames with the GPU finished each time - on SwiftShader an upper
  bound for a GPU, said in the file - devices by tier, batch rows, crowd figures, impostors, live models, devices hidden
  by deck culling, the camera's deck and wells, browser errors; over 650 draws or 1.2 M triangles flagged; the automatic
  gates of CLIENT 10.5, each passed, failed, flagged or not judged with the reason), `index.html`, `review.md` and
  `compare.json` with `--compare`. Inside a hive the server brings everyone within 72 m into the world (up to 88), so the
  stand-in shots of a small hive find every occupant live and say so.
A kind module can help the tools: `KIND.palette` (`'#rrggbb'`) is the glow colour the devices gallery judges the light a
kind adds against (within 25 degrees; with none the hue is measured and printed, not judged); a pose registered with
`registerPose(name, def)` may give `def.gallery` (rows `{label, hold, s, seat, h, origin, len}` for the people gallery: the hold's mode and signs, the person's state, the seat),
`def.seat`/`def.seatH`/`def.origin` (the seat it is drawn on: a biomech SEAT_DEFS name, its height, and whether the
pose's origin is the seat or the floor) and `def.lying` (drawn as a lying pose).
```

---

## 3. `docs/client.md`, section on the Hollow's client (the "* **Checks**:" bullet)

Anchor: the bullet beginning `* **Checks**: \`tests/test_hollow_people.py\``.

Old text:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py` (Node, with
  shader compiles in headless Chromium where it is there); galleries `tools/hollow_people_gallery.mjs`,
  `tools/hollow_devices_gallery.mjs`, `tools/hollow_ufo_gallery.mjs`, `tools/hollow_ui_shots.mjs` (mock data) and
  `tools/hollow_tour.mjs` (a live hive in the real game).
```

New text:

```
* **Checks**: `tests/test_hollow_people.py`, `tests/test_hollow_devices.py`, `tests/test_hollow_ufo_client.py` (Node, with
  shader compiles in headless Chromium where it is there); galleries `tools/hollow_people_gallery.mjs` (holds on their
  real seats, the crowd beside the live model, chores), `tools/hollow_devices_gallery.mjs` (the game's own hub: 12-cell
  sheets, rows, effects, panels, `report.json` with each kind's budgets, `--compare`), `tools/hollow_ufo_gallery.mjs`,
  `tools/hollow_ui_shots.mjs` (mock data; the panel sheet of every kind) and `tools/hollow_tour.mjs` (a live hive in the
  real game: `--found size:doctrine`, groups by deck, `tour.json` with each shot's numbers and frame time). None of them
  writes inside the repository (`tests/test_hollow_tools.py`); each writes a `review.md` with the content gate, read
  before a picture is called right (docs/testing.md, "Looking at it").
```

---

## 4. Notes for the closer and the wave builders (not doc text)

* The gallery's panels are `Devices.panel_spec` on this base (the v1 legacy spec, "a v1 panel" in the cell); WP-21a
  routes it to the panel v2 engine, after which the same cells show v2 panels with no change to the tool. The panel
  sheet in `hollow_ui_shots.mjs` already reads `panel.spec` (v2 for every kind through the legacy adapter).
* The tour's `dark` group needs a hollow_admin `power` op (ECONOMY's G-14 list); this base has none, so the dark shots
  are taken at the hive's own power and say so. Its `chores` group needs `tend` in the snapshots (WP-26/WP-22's server
  side); until then it says "no unit at work". Deck culling numbers (`hiddenByDecks`, `deckCulling`, `wells`) read 0 /
  false / null until WP-25's decks.js is on the tree.
* The devices gallery draws CLIENT 8.2's new effects only where fx.js has them (WP-26); a cell with nothing drawn says so.
