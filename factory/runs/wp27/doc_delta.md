# WP-27 doc delta (plan 4.6: for the I-D closer; shared docs are not edited by this package)

Three deltas: a row in `docs/testing.md`'s suite table, a paragraph in its "Looking at it" section, and the "Checks"
bullet of `docs/client.md`; the last lines of the paragraph are the four conventions the tools read from kind modules (for
the wave builders' docs, D-4). Written again by the repair: the earlier text claimed more than the tools did. The anchors
were checked on `fp/wp27` and on `factory-next` (3076f61c).

---

## 1. `docs/testing.md`, section "## The suite": a new table row

Anchor: the row that begins `| \`python tests/test_hollow_ufo_client.py\` |` (insert the new row directly after it).

Old text: (none - a new row)

New text:

```
| `python tests/test_hollow_tools.py` | ~5 s (Node.js and the server's Python; no browser, no game server) | the Hollow's picture tools - `tools/hollow_devices_gallery.mjs`, `hollow_people_gallery.mjs`, `hollow_ui_shots.mjs`, `hollow_tour.mjs` - and what they share (`tools/hollow_shots_common.mjs`), run with `--dry-run` (paths and words) or `--review` (gates judged again from a report's own numbers): (1) nothing is written into the repository: an output or data folder in any folder of the project's - the checkout, the main checkout, the shared `.git`, any linked worktree, from any of them - is refused with exit 2, one line on stderr and nothing made, however it is given (absolute, relative, the root, through a symlink, one whose target is not there yet, `..`, a TMPDIR inside, positional); one outside is taken, and the default is `os.tmpdir()/hollow_<tool>` (the tour: `--data` required, shots in `<data>/shots`); (2) a word a tool does not know is refused, never dropped (a flag it has not, one without its value, a stray word, `--found` against the server's own sizes and doctrines, `--gpu`, `--only`, `--sheets`), and `--help` prints the tool's header with every flag it takes; (3) each automatic gate broken in turn in a made-up report gives its exit code - 1 browser errors or a picture not made, 2 a budget (a batched kind's in its batch), the coverage, the hue, the light rule, the stand-ins, the deck culling, a unit's hands, an effect that throws or flickers - while a flag and a gate not judged give none and never read as a pass; (4) every tool's review carries all 13 lines of the content gate, each in its full reach, and a box for every picture made, none for one that was not; (5) `--gpu auto` takes a GPU when the browser gets one, else SwiftShader called an upper bound, `on` without one fails (a stand-in browser); (6) a chore picture's unit stands outside the device at the point a service row names, or without one watches beside it, its hands measured against the captive; what someone lies on goes under her body as posed; the devices gallery draws no block by hand; a founding is waited for until the server answers it; (7) the failing panel's woman is bled to the vital floor's mark and eased by the framework's own step; (8) a panel's sequence under way, its lock half set or seized and its key half held are that in the browser's real panel (the page of `tests/test_hollow_panel_client.py`), with the server's values for the tab they are on, and one that does not come to its state is no picture; every effect of integration 3.5 is sent with the fields it names there, whether anything is seen of it is told from what the stage does by itself, and its light may not flicker; what a tour's shot says of the deck culling is read from the real `decks.js` and held against the plan; (9) every Python a tool spawns runs as `PYTHONDONTWRITEBYTECODE=1 python3 -B` (never `-I`). Bounded in processor time (10 s), not by the clock |
```

---

## 2. `docs/testing.md`, section "## Looking at it": a new paragraph at the end

Anchor: after the last paragraph of the section (the one that begins "`node tools/outfit_shots.mjs` does this for
clothes").

Old text: (none - a new paragraph)

New text:

```
The Hollow's picture tools (docs/factory-design/design/client_arch.md 10) are the four below and what they share,
`tools/hollow_shots_common.mjs`. None writes into the repository: an output folder in any folder of the project's (this
checkout, the main checkout, the shared `.git`, any linked worktree, wherever they stand; resolved through symlinks) is
refused with exit 2 before anything is written, and with none given each writes to `os.tmpdir()/hollow_<tool>` and
prints it. A flag a tool has not, one without its value or a stray word is refused too, never dropped in silence. `--help`
prints the tool's header; `--dry-run` prints the paths and stops; `--review <report.json>` (the tour: `<tour.json>`) judges an earlier
run's gates again from its own numbers and prints its checklist, no browser, nothing written. Each writes beside its
pictures a report (`report.json`, `tour.json`) and a `review.md`: the automatic gates, the content gate - the same 15
lines in every tool (the content rules v2, plan 4.4, audit A1 and A3-A5, CLIENT 0.2: nothing sexual or reproductive; no
gestation and no hatching image, round a person or not; the Throatway; no wet or damp look; everyone dressed and adult,
living or dead; intimate parts never touched or shown; no real person or atrocity; the player's controls never worsen harm
to a living captive; neutral poses; attachments only where allowed; a unit's hand only at a point its device's service row
names; the horror register, dark in earnest; the light rule) -, the look (Giger-grade biomechanical, one organism rather than
parts standing apart, a visible seat pad dressed - veined membrane, ribbed quilting or sinew straps - never glossy red
upholstery) and a box for every picture made. Read every picture before ticking its box, and write a note under any box
that cannot be ticked. Exit: 0 clean; 1 browser errors or a picture that could not be made; 2 a refused path or word, a
shader error, or another failed gate (a flag and a gate not judged never fail a run). `--gpu auto|on|off` (the devices
gallery and the tour): auto draws on this machine's GPU when the browser gets one, else on SwiftShader, whose frame
times are an upper bound for a GPU; `on` fails without one; `off` keeps to SwiftShader, for `--compare` with an earlier
software run. `tests/test_hollow_tools.py` checks all of this without a browser.
* `node tools/hollow_devices_gallery.mjs [--out <dir>] [--kinds <list|deck1|deck2|deck3|every|old|new|live|all>]
  [--sheets device,row,fx,panel,all] [--size 512x384] [--compare <earlier out>] [--gpu auto|on|off]` draws every device
  kind with the game's own hub (hollow/index.js: the device manager, the crowd of stand-ins, tethers, effects) over a
  tiny world and no server - its floors, walls and every anchor block drawn by the game's own terrain code (world.js's
  mesher, tiles and shader), a block the registry calls `bare` left out under a drawn model as in the game -, its occupants
  posed as entities.js poses them: `<kind>.png` (12 cells: occupied by day, at
  night and from another side, empty at night, the working state, stand-ins at night, 30 m and 70 m with the tier and
  beacons, close by day and night, the hive's power failing, and a chore - a Wright at the first point the kind's
  service row names; a kind without one is not worked: the Wright watches beside it, arms down), `rows_<kind>.png`
  (batched kinds: eight in a row near and at 40 m), `fx.png` (every effect of integration 3.5 through the hub's onFx,
  the frame it changes most, its light over the whole of it at the cell's foot; a cell says where nothing or hardly
  anything is seen of it), `panel_<kind>.png` (the panel docked at night from the server's own spec: full, `_failing` -
  a woman bled to the vital floor's mark, the device eased by the framework itself -, `_empty`, and for a panel v2 spec
  that has them `_seq`, `_lock`, `_hold`: opened on the part's own tab and brought to that state in the real panel, or
  no picture), `together.png` (every kind on a ring), `index.html` and, with `--compare`, `compare.json` (per cell an 8
  x 8 average hash and a 64-bin luminance histogram against the earlier run; over 10 bits flagged). Its gates: each
  kindMeta budget near and far (a batched kind's in its batch), vertices, the Display Stand's pixel coverage, the glow
  hue against a declared palette, the largest glow step over 180 frames of flips, the stand-ins, the occupants' poses,
  how near the unit's hands come to a captive over a whole turn of its work, a picture that shows someone by the hips
  with her head out of it (a kind whose `detail` would is flagged and its close cells aimed at her face), an effect that throws
  or whose light rises more than twice in a second, device and shader errors. A kind that is only a registry placeholder
  (`stub`) is flagged, and fails the run where the server builds that kind live.
* `node tools/hollow_people_gallery.mjs [<out> | --out <dir>] [--only castes,night,walk,stalker,mask,gear,cradle,holds,
  standins,chores] [--kinds <kinds>] [--zoom 1]` (`--kinds loom,echo`: those kinds alone - the holds sheet with every pose
  they use, their pairs of the stand-ins sheet - and nothing else unless `--only` asks): the castes, a Stalker cloaking, a Mask's eyes, the gear, `hollow_holds.png` (every hold
  kind - the built-in ones and every pose a kind module registers - on a stand-in of its real seat from biomech.seatGeo,
  or, when the pose names none, on a plain stool, block or bed at the height its kind holds her; three views, someone
  lying seen from her head, along her whole length and from above, never from her feet; the rows numbered and side by
  side, what one readable picture does not hold on `hollow_holds_2.png` and so on), `hollow_standins.png` (each held
  pose as the live model and as the crowd's 16-box figure side by side in one day's light, each lit as the game lights
  it, then a row of looks) and `hollow_chores_<caste>.png` (every chore style on a Wright, a Drone, a Keeper and the
  Cantor, with its prop and the work point marked; only where `web/js/hollow/chores.js` is on the tree - otherwise the
  run says so).
* `node tools/hollow_ui_shots.mjs [<out> | --out <dir>] [--only map,f6,menu,atlas,items,panels] [--no-fixtures]`: the
  map, F6, the NPC menu, the atlas, the items (mock data, no server) and the panel sheet (CONTROLS 7.4): every
  registered kind's panel from the engine's spec (sentient/hollow/panel.py) on a stand-in hive - each tab, empty, a
  failing woman, a running sequence step and a locked-out glyph lock where the panel has them - as
  `panel_<kind>_<state>.png`, a contact sheet `panels_<kind>.png` and `panels.json`; the panel suite's stand-in kinds
  come too, marked as fixtures.
* `node tools/hollow_tour.mjs --data <dir> [--out <dir>] [--found <size>:<doctrine>] [--found-here] [--found-towns 8] [--hive <id>]
  [--only <groups or shot names>] [--weather clear|auto|...] [--fps 6] [--compare <earlier out>] [--gpu auto|on|off]
  [--keep]` tours a live hive in the real game: it starts its own server on its own port with `--data` (required,
  outside the repository), can found a v2 hive of the given size and doctrine (the server's own words; hollow_admin
  hive_found, beside the start's town or the next towns when one has no room; `--found-here` tries the camera's own spot
  first; `--hive` takes one the world has; the server works a founding off a few milliseconds a tick, and the tour waits for
  its answer, half an hour at most), reads the hive's plan (GET /api/hollow/plan with the world's tools key) and
  devices, and takes the groups `surface`, `kinds` (right after the surface: the devices read again at each shot - the
  Cantor moves people on - the occupant activated through GET /api/hollow/activate and followed to the device the server
  says holds her; "empty" when none of the kind holds anyone now), `deck1`..`deck3` (the foot of each stair run, every
  hall from inside its edge nearest the Vital Column, the Long Throat, the column landing in, up and down), `standins`,
  `night`, `dark` (the hive's power at 0.1 where the server takes that op; otherwise the shots say so), `column`,
  `chores`, `ufo`. Every camera is the eye, kept out of walls by the game's own collision (a device framed on its model,
  its sides tried clear of its neighbours when its front is in a wall); the hour is asked again until the browser's
  clock is at it and the weather is clear unless `--weather` says otherwise. Into the out folder: `<shot>.png`,
  `tour.json` (per shot draw calls, triangles, programs, the mean and p90 frame ms over 30 of the game's own frames, a
  pixel read back each time so the draw is finished, devices by tier, batch rows, crowd figures, impostors, live models,
  how near a working unit's hands come to a captive beside it, devices hidden by deck culling and any drawn on a deck
  the camera does not see, the camera's deck, the decks and wells it sees, browser errors; over 650 draws or 1.2 M
  triangles flagged), `index.html`, `review.md` and `compare.json` with `--compare`. Its gates are CLIENT 10.5's, that
  the hive founded is the one asked for, and (a flag) that no shot shows someone held by the hips with her head out of
  it. Inside a hive the server brings everyone within 72 m into the world (up to 88), so the stand-in shots of a small
  hive find every occupant live and say so.
A kind module can help the tools: `KIND.palette` (`'#rrggbb'`) is the glow colour the devices gallery judges the light a
kind adds against (within 25 degrees; with none the hue is measured and printed, not judged); a pose registered with
`registerPose(name, def)` may give `def.gallery` (rows `{label, hold, s, seat, h, origin, len}` for the people gallery:
the hold's mode and signs, the person's state, the seat), `def.seat`/`def.seatH`/`def.origin` (the seat it is drawn on:
a biomech SEAT_DEFS name, its height, and whether the pose's origin is the seat or the floor; without them she is drawn
at the height of her kind's own place on a plain seat, and the box says so) and `def.lying` (drawn as a lying pose, its
bed laid under her).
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
  sheets, rows, effects, panels, each kind's gates, `--compare`), `tools/hollow_ui_shots.mjs` (mock data; the panel sheet
  of every kind) and `tools/hollow_tour.mjs` (a live hive in the real game: `--found size:doctrine`, groups by deck,
  `tour.json` with each shot's numbers and frame time), and `tools/hollow_ufo_gallery.mjs`. The first four share
  `tools/hollow_shots_common.mjs`: none writes inside the repository, each writes a `review.md` with the same content gate,
  read before a picture is called right, and a failed gate is its exit code (`tests/test_hollow_tools.py`;
  docs/testing.md, "Looking at it").
```

---

## 4. Notes for the closer and the wave builders (not doc text)

* `tools/hollow_ufo_gallery.mjs` (not in this package's file list) still defaults to `.shots/ufo` inside the repository
  (l. 29) and has neither the guard nor a review.md; the text above says "the first four" for that reason. One import of the
  shared module (`guardPaths`, `reviewHead` ...) would bring it in line.
* The gallery's panels are `Devices.panel_spec` on this base (the v1 legacy spec, "a v1 panel" in the cell); WP-21a
  routes it to the panel v2 engine, after which the same cells show v2 panels with no change to the tool. The panel
  sheet in `hollow_ui_shots.mjs` already reads `panel.spec` (v2 for every kind through the legacy adapter).
* The tour's `dark` group needs a hollow_admin `power` op (ECONOMY's G-14 list); this base has none, so the dark shots
  are taken at the hive's own power and say so. Its `chores` group needs `tend` in the snapshots (WP-26/WP-22's server
  side); until then it says "no unit at work". Deck culling numbers (`hiddenByDecks`, `deckCulling`, `wells`) read 0 /
  false / null until WP-25's decks.js is on the tree.
* The effects sheet sends CLIENT 8.2's new effects with the contract's own fields; what draws them is fx.js (WP-26: the
  vent, jam, grow, overload and flask) or the kind's own `onFx`, as its wave brings it: until then the cell says that
  nothing is seen of it. A wave builder reads the effect of a kind there with no change to the tool.
* A wave builder's own review.md: the tools write the boxes empty. Ticks and notes are the reader's; run the tool into a
  fresh folder (or keep a copy) when the pictures are taken again, since the run writes review.md anew.
