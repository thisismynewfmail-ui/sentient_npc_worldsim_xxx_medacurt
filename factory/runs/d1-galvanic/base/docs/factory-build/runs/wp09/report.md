# WP-09 v1 boundary fixes, client (CLIENT, I-B) - builder's report

Branch `fp/wp09` (worktree `.claude/worktrees/fp-wp09`), base `factory` e814499. Resumed from the first builder's WIP
59eeaa7 (its `poses.js` comments, `HEAD.echo`, `ECHO_SEAT` and a `SHUT` table - the echo case itself was not written):
kept, finished and corrected (the bench instead of a stool, `SHUT` widened to every open-mouthed face of face.js).

## What was done (plan WP-09; audit A1/E1, A2, D4; decisions: the Echo seated, the Maw's band, the Memory Loom's filaments)

* `web/js/hollow/poses.js` (the echo case only, and its helpers): she sits upright on a low bone bench `ECHO_SEAT` =
  0.2 m over her soles (exported for devices.js). Her place stays the server's (`Kind.body_at`: upright on the anchor's
  carpet, unchanged), so the pose raises the hips onto the bench and `seatLow` solves her legs for her own length: the
  shins 0.12 rad forward of upright, the thighs about level (1.21..1.93 rad clamp), the soles on the floor. In this
  game's body proportions (legs 12 of 32 skin pixels) a 0.2 m seat is a normal chair: thighs level, knees 0.28-0.36 m
  up. Hands in her lap (shoulders 0.42 forward, turned in 0.3, elbows 0.78), head about level (`HEAD.echo` 0.5 of the
  mode's head, no look target). A struggle clenches the hands in turn; sag slumps her a little forward and bows the head.
  The mouth moves only when she speaks (the mode's `talk`: speak, plead, call, talk, count); her face is never held open
  - `shutFace` shows an open-mouthed expression by its closed-mouthed neighbour (surprised->curious, scared->worried,
  humming->uneasy, crying->sad, happy/playful->content), so the old `['surprised', 0.7]` on 'speak' and the hum's open
  mouth are gone. Never kneeling (the header says so).
* `web/js/hollow/devices.js`:
  * Echo Cistern: the ribbed probe at her throat is gone. A low bone bench (a slab 0.54 x 0.3 m, its top at
    `ECHO_FLOOR + ECHO_SEAT`, ribbed underneath, four knuckled legs splayed to the carpet, stretchers) stands under her -
    this is the "stand-in seat" of the plan: the furniture the server does not model, drawn under the server's place for
    her. A resonator plate (a shallow oval of chitin in a rim, a faint membrane glow on its outer face, sized for her
    head) on a jointed two-bone arm from the bell's crown rests at the side of her jaw: in her head's own frame at
    (4.4, 1.25, -1.9) skin px - outside the right side of the head, at the jaw line, 0.26 m from her mouth and 0.25 m
    from her throat. 11 x 15 cm (enlarged after the first picture read: at 8 x 11 cm it was a speck under the tinted
    glass). Its glow follows the voice ring (`on`), drawn under the bell's glass.
  * Sorting Maw: the fourteen sinew feelers that hung from the middle rib and swept toward the passage when `busy` are
    gone. A tray of black chitin on a knuckled bone stalk stands at her right, a hand's reach away (`MAW_TRAY`), lit pale
    while the arch works ("what it took from her pockets"); the scan light and the throat stay. The band round her left
    wrist is her own gear (the snapshot's `band`, WP-08), not the arch's: nothing of the Maw reaches for her.
  * Memory Loom: the halo's sockets are the roots of the contact filaments resting on her hair (tether.js draws the
    filaments; nothing pierces her). Found while measuring (see below): the two inner fingers of the bone hand that cups
    the chair's back ran through the back of her reclined head (1.5-1.8 px deep, 40-70 vertices, for women of 1.50 and
    1.67 m) - now they end behind her head (the outer two curl forward beside it), and the stalk rises a few centimetres
    further back.
* `web/js/hollow/devpanel.js`: `DESC` for echo (a bell of dark glass over a low bone seat, the resonator plate resting
  at the side of her jaw), maw (her pockets into its tray, a pale light scans her, a band of black chitin closes round
  her left wrist - the hive's tally of her; no "strip", no burn, no mark) and memory (fine contact filaments resting on
  her hair; no needles), as WP-08's `describe` strings word them. `KIND_WORDS`: what she is doing in those three kinds,
  in the server's words (`captive_mind.WORDS` as WP-08 writes them), ahead of `MODE_WORDS` when her mode changes while
  the panel is open; `MODE_WORDS` gains `rage`. The Maw's state line names its phases: "at work: search, scan, band".
* `tests/test_hollow_people.py`: see "Acceptance" - the echo's checks rewritten (seated, never kneeling), G9 for the
  echo, and a device run that measures the three models round a posed woman.

No nosebleed is drawn anywhere in the client (grep: no `hollow_bleed`, no nose or blood effect in `web/js`).

## Commits (fp/wp09, all signed, each ending with the attribution lines)

| sha | subject |
|---|---|
| 59eeaa7 | WIP: the builder's uncommitted work when the container restarted (the first builder's, kept) |
| 1689f2c | poses.js: the Echo Cistern seats her upright on a low bone bench (audit A1/E1) |
| 8d989ff | devices.js: the echo's bench and resonator plate, the Maw without feelers, the Memory Loom's filaments |
| 7073299 | devpanel.js: the panel's words for the echo, the Maw and the Memory Loom (audit A1, A2, D4) |
| f1439dd | devices.js: the Memory Loom's bone hand no longer reaches into her head; the Maw's tray set back |
| 92d6346 | test_hollow_people.py: the echo seated, in the G9 envelope; the three devices round a posed woman |
| b914266 | test_hollow_people.py: the echo's face judged as person.js shows it |
| 27dec5c | devices.js: the echo's plate glow drawn under the bell's glass, as its voice ring |
| 63b7315 | devices.js: the echo's resonator plate made larger, so it reads at a glance |
| 86aae75 | test_hollow_people.py: the device checks take the worst of twelve moments |

`owncheck.py --base factory --head fp/wp09 --allow runs/wp09/allow.txt`: CLEAN (4 files: poses.js, devices.js,
devpanel.js, tests/test_hollow_people.py). No `.pyc` touched; worktree clean; `git merge-tree factory HEAD` clean.

## Acceptance (every run through `hrun`, from the worktree root; logs in `runs/wp09/logs/`)

| command | result | log |
|---|---|---|
| `hrun wp09 browser 900 tests/test_hollow_people.py` (with the Chromium part) | rc 0, 94 ok, 0 FAIL (158 s with the lock wait; the suite itself 2 s) | `003238_21496_test_hollow_people.log` |
| `hrun wp09 light 300 tests/test_hollow_people.py --no-browser` | rc 0, 92 ok, 0 FAIL | `003146_20680_test_hollow_people.log` (+ three repeat runs `003117`, `003118`, `003120`, all 92 ok / 0 FAIL) |
| `hrun wp09 light 300 tests/test_hollow_devices.py` | rc 0, 57 ok, ALL OK | `003021_20029_test_hollow_devices.log` |
| `hrun wp09 light 300 tests/test_hollow_words.py` | rc 0, 19 ok; notes: 4 [pending] lines of other packages; the devpanel.js [pending] entry now stale (fixed here; the closer removes it) | `003023_20115_test_hollow_words.log` |
| `hrun wp09 light 300 tests/test_hollow_ufo_client.py` | rc 0, all passed (loads person.js/poses.js) | `003027_20157_test_hollow_ufo_client.log` |
| `hrun wp09 light 300 tests/test_hud.py --no-browser` | rc 0, 0 failures | `003028_20186_test_hud.log` |

The numbers (`003146_20680` / `003238_21496`):
* echo, 1.67 m woman, 'speak': thighs 1.59 rad (level), soles 0.000 m off the floor, knees 0.31 m up, hips 5.8 px (12.0
  standing), thighs' undersides 0.197 m over her soles on a 0.20 m bench; head pitch -0.07; mouths talk1/talk2/wavy.
  Silent and afraid: 'wavy'; crying: 'frown'; surprised on a hum: 'small' - never 'o', 'cry' or 'grin'.
  1.50 m woman: thighs 1.50, knees 0.28 m, undersides 0.202 m; 1.92 m woman: thighs 1.69, knees 0.36 m, undersides 0.191 m.
* G9 (CLIENT 5.5) on holdPose: 3456 poses (36 modes - the 32 and rage, zzz, __proto__, constructor - x sg, sa in {0,1} x 8
  moments x 1.50/1.67/1.92 m), none outside the envelope; soles within 0.000 m, knees >= 0.28 m, thighs within 0.12 rad
  of level; headX -0.15..0.45 (never tipped back); talk exactly in the talking modes; 2592 faces over face.js's 22
  expressions (6 open-mouthed: happy, surprised, scared, crying, playful, humming) - none open; the figure never turned.
* devices.js round posed women (the worst of 12 moments): the plate at (4.40, 1.25, -1.90) px in her head's frame, 0.26 m
  from her mouth, 0.25 m from her throat, nothing of the cistern inside her head; the bench's top 0.262 m over the floor,
  her thighs' undersides 0.260 m, soles on the carpet; the Maw's nearest solid part (the tray's rim) 0.36 m from the axis
  of her forearm (threshold 0.3 m; 3871 vertices); the Memory Loom: 0 vertices more than 0.6 px inside the head of a 1.67
  m woman (the deepest a 0.29-0.39 px graze of the halo ring at a box head's top corners) or a 1.50 m one (0.00 px).

Mutation proofs (scratch copies of `web/` and the suite under `out/wp09/mutants/<name>`, built by
`out/wp09/tools/make_mutants.py`; each run through hrun; logs `003155..003205`):

| mutant | what is put back / broken | FAILs |
|---|---|---|
| kneel | the old echo case (kneeling, head raised, 'surprised' open mouth) | 8 (seated x3 heights, head, closed mouth, G9 seated, G9 head, G9 face) |
| face | `shutFace` removed | 2 (closed mouth, G9 face: happy, surprised, scared, ...) |
| feelers | the old Maw with its 14 feelers | 0 - the old client feelers never came within 0.63 m of her: they swept the passage, they never touched her; the check is "no feeler on her body" and the new model has none at all |
| feelers_long | the old feelers aimed at her chest | 1 (the Maw within 0.01 m of her) |
| fingers | the old Memory Loom hand | 2 (48 and 39 vertices 1.5-1.7 px inside the heads of the 1.67 and 1.50 m women) |
| throat | the plate where the probe was (at the throat) | 2 (not at the jaw side; 0.10 m from her mouth, 0.07 m from her throat) |
| bench | the bench at a chair's height (0.46 m) | 1 (bench 0.522 m, her thighs at 0.260 m) |

## The pictures (read with the Read tool)

Rendered under the browser lock, one at a time, 512 x 384 cells:
* `hrun wp09 browser 1500 node tools/hollow_devices_gallery.mjs --kinds echo,maw,memory --port 8871 --out
  out/wp09/gallery_stock` (rc 0, no browser errors; `001151_10452_node.log`) - the stock tool.
* `HOLLOW_ROOT=<worktree> hrun wp09 browser 1500 node out/wp09/tools/devices_gallery_faithful.mjs --kinds
  echo,maw,memory --port 8872 --out out/wp09/gallery_faithful`, and `--kinds echo ... --out out/wp09/gallery_faithful2`
  after the plate was enlarged (rc 0, 77 s; `002559_18028_node.log`) - a scratch copy of the tool with four lines changed
  (ROOT from the environment; the occupants posed through poses.js by passing the snapshot's `hold`, as the game does,
  with a per-kind mode - echo 'speak', maw 'terror', memory 'relive'; a 640 x 480 page).

**Read this first, verifier:** the stock tool does not use poses.js ("the device poses are poses.js's, not used here"):
it poses each occupant with a stock person.js anim, and its echo occupant is `{ anim: 'kneel' }` (person.js's farm
kneel, on one knee). So `gallery_stock/echo.png` shows a woman kneeling through the bench whatever poses.js says, and
`gallery_stock/memory.png` shows the Memory Loom's woman sitting upright (`sit`), not reclined, so its halo cuts her
head. Those are the tool's stand-ins, not the game; the game poses her with `hold` (person.js -> holdPose). The faithful
sheets are the evidence. (Owner of the fix: WP-27, `tools/hollow_devices_gallery.mjs` - pass `hold` and drop the kneel.)

What the faithful sheets show:
* `gallery_faithful2/echo.png` (and `gallery_faithful/echo.png`): she sits upright on the low bone bench under the bell
  - feet flat on the floor, knees together, forearms forward with her hands in her lap, head level; nothing kneeling.
  The jointed arm comes down from the bell's crown beside her head to the resonator plate at the side of her jaw (a
  dark oval with a faint green rim, at the jaw line, behind the cheek): not at the throat, nothing at the mouth. In the
  close look (day) her mouth is closed between the talk frames ('worried' face); the ring of light rises through the
  glass. Empty: the bench alone under the bell. No gore, nothing sexual, nothing presented.
* `gallery_faithful/maw.png`: she stands still under the arch, arms a little out; the tray of black chitin on its
  bone stalk stands at her right, apart from her; the pale scan band crosses the arch; the teeth of the front rib are
  far above and beside her. No feeler anywhere, nothing touching her.
* `gallery_faithful/memory.png`: she sits reclined in the chair, head back under the halo; the halo ring circles the
  top of her head (resting on the hair at its corners), the lens ring before her right eye; the bone hand's outer
  fingers curl forward beside her head, the inner ones stay behind it. No needles (the gallery does not load tether.js;
  in the game its hair-fine filaments run from the ring to the top of her head and end there, on the scalp). No
  nosebleed, no blood.
* `gallery_stock/maw.png` and `gallery_stock/echo.png` (empty cells) agree with the above for the devices themselves.

Crops read: `out/wp09/crops_f2_echo_close_day.png`, `crops_f2_echo_close_night.png`, `crops_f_echo_plate.png`,
`crops_f_echo_occ_day.png`, `crops_echo_empty_day.png`.

## Deviations from the plan (with reasons)

1. "a low bone stool" (plan, audit A1) is drawn as a **low bone bench** (a slab 0.54 x 0.3 m on four legs): the binding
   decisions (and errata D-2) say "a bone bench", WP-08's strings say "a low bone seat"; a bench reads as both. Its top
   is 0.2 m over her soles - low in metres, but a normal chair for this game's body (legs are 12 of 32 skin pixels):
   her thighs lie level and her feet rest on the floor at every height from 1.50 to 1.92 m.
2. Beyond the audit's list, in the Memory Loom's model (my file): the bone hand's two inner fingers ran through the back
   of her reclined head - found by the new device check, fixed (they now end behind her head).
3. Beyond "the echo in G9 + a seated check", `test_hollow_people.py` gains a device run (devices.js round posed women):
   the plate's place on her head, the bench under her, the Maw's clearance from her body, nothing of the Memory Loom in
   her head - the numbers behind the picture gate, guarded against regressions (mutation-proved above).
4. `devpanel.js` gains `KIND_WORDS` (the server's mode words for the three kinds) and the Maw's phase words in its
   state line - the plan's "`MODE_WORDS` for those kinds", done per kind because the server's words are per kind.
5. The visual proof uses a scratch copy of the gallery tool (the stock tool cannot show the pose: see "The pictures").

## Notes for the verifier and the coordinator

* The stock devices gallery shows the echo kneeling (a tool stand-in): read the faithful sheets, or re-render them with
  the command above (the scratch tool is `out/wp09/tools/devices_gallery_faithful.mjs`). WP-27 should fix the tool.
* Not WP-09's files, still to follow the decisions (for their owners):
  * `web/js/hollow/tether.js` (WP-19): the Memory Loom's threads are still named needles in its comments and names
    (`needles`, `memory-needle`, `S.needleGeo`); what it draws is the decided picture (hair-fine glass threads from the
    halo ending on top of her head); rename to filaments. The same word in `web/js/hollow/index.js`'s header (WP-19 ->
    WP-25) and in `web/js/textures.js`'s memory sigil comment "an eye under a halo of needles" (WP-10 -> WP-31; the
    sigil is abstract rays). The halo's height is fixed (1.62 m over the anchor, in devices.js and in tether.js): a
    woman of about 1.75 m or more reaches the halo ring itself (1.4 px into her head at 1.80 m) - the halo and its
    filaments should follow her head (WP-18 / WP-19); the device check covers 1.50 and 1.67 m.
  * `web/js/person.js` (WP-26): it still draws `mark: 2` as a scar (the server never sends 2 after WP-08) and does not
    draw the snapshot's new `band: 1` (the band round her left wrist, WP-08). The people suite's gear check "the hive
    mark: the glowing sigil, then the scar" exercises that person.js code; whoever changes person.js rewrites it.
  * `web/js/hollow/fx.js` (WP-26): `hollow_mark` is still "the hive mark burning into a hand" and `hollow_strip` emits
    sparks from her hands, hips and chest toward the one who touched her; WP-08's new `hollow_maw {pos, id, band,
    twitch}` is not handled (ignored).
  * `web/js/displaymenu.js` (the Display Stand's panel): decisions E2 want the panel to show the hive's clamp; WP-08
    sends `hive: {why, keys, env}` and a notice; no package lists this client file - it needs an owner.
* The words suite's `[pending]` entry for `devpanel.js` is stale now (fixed here); the closer removes it (doc_delta.md).
* G9 is written for the echo only (my scope); the helper in the suite is generic - WP-19 extends it to every kind (the
  v1 beam's arms reach shLZ -0.85, outside 5.5's -0.7: WP-19 will meet it).
* WP-08's doc delta words the same docs lines for the echo row and the three model bullets and defers to WP-09's words
  for the models; `doc_delta.md` says which to apply.
* No server file, no shared doc, no other package's file was edited. Browser runs: three gallery renders and two
  people-suite browser runs, one at a time under the browser lock.

## Repair round 1 (after the verifier's FAIL: verdict.md, 1 SHOULD + 3 NIT)

Repaired on fp/wp09 from 86aae75 (worktree `.claude/worktrees/fp-wp09`), 2026-12-18 01:23-01:45 UTC. Three new commits,
each signed (one `gpgsig`) and ending with the attribution lines:

| sha | subject |
|---|---|
| c36fdfa | devpanel.js: the echo's rage words keyed by the mode her snapshot carries, checked against the server |
| ecd39f9 | test_hollow_people.py: a look target never lifts or turns the echo's head |
| 9930923 | test_hollow_people.py: the echo's device checks over three heights and every mode, the bench in her own frame |

Every finding was confirmed before it was fixed; every fix is proved by a check that fails before and passes after.
Scratch tools: `runs/wp09/repair/probe_panel.py` (the real panel end to end), `runs/wp09/repair/mutants.py` (16 mutants
built from the worktree under `out/wp09/repair/mutants/<name>`, `sentient/` linked read-only for the server tables).

### Finding 1 (SHOULD, bug) - CONFIRMED, FIXED (c36fdfa)

* Confirmed in the code: `_doing` looks words up by the snapshot's `hold.m`; `captive_mind.SPEC["rage"][0]` is
  `'struggle'` (`_hm`), the same on fp/wp08 (6e198b6) and in the factory kspec echo row (`"hm": {"rage": "struggle"}`);
  no SPEC row and no `HM_OVER` entry shows any mode as `'rage'`, so `'echo.rage'` and `MODE_WORDS.rage` could never be
  shown. The panel opens right (the server sends `mode: 'struggle'` with `mode_words`' "raging at the bell"), but when
  her mode changes to rage while it is open it said "Struggling against the restraints".
* Confirmed end to end: `probe_panel.py` drives the real `devicePanel` (the devices suite's own page stub) for every
  pair of modes of the echo, the Maw and the Memory Loom (44 cases: open in one mode, the snapshot changes to another,
  `tick`): on 86aae75 3 cases wrong, each "-> struggle [rage]: 'Struggling against the restraints'" (log
  `012734_11767_probe_panel.log`); after the fix 0 wrong (`012751_11847_probe_panel.log`).
* Fix (root: the table was keyed by the mind's mode, the panel reads the snapshot's): `KIND_WORDS['echo.struggle'] =
  'Raging at the bell'`; `MODE_WORDS.rage` removed (no snapshot carries it). The lookup is now one exported function,
  `doingWords(dev, mode)`, which `_doing` calls - so the suite tests the very lookup the panel uses.
* Check (test_hollow_people.py, `PANEL_JS` + `panel_words_checks`): for every mode the mind has in each of the three
  kinds (`captive_mind.KIND_MODES`), `doingWords(kind, _hm(kind, mode))` equals `captive_mind.WORDS[(kind, mode)]`
  (first letter capitalised; WP-08's "filaments" for the Memory Loom's "needles", so it holds whichever of WP-08/WP-09
  merges first); and no kind keeps words under a mode its snapshot never carries there (its modes through `_hm`, plus
  `talk`, `limp`, `enter`). Mutant `panel_rage` (the builder's table put back): 2 FAIL - "wrong: {'rage':
  "'Struggling against the restraints', not 'Raging at the bell'"}" and "(['rage'])". Real code: 6 ok.
* Also run with fp/wp08's server tables (`out/wp09/repair/with_wp08`: this branch's web/ and suite, fp/wp08's
  `sentient/`): the whole suite 0 failures (log `013816_16422`).

### Finding 2 (NIT, test) - CONFIRMED, FIXED (9930923)

* Confirmed: mutants `bench_behind` (the verifier's: slab at z +0.5) and `bench_forward` (mine: slab at z -0.3, over her
  shins) both pass the old suite (0 FAIL, logs `013008_12763`, `013010_12815`).
* Check: in her own frame (her entity group), the bench's slab (the bone within 3 cm of its top) spans x -0.27..0.27,
  z -0.18..0.12 m; her hips must be at least 0.05 m inside its edges (today 0.12 m at the worst) and no point of her
  shins (11 along each, knee to ankle) inside the slab's volume (today 0) - every case, every moment. Now red:
  `bench_behind` 1 FAIL ("at least -0.35 m inside its edges"), `bench_forward` 1 FAIL (hips -0.15 m, 96 shin points).

### Finding 3 (NIT, test) - CONFIRMED, FIXED (ecd39f9)

* Confirmed: mutant `look_on` (the line `o.look = false;` removed) passes the old suite (0 FAIL, `013011_12867`).
* Check: the echo posed through person.js (`HumanModel.update` with `pose: 'hold'`) with a look target high above her
  (`[0, 3.4, -0.5]`) and one at her side (`[2.5, 1.4, 0.3]`): once settled, her head's pitch stays within -0.2..0.3 and
  within 0.02 of her pitch without a look target, and it never turns more than 0.05 rad. Real code: pitch -0.07 steady
  (-0.07 without), turned 0.000 rad. `look_on`: 2 FAIL (pitch -0.50 - tipped back to person.js's clamp; turned 1.220
  rad). (Idle fidgets, the only random head motion in person.js, apply only without `s.pose`, so this cannot flake.)

### Finding 4 (NIT, test) - CONFIRMED, FIXED (9930923)

* Confirmed: mutant `arm_across` (the arm's IK pole set to (-1, 0.1, -0.35)) passes the old suite (0 FAIL,
  `013013_12926`).
* Check: the echo's device run now draws 24 women: 1.50, 1.67 and 1.92 m x every mode her snapshot carries, read from
  the server (`echo_modes`: her own modes through `_hm` - speak, silence, struggle for the rage, despair - then talk and
  limp, each with `SPEC`'s struggle and sag, plus the struggle at sg 1 and the despair at sa 1), facing two ways in turn,
  all inside the devices' full detail; each the worst of twelve moments. Per case: the plate in her head's frame, the
  nearest vertex of the plate or its arm to her mouth and to her throat (> 0.12 m; it was the plate's centre), nothing of
  the cistern deeper than the hair's layer (0.25 px) inside her head, plus the bench checks above. Real code: plate at
  (4.40, 1.25, -1.90) px in every case, 0.20 m from mouth and throat at the nearest (1.50 m, limp), 0 vertices in her
  head (deepest 0.00 px), thighs on the bench within 0.009 m. `arm_across`: 1 FAIL ("9 vertices at the worst: 1.92 m,
  limp; the deepest 0.65 px") - a case the old single woman in 'speak' never drew.

### The mutation table (the new suite, `--no-browser`, through hrun)

| mutant | FAIL | | mutant | FAIL |
|---|---|---|---|---|
| panel_rage (finding 1) | 2 | | plate_under_jaw | 2 |
| bench_behind (finding 2) | 1 | | talk_always | 2 |
| bench_forward (finding 2) | 1 | | hum_open | 1 |
| look_on (finding 3) | 2 | | knee_down | 6 |
| arm_across (finding 4) | 1 | | head_up | 4 |
| bench_gone | 2 | | legs_apart | 1 |
| plate_mouth | 2 | | seat_high | 5 |
| tray_on_her | 1 | | needle | 2 |

All 16 red (the verifier's 14 with the same substitutions, plus panel_rage and bench_forward); the real code 0.

### Acceptance, rerun after the repair (through hrun, worktree root)

| command | result | log |
|---|---|---|
| `hrun wp09 light 300 tests/test_hollow_people.py --no-browser` | rc 0, 101 ok, 0 FAIL, 2 s | `013743_15940` |
| `hrun wp09 browser 900 tests/test_hollow_people.py` | rc 0, 103 ok, 0 FAIL: both programs compile in Chromium, no errors (372 s with the lock wait behind the WP-08 verifier's run; the suite itself 3 s) | `013657_15316` |
| `hrun wp09 light 300 tests/test_hollow_devices.py` | rc 0, 57 ok, ALL OK | `013745_15991` |
| `hrun wp09 light 300 tests/test_hollow_words.py` | rc 0, 19 ok, 0 failures (note: the stale devpanel.js `[pending]` entry, line 345: the closer removes it) | `013746_16021` |
| `hrun wp09 light 300 tests/test_hollow_ufo_client.py` | rc 0, 46 ok | `013749_16044` |
| `hrun wp09 light 300 tests/test_hud.py --no-browser` | rc 0, 29 ok | `013750_16074` |
| `hrun wp09 light 300 tests/test_client_state.py` | rc 0, 15 ok | `013750_16104` |
| `tests/test_hive_v1_pin.py` | not present in this phase (skipped by name) | - |
| `owncheck.py --base e814499` and `--base factory` (`--head fp/wp09`) | CLEAN (4 files: poses.js, devices.js, devpanel.js, tests/test_hollow_people.py) | - |
| `git merge-tree --write-tree factory fp/wp09` (factory 5444a31) | clean | - |

No model file changed in the repair (devices.js and poses.js untouched since 86aae75), so the pictures read in the
build round still stand; no picture was re-rendered.

### Not done here, for others (unchanged from the verdict, plus one)

* The panel's shared words for modes every kind's snapshot can carry are not the server's: `limp` reads "Hanging limp"
  (the server: "unconscious"; the echo sits, the Maw's captive stands, the Memory Loom's reclines) and `enter` falls
  back to the raw "Enter" (the server: "just put in"). `MODE_WORDS` serves all 14 kinds, so this is for WP-12 (the next
  owner of devpanel.js; panel v2 takes its words from the server).
* R1-R8 of the verdict stand as written (the stock gallery's kneel - WP-27; the halo height - WP-18/WP-19; person.js,
  fx.js - WP-26; tether.js names - WP-19; displaymenu.js - no owner; words_allow.txt:344-345 - the closer; docs/hollow.md
  :6-7 - the closer).
* doc_delta.md: blocks 3 (the device panel paragraph: `doingWords`, keyed by the snapshot's mode) and 4 (the people
  suite's row: the new coverage) updated for the repair.

Repair round finished 01:44 UTC: three signed commits (c36fdfa, ecd39f9, 9930923) on fp/wp09; worktree clean; owncheck
CLEAN; merges cleanly into factory 5444a31. For the re-verification: the findings' mutants are rebuilt by
`python3 -B runs/wp09/repair/mutants.py <worktree> [names]` and run with `hrun <pkg> light 300
<root>/tests/test_hollow_people.py --no-browser`; the end-to-end panel probe is `runs/wp09/repair/probe_panel.py <root>
<worktree>` (root: a tree with web/ and tests/, e.g. the worktree itself).
