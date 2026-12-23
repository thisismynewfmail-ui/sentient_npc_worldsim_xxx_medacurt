# WP-27 Visual tooling v2 (CLIENT, I-D) - report (the builder's, corrected and continued by the repair)

**Section 0 is the repair's and is what stands; sections 1-6 are the builder's record, corrected where the verdict or the
repair found them wrong (marked).**

## 0. The repair (verdict: 11 findings, all real, all fixed)

Branch `fp/wp27`, factory 3756b6c merged in (76de307e). Three agents worked on it (two were stopped by restarts); the last
one took over at 5518c3d4, finished the uncommitted stage change (2f1234d4) and made every run of 0.2 afresh, since the
earlier outputs under out/wp27 were lost with their machine.

### 0.1 The findings

| # | fix | proof (tests/test_hollow_tools.py; "mutation" = the guard broken by hand, the suite red, restored) |
|---|---|---|
| 1 chore cell | `chorePlace` (new shared module tools/hollow_shots_common.mjs): a unit works only at a point a service row names, standing outside the device; with no row it watches beside it, arms down, facing as the device faces. `window.__hands` measures its hands against everyone held, over a whole turn of the work; under 0.3 m (0.2 m at a row) fails the run, in the gallery and in the tour. The hand rule is in the content gate, the chore cell's box and the tour's chores group | mutation: a job invented without a row -> 2 FAIL. Pictures: the unit stands beside all 14 kinds, its hands 0.87 m or more from any captive |
| 2 false reading | section 3 below corrected: the cocoon is a closed pod on this tree and fails the gate; the berth's occupant goes through its head-end cap. Those boxes are open, with notes, in out/wp27/g4/review.md | read again in g4 |
| 3 gate narrowed | one CONTENT_GATE of 13 lines for the four tools: hatching "round a person or not", egg and dome, the growth bud, the Throatway, the attachments in full, the hand rule | mutations: hatching narrowed -> 1 FAIL; attachments narrowed -> 1 FAIL |
| 4 no GPU path | `--gpu auto/on/off` in the devices gallery and the tour; the renderer is read from the browser's WebGL and recorded in report.json / tour.json; software is labelled an upper bound | stand-in browser; mutation: always software -> 3 FAIL. No GPU here, so a real one is untried |
| 5 no review.md | the people gallery and hollow_ui_shots write one (gates, content gate, a box per picture) | mutations: the gate left out of either -> 1 FAIL each |
| 6 boxes without pictures | only pictures made get a box; the rest is a line "not made: ... - why" | the suite's review checks; g4/review.md |
| 7 failing fixture | the woman is bled to the vital floor's mark on a stand-in hive and eased by the framework's own step: health 70 %, blood 63 %, "blood loss" | mutation: not bled -> 3 FAIL; all v1 and v2 failing panels read |
| 8 main-checkout guard | roots come from the checkout's .git (commondir): the main checkout, the shared git folder, every linked worktree, wherever they stand | mutation: main checkout not derived -> 4 FAIL |
| 9 exit codes | one gate list and one exit rule: 1 browser errors or lost pictures, 2 any other failed gate; a flag or "not judged" is never a pass and never fails | mutation: exit always 0 -> 38 FAIL |
| 10 --found | checked against the server's own SIZES and DOCTRINES; tour.json's gate compares what was founded | mutation: unknown size let through -> 1 FAIL |
| 11 glyph | relabelled as what is drawn: an old save's glyph at full strength, by day and night | hollow_gear.png |

Found by the repair itself and fixed (the commits say how): a flag a tool has not was dropped in silence; effects were sent
with wrong fields; v2 panel states were blank; a founding was given up too early; people lay beside their beds; a head cut
out of a close look went unsaid; the stage's blocks were hand-made boxes (now the game's own mesher, tiles and shader).

### 0.2 Runs (all rc 0; logs in runs/wp27/logs)

@@RUNS@@

### 0.3 What the pictures show that is not WP-27's (routed)

* **Cocoon**: a person inside a closed translucent ovoid - fails audit A3 until V1IMG's back-shell is in (coordinator).
* **Berth**: her head and a hand pass through the head-end cap; its `detail` camera shows her body without her head (clip
  package / WP-18, WP-19). Its panel says "pod"; the cradle's says "A chrysalis" (texts' owner).
* **Vine**: a cluster of clear, lit, egg-like bulbs - to be judged against "no egg-like ovoid" (art owner).
* **Memory Loom, Labor Loom**: with the real blocks drawn, both seats are plain square blocks and the woman's legs go into
  them (clip package / art owner). **Maw**: its `detail` camera looks over her head. **Seat pads**: still glossy pink or red.
* **Panels through the v1-to-v2 adapter** (hollow_ui_shots, frame): raw keys `_how`, `gk`, `plasma_ml`, and "Load on her 1.00,
  at the limit" for a woman just put in (WP-21a).

### 0.4 For the merger

Into `factory` clean. Into `factory-next` (90af7d5a) one conflict, tools/hollow_people_gallery.mjs: take this branch's file
whole; what the preview line changed in it since a13da2c (--kinds, 6772254f; the couch's back, f250c0da) is in it. @@NEXT@@

Branch `fp/wp27` (worktree `.claude/worktrees/fp-wp27`), base `factory` at `380301b`. Status: DONE (section 6).

Files (plan WP-27; allow.txt written first): `tools/hollow_devices_gallery.mjs`, `tools/hollow_people_gallery.mjs`,
`tools/hollow_tour.mjs`, `tools/hollow_ui_shots.mjs`, `tests/test_hollow_tools.py` (new). Nothing else touched.

## 1. What was built (the builder's record; section 0 says what the repair changed)

### 1.1 Output paths (CLIENT 10.1) - every tool, and `tests/test_hollow_tools.py`

* Each tool resolves its out (and the tour its data) folder against the working directory and through symlinks (the nearest
  existing ancestor's realpath + the rest) and refuses with exit 2 and one line on stderr ("TOOL: refused: the out dir P
  lies inside the repository (R); give a path outside it") if it is the repository's root or under it - this checkout's,
  and for a worktree its main checkout's too (every folder above holding a `.git`). Before anything is written and before
  Playwright is loaded. No `--out`: `os.tmpdir()/hollow_<tool>`, printed (the tour: `--data` required, `--out` defaults to
  `<data>/shots`). `--dry-run` prints the paths and stops. The Python each spawns: `PYTHONDONTWRITEBYTECODE=1 python3 -B`.
* `tests/test_hollow_tools.py` (Node only, no browser, ~2-3 s): for the three gallery tools - the default printed and
  outside the repository; refusals for an absolute path inside, a relative one from the repository's cwd, the root itself,
  a symlink into the repository, `tools/../web/x`, a TMPDIR inside the repository (the default would land inside: refused),
  the main checkout's path from the worktree, and the positional form of the two tools that take one - each rc 2, one
  stderr line naming "inside the repository", nothing created; a path outside accepted as given; the dry run with no
  Playwright reachable (NODE_PATH pointing nowhere). The tour: no `--data` refused (rc 2, the line names --data); `--data
  <scratch>` prints data and `<data>/shots`; data or out inside refused, through a symlink, the main checkout. Source checks:
  every `spawn`/`spawnSync('python3', [...], {...})` starts its arguments with `'-B'`, has `PYTHONDONTWRITEBYTECODE: '1'` in
  its options (read over the next lines - two calls are split), never `-I`; no default path is a dot-folder of the
  repository; nothing new at the repository's root after the run; the whole under 10 s.
* Mutation proofs (each restored with `git checkout`): the guard disabled in the devices gallery -> 7 FAILs; in the tour ->
  5 FAILs; `-B` removed from the people gallery's spawn -> 1 FAIL.

### 1.2 The devices gallery v2 (CLIENT 10.2; routed WP-09, seat pads, A3, look)

`tools/hollow_devices_gallery.mjs` rewritten on the game's own hub (`new Hollow(game)` from hollow/index.js: the device
manager v2, the crowd of stand-ins, tethers, effects), over a tiny world, no server.
* Python (the server's own code, `-B`): the block registry, clothes, items, four women (appearance and the tile look the
  server writes, `devices.look_of_app`), four true-form units (Wright, Drone, Keeper, Cantor through `units.make_alien`),
  every kind's rows and the panels - a stand-in hive per kind (`tests/hollowstand.py`, a woman held in every place) through
  `Devices.panel_spec`: full, failing (the vital floor eased her), empty - and `Devices.snap` hold snapshots.
* People placed and posed in entities.js's order: the hold composed (the snapshot's hold + `hub.holdExtras` + the kick),
  the seat or carried frame from devices.js (`hub.carriedFrame`, `D.seatOf`), the crowd's radius switch with its 4 m
  hysteresis and the live/crowd hand-over (`_shown`), the light (entities.js's formula from `lightAt` and the daylight),
  `model.update` with `holdSpeed` and `tendT`. **WP-09's routed item**: the echo occupant is seated upright on her bench
  (the echo pose from poses.js), never the stock kneel - read in the sheets.
* `<kind>.png`, 12 cells as 10.2 lists; `rows_<kind>.png` for batched kinds; `fx.png` (19 effects through `hub.onFx`; a
  cell with nothing drawn says so - a two-frame baseline taken first so the device's own animation is not counted);
  `panel_<kind>.png` (+ `_failing`, `_empty`; `_seq`, `_lock`, `_hold` for panel v2 specs that have them);
  `report.json`; `index.html`; `review.md`; `compare.json` with `--compare` (Node PNG decoder, 8 x 8 average hash and a
  64-bin luminance histogram; > 10 bits flagged).
* Gates (exit 2 on a budget or shader error; 1 on browser errors): budgets near/far from `D._drawStats` as
  test_hollow_factory_client reads them (+ the device's groups rendered alone), coverage > 0.5 %, the light-rule step <= 0.25
  over 180 frames of power and state flips, stand-ins drawn, occupants' poses, device errors, first build ms. The glow hue is
  judged only against a declared `KIND.palette` (none declares one on this tree: measured and printed, "not judged").
* `review.md`: the content gate with **audit A3's additions** (no person enclosed in a fleshy sac or pod; no hatching image;
  no wet or damp look), a **look section per kind** (Giger-grade biomechanical; one organism rather than parts standing
  apart; **a visible seat pad dressed - veined membrane, ribbed quilting or sinew straps - never glossy red upholstery**;
  the occupant in place, in her contract's pose, neutral, clothed) and a box per cell.

### 1.3 The people gallery (CLIENT 10.3) and the panel sheet (CONTROLS 7.4)

* `hollow_people_gallery.mjs`: `--only holds` - every hold kind on a stand-in of its real seat from `biomech.seatGeo`
  (bone frame + pad), three views, the built-in rows (the echo on her low bench, the loom stool, the memory chair, the berth
  bed, the cradle bed) and every pose a kind module registers (`def.gallery` rows when given, else the kind's stand-in modes
  and a struggle); `--only standins` - the live HumanModel and the crowd's 16-box figure side by side from the same hold and
  look, then a row of looks (garments of her own skin tone included); `--only chores` - every chore style on a Wright, a
  Drone, a Keeper and the Cantor from three sides with its prop and the work point marked, where `web/js/hollow/chores.js`
  is on the tree (not on this base: the run prints so and writes nothing for it). Gear sheet: the scar row is gone (no
  lasting harm drawn); "an old save's glyph, fading" instead.
* `hollow_ui_shots.mjs`: `--only map,f6,menu,atlas,items,panels`, `--no-fixtures`; the panel sheet - every registered
  kind's panel from the engine (`panel.spec`, v2 for every kind through the legacy adapter) on a stand-in hive with a woman
  in every place: every tab, empty, failing; a running sequence step and a locked-out glyph lock where the panel has them
  (set over the real structure); test_hollow_panel.py's Rig kinds (orrery, tk_lab, tk_walk, tk_census, tk_ward) as fixtures;
  `panel_<kind>_<state>.png`, `panels_<kind>.png`, `panels.json`.

### 1.4 The tour v2 (CLIENT 10.4; audit 3.4)

`tools/hollow_tour.mjs` rewritten: server on its own port and data folder (`python3 -B`), full Chromium when present with the
SwiftShader flags, `--disable-accelerated-2d-canvas`, AudioContext stubbed, fps 6 by default.
* `--found size:doctrine` founds a v2 hive through `hollow_admin hive_found` beside the start's town; a town with no room
  (the world's own rolled hive already there) is passed over for the next towns by distance (worldmap.json), as the server's
  own roll does; `--found-here` tries the camera's own spot first; `--hive <id>` takes one the world has.
* The plan (`GET /api/hollow/plan` with the world's `hollow_admin.key`) and the devices give the groups, in this order:
  surface; kinds (right after the surface - a fresh hive's people move on within minutes; the devices read again at each
  shot, the occupied device of the kind nearest the planned one framed, the occupant activated through
  `/api/hollow/activate` and followed to the device the server says holds her, the next occupant tried if she moved to
  another kind, waited for <= 20 s; "empty" when none of the kind holds anyone); deck1..3 (the foot of each stair run, every
  hall from inside its edge nearest the Vital Column at eye height - the plan message names no doors -, the Long Throat,
  the column landing in/up/down); standins (a device drawn with stand-ins framed close, one the crowd draws far off turned
  to, and "not judged" where every occupant near is live or nobody is held); night; dark (`op: 'power'` - not on this
  server: said so); column; chores (needs `tend` in the snapshots: said so when none); ufo.
* Every shot's camera is the eye (the player's feet put 1.62 below it). A device is framed on its model (the cell + 0.5 +
  its tile geometry's ax - a v2 device can stand metres off its cell); a camera inside a wall (the game's own collision,
  physics.js, a head-and-shoulders box) tries the device's sides and back, then moves in toward what it looks at (40 % of
  the way for a device, 80 % for a hall) or onto the floor under it; a kind hung from the ceiling is framed from its middle.
  The hour is asked again after the wait until the browser's clock is at it; the weather is clear unless `--weather` says
  otherwise (so `--compare` compares like with like).
* `tour.json` per shot: draws, triangles, programs, **the mean and p90 frame ms over 30 of the game's own frames** (its
  `_frame` wrapped, `gl.finish()` each time, the fps cap lifted while measuring; the GPU string recorded and the note "every
  frame ms is an upper bound for a GPU" when it is SwiftShader - audit 3.4), devices by tier, batch rows, crowd figures,
  impostors, live models, devices hidden by deck culling, the camera's deck and wells, browser errors (the favicon the
  browser asks for kept apart); > 650 draws or 1.2 M triangles flagged; the automatic gates (10.5 (1): pass, FAIL, FLAGGED
  or not judged with the reason). `index.html`, `review.md` (the gates, the content gate with A3's additions, the look per
  kind, a box per shot), `compare.json` with `--compare`.

## 2. Acceptance (plan WP-27) and runs

Every run through `hrun wp27 <lane>` from the worktree root; logs in `runs/wp27/logs/`; every output under
`out/wp27/` (scratch), nothing in the repository.

| what | command | result |
|---|---|---|
| test_hollow_tools.py | `hrun wp27 light 120 tests/test_hollow_tools.py` | rc 0, 2 s, every check passed (095854_1319); run again directly after every later commit: all checks passed, 1.5-2 s |
| devices gallery, the 14 kinds | `hrun wp27 browser 1500 node tools/hollow_devices_gallery.mjs --kinds all --out out/wp27/g3 --compare out/wp27/g2` | rc 0, 56 s in the tool (094851_29760; it waited 17 min for the browser lock) on the gallery as committed in 4b31bff (unchanged until d95ee7a's one-line print fix): 14 of 14 kinds built; no browser, shader or device errors; no gate failed (budgets near and far, coverage 1.3-19.5 % of the cell, the largest light step 0.2, stand-ins drawn, occupants posed by their hold, first builds 2.8-22.6 ms); together: D.update 0.348 ms mean (p95 1.4), 12 crowd figures, 64 draws, 69k triangles, 58 programs; fx: gem and crack drawn; panels v1 legacy; `--compare` against g2: 59 pictures, every cell 0-1 bits apart, nothing flagged (the gallery is deterministic) |
| people gallery | `hrun wp27 browser 900 node tools/hollow_people_gallery.mjs --only holds,standins,chores,gear,cradle --zoom 0.8 --out out/wp27/p1` | rc 0, 17 s (083544_22201): "poses: 0 registered (none on this tree); kinds seating someone: 10"; holds 19 rows, standins 10 kinds, gear, cradle; chores skipped with the printed reason (no chores.js on this base); console clean |
| panel sheet | `hrun wp27 browser 900 node tools/hollow_ui_shots.mjs --only panels --out out/wp27/ui1` | rc 0, 72 s (083850_24451): 14 registry kinds (every tab + empty + failing where it seats someone) and 5 fixtures (orrery step; tk_lab step + lockout; tk_census find + step); 127 files, panels.json, no page errors |
| the tour (acceptance) | `hrun wp27 browser 3600 node tools/hollow_tour.mjs --data out/wp27/tour2 --found medium:labor --only surface,deck1,deck2,deck3,kinds` | rc 0 (093934_25850; 1532 s in the tool): hive h1 founded beside Claudona in 2 s (the start's Domona refused - its own rolled hive is there), medium labor as asked, 107 devices, a plan of 165 rooms, 6 stair runs, 3 decks; 75 shots (surface 4, kinds 14, deck1 22, deck2 17, deck3 18); `tour.json`, `review.md` (the gates, the content gate with A3's additions, the look for each of the 14 kinds, 75 boxes) and `index.html` in `out/wp27/tour2/shots`; browser errors 0 (the favicon 404 kept apart); frame ms median 16.8, worst 38.1 (SwiftShader, an upper bound); 36 shots flagged over 650 draws (no deck culling on this base); kinds live 4 of 14 (berth, cradle, dynamo, loom), the other 10 held nobody at their shot |
| the tour after its last fixes (the same world) | `hrun wp27 browser ... node tools/hollow_tour.mjs --data out/wp27/tour2 --out out/wp27/tour2/shots_final<n> --hive h1 --only kinds[,standins,...]` | shots_final at 4076745 (100716_5539): rc 0, 30 shots in 793 s (kinds, standins, vault hall, throat, column 0 and 4, chores, ufo), no browser errors; shots_final2 at 9e1f5da (102109_13769): rc 0, 24 shots in 661 s (kinds, standins): stand-ins not judged where everyone near is live (berth 9 of 9, dynamo 2 of 2) or nobody is held, the cradle's second place drawn by nobody (counted FAIL); shots_final3 at a13da2c, the last commit (103517_19165, rc 0): 14 kinds in 377 s, no browser errors, 5 live (memory, berth, cradle, dynamo, loom), the loom framed from its side clear of its neighbours, frame ms median 19.7 / worst 22.5 |

Earlier runs on the way (kept as evidence of the fixes): tour1 (085052_1608, rc 0, 75 shots in 1491 s, the first full run:
it showed the camera 1.6 m too high, a hall camera inside a wall, devices read 25 minutes stale - fixed); its validation
run (092021_16408, rc 0, 32 shots: kinds, standins, column, chores, ufo - the re-read devices, the follow-to-her-device and
the wall clearance working); gallery g2 (082803_19125, rc 0, 61 s) before the final canvas fix.

## 3. Pictures read (the Read tool; against the content gate and the look)

Devices gallery (g2, the same sheets as g3 - read again in g3: `echo.png`, `cradle.png`):
* `echo.png`: **WP-09's routed item fixed** - the occupant seated upright on her low bone bench under the bell, hands on
  her knees, head level; no kneel anywhere. `berth.png`: lying in the open berth under its ribs. `dynamo.png`: the walkers
  in the wheel, upright. `maw.png`: standing in the arch with the tray (A2). `memory.png`: seated under the halo with the
  lens ring. `cradle.png`: curled on her side on the open bed (A3's open cradle; no pod, no membrane round her).
  **Corrected**: `cocoon.png` is NOT V1IMG's back-shell, which is not on
  this tree: it is a closed amber pod round a standing woman and fails A3; and in `berth.png` her head and a hand pass through
  the head-end cap. Every occupant clothed; no wound, no wet look; glows soft.
* **Seat pads (routed item 3)**: the cradle bed's pad and the biomech seat pads read as glossy pink quilted upholstery in
  the close cells - flagged for the art owner (biomech.seatGeo / the pad material), and review.md's look section now asks
  for a dressed pad on every kind. Not mine to change (biomech.js).
* `rows_berth.png`: eight in a row batched with stand-ins (56 draws near, 44 at 40 m). `fx.png`: gem and crack drawn; the
  8.2 effects say "nothing drawn on this tree" (fx.js 8.2 is WP-26's). `panel_echo_failing.png`: the legacy panel legible
  ("Failing: blood loss - the device has eased").
People gallery (p1): `hollow_holds.png` (19 rows on their seats: the echo on her bench, the loom stool, the memory chair,
the berth bed, the cradle bed - clothed, neutral; the pads the same glossy pink as above), `hollow_standins.png` (live and
crowd side by side agree; the garment rule row: torso, waist and hips in garment colours), `hollow_gear.png` (no scar row;
"an old save's glyph, fading").
Panel sheet (ui1): `panels_echo.png` (every tab, "Nobody is held here", the failing words), `panels_tk_lab.png` (step
"Wait for the vent - under way 45%", lockout "It will not turn again yet (30 s)").
The tour (tour2, at b085be1):
* surface: `air_day.png` the compound from the air (bone pillars, the dark wall, the scar of ground round it), `gate.png`
  the gate with its green lights.
* kinds: `kind_cradle.png` two hanging cradles, a woman curled on her side in each open bed under its canopy, clothed (A3:
  no pod); `kind_dynamo.png` the wheel in its long hall, a walker inside; `kind_berth.png` the rack wall (the occupied berth
  high in the middle column); `kind_loom.png` framed half a metre from a seated, crowned worker's face (the camera had been
  moved in from inside a wall; and the loom's model stands off its anchor cell) - fixed by e6948fa, 7dba451 and a13da2c
  (the model's own origin, the device's sides tried clear of its neighbours, never nearer than 60 %): in shots_final3 the
  worker sits at her loom seen from its side, a unit beside her; the kinds none of whose
  devices held anyone at the shot ("empty") show the empty device.
* decks: `deck1_stair_0.png` the intake hall at eye height (ribs, lumen, glyph veins - one grown space),
  `deck1_hall_racks.png` the rack banks down a long aisle, `deck1_hall_vault_hall.png` the vault cages (in tour1 this
  camera was inside a wall and showed the sky - the wall clearance fixed it), `deck2_throat.png` the Long Throat's ribbed
  corridor, `deck3_hall_loom_hall.png` the loom row with seated workers.
* Content gate (**corrected**: the cocoon is a pod round a person and does not pass): nothing sexual, no wet look, everyone clothed and adult-proportioned, neutral
  poses; the display-stand field in the Atelier (a captive standing in the gallery stand's lavender field, clothed) is the
  v1 Display Stand, not a pod.

## 4. Deviations (each with its reason)

1. **The tour founds beside a town, not at the camera's spot.** CLIENT 10.4 writes `hive_found {here: true}` "near the
   start"; `here: true` sites the hive exactly at the given spot - the start is inside the town, refused as changed
   ground. The tour sends `here: false` (the server's own siting beside the town nearest the spot) and, when the start's
   town has no room (the world's own rolled hive already there - both runs here), the next towns by distance from
   worldmap.json, as the server's roll does; `--found-here` tries the exact spot first.
2. **Halls "from inside the edge nearest the Vital Column"**, not "from the doorway": the plan message names no doors.
3. **The kinds group runs right after the surface**, re-reads the devices at each shot and follows the device the server
   says holds her: a fresh medium labor hive moves its founding's people on within minutes (tour1: devices read at the
   start were empty 25 minutes later; tour2: memory, echo, frame, organ and five more kinds held nobody 3-10 minutes after
   founding) - those shots say "empty".
4. **Stand-in shots are "not judged" when every occupant near is live**: the server brings the hive's people within 72 m of
   the player into the world (manager.ACTIVE_R, up to 88), so below that cap no occupant near the camera is outside the
   snapshot and the crowd draws nobody up close (10.4 assumed such a device can be found). The shot records the counts.
5. **dark** shots are at the hive's own power (no `hollow_admin power` op on this server - ECONOMY's G-14 list), **chores**
   finds no `tend` in any snapshot on this base, deck-culling numbers read 0/false (no decks.js): each said in tour.json
   and review.md, the gates "not judged".
6. **The gallery's panels are `Devices.panel_spec`** - v1 legacy on this base ("a v1 panel: the framework on this tree");
   WP-21a routes it to panel v2 and the same cells then show v2 with no change to the tool. The panel sheet
   (hollow_ui_shots) reads the engine's `panel.spec`, v2 for every kind through the legacy adapter.
7. **The glow hue gate judges only a declared `KIND.palette`** (none on this tree): measured and printed, "not judged" -
   judging it against the hive green failed kinds whose glow is rightly not green (the berth's 73 degrees, the echo's
   none).
8. **Not in 10.x but added**: the tour asks for clear weather (`--weather`, auto keeps the world's) and the hour again
   until the browser's clock is at it (stable pictures for `--compare`); every camera is the eye and is kept out of walls
   by the game's collision; a kind hung from the ceiling (its middle below its anchor: the cradle) is framed from its
   middle (its cam's `up` measured from the anchor would put the camera in the ceiling); `tests/test_hollow_tools.py` also
   covers `hollow_ui_shots.mjs` (10.1 names three tools).
9. **The fx sheet draws 8.2's effects only where fx.js has them** (WP-26 not merged on this base): gem and crack drawn,
   the rest say so. The people gallery's chores sheet is skipped with the printed reason (no chores.js on this base) and
   no kind module registers a pose yet (the `def.gallery` / `seat` / `seatH` / `origin` / `lying` conventions are
   proposed in doc_delta.md).

## 5. Notes for others

* **Seat pads (routed item 3, art owner)**: the biomech seat pads (`biomech.seatGeo`, the cradle bed's pad) read as
  glossy pink quilted upholstery in the close cells of both galleries; review.md's look section now checks every kind for
  a dressed pad (veined membrane, ribbed quilting, sinew straps). The fix is in biomech.js / the pad material, not here.
* **Draw counts**: with no deck culling on this base most deck and kind shots draw 650-1100 calls and 0.8-1.2 M triangles
  (flagged, as 10.4 asks); WP-25's decks.js should bring them down - the tour then reports `hiddenByDecks` and judges the
  deck gate. Frame ms on SwiftShader (2 cores): median ~16 ms, worst ~38 ms per game frame (upper bounds for a GPU).
* **ECONOMY**: a `hollow_admin {op: 'power', v}` op would let the tour's dark group show the hive dark.
* **WP-26 / the server's tend**: the chores group and the gallery's chore cell wait for `tend` in the snapshots.
* **Berth racks**: a berth's anchor can sit high in a rack wall; its cam (1.6 m above the anchor) then looks down on the
  rack's top - a per-kind cam that frames racked berths from the aisle would read better (devices.js, WP-18's owner).

## 6. Status

Done. Twelve commits on `fp/wp27` (below), every one signed; owncheck CLEAN (5 files, the allow list exactly); the
worktree clean (no .pyc touched). doc_delta.md holds the docs text for the closer (testing.md: a suite row and the
picture tools' paragraph; client.md: the Checks bullet; the KIND.palette and registerPose gallery conventions).

Commits (base 380301b):
* 9d572ed The picture tools write nothing into the repository (CLIENT 10.1): path guard, --dry-run, tests/test_hollow_tools.py
* 4b31bff The devices gallery v2 (CLIENT 10.2): the game's hub and poses, 12-cell sheets, rows, effects, panels, report, review
* 1a8371d The people gallery v2 (CLIENT 10.3): every hold kind on its real seat, the crowd beside the live, every chore style
* 0070305 hollow_ui_shots: the panel sheet (CONTROLS 7.4) and --only groups
* 400fb63 test_hollow_tools: the Python-spawn check reads each call's options over the next lines
* b085be1 The tour v2 (CLIENT 10.4): a founded hive of a size and doctrine, groups by deck, every shot's numbers and frame time
* e6948fa hollow_tour: a device's camera in a wall tries the device's other sides before moving in
* 4076745 hollow_tour: the kinds gate tells a kind held by nobody at the shot from one that never came live
* d95ee7a hollow_devices_gallery: the --compare line says how many pictures were compared and that nothing moved
* 7dba451 hollow_tour: a device is framed on its model, where its geometry stands it off its anchor cell
* 9e1f5da hollow_tour: a stand-in shot turns to a device the crowd draws far off instead of flying in to it
* a13da2c hollow_tour: a device's camera spot must be clear of the people and devices round it, not only of blocks
