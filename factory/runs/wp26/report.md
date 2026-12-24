# WP-26 Chores, fx and sound (CLIENT, I-D) - builder report

Branch `fp/wp26` (worktree `.claude/worktrees/fp-wp26`), base `380301b` (`factory`, still its head: a fast-forward).
Restarted fresh after the owner's pause (the first builder committed nothing). Every commit signed; the worktree clean;
owncheck CLEAN (6 files).

## Repair 2 (after the second verdict; head `d73072d6`)

Commits: 1b61c3d0 (6), 93024496 (1-5, 7, 8), 74bd068a and 98a9731d (1), 840879c6 and d73072d6 (4), merges c5db45fc and
89cc8319 (factory-next 3076f61c). All eight findings were real; findings 1-4 (kinds boundary and bug) and the minors 5-8 are done.

| finding | what was done | its check, and the mutation that turns it red |
|---|---|---|
| 1 the hand's way through her | choreArms moves the hand's place, not its joints: close up the unit's own body, straight out, back the same way; a guiding hand on her near side only, else watched; heads kept apart | section K without a skip, from standing, there and back; K2 (192 guides, 48 at a glass, 162 near points). Red: the way switched off (5), the beyond-her rule off (3), the heads' distance 0 (1) |
| 2 light cut off | a tool leaves only at the body and dark (_inHand, _propShow), all ways out | C3 hands_over. Red: leaves at once (3), light not eased (2) |
| 3 a watcher with a crate | nothing lifted, poured or two-handed while watching | C4 watching. Red (1) |
| 4 the suite against service rows | each point judged by whether a row names it; two tables put on a frame; now also: the anchor cell's own frame (the Heart's console), a row above the arm (the Ganglion's) listed, not failed | kinds, boundary: 9 kinds, 34 rows. Red: all rows too far (1), an 'a' row in the model's frame (1) |
| 5 behind, far aside | judged where the point is, before any clamp | L far. Red: rule off (1), side clamped first (1) |
| 6 silent ring | fx.js sounds the rest under the kind's own sound; doc delta: r 90 / 60 | I2 walkIn. Red (1) |
| 7 hem on the display stand | no floor while s.disp | H field. Red (1) |
| 8 suite's claims | seeded, clocks fixed, dispose and item material counted, seats sampled, `--only`; 12 other seeds and clocks green (INTEG's phase 9.3 too) | props. Red: tools not freed (1), material not freed (1) |

Suites on the head: test_hollow_chores 103 ok, test_hollow_ufo_client 64 ok. On the merge (only the chores suite changed
since): standins, devices, biomech, words, factory_client, tools, client_state, androids_client rc=0. RED, and red the same on a clean
export of factory-next 3076f61c (not this package's):
- test_hollow_people.py --no-browser: 40 fails, the same 40 count - the crowd's figure against the live woman (up to 0.55 m) since
  main's new body for people born here (web/js/folk/model.js, HumanModel.Person). Section 5's acceptance names this suite: it cannot be
  green on this base. The browser half was not run. On the merge before it (c5db45fc) the --no-browser run was rc=0.
- test_placement.py: 2 fails on both. test_weapon_client.py: 5 on both; two more ("comes up with the hand", limit 10.0) come and go on both trees
  (section `lying`, 6 runs each: 7.3-9.4 here, 6.1-11.5 on factory-next; one more run here gave 11.5).
Not rerun: test_culture_clothing.py (983 s; green in the re-check, person.js's skirt floor changed since for s.disp only).

Pictures read: out/wp26/repair2/sheets (4 castes, 17 styles) and out/wp26/repair2/way (each chore frame by frame, there and home, made with an edited copy
of the gallery): hand and tool on the point, crate in both hands, wand dark before it goes, watcher empty-handed. Pale arms in some cells
are the chitin's sun glint (also in factory-next's sheets).

For the coordinator: main's 70ecaba9 (web/js/folk/body.js) paints adult women's skin with intimate anatomy; dark.md section 2 rules 2 and 4 speak
against that in the Hollow. Read from its commit message only; not touched. Minors left: later.md.

## Repair after the verifier's FAIL

The verifier's verdict (`runs/wp26/verdict.md`: FAIL, 1 boundary, 1 bug, 5 minor) is repaired on `fp/wp26` (the
builder's report follows below, unchanged; `report_builder.md` is its copy, `doc_delta_builder.md` the builder's delta).
Every finding was confirmed first with the verifier's own probes, rerun on the builder's head `6c686ba` (copies and
outputs: `runs/wp26/repair/`, `out/wp26/repair/`); each fix has a check that fails before it and passes after (a mutation in
a scratch copy of the worktree, `runs/wp26/repair/mutate.py`).

| sha | finding | what |
|---|---|---|
| b1908bd | 1 (boundary), 5 | a point no service row names is never reached for (guiding jobs watch; the rest work at arm's length before the near face and clear of the anchor cell); a named point out of reach is watched |
| 6d2b1c2 | 2 | a chore's prop put in the hand once and shown in place; the hive's tools made once a model; the tool's glow eased (<= 0.2 a frame); setHeld frees the item's material |
| ab4e79f | 4 | no skirt floor in her hips' frame while a device lies her down or turns the whole of her (the Hush Cradle) |
| fa7ec43 | 3, 6 | the landmarks follow the device (a handover's 40 bpm, an eased breath x1.3) and have one owner (fx.js yields while devices.js sounds a kind's own landmark) |
| ceacbb7 | 5 | the out-of-reach rule's hysteresis reset at another anchor too (the next chore judged afresh) |
| ab714a4 | 5 | ... and for another job or a point that jumps (another row of the same style on the same device) |
| 98707d5 | 1 (boundary) | a point no row names is worked only in front of a near face the target gives (`T.face`), else watched: the hub's fallback (the device's middle) gives none and is watched; a lifted thing at such a point set back down where it was taken |

### Finding 1 (boundary) - confirmed, fixed

Confirmed: P1 on `6c686ba` - 46 of 135 cases within 6 cm of the held woman's torso axis (frame, cocoon, echo: the wand's
tip 0.001 m, a guiding hand 0.041 m at her chest). The coordinator's Dec 19 rule (decisions.md, "Where a unit's hand goes")
is what chorePose now does (chores.js):

* a point is a service row's only when the target says so (`T.row === true`), or - until the hub marks its fallback - when
  it names a style of its own or a prop, which the hub's fallback (`style 'tend'`, `prop null`) never does; person.js's
  anchor fallback (no device record: a gullet, a vault, a device not loaded) says `row: false`;
* a point no row names is never reached for: a guiding job (put, take, round, keep, meet, wake, tonic) watches; any other
  works at arm's length in front of the unit (at most 0.5 m), at least `NEAR_FACE` 0.5 m short of the point along the way
  to it (before the device's near face) and as far from the middle of the chore's anchor cell (person.js passes it:
  where a woman held in a v1 kind sits - the loom's Keeper stands behind her, the middle beyond her; without this second
  clearance the loom case came to 0.206 m), at the unit's own working height (0.45-0.75 of its height; a low job at the
  floor, a high one above its head); with less than 0.2 m of room, or the point not ahead, it watches. `chore.named` says
  which.

Proof: P1 after the fix - worst 0.405 m (was 0.001). test_hollow_chores.py section K: every registered kind that holds
someone (berth, frame, cocoon, loom, memory, cradle, organ, dynamo, maw, echo), a woman posed by its hold on each seat, units
all round the device's middle at 0.9 and 1.3 m (never inside its pick boxes nor on her): 492 cases through the hub's real
serviceTarget (a job a style at the front, the three farthest-reaching everywhere) and 177 with no device record - no hand
nor tool tip within 0.3 m of her body (hips-chest-neck-head), worst 0.329 m; every guiding job watches. Section F: the row
classification (11 cases) and the anchor fallback at the cell's near face. Mutations: every point taken as named (the
builder's behaviour) turns 5 checks red (worst 0.001 m); the anchor clearance off turns the boundary check red (0.206 m).
The index.js marker (`out.row`) is WP-19's file: the exact two lines are in `runs/wp26/index_row_marker.diff` (checked to
apply; the suite passes with it applied in a scratch copy) - for the coordinator. The service rows of the 14 v1 kinds and
a safe `service._` per holding kind are WP-21b's (decisions, Dec 19); not WP-26's files.

Follow-up (98707d5), found reading the repair's own fallback sheet (`out/wp26/repair/sheets/wp26_fallback.png`, first
render): with the 0.5 m rule a Wright inspecting the frame with no row held its wand out toward the woman held in it, the
tip about 0.4 m before her chest and 0.3 m inside the frame's front face - the frame's near face lies 0.82 m from its
middle (the echo's 0.74 m, the maw's 1.62 m at its sides), so "0.5 m short of the middle" is not "in front of the near
face", and the tool still pointed at her. The client does not know a device's extent (the hub does), so chorePose now
works a point no row names only when the target gives its near face (`T.face`: metres short of the point on the unit's
way to it) - at arm's length, `FACE_GAP` 0.15 m in front of that face (a style's swing, the grip beyond the wrist, a
tool's tip a little past its point), 0.65 m from the anchor cell's middle - and watches otherwise. The hub's fallback
gives no face, so every rowless chore at a device is watched until WP-21b's rows land (decisions: "or it watches");
person.js's anchor fallback (no device record: a gullet, a vault) gives its cell's near face (`NEAR_FACE`, half a block)
and works in front of it. A lifted thing at a point no row names is set back down where it was taken (nothing past the
point, nothing out to the side). Proof: the verifier's P1 at `98707d5` - all 135 cases watch, nearest hand or tool tip
0.456 m from her torso axis (`out/wp26/repair/p1_after3.json`). Section K now runs every case three ways: as the hub
gives it (492 of 492 watched; worst 0.448 m), with the device's near face given as a hub that knows the extent would
give it (269 of 492 worked in front of it - no hand nor tool tip over the device's footprint, at most 0.013-0.045 m
over an edge met slantwise across runs, 0.05 allowed; worst 0.449-0.450 m from her body) and with no device record (177;
worst 0.449 m); every guiding job watches. Mutations: a missing face taken as 0.5 m (the first repair's rule) turns 3 checks red; the lift's
limit off, 1 (0.161 m over the footprint); `FACE_GAP` 0, 2 (0.276 m over; the gullet's hands past its cell's face).

### Finding 2 (bug) - confirmed, fixed

Confirmed: P2 on `6c686ba` - 20 s of steady collect: 6 Groups, 6 materials, 18 geometries added to the grip; goods (a
crate): 7 Groups, 14 materials. Fixed in person.js: the chore's prop is put in the hand when the chore's prop changes and
shown from the grasp to the setting down in place (`_propShow`); each tool is made once a model and kept when put down
(`_tools`, freed by build() and dispose()); a tool's glowing part comes up from dark and eases at most 0.2 a frame (4.5 a
second) - its body stays in the hand until the light is out; setHeld frees the item's material (its texture is the
shared one). Proof: P2 after - 0 adds for every case. Suite (section C2): three's id counters around 20 s of steady
lifting (a row's item, a crate) and a held wand: 0 Object3Ds, 0 materials, 0 geometries; the crate's light steps at most
0.150 a frame (0.00 to 0.90); four rounds of wand, scraper, crate and hook make nothing after the first; dispose frees
every prop material, the tools put down included. Mutations: the prop chosen by `show` again - 3 checks red (24
Object3Ds, a 0.750 light step); the tool cache off - the rounds check red (48 Object3Ds, 32 materials).

### Finding 3 (minor) - confirmed, fixed

Confirmed: fx.js `_landmarks` read neither `ho` nor `ease` (CLIENT 6.20: a handover idles at 40 bpm; 6.12: ease x1.3).
Fixed; suite section I2: 40 bpm in a handover against the tile's 120; the eased breath 0.0769 of a breath a second against
0.1000 (x1.30). Mutations: each rule off turns its check red.

### Finding 4 (minor) - confirmed, fixed

Confirmed: P3 (the verifier's base/branch outputs): the cradle's gown reached 0.578 m behind her (the base 0.341; the
bed's back edge 0.40) and 0.676 m before her (base 0.424); no other hold moved. Fixed in person.js: no floor while she is
held lying (`holdLying`) or her whole figure is turned more than 0.5 rad (`holdTurn`). Suite section H: a long skirt and a
gown in the cradle at three heights and three modes: back reach 0.341 m at most, front 0.424 m (the base's); the mutation
that puts the clamp back turns it red (0.577 m).

### Finding 5 (minor) - confirmed, fixed

Confirmed: P5 on `6c686ba` - points 1.8-3.5 m ahead: torso 0.86-0.89 rad from upright, hands 0.85-2.0 m short. Fixed in
chorePose (with finding 1): a named point more than `FAR_OUT` 0.4 m past the arm's reach with the torso leaned in as far
as it goes is watched (the torso upright, the head toward it); worked again within `FAR_BACK` 0.3 m (no flicker at the
edge). Suite section L: in reach worked, out of reach (1.8-3.5 m ahead, 3 m up, 1 m under the floor) watched with the
lean 0; the edge at 1.24 m (back to work) / 1.35 m (given up), no flip while the point swings inside the band; the
judgement is kept only while the point moves with the unit - another anchor, job or row (a jump over 0.25 m in a frame) is
judged afresh (ceacbb7, ab714a4: found by rerunning the verifier's reach grid P4 with named points, whose one model per
caste is teleported from point to point; mutations of both resets turn their checks red). P4 after: every point the
builder's head reached within 0.35 m is worked but one (a guide 0.15 m off the floor, 0.4 m aside: shortfall 0.403 m,
real reach 0.351 m); the other differences from the verifier's P4 output are the solver's cold starts after a watched
point - the builder's own code gives identical results from a fresh model on the same points (`runs/wp26/repair/
p_far_dbg2*.mjs`, `dbg/far2*.json`).

### Finding 6 (minor) - confirmed, fixed

Confirmed: devices.js keeps two landmark slots for kinds that declare `sound.landmark` (LANDMARKS 2, `_sounds`), beside
fx.js's own Heart and Lung; a D1 kind following CLIENT 8.5 would have beaten twice. Fixed in fx.js (the device manager is
not WP-26's): while the manager sounds a device whose kind declares its landmark (it is in the manager's `_loudA[0..
_loudN)`), fx.js keeps the beat's phase and its breath graph silent; the moment the manager lets it go (out of its radius,
its visuals gone) fx.js's goes on - one beat, one breath, still heard on every deck (8.4). Suite section I2: 0 beats and a
silent breath while the manager sounds them, 120 bpm and the same graph (none made) when it lets go; only the device in
the list yielded; a kind with only an ambient sound never yielded to; a tripwire that devices.js still keeps `_loudA`,
`_loudN` and its landmark slots. Mutation: the yield off turns two checks red.

### Finding 7 (minor) - confirmed, corrected in the residue and the doc delta

Confirmed: devices.js passes `f.tend` as one entity (`_tendOf` returns `l[0]`): the first unit at the device. The residue
(below, "Residue after the repair") and `doc_delta.md` now say `f.tend.model.chore` (and `named`), one unit only.

### Acceptance after the repair (hrun, head `98707d5`)

| suite | result |
|---|---|
| test_hollow_chores.py (light) | rc=0, 71 ok, 0 FAIL, 4 s (log 124024; at `ab714a4`: 68 ok, 3 more runs green) |
| test_hollow_ufo_client.py (light) | rc=0, 61 ok (log 123825) |
| test_hollow_people.py with the browser half (browser) | rc=0, 122 ok, 0 FAIL - the browser half's program compiles included (log 124405) |
| test_hollow_people.py --no-browser (light) | rc=0, 120 ok (log 123811) |
| related light suites | rc=0: standins 69, factory_client 59, devices 57, biomech 41, client_state 15, words 19, motion_client 27, placement 53, labels 17, panel_client 122, hud --no-browser 29 (logs 1238xx-1240xx) |
| test_culture_clothing.py (heavy) | rc=0, 67 ok, 0 FAIL: all culture clothing checks passed in 100 s (log 124533) |
| chores sheets (scratch renderer `out/wp26/repair/tools/repair_sheets.mjs`, browser) | rendered at 98707d5 (fallback) and ab714a4 (the rest) and read (out/wp26/repair/sheets/): chores_a/b (named rows; every style reads as its work, same poses as the builder's sheet with only the cycle phases differing), tools (wand, scraper, hook, canister, crate and a lifted item in the hand), called (shorter steps, arms close, head bowed; the car seat with the long skirt down to the floor), far (within reach worked; out of reach upright and watching), cradle (the long skirt and the gown cover her to the ankles, curled on her side), fallback (no row and no near face: every unit watches; near face given: the wand, scraper and lift work at the device's front face, outside its pick boxes, about 0.8 m or more from her; behind her and the guiding jobs watch). Content gate: every woman an adult, fully dressed, in a neutral pose (standing, seated, curled); no hand or tool near any woman; nothing sexual |
| mutations (`runs/wp26/repair/mutate.py`, scratch copies) | 13/13 red: all points named; anchor clearance; prop by show; tool cache; cradle clamp; handover; ease; landmark yield; anchor-keyed and jump-keyed resets; a missing face taken as 0.5 m; the lift's limit; `FACE_GAP` 0 (a fourteenth, the anchor fallback's face set per call, is equivalent: the model's target object is made with it) |
| owncheck `--base 380301b --head fp/wp26` | CLEAN (6 files, log 124223); all 13 commits since `380301b` carry `gpgsig`; attribution lines exact; no `.pyc`; worktree clean; `git merge-tree` with factory `3756b6c` clean |

### Residue after the repair (supersedes the builder's residue 3 below)

1. **The coordinator, for index.js (WP-19's file)**: `serviceTarget` should mark its target - `out.row = true` for a
   service row's point, `false` for the fallback middle: the exact two lines (and the comment) are in
   `runs/wp26/index_row_marker.diff`, checked to apply to `fp/wp26` (`git apply --check`), and test_hollow_chores.py passes
   with it applied in a scratch copy (worst 0.335 m). Until it lands chores.js takes a point for a row's only when it names
   a style of its own or a prop - safe either way (a fallback is never taken for a row); a row `['tend', point]` with no
   prop is treated as a fallback until then. Optional, for liveliness at a device with no row for the job: the fallback
   may give `out.face`, how far short of the middle the device's near face lies on the alien's way to it (the first of
   `kindMeta(kind).pick`, turned by the device's frame, that the level line from its feet to the middle enters -
   test_hollow_chores.py's `faceOf` is the reference); with it a rowless job is worked in front of that face, without it
   (today) it is watched.
2. **WP-21b (the 14 v1 kinds) and every device wave (decisions, Dec 19)**: every holding kind's `service` table names its
   points - CLIENT 7.3's "the 14" (frame `restart` at the gland's port, cocoon `crack` at the shell's outer face, loom
   `collect` at the tray, skinvat `skin` at the vat, dynamo `unjam` at the stator, `inspect`/`study` points) and a safe
   `service._`; no row names a point inside the space a held woman fills (a guiding hand at her wrist or shoulder only).
   Until then every v1 chore is watched (no row, no near face given; test section K proves it for every holding kind).
3. **devices.js / the kinds (7.4 reactions)**: `f.tend` is ONE entity - the first unit at the device (`_tendOf` returns
   `l[0]`), not a list: a kind reads `f.tend.model.chore` (`style`, `k`, `n`, `show`, `named`; react only when `named`
   if the reaction is to a named point's work). The soft glow ring at a tended point (7.1) is still unowned (devices.js).
4. **D1 inmost / lung**: a kind that sounds its own landmark declares `sound.landmark`; fx.js yields to it while the
   manager sounds that device and takes over when the manager lets it go (heard on every deck). An ambient sound of its
   own (the lung's rasp, CLIENT 8.5) leaves fx.js's beat and breath on. fx.js reads the manager's `_loudA`/`_loudN`
   (a tripwire in test_hollow_chores.py fails if devices.js renames them).
5. **WP-27**: the people gallery's chores sheet passes `T` without `row`; its `tend` row (no style of its own, no prop)
   now shows the unit watching - add `row: true` to the gallery's `T` (a gallery point stands for a row's).
6. Unchanged from the builder: the server must send `tend` and `called` (WP-23 / `hooks.snapshot`); thorn `refill` (2.4
   m) and ganglion `ground` (2.6 m) are out of a Wright's reach - with the far rule a unit now watches them instead of
   bowing (lower the points or give a step); person.js's positive `lean` tilts back (pre-existing, not WP-26's to flip).

## Status

Done. Code, tests, pictures, doc delta. Every acceptance suite passes (numbers below). The client half is complete but
cannot be seen in a live game until the server sends `tend` and `called` (WP-23 / `hooks.snapshot`, integration P-5,
G-2; at `380301b` the server sends neither, and a Wright at a machine keeps today's generic work) and until device
packages add `service` rows and their `frame` reactions (CLIENT 7.3, 7.4: devices.js and the kind modules, not WP-26's
files).

## Commits (`git log --oneline 380301b..fp/wp26`)

| sha | subject |
|---|---|
| b3c2875 | The Hollow at work: chores.js (styles, jobs, a reaching solver) and person.js poses a chore |
| 12c956d | The factory's sounds and generic effects: audio.js helpers, fx.js kinds, the landmarks |
| f3008dd | tests/test_hollow_chores.py: the Hollow at work, the landmarks, the called walk, the hem |
| 0924df4 | chores.js: the unit's eyes on its work |
| 3d2322d | fx.js: the grown device's husk described without the banned word |
| 6c686ba | audio.js: no sound for a loudness a sound card cannot take |

Files (allow.txt): `web/js/hollow/chores.js` (new, 535 lines), `web/js/person.js` (+155), `web/js/hollow/fx.js` (+264),
`web/js/audio.js` (+193), `tests/test_hollow_chores.py` (new, 738), `tests/test_hollow_ufo_client.py` (+130).

## What was built

### CLIENT 7: the Hollow at work (`chores.js`, `person.js`)

* `hollow/chores.js`, import-free: `CHORE_STYLES` (the 17 of 7.2), `REACH_STYLES`, `CHORE_CYCLE`, `CHORE_TOOLS` (wand,
  hook, scraper, canister, crate), `CHORE_JOBS` / `jobStyle` / `jobProp` (43 jobs: ECONOMY 6.3's chores, N-10's action
  names, the v1 jobs of 7.3 "the 14", the logistics' `collect`, `haul`, `sort`, `deposit`, `goods`), `resolveStyle`
  (a row's own style wins; `tend`, none or junk means the job's own; an unknown job is today's work) and
  `chorePose(m, p, s, T, dt, out)`.
* The hands go to the work: a damped least-squares (Levenberg-Marquardt with step acceptance) solver per arm over the
  shoulder's three turns (person.js's ZXY order) and the elbow, warm-started, pulled toward each style's nominal angles,
  with an analytic first guess and a cold retry; the torso's tilt searched for low or far work (forward) and high work
  (back); a long tool's length (wand 0.33, hook 0.30, scraper 0.25 m) added to the forearm; the caste's hunch
  (`alienPosture`, applied after by person.js) counted in. Each style's motion follows 7.2 (the lever's eased pull every
  2.5 s with the left hand braced, the crank's circle, the scrape's strokes, the lift's bend-grasp-rise-turn-set-down
  over 3 s with the thing in the hand only from grasp to set-down, the pour's tilt and hold, the thread's fine work at
  1.4 Hz, the read's raised palms, the brace's push, the guide's still hand, the watch's head). The head is aimed at the
  work; the legs stay together (both alike, no sideways swing) - a squat for `low`, a braced stance for `brace`; a unit on
  the move keeps its gait's legs (a crate carried before the chest).
* Nothing is allocated per call: module-level `Float64Array` scratch, the per-unit state on `out` (made with the unit's
  first chore). Measured 11.5 bytes a call once optimised, no typed array made.
* person.js: `case 'work'` with a service target (`s.tendT` from entities.js / index.js `serviceTarget`, or - a place no
  device answers for: a gullet, a vault, a device not loaded - the middle of `s.tend.at`) calls `chorePose`; the props
  (`setTool` for the hive's tools: shared geometries in metres on the right grip, the model's own materials, lit as the
  body; `setHeld` for item keys); the model publishes `model.chore` ({style, k, n, prop, show, lean, reach}) for a kind's
  `frame` to time its reaction to (7.4 via `f.tend`); the emotion layer and the held-item elbow leave a chore's arms
  alone. A Keeper's guiding hand goes to the point its device's row names (forearm or shoulder), never a torso.

### Audit 2 #5: the called walk (`person.js`)

`s.called` (not held, displayed, dead or out cold): steps x 0.7 (the cadence rises for the same pace), arm swing x 0.45,
the arms close at the sides and barely bent, the head bowed 0.25, pelvis and chest twist halved, the lids at 0.6 unless the
server sends `lids`; stopped on the way (an alarm) she stays so and the idle fidgets are off.

### Routed: the long skirt through the transit car's floor (WP-10 -> WP-19 -> WP-26)

WP-19's proposed diff (`runs/wp19/wp26_person_skirt.diff`) adopted and bettered: the hips-frame floor (her lower sole's
plane) passed to `Skirt.update`, every ring kept 0.3 px above it with what would hang below carried along the floor
(front forward, back behind). Two changes to the proposal: the per-frame `sole` closure is inlined (no allocation a
frame), and a ring is kept `R.w * |sin(roll)|` higher when the hips roll (`c.pelvisZ`) - without it a gown on a 1.50 m
woman standing with her weight on one hip dipped 7.8 mm below her soles' plane (the new test found it). On the car's
0.11 m seat the lowest hem is now 14-52 mm above the floor (was 12-22 cm through it, WP-19's measure).

### CLIENT 8: effects and sound (`fx.js`, `audio.js`)

* fx.js draws the generic factory effects - `hollow_vent {pos, k}` (a puff of vapour coloured by sap / pneuma / heat
  with embers / air), `hollow_jam` (a dust ring, sparks off the teeth), `hollow_grow` (the chitin husk cracking: 34
  tumbling shards, glints, a dust ring; audit A5), `hollow_overload` (sparks bursting and sputtering, smoke, no flash),
  `hollow_flask` (a glint of glass) - and sounds every factory effect of CLIENT 8.2 and integration 3.5 once (17 kinds,
  `HEAR` per kind): the device-bound ones (arc, peal - the striker's sequence, a strike every 0.45 s, at most 12 -, haze,
  startle, bobbin, heart stop/shock/restart, strike, scream, seen, missing, `hollow_hold_noise`, the capsule) are drawn by
  their kind's `onFx` (devices.js routes them). `hollow_hold_noise {pos, a, noise}`: a rising whine, louder with `noise`
  (3 s for `ov_push`, 1 s for `ov_open`). `hollow_capsule {id, from, to, dur}`: the whoosh and iris at the `from`
  station, the far iris at `to` after `dur` (4..25 s) - stations found by device id in the hub's records (the logistics
  emits no `pos`).
* The deck rule (8.1): an effect on a deck the camera cannot see - `hub.hides(x, y, z)` / `hub.deckSteps(x, y, z)`
  (WP-25's decks.js; optional: without them nothing is hidden) - or above the F6 cut is heard and not drawn, 9 dB quieter
  a deck boundary (`deckGain`).
* The landmarks (8.4), in fx.js beside the devices' nearest-three sounds (devices.js already keeps the nearest 3
  sounding devices and its 2 landmark slots for kinds that declare `sound.landmark`): the nearest `inmost` record within
  220 m beats at its tile's `bpm` (40..140, default 60; `hollowBeat` at `landmarkGain(0.9, d, 90, decks)`, d to the
  column's axis, strength by `fl`) and is silent while `stop`, unpowered, or after a `hollow_heart` stop until the beat
  comes back; the nearest `lung` breathes - one persistent `hollowBreath` graph following its tile's `ph` and `per`
  (re-anchored on each new tile version) at `landmarkGain(0.5, d, 60, decks)`, let go out of range, `still`, unpowered,
  with no sound card, or on dispose. `hub.fx.lm.ph` is the beat's phase (0 at a beat) for a Heart drawn in time.
* audio.js: all 20 helpers of CLIENT 8.3 (`hollowBeat`, `hollowBreath` (graph: `set(loud, phase)`, `stop()`, `gain`,
  `nodes` - the shape devices.js's `_stopSound` frees), `hollowPeal`, `hollowRatchet`, `hollowArc`, `hollowWhoosh`,
  `hollowIris`, `hollowGulp`, `hollowDrum`, `hollowHiss`, `hollowChime`, `hollowCrackle`, `hollowShriek` (no vowel
  formants), `hollowGlass`, `hollowGrind`, `hollowExhale`, `hollowBell`, `hollowSink`, `hollowGasp`, `hollowCreak`) plus
  `hollowWhine` (the held noise; 8.3 gives no recipe for `hollow_hold_noise`), and the pure `landmarkGain` and
  `deckGain`. The primitives (`_burst`, `_tone`, `_sweep`, `_voice`, the new `_breathOut`) take only a positive, finite
  gain and finite times: a junk loudness makes nothing and throws nothing. No device makes a human voice.

## Acceptance (hrun, from the worktree root; logs in `runs/wp26/logs/`)

| suite | command | result |
|---|---|---|
| test_hollow_chores.py | `hrun wp26 light 300 tests/test_hollow_chores.py` | rc=0, 50 ok, 0 FAIL, 2 s (080931) |
| test_hollow_ufo_client.py | `hrun wp26 light 300 tests/test_hollow_ufo_client.py` | rc=0, 61 ok, 0 FAIL, 1 s (080923) |
| test_hollow_people.py (with the browser half) | `hrun wp26 browser 600 tests/test_hollow_people.py` | rc=0, 0 failures, 7 s (080259; rerun at the final head below); in headless Chromium the person's and glow programs (and the cloaked one) compile, no errors |
| the people gallery's `chores` sheet | (WP-27 owns the gallery and has no `chores` sheet yet) scratch renderer `out/wp26/tools/chores_sheet.mjs` under the browser lock | read - see "Pictures read" |

Numbers from test_hollow_chores.py:

* every style x 9 castes (Wright, Drone, Keeper, Cantor, Sentinel, Mask, Pilot, Seeker, Reaper), 162 runs, 3 s at 30 fps
  after settling: all finite; the reaching styles within 0.35 m of the service point (both hands for the two-handed, once
  a cycle for the cyclic) - worst steady reach 0.225 m (tall Cantor 2.18 m, squat Drone 1.69 m);
* legs together at every style (both alike within 0.02 rad, |hipZ| <= 0.08); the chore published; the lever pulled
  every 2.5 s; the lift's thing in the hand from k 0.30 to 0.95 only; the tools on the grip (probe a wand, scrape a
  scraper, pour a canister, a row's hook), replaced and freed without freeing the shared geometry; item props through
  `setHeld`; a crate hauled on the move (swing 0.732);
* unknown jobs (and junk, `__proto__`) fall back: `serviceTarget` row -> `service._` -> today's work at the middle; a
  chore no device answers for works at its anchor (best 0.174 m); anim `work` with no tend is today's work;
* nothing per call: 0 typed arrays, 11.5 bytes a call (8 clean samples) once optimised;
* the called walk: swing 0.345 against 0.512 (x 0.7), cadence 4.99 against 3.49, |shZ| 0.030 against 0.180, elbows 0.30,
  head 0.25, lids 0.60; stopped: still bowed, no fidget, drift 0.000;
* the hem: a long skirt, a gown, a robe and a mini on every seat of SEATS (chair, throne, stool, bench, seatN, couch,
  deep, capsule), standing and walking, at 1.50 / 1.67 / 1.85 m (150 cases with skirts): never below her soles' plane
  (0.5 cm) nor the floor; on the car's 0.11 m seat the lowest hem 14.1-51.9 mm above the floor;
* landmarks: 11 beats in the window at gain 0.595, one breath graph (0.329), two deck boundaries 0.1487 / 0.0823, a
  stopped Heart silent and the held breath let go, a `hollow_heart` stop silent at once and the beat back on the tile's
  restart, past 220 m every graph stopped and every node let go, dispose frees it, no graph without a card;
* every `hollow_*` of 8.2 and junk variants run with and without a card (908 nodes with one).

Numbers from test_hollow_ufo_client.py: every factory effect heard (vent 6, jam 2, grow 3, overload 6, flask 3, missing 2,
hold_noise 4, arc 2, peal 17, haze 2, startle 1, bobbin 1, heart 3, strike 1, scream 4, seen 1, capsule 4 helper calls);
no factory effect draws a flash; the factory's rings change 0.000 a frame (<= 0.25); an effect on a hidden deck drawn 0,
heard 4; every helper heard with a card, silent without; every helper silent for a junk loudness (NaN, infinite,
negative, a string; new check); the breath one 3-node graph stopped twice harmlessly; `landmarkGain` 0.9 / 0.45 /
0.1125 / 0, junk 0, `deckGain` 1 / 0.3548 / 0.1259.

Related suites, all rc=0: test_hollow_standins.py (69 ok), test_hollow_factory_client.py (59 ok), test_hollow_devices.py
(57 ok), test_hollow_biomech.py (41 ok; imports person.js), test_client_state.py (15 ok; imports person.js),
test_hollow_words.py (19 ok - see the fix below). No server code changed, so the server suites were not run; the known
reds (test_hollow_aliens.py seeds 777 / 4242, test_hollow_captive_mind.py 30 s, test_hollow_plan_msg.py sec_place,
test_display_stand.py under load, test_hollow_capsule_place.py) are untouched by this package.

Final-head reruns: test_hollow_people.py (browser) and test_hollow_standins.py - see the last section.

## Pictures read

* `out/wp26/sheets/wp26_chores_a.png`, `wp26_chores_b.png` (side views of every style for a Wright, a Drone and the
  Cantor at a bone-coloured device box with a green bead at the service point): every style reads as its work - both
  hands at the device face for tend / valve / thread / tap, the lever pulled with the left hand braced, a deep squat for
  `low` with the canister, the hook up at the top of the box for `reach_up`, the flask lifted from the bend, the crate
  before the chest, the torso bent into the work, the legs together. The first render showed heads tipped up and away
  (each style's fixed bow plus the caste's raised head): fixed by aiming the head at the work (0924df4); re-rendered and
  read - the heads now face the hands.
* `wp26_tools.png` (close-ups): the wand (bone rod, glowing tip), the scraper (flat blade, honed edge), the hook (curled
  end), the canister (ribbed, a seam of light), the crate (both hands), and a flask in the hand - each in the right grip.
* `wp26_called.png`: walking vs called rows - the called figure's shorter steps, arms close, head bowed; the close-ups
  show the half-lidded eyes; the transit car's seat (3/4 and side): the long skirt rests on the floor around the 0.11 m
  seat, nothing through the floor.
* `out/wp26/people/hollow_holds.png`, `hollow_walk.png`, `hollow_cradle.png` (WP-27's people gallery as it is, with this
  branch's person.js): every device pose as before - the berth, the frame, the cocoon, the looms on their stools, the
  memory chair, the cradle, the organ, the wheel, the maw, the echo's bench, the beam and the sling - the skirts and gowns
  on the seats with no hem through a floor or seat and nothing else changed; the castes' walks unchanged. Console clean.

## Deviations

1. **20 helpers (and `hollowWhine`), not "16".** The plan says "the 16 `audio.js` helpers of 8.3"; 8.3's table lists 20.
   All 20 are there, plus `hollowWhine` for `hollow_hold_noise` (8.3 has no recipe for it; integration 3.5 emits it).
2. **The `chores` sheet read through a scratch renderer.** The people gallery (`tools/hollow_people_gallery.mjs`) is
   WP-27's and has no `chores` sheet yet; WP-26 rendered the same views with
   `out/wp26/tools/chores_sheet.mjs` (serving the worktree's web/, headless Chromium, under the browser lock).
3. **Primitive guards.** `_burst`, `_tone`, `_sweep`, `_voice` (existing) now return silently for a non-finite or
   non-positive gain or a non-finite time instead of passing it to the card (a real card throws on non-finite values).
   Valid calls are unchanged; this made the junk-loudness rule true for every helper, old ones included.
4. **A `caul` in two fx.js comments** (written to say it was not used) would have failed test_hollow_words.py (it scans
   every comment of web/js/hollow); reworded (3d2322d). test_hollow_words.py passes.
5. **The skirt diff bettered**, not taken verbatim (the roll term and no per-frame closure; above).
6. **Device reactions (7.4), service rows (7.3), the tended point's glow ring (7.1)** live in devices.js and the kind
   modules (not this package's files): WP-26 provides the contract (`model.chore`, `f.tend` already indexed by
   devices.js) and the job styles so that every job reads as its work even with no row (at the device's middle).
   No registered kind carries a `service` table today (test section E: 0 kinds, 0 rows; it checks every row a kind adds).

## Residue for other packages

1. **The server (WP-23 / `hooks.snapshot`)**: send `tend: {k, j, at}` with `anim: 'work'` for the whole chore - a haul's
   walk included (the `carry` style walks on the gait's legs when the speed passes 0.25) - and `called: 1` (P-5, G-2). At
   `380301b` neither is sent. `j` as integration 2.4 names it (`haul` arrives as `goods`: a crate lifted).
2. **Device packages (service rows)**: two of CLIENT 7.3's points are out of reach - thorn `refill` at 2.4 m (a Wright
   with a canister) and ganglion `ground` at 2.6 m (a Wright with a wand). Measured highest point within 0.35 m at 0.35 m
   forward: Wright 2.15 m by hand / 2.50 m with a wand; Drone 2.00 / 2.35; Keeper 2.15 / 2.50; Cantor 2.40 / 2.75;
   Sentinel 2.25 / 2.60; Pilot 2.25 / 2.55; Seeker and Reaper 2.35 / 2.70. Lower those points, or stand the unit on a step.
3. **devices.js / kinds**: the 7.4 reactions read `f.tend[i].model.chore` (`style`, `k` 0..1, `n` the cycle counter,
   `show`); the soft glow ring at a tended point (7.1); no D1 `inmost` / `lung` SOUNDING entry that would beat or breathe a
   second time beside fx.js's landmarks (fx.js owns both landmark graphs; a Heart's kind may draw its contraction from
   `hub.fx.lm.ph`).
4. **person.js's `lean` sign (pre-existing, not changed)**: a positive `lean` tilts the torso BACK (the model faces -z;
   `spine.rotation.x = lean * 0.6 + ...`). Measured head-to-hips with today's anims: `bend` 0.37 m behind the hips (a
   backbend where a bend-over is meant), `vomit` 0.30, `crouch` 0.14, `walk` 0.08 (`hammer`, `saw`, `wash`, `farm`, the
   generic `work`... likewise). chorePose returns its lean in person.js's convention (`< 0` bends forward), so the chores
   are right. Flipping the sign globally would move every hold and display pose that returns a `lean` (WP-19's G9
   envelope, the display stand); left for the owner of those poses to decide - the fix is the sign of the activity
   switch's `lean` values, not of the joint.
5. **WP-27**: the people gallery's `chores` sheet (this package's scratch renderer can be its model: side view at
   pi/2 + 0.25, a device box and a bead at the point, the tools' close-ups).
6. **WP-25**: fx.js uses `hub.hides(x, y, z)` and `hub.deckSteps(x, y, z)` when they are there (decks.js, in flight);
   without them every effect is drawn and no deck attenuation applies.

## Content boundaries

Checked against decisions.md: no device or helper makes a human voice (the shriek has no vowel formants, the gasp is "the
sacs'"); no flash anywhere (overload: sparks and smoke; the rings' change 0.000 a frame); no hand to a captive's torso (the
guide style goes where the row points); the grown device's husk is a chitin burl / crystalline husk (audit A5; the words
scan passes); nothing wet in the vent or hiss (dry). Random numbers only for particle scatter, a fixed per-particle tint
at birth and sound pitch, as the existing particle helpers do - never a brightness over time.

## Final-head reruns

At `6c686ba` (the branch head): test_hollow_people.py with the browser half rc=0, 0 failures (log 081300; the person's,
glow and cloaked programs compile in headless Chromium, no errors); test_hollow_standins.py rc=0 (081325);
test_hollow_chores.py, test_hollow_ufo_client.py, test_hollow_devices.py, test_hollow_factory_client.py and
test_client_state.py rc=0 after the last code change (080923-080938). owncheck: CLEAN (6 files). Every commit signed
(`gpgsig`). `git status` clean, no `.pyc`. The base `380301b` is still `factory`'s head, so the branch merges as a
fast-forward.
