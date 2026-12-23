# WP-26 Chores, fx and sound (CLIENT, I-D) - builder report

Branch `fp/wp26` (worktree `.claude/worktrees/fp-wp26`), base `380301b` (`factory`, still its head: a fast-forward).
Restarted fresh after the owner's pause (the first builder committed nothing). Every commit signed; the worktree clean;
owncheck CLEAN (6 files).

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
