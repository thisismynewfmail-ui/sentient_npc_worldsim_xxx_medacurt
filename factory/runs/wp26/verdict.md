# WP-26 Chores, fx and sound - verifier's verdict

Verdict: **FAIL** (1 boundary, 1 bug, 5 minor). Branch `fp/wp26` at `6c686ba` (6 commits on `380301b`, which is still
`factory`'s head: a fast-forward). Verified on a fresh detached worktree
`.claude/worktrees/v-wp26` (removed when done). Probes, outputs and logs:
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/verify/`, `/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp26-v/`,
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26-v/logs/`.

## What I checked that holds

* Mechanical: all 6 commits signed (`gpgsig` 1 each), attribution lines exact, no `.pyc`, worktree clean;
  `owncheck.py --base factory --head HEAD --allow runs/wp26/allow.txt` CLEAN (6 files, all in the plan's list).
* Acceptance reruns (hrun as `wp26-v`): `test_hollow_chores.py` rc=0 (50 ok); `test_hollow_ufo_client.py` rc=0 (61 ok);
  `test_hollow_people.py` rc=0 with its browser half (122 ok, 0 failures; below) and `--no-browser` rc=0.
* Suites that load the changed modules, all rc=0: standins 69, factory_client 59, devices 57, biomech 41, client_state 15,
  words 19, motion_client, placement, culture_clothing, labels, panel_client, hud --no-browser.
* Integration: a scratch `git merge --no-commit fp/wp25` into this branch (WP-25 adds `hub.hides`/`deckSteps`, the API
  fx.js uses): chores, ufo_client, decks, factory_client, standins all rc=0; then aborted and removed.
* Mutations (scratch copy outside the repo): skirt floor clamp off -> the hem check fails (car seat); called stride x0.7
  off -> the called-gait check fails; the caste's hunch not counted -> the reach check fails; the hidden-deck rule off
  -> the hidden-deck check fails. Restored: all green. The tests have teeth for those rules.
* Reach (P4, 2376 cases): within 0.35 m for the reaching styles at fwd <= 0.75 m, heights 0.5-1.7 m, except the
  squat (`low`) at high points and points out of the arm's span - consistent with the claim at the suite's points.
* The skirt (P3: 12 built-in holds x 24 modes x long skirt/gown x 3 heights, base vs branch): no hem raised above the
  knees anywhere; the echo, loom and memory gowns that hung 13 cm below the soles' plane on the base now rest on it; the
  car seat fixed (builder's 14-52 mm). WP-19's diff adopted and bettered (roll term, no per-frame closure).
* Called walk: stride x0.7 (cadence up for the same pace), arms close (|shZ| 0.03), head bowed 0.25, lids 0.6 unless the
  server sends `lids`, chest breathing kept, no fidgets; captives only via `called`.
* fx/audio: every 8.2/3.5 factory kind sounded once, none draws a flash (overload: sparks and smoke), deck rule -9 dB a
  boundary, junk fields never throw; the 20 helpers of 8.3 match their recipes; `hollowShriek` and `hollowWhine` have one
  formant (no vowel), no human voice; the primitives' new guards keep valid calls unchanged (all existing callers pass
  numbers); capsule stations found by string id (server ids are strings).
* Content: every added line scanned against the three rule lists, caul/womb, strip, the wetness list and an extra list
  (breast, crotch, egg, hatch, sac, pod, spread, kneel ...): only code names (`sex:` in test apps, `seed`, `.strip()`,
  "damped", "nothing is wet", "no spread"). The builder's sheets read: aliens only, legs together; the called rows and
  the car seat (clothed, knees together, the gown on the floor).
* WP-27's people gallery (fp/wp27) reads `CHORE_STYLES`, `CHORE_JOBS`, `jobStyle`, `jobProp`: the exports match.

## Findings

### 1. BOUNDARY - with no service row, a unit's hand or tool lands on the held woman's chest or abdomen

`web/js/hollow/chores.js` (chorePose sends the hands, or a long tool's tip, to whatever point it is given) with
`web/js/hollow/index.js:234` (serviceTarget's fallback: the device's middle, `dev.mid` = `KIND.at`) and
`web/js/person.js:777-790` (`_tendTarget`: no device record -> 0.5 m above the anchor cell).

No registered kind carries a `service` table (the suite's section E: 0 kinds, 0 rows), and no package is to give the 14
v1 kinds one; integration N-10/G-2 send `tend` for the action names `put`, `take`, `inspect` at every device and for
the v1 chores (`restart`, `crack`, `collect`). For a holding kind the middle is on the occupant: frame `at` [0, 1.3, 0]
over her standing seat [0, 0.0625, 0]; cocoon [0, 1.0, 0]; echo [0, 1.0, 0] over the seated echo; nexus [0, 0.8, 0].
Probe P1 (`verify/p1_fallback_torso.mjs`, output `out/wp26-v/p1.json`): real HumanModels, the real
`Hollow.prototype.serviceTarget`, a Keeper or Wright 0.9 m in front of the device facing it, the occupant posed by her
hold, distance from the right hand (or tool tip) to her torso's centre line (hips - chest - neck joints):

| device, 1.67 m woman | job (style) | hand/tip to her torso axis | at |
|---|---|---|---|
| frame | put / take (guide) | 0.042 / 0.036 m | y 1.29 m: her chest (chest joint 1.00, neck ~1.4) |
| frame | inspect (probe, wand tip) | 0.002 m | inside her chest at 1.30 m |
| frame | restart (tap) | 0.041 m | her chest |
| cocoon | put / take (guide) | 0.027 / 0.028 m | y 1.0 m: lower chest / abdomen (abdomen for 1.85 m) |
| cocoon | inspect / crack (wand / scraper strokes) | 0.001 / 0.018 m | abdomen |
| echo (seated) | put / crack | 0.026 / 0.015 m | her chest |
| nexus | inspect / put | 0.002 / 0.077 m | abdomen |

46 of the 135 cases put the hand or tip within 6 cm of her torso's centre line. The builder's code comment
(chores.js:28), report and doc delta state "No hand is ever sent to a captive's torso ... never to a torso"; that holds
only where a row names a forearm or shoulder point. CLIENT 7.2 (`guide`: never her torso), CLIENT 0.2 #1 (never the
chest front, pelvis), decisions boundaries 1 and 4 (intimate parts never touched). Latent until WP-23 sends `tend`, then
seen on every v1 frame, cocoon and echo in every hive.

Fix: never aim a hand or tool at a device's middle (or an anchor cell) that no row names: a fallback target gets the
generic in-front work at arm's length that never passes the device's near face, and the captive-facing job styles
(`guide` for put/take/round/keep/meet/wake/tonic; `probe`, `scrape` on a holding kind) become `watch` (or a point
outside the occupant) unless a row names the point. Mark the fallback explicitly (serviceTarget `o.row = false`:
index.js is WP-19's file - route through the coordinator) rather than guessing from `style 'tend'`. Route to the
coordinator: CLIENT 7.3's "the 14" rows (frame restart -> the gland's port, cocoon crack -> the shell's outer face, loom
collect -> the tray, skinvat skin -> the vat, dynamo unjam -> the stator) and a safe `service._` for every holding kind
(devices.js). Add a test: for each holding kind with an occupant posed by her hold, put/take/inspect/restart/crack/collect
never bring a hand or tool tip within ~0.15 m of her chest or pelvis. Correct the comment and the doc delta's sentence.

### 2. BUG - the lift chore builds its prop anew every 3 s cycle (steady-state allocation; the crate's glow blinks)

`web/js/person.js:1431-1434` with `web/js/hollow/chores.js:277` (`H.show = k > 0.3 && k < 0.95`): each cycle
`setHeld(null)`/`setHeld(k)` (makeItemMesh: a Group, a MeshLambertMaterial, 3 meshes, 3 geometries; setHeld disposes only
the geometries) or `setTool(null)`/`setTool('crate')` (a Group, 2 meshes, a shadedMaterial and a glowMaterial). Probe P2
(`verify/p2_prop_churn.mjs`, `out/wp26-v/p2.json`), one Drone over 600 frames (20 s) of steady work: `collect` with a row
item (haem_flask) 7 Groups, 7 materials, 21 geometries; `goods` (crate) 7 Groups, 14 materials; a held wand 0. CLIENT 0.2
#3 (no `new` of a THREE object in a per-frame path, never in steady state; 11.1 #4 counts 0 over 600 frames with people
moving) and 7.1 ("small meshes built once per name ... attached to the right grip"). `collect` is the most common
chore (WP-15's collect/haul/sort). The crate's additive seam (0.37 x 0.28 m, opacity 0.9) also appears and vanishes in
one frame every cycle, a step of 0.9 against the light rule's 0.2 a frame. The suite's allocation check measures
chorePose alone. Fix: build the chore's prop once when the chore's prop changes and toggle `visible` with `show` (or keep
the thing shown for the whole chore), fade a tool's glow in and out (<= 0.2 a frame), cache the tool materials on the
model; add a construction count over person.update with a lifting unit to the suite.

### 3. MINOR - the landmarks ignore the Lung's `ease` and the Heart's handover

`web/js/hollow/fx.js:668-682` reads only `bpm`, `stop`, `fl` and `ph`, `per`, `still`. CLIENT 6.12: `ease` makes the
breath's period x1.3; 6.20: during `ho` the heart idles on its own slow beat (40 bpm). What is heard then disagrees with
the device drawn (once D1 draws it). Fix: `bpm = hs.ho ? 40 : bpm`; `per *= us.ease ? 1.3 : 1`; extend the landmark test.

### 4. MINOR - the skirt floor clamp runs in the Hush Cradle's sideways frame

`web/js/person.js:1362` skips the clamp only for `c.lie > 0.5`; the cradle lies her on her side through the group turn
(holdGroupMath rz 1.45; `holdLying` true) with `cur.lie` 0, so the "floor" is sideways: P3 shows a gown's back reach
moving from z 0.32 to 0.58 m (past the bed's back edge, BED_Z 0.40) and its front from -0.41 to -0.67 m; no other hold
moved outward. Fix: skip the clamp when `holdLying(hold)` or the hold's group turn exceeds ~0.5 rad; add the cradle to
the hem test.

### 5. MINOR - an unreachable target makes the unit bow ~50 degrees into the void

`chorePose`'s tilt search always takes the nearest tilt (up to 1.25 rad) toward the point. P5
(`verify/p5_far_target.mjs`): a point 1.8-3.5 m ahead at 1 m: torso 0.86-0.88 rad from upright, hands 0.85-2.0 m short.
A big kind's middle (the fallback) or a unit not yet at its place reads as broken. Fix: past ~0.4 m beyond reach keep the
style's stance (no tilt) and work at arm's length toward the point (or `watch`).

### 6. MINOR - two owners of "at most two landmark graphs"

devices.js already keeps two landmark slots for kinds whose `KIND.sound.landmark` is set (devices.js:63, :3432); fx.js
adds its own Heart and Lung graphs. CLIENT 8.5 marks `inmost` "(landmark)" and `lung` "18 (+ landmark)", so a D1 package
that follows it beats twice and runs up to four landmark graphs; nothing guards or tests the combination (the suite counts
fx.js's graphs only; the warning is only in the report's residue). Fix: fx.js yields to (or devices.js skips) a kind that
declares `sound.landmark` (`hub.kindDef`), and the test counts both.

### 7. MINOR - the residue tells device packages to read `f.tend[i].model.chore`

devices.js passes `f.tend` as one entity (`_tendOf` returns `l[0]`, devices.js:2657, 2894), not an array: the kinds read
`f.tend.model.chore`, and only the first unit at a device is seen. Fix the report's residue (and say it in the doc
delta) so D1-D6 do not code against an array.

## Notes (not WP-26's to fix; for the coordinator)

* The plan gives WP-26 "the device reactions from `f.tend`" but not devices.js: the reactions and CLIENT 7.1's glow ring
  at a tended point are unowned now (builder's deviation 6); route them (devices.js / the kinds).
* Thorn `refill` at 2.4 m and ganglion `ground` at 2.6 m are out of a Wright's reach (builder's residue, confirmed by the
  shape of P4's results): the D4/D5 rows must lower them.
* `collect` with no row prop lifts nothing (cosmetic until rows give each kind its item).
* Pre-existing (not WP-26): person.js's positive `lean` tilts the torso back (`bend` is a backbend), as the builder says.

## Browser run

`hrun wp26-v browser 900 tests/test_hollow_people.py`: rc=0, 122 ok, 0 failures; in headless Chromium the person's,
glow and cloaked programs compile (log `runs/wp26-v/logs/090720_11039_test_hollow_people.log`; 980 s wall, most of it
queued on the lane and browser locks).

The `chores` sheet of WP-27's people gallery is on fp/wp27 (not merged): its API use matches chores.js; the builder's
scratch sheets were read instead (above).
