# WP-26 Chores, fx and sound - round-2 verdict on the repair

Verdict: **FAIL** (1 boundary, 3 bugs, 4 minor). Branch `fp/wp26` at `98707d5` (base `380301b`; builder's head
`6c686ba`, seven repair commits on it). Checked on a detached worktree of my own (removed at the end); nothing in the
repository was changed. `factory-next` (tested at 4bf2378, the same at 66dabc8) already carries the six files byte for byte, and every device
branch is cut from it: the next repair belongs on `fp/wp26` and is then merged there again.

The repair is real work and most of it holds: three of the seven findings are closed, the hub's own fallback is safe
(every rowless chore is watched), nothing is built per frame any more. Four findings are closed only in part, and the
repair brought two faults of its own (3 and 4 below).

## The first verdict's seven findings

| # | finding | state now |
|---|---|---|
| 1 | boundary: hand or tool in the held woman's chest | **not closed.** Settled poses and the hub's fallback are safe (135 of 135 watched, nearest 0.456 m). On the way there the arm still swings through her (finding 1 below), and the new test skips those frames |
| 2 | prop rebuilt each cycle; light steps of 0.9 | **half.** Nothing is built (0 objects in 20 s), the steady cycle steps 0.15; at a chore's end and at a change of tool the light still drops 0.9 / 0.75-0.825 in one frame (finding 2) |
| 3 | handover and eased breath ignored | closed: 40 bpm, x1.3; mutations red |
| 4 | the cradle's skirt | closed: 0.341 / 0.424 m, as on the base; nothing else moved |
| 5 | bowing into the void | **half.** Closed for points ahead, above and below (63,450 cases, no flicker); points behind the unit and far to its side are still "worked" (finding 5) |
| 6 | two owners of a landmark | never two beats now; but the hand-over leaves a silent ring at a kind's own radius (finding 6) |
| 7 | `f.tend[i]` | corrected in the report and the doc delta |

## Findings

### 1. BOUNDARY - as a chore begins, the hand and the tool still pass through the woman

All arm joints ease separately (`person.js:1385`, `k = 1 - exp(-12 dt)`), so a hand that hangs at the hip and is sent up
to a point does not go to it: it is flung out in an arc and passes well beyond the point first. The repair settled only
where the hand ends up. Every frame counted from the first, each case from a standing unit:

| case | on the way | settled |
|---|---|---|
| `guide` to a point 6 cm outside her shoulder or forearm - the one use of a hand on her the rule allows (Keeper and Drone, 0.6-1.1 m from her, 1,236 cases) | the hand crosses in front of her trunk in 351, comes within 0.15 m of her hips-chest line in 267, nearest **0.005 m** (at her hips) | 0.24 m in that same case |
| the same, only units on the point's own side that do reach it (506) | 64 cross, 57 within 0.15 m; a Drone's hand 0.011 m from the line, just under her chest | 0.50 m |
| CLIENT 7.3's own row: vigil `stalk`, `reach_up` at [0, 2.2, -0.45], wand, the glass at z -0.65 (360) | the wand goes 0.28-0.83 m **through the glass in every case**, to 0.059 m from her chest-neck line, within 0.15 m in 44 | 0.83 m |
| no device record (person.js's anchor fallback), units as the server faces them (27,830) | 57 within 0.15 m (55 `cut`, 2 `inspect` at the dynamo: 0.113 and 0.144 m), 459 within 0.3 m; a hook's tip 0.022 m | 0.254 m |
| any `reach_up` with the hook, all nine castes | the tip 0.21-0.73 m past the point, up to 6 frames at 30 a second | 0.00-0.01 m |

Seen in pictures: `out/wp26-rv2/sheets/rv2_swing.png` (rows 2 and 3: a Drone's hand comes out behind her back on its way
to her shoulder; a Wright's arm and wand go through the lantern's glass to her neck and face).

The new suite section hides it: `tests/test_hollow_chores.py:712` `if (i < 20) continue;` drops the first 20 frames of
every case without a word, while its check says "no hand nor tool tip **ever** comes within 0.3 m". With that line out and
each case begun from a standing unit the same section is red twice: 0.460 m over the device's footprint, 0.092 m and
0.080 m from her body (`inspect`, a job the first verdict names, 0.111-0.142 m over the footprint).

Reach today: at a device the hub knows, a rowless chore is watched, so little shows yet (only a chore at a device the browser
has no record of). But rows are what every device wave is about to write, and this is the path they use.

**Fix** (chores.js, person.js): move the hand's target, not only the joints. When a chore begins, or its point or tool
changes, take the hand from where it hangs up close to the unit's own body to the point's height, then straight out
along the line to the point; never more than 0.1 m past it, the tool's tip counted; the arm's joints follow that path as
solved, not eased again. The same way back at the end, while a tool is still held. A guide's point that lies beyond her
middle from where the unit stands is watched. Test: take out the 20-frame skip, begin every case from a standing unit,
and add named rows (guide to her shoulder and forearm from all round at 0.6-1.1 m; `reach_up` with a wand over a glass)
with every frame counted.

### 2. BUG - a tool's light goes out in one frame

CLIENT 0.2 #2: "Every glow strength changes by at most 0.2 a frame"; the first verdict asked "fade a tool's glow in and out". Largest one-frame change of
the drawn light, at 30 and at 60 frames a second:

| | change |
|---|---|
| wand, chore ends | -0.90 |
| crate carried, then walking on without it | -0.90 |
| wand to scraper, canister to wand | -0.75 / -0.825 |
| crate, lift ends | -0.45 |
| the steady lifting cycle (the only one the suite checks) | 0.15 |

`setTool` (`person.js:765`) takes the old tool off the hand at once, light and all (picture: row 4 of rv2_swing.png: the
wand is there in one frame and gone in the next, the arm still raised). It contradicts person.js's own comment ("its body
stays in the hand until the light is out"), the repair report and the doc delta ("eased in and out").

**Fix**: keep the outgoing tool in the hand until `_propShow` has brought its light to 0, then take it off or put the next
one in, for all four ways out (tool to none, to another tool, to an item, crate to walking). Check each in the suite.

### 3. BUG, new with the repair - a watching unit holds a crate in one lowered hand, through its own thigh

`chorePose` picks the prop (`chores.js:452`) before the fallback or the far rule turns the style into `watch`
(`:476`, `:521`), and `watch` leaves `H.show` true. So a unit that only stands and watches shows the two-handed crate all the
time, hung from the right hand: 35 of 41 points along its right thigh lie inside the box (Drone; Keeper and Wright 28-29,
thigh and trunk together), the left hand 0.35-0.44 m away from it. `collect` out of reach shows a flask nobody picked up. On the
builder's head the crate was always in both hands (0.09-0.18 m) and cut nothing. Picture:
`out/wp26-rv2/sheets/rv2_watchprops_head.png` (7 of 12 cells). It shows wherever a `goods` chore is at a device with no
row for it, and whenever a row's point is out of reach (a unit not yet at its place).

**Fix**: when the style becomes `watch`, show no lifted, poured or two-handed prop (or hold the crate before the chest in
both hands); one-hand tools may stay, lowered. Check: no crate line over the thighs or trunk, the left hand on the crate.

### 4. BUG, new with the repair - the suite goes red as soon as a holding kind gets its service table

The Dec 19 rule ends: "Every holding kind's service table names its points (D1-D6 and WP-21b for the 14 v1 kinds)." Section
K demands the opposite: `test_hollow_chores.py:1110` `Bd["named"] == 0`, and it judges named rows by the no-row rule. In
scratch copies of the head:

* `KIND.frame.service = { restart: ['tap', [0.7, 1.1, -0.75]], _: ['read', [0.7, 1.3, -0.75]] }` (points on the machine's
  outer side): rc=1, 3 checks red (54 named; footprint 0.086 m; "a guiding job ... never a hand to her" - for a `read`).
* the same with `put`/`take` guiding to a point outside her shoulder and a safe `_: ['watch', ...]`: rc=1, 5 checks red
  (also: her own shoulder's row 0.293 m from her against 0.3; and section E, the builder's, wants a `watch` row to
  "reach": CLIENT 7.3 has such a row, lexicon `listen`).

Wave 1 already meets it (inmost and galvanic `restart`, stepmill `unjam`, any `inspect`), and the device packages may edit
only their own kind's files, not this suite.

**Fix**: judge by what the target is. Unnamed: as now. Named: the hand or tip goes to the row's point, stays out of her
trunk (finding 1's test), and a guide's point lies outside her; no count of rows; `watch` left out of section E's reach.
Prove it with a kind that has a table (registered in the suite, as section F does).

### 5. MINOR - a point behind the unit, or far to its side, is still worked in the air

`chores.js:460` clamps the point (`f` to 0.12-3, `sd` to 1.5) before the far rule looks at it. Nine castes x 15 reaching
styles, named points: 0.6, 1.5 and 3 m behind: 135 of 135 worked at the unit's own belly, the hand 0.62-3.32 m from the
point while `chore.reach` says 0.01; 1.6, 3 and 8.6 m to the side: `probe` and `scrape` worked, the hand 0.81-7.86 m away.
It can happen: the server turns a unit to its device's middle, and long devices have rows metres from it (galvanic
`restart` [8.6, 1.1, -0.55], shelfward `spouts` [9.7, 0.2, 0.2]).

**Fix**: judge the far rule on the point as given; not ahead, or beyond the arm to the side: watched. Test both.

### 6. MINOR - walking to the Heart, its beat fades out and comes back

`fx.js:679` and `:692` yield all or nothing the moment the device manager sounds the kind. The manager's loudness starts
from 0 at the kind's own radius (`sound.r`, or 18), so with CLIENT 8.5's radii (inmost none, lung 18) there is a silent
ring. Real manager, real HollowFx, a listener walking in: r 18: Heart 0.687 at 21.3 m, 0 at 19.5-18.5 m, 0.111 at 15.5 m;
Lung 0.346 at 18.5 m, 0.067 at 16.5 m; r 26: Heart 0.634 at 26.6 m, 0.046 at 24.5 m. With r 90 and 60 it is smooth. The
design's rule is "grows toward the centre". The doc delta tells D1 only to declare `sound.landmark`, not with which radius.

**Fix**: while the manager sounds it, fx.js plays the remainder (its landmark gain less the manager's), or cross-fades; or
the doc delta and the hand-off say "a landmark kind declares r 90 (Heart), 60 (Lung)". Test: never quieter on the way in.

### 7. MINOR - on the display stand a floating woman's hem lies on a floor that is not there

The same cause as the first verdict's finding 4, in a state nobody measured: `person.js:1421` puts the skirt's floor under
her soles unless she lies or a device turns her, and on the NPC Display Stand she hangs in the field with nothing under
her. With the legs drawn forward the hem of a long skirt or a gown is lifted and bent back along that plane: against the
base 2 cm at a hip setting of 15 (the Rest preset), 3 at 20, 7 at 30, 14 at 45 (the slider's end), the back hem flaring as much.
She stays covered. Picture: `rv2_display_head.png` beside `rv2_display_base.png` (hip 45).

**Fix**: no floor while `s.disp` is set (`const turned = ... || !!s.disp`), and a case in the hem check.

### 8. MINOR - the suite claims things it does not check, and about one run in a hundred fails by chance

* `dispose frees ... the tools it put down too` (`:989`): with that freeing taken out of `build()` and `dispose()` the
  suite stays green (71 ok); each case makes one tool, still in the hand. `setHeld` freeing an item's material: not
  checked either.
* the footprint check allows 0.05 m and `Math.random` is not seeded, so where a unit's cycle starts differs from run to
  run. Section K on the unchanged head with 120 seeds: 34 above 0.04 m and one red (seed 73: maw, `collect`, 1.3 m,
  0.051 m); it was also red once in a mutation run that cannot move a hand.
* section K runs every seat of every built kind: 12 seats today, 94 more slots in the 33 new kinds, and it is already a
  third of the suite's time.

**Fix**: seed `Math.random` in the suite and begin every case from a standing unit; dispose a model that has put tools
down; count an item's material; sample seats of the big kinds.

Sentences of `doc_delta.md` that are not true until 1, 2 and 5 are done: "its glowing part eased in and out (at most 0.2 a
frame)"; "a lifted thing is in the hand only from the grasp to the setting down"; "a named point out of reach ... is
watched"; the testing row's "no hand nor tool tip within 0.3 m of her body".

## What holds

* All 13 commits signed, attribution right (older wording, allowed); owncheck clean (6 files of the list, nothing else);
  merges cleanly with `factory` and eight open branches (wp14r3, wp16, wp21a, wp22, wp24, wp25, wp27, v1img); no `.pyc`.
* Every added line, the commit messages, the report, the doc delta and the marker diff read for content: clean. Every
  sheet read (the repair's and mine): women dressed, adult, neutral. No model name outside the attribution line.
* No test was made weaker by the repair apart from what is said above (the changed lines read one by one).
* The repair's fourteen mutations on the head: 12 red again, one equivalent (as the report says), one whose text a later
  repair commit replaced. Of mine red: guide rule, hysteresis, row mark, glow step, far rule, ease.
* `index_row_marker.diff` applies to `fp/wp26`, `factory` and `factory-next`; the suite passes with it (71 ok).
* The 18 anchors of the doc delta are each found once at the base, on `factory` and on `factory-next`.
* Declined points: index.js not edited (right: WP-19's file, routed); watched instead of worked without a near face
  (right, safer than asked); fx.js reads the manager's list with a tripwire in the suite (fair).

## Suites (hrun as `wp26-rv2`)

| suite | result |
|---|---|
| test_hollow_chores.py (light) | rc=0 in 3 of 3 runs, 71 ok; also on the preview merge `factory-next` 4bf2378: rc=0, 71 ok |
| test_hollow_ufo_client.py (light) | rc=0, 61 ok; on the preview merge rc=0, 61 ok |
| test_hollow_people.py | with its browser half rc=0, 122 ok; `--no-browser` rc=0, 120 ok |
| test_hollow_factory_client.py | light lane under load: 1 red (the timing check, 0.05 ms a device); rerun once `timed`: rc=0, 59 ok |
| standins, devices, biomech, client_state, words, motion_client, labels, panel_client, hud `--no-browser` | rc=0: 69, 57, 41, 15, 19, 27, 17, 122, 29 ok |
| test_placement.py (light) / test_culture_clothing.py (heavy) | rc=0, 53 ok / rc=0, 67 ok |
| the suite with `index_row_marker.diff` | rc=0, 71 ok |
| section K without its 20-frame skip / the same from a standing unit | 2 red / 2 red (finding 1) |
| section K, 120 seeds of `Math.random` | 1 red, 119 green (finding 8) |
| the suite with a service table on the frame, two versions | rc=1, 3 red / rc=1, 5 red (finding 4) |

## Notes (nothing to change in this package)

* Nobody owns two hand-offs: the index.js marker, and the `service` rows of the 14 v1 kinds (WP-21b's list has no browser
  file, the brief of `clip` does not name rows). Until both are taken every v1 chore stays watched.
* A guiding unit leans its own head into hers when it stands 0.9 m from her or nearer (Keeper: 8 of 27 points of its head
  inside hers at 0.9 m, a corner at 1.0 m, clear from 1.1 m). Worth keeping off in the same pass as finding 1; device
  packages should stand their units 1.1 m from her or more.
* A few named points at the edge of the arm's reach are found or lost by the solver's cold start (7 lost, 6 gained of
  2,376): the same with the builder's code.
* A unit watching from 0.45-0.8 m may hang its lowered wand 0.05-0.07 m from her axis.
* The comment "where a woman held in a v1 kind sits" is not true of the dynamo's outer seats (0.9 m to each side).
* The Lung's default period is 9 s where CLIENT says 10; the glow ring at a tended point (7.1) is still nobody's; thorn
  `refill` (2.4 m) and ganglion `ground` (2.6 m) are above a Wright's reach.

## Files

Probes `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26-rv2/probes/` (r1-r16, harness, mutations), outputs
`/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp26-rv2/`, pictures in its `sheets/`, logs
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26-rv2/logs/`.
