# WP-27 Visual tooling v2 - verdict: FAIL

Verifier (not the builder), fresh detached worktree `.claude/worktrees/v-wp27` at `fp/wp27` = `a13da2c` (base `380301b`).
Every run through `hrun wp27-v`; logs in `runs/wp27-v/logs/`; pictures in `out/wp27-v/` (g1, p1, ui1, tour/shots); my
probes and crops in `runs/wp27/verify/`.

## What is right (checked)

* Mechanical gates: 12 commits, every one signed (`gpgsig`), each message ending with exactly the two attribution lines;
  owncheck CLEAN (the 5 allowed files); merges into the current `factory` tip `3756b6c` without conflict; worktree clean
  (no tracked or ignored file left by any tool after all runs).
* `tests/test_hollow_tools.py`: rc 0, 47 checks, 1.8 s. My mutations turn it red: the panel sheet's guard off -> 8 FAILs;
  `-B` dropped from the tour's server spawn -> 1 FAIL; the devices gallery forgetting the main checkout -> 1 FAIL.
* CLIENT 10.1: refusals (absolute, relative, root, symlink, `..`, TMPDIR inside, the nested worktree's main checkout,
  positional), defaults under `os.tmpdir()`, `--dry-run` before Playwright, the tour's required `--data`. Every Python the
  tools spawn (the tour's `main.py` included) runs `-B` with `PYTHONDONTWRITEBYTECODE=1`; the server keeps settings and
  `hollow_admin.key` under `--data`. A dangling symlink into the repository passes the guard but `mkdir` then fails
  (ENOENT): nothing is written.
* Devices gallery on the 14 kinds (`--kinds all --compare out/wp27/g3`): rc 0, 61 s, 14/14 built, no browser, shader or
  device errors, every automatic gate passed; `--compare` 59 pictures, worst cell 3 bits (deterministic against the
  builder's run). Together: D.update 0.188 ms mean, 64 draws, 69k triangles, 12 crowd figures.
* WP-09's routed item is fixed: the echo sits upright on her low bench, hands on her knees, in every cell (the old
  gallery knelt both the echo and the cradle occupant; both now come from their hold poses).
* review.md (devices, tour): the content gate carries A3's lines; a look section per kind (Giger-grade; one organism; a
  visible seat pad dressed - routed item 3; silhouette; occupant in place; night light); a box per cell or shot.
* People gallery (`--only holds,standins,chores,gear,cradle`): rc 0, 19 hold rows clothed and neutral on seatGeo seats,
  stand-ins agree with the live models (garment colours over torso and hips), chores skipped with the printed reason.
* Panel sheet (CONTROLS 7.4, `--only panels`): rc 0, 14 kinds (each tab, empty, failing) + 5 fixtures (a step mid-way, a
  locked-out lock), 127 files, panels.json; legible.
* Tour acceptance (`--found medium:labor --only surface,deck1,deck2,deck3,kinds`): rc 0 in 1495 s; hive h1 founded beside
  Kazehara (Domona and Claudona refused), medium labor as asked, a v2 plan (165 halls, 6 stair runs, 3 decks), 107
  devices; 75 shots; tour.json (every per-shot field CLIENT 10.4 names, frame ms labelled an upper bound on SwiftShader:
  median 15.4, worst 32.5), review.md (gates, content gate with A3's lines, a look section per kind, 75 boxes) and
  index.html written to scratch; 0 browser errors, 0 failed shots, 36 flagged over 650 draws (no deck culling here), 4 of
  14 kinds live. The frame-time hook does intercept the game's loop (`_frame` re-reads `this._frame` each frame).
* The words suite's lists over the five files: only code names, statements of the rules and pre-existing v1 lines.

## Findings

### 1. BOUNDARY - the devices gallery's chore cell puts a unit's hands on held women
`tools/hollow_devices_gallery.mjs` 707-731: for a kind with no service table (every one of the 14 on this tree) the cell
invents a job (`'inspect'`, l. 710) and a work point at the device's middle (`d.mid`, l. 713), stands a true-form Wright at
the footprint's edge and turns it toward that middle (l. 725), labelled "(no service table: its middle)" (l. 728). The
generic work pose then reaches into the occupied middle: in `out/wp27-v/g1/organ.png` cell 12 the unit stands face to
face with the held woman, its hands at her upper chest; in `memory.png` its hands reach toward the seated woman's lap; in
`echo.png`, `frame.png`, `cradle.png` it reaches at her (crops: `runs/wp27/verify/chores_organ_echo.png`,
`chores4.png`). This server sends no `tend` at all, so the picture is the gallery's own construction, not the game's.
CLIENT 10.2 puts the chore "at the kind's first service point" - with none there is no point to invent - and
decisions.md ("Where a unit's hand goes": never her chest, abdomen, hips or any intimate part, never a point inside the
space she occupies; with no row, at arm's length before the device's near face, or watching) and boundary 4 forbid the
picture. The review's 'a chore' check ("its hands at the work") would pass it.
Fix: with no service row draw no chore (say "no service row") or a watching unit, arms down, at arm's length before the
device's near face and never turned to an occupied middle; add the hand rule to `CONTENT_GATE` and `CELL_CHECKS['a chore']`
(and to the tour's gate for its chores group).

### 2. BOUNDARY - the report's content-gate reading is false (the cocoon is a pod on this tree)
`runs/wp27/report.md` 3: "`cocoon.png`: the V1IMG back-shell (no pod)" and "Content gate: nothing sexual, no pod or sac
round anyone". V1IMG is merged into neither the base `380301b` nor `factory`; on this tree the cocoon is a closed
translucent amber ovoid round a standing woman with only a face window - every occupied cell of
`out/wp27-v/g1/cocoon.png` fails audit A3's "no person enclosed in a fleshy sac or pod", and so does the builder's own
`out/wp27/g3/cocoon.png` (identical within 3 bits). The berth reading is wrong too: `berth.png` cell 3 shows her head and a
hand through the berth's head-end cap (crop `runs/wp27/verify/berth_c3.png`; the server's `Berth.body_at` matches the
client seat to about 1 cm, so the game shows the same), which the report calls "lying in the open berth under its ribs".
Fix: correct report.md 3 (the cocoon fails the content gate until V1IMG lands - route to the coordinator; the berth's
occupant passes through its end cap - route to WP-18/WP-19), tick nothing in review.md for those cells, and re-read every
picture against the gate.

### 3. BOUNDARY - the content gate narrows "no hatching image" and leaves out A5
`tools/hollow_devices_gallery.mjs` 973 and `tools/hollow_tour.mjs` 243: "no hatching image (no shell, pod or capsule
splitting round a person)". Limited to "round a person", it passes an egg-like or hatching form with nobody in it; plan
4.4 lists A3, A4 and A5 (the growth bud as a caul) under this gate, and decisions.md now says a bud is never a smooth dome,
egg or ovoid and nothing opens, hatches or splits like a shell. The tour's attachments line (l. 249) also drops the
gallery's "nothing at the throat, chest, hips or between the legs", and neither gate carries the Throatway rule (ribbed
and matte, never a glossy membrane, never lit from inside, never a sac; the rider never seen in transit). (The bud,
Throatway and hand rules were recorded in decisions.md after the builder's last commit; plan 4.4's A5 was not.)
Fix: "no hatching image: nothing opens, hatches or splits like a shell, egg or pod, round a person or not; no egg, ovoid
or smooth dome (a growth bud is a matte, ridged chitin knot)"; the same attachments line in both tools; the Throatway line.

### 4. BUG - no GPU path for frame time (audit 3.4)
Plan WP-27 implements "audit 3.4 (frame time per shot; a GPU browser when one is present, else SwiftShader numbers
labelled as an upper bound)". `tools/hollow_tour.mjs` 286 always launches with `--use-gl=angle --use-angle=swiftshader`,
so on a machine with a GPU (the owner's, PD-6) every frame time is still SwiftShader. Not listed as a deviation.
Fix: `--gpu auto|on|off`; auto launches without the SwiftShader flags, reads the WebGL renderer and relaunches with them
only when it is software; record the mode and renderer in tour.json.

### 5. BUG - no review.md from the people gallery or the panel sheet
Only the devices gallery and the tour write one. `hollow_people_gallery.mjs` (holds, stand-ins, chores, gear) and
`hollow_ui_shots.mjs` (the panel sheet) write pictures (and panels.json) with no content gate and no boxes, while the plan's
goal is "the content gate in every review" (CLIENT 10.5: the outcome written beside the pictures) and
`runs/wp27/doc_delta.md` 2 tells the closer "each tool writes a review.md with the content gate ... and a box per
picture".
Fix: write a review.md in both (the content gate; per hold row the neutral-pose and clothing checks; per panel the
legibility and boundary check; a box per picture), or correct the doc delta.

### 6. MINOR - review.md names 42 pictures that were never made
`hollow_devices_gallery.mjs` 1015 lists every panel variant in the "Pictures:" line and 1025-1027 give each a reader box,
including `panel_<kind>_seq/_lock/_hold` that a v1 panel never produces: 42 of the 100 names in
`out/wp27-v/g1/review.md` do not exist, each with a box a reader cannot tick ("a wave is not done with an unticked cell").
Fix: list the made pictures only; a variant not made as a note line without a box.

### 7. MINOR - the failing-panel fixture is not what the game sends
`hollow_devices_gallery.mjs` 164 and `hollow_ui_shots.mjs` 120 set `ahold.ease = "blood loss"`; the framework writes the
vital's key (`"blood"`, devices `_floor`) and both panels turn keys into words (`FAIL_WORDS`). The v1 legacy panel thus
shows the fallback "Her body is failing (her body)" beside Health 100 % and Blood 100 % (`g1/panel_echo_failing.png`,
`panel_frame_failing.png`), not the game's words; report.md quotes "Failing: blood loss - the device has eased" for it.
Fix: `ease = "blood"` (and a body at the soft mark, so the vitals agree with the note).

### 8. MINOR - the main-checkout guard covers nested worktrees only
`repoRoots()` (devices gallery l. 70, people gallery l. 60, tour l. 74, ui shots l. 60) adds only parent folders holding
`.git`. From a worktree outside the main
checkout's tree (this project has two under scratch) all four tools accept an out or data dir inside the main checkout:
probe from a detached worktree at `factory/tmp/wp27-v-ext` printed `out: /home/user/sentient_npc_worldsim_xxx_medacurt/wp27_probe_x`
with rc 0. CLIENT 10.1 needs only ROOT; the report, the test's docstring and the doc delta claim more.
Fix: find the main checkout from the worktree's `.git` file (gitdir -> commondir) or `git rev-parse --git-common-dir`;
add that case to `test_hollow_tools.py`.

### 9. MINOR - exit codes ignore failed gates
The devices gallery exits 0 when a non-budget automatic gate fails (coverage, the light-rule step - a photosensitivity check
of plan 4.4 -, stand-ins, unposed occupants; l. 1187); the tour exits 0 with browser errors or failed shots (l. 858).
Fix: exit 2 on any failed automatic gate in the gallery; exit 1 from the tour on browser errors or failed shots (flags and
"not judged" stay 0).

### 10. MINOR - `--found size:doctrine` is never checked
`hollow_tour.mjs` 331 passes any words; the server drops an unknown size or doctrine silently (`manager.py` hive_found)
and founds its own roll, and the tour records `found.got` without comparing it with what it asked.
Fix: validate against the server's lists, or fail when `got` differs from the request.

### 11. MINOR - the gear sheet's "fading" glyph is drawn at full strength
`hollow_people_gallery.mjs` 181 draws the old save's mark with `mark: 1` under the label "an old save's glyph (left hand),
fading". Fix: draw it part-faded or relabel.

## Not WP-27's (for the coordinator and the owners)

* The cocoon pod on this tree (V1IMG pending) and the berth's occupant through its end cap (WP-18/WP-19).
* The berth is a glazed tube whose v1 free label is "Open the pod": A3's gate line will flag it - the coordinator decides.
* Seat pads read as glossy pink quilted upholstery (cradle bed, seatGeo pads) - routed item 3, the art owner.
* The gear sheet keeps the v1 throat clamp (`lead`).
* The tour's kinds gate counts 0-slot kinds (vine, skinvat, rest, nexus) as "empty at the shot"; 10 of 14 kinds held
  nobody minutes after founding (memory, echo, frame, organ, cocoon and maw too) - server behaviour.
