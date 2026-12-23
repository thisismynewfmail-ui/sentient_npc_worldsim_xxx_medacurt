# WP-09 v1 boundary fixes, client - verdict (adversarial verifier, round 1)

**Verdict: FAIL, on minor findings only.** No BLOCKER and no MUST. The boundaries hold: the echo sits upright on the
bench, the plate is at the side of her jaw, the Maw has no feelers, and the Memory Loom has no needles and no nosebleed.
The four findings are one SHOULD (a wrong panel label in WP-09's new code) and three NIT test-coverage gaps, all in
WP-09's own files and each a few lines to fix. Plan 4.1 lets the coordinator either send them back to the builder or
merge and list them for the I-B closer.

Worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp09 (fresh, detached at fp/wp09 86aae75).
Base: merge-base e814499. Factory tip: 5444a31.
Logs: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp09-v/logs/
Probes and mutants: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp09/verify/v2/
Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp09-v/

## Findings (for the builder)

1. **SHOULD (bug): the panel shows the wrong words when an echo captive starts raging.** In
   `web/js/hollow/devpanel.js`, KIND_WORDS has `'echo.rage': 'Raging at the bell'`, but that entry can never be used.
   The panel looks words up by the snapshot's `hold.m` (`own(KIND_WORDS, this.dev + '.' + mode)`, where
   `mode = hold.m`). The mind sends rage as `hold.m` 'struggle': `captive_mind.SPEC["rage"][0] == "struggle"` and
   `rt["mode"] = _hm(kd, m)` (captive_mind.py:182 and :889, the same on fp/wp08), and the factory kspec echo row says
   `"hm": {"rage": "struggle"}`. So when her mode changes to rage while the panel is open, the panel shows
   MODE_WORDS.struggle, "Struggling against the restraints". She has no restraints, and the server's own words are
   "raging at the bell". The new MODE_WORDS `rage` entry can never be used either.
   *Fix:* key the entry `'echo.struggle': 'Raging at the bell'`. Optionally add a panel check that (echo, struggle)
   gives the server's words.
2. **NIT (test): the "bench under her" check only compares heights.** `device_checks` compares the bench top with the
   height of her thighs, so a bench drawn away from her still passes. Mutant `bench_behind` (the slab moved to z +0.5,
   so she sits on air) passes the suite with 0 FAIL. Today the bench is under her: probe_devices.py finds her hips over
   the slab and her shins clear of it in all 60 cases.
   *Fix:* in her own frame, assert that her hips fall within the slab's x/z extent and that her shins are outside it
   (as probe_devices.py does).
3. **NIT (test): nothing tests that the echo's head ignores look targets.** The echo's `o.look = false` keeps her head
   still, but no check covers it. Mutant `look_on` (that line removed) passes the suite. Yet in person.js a look target
   then turns her head up to 1.22 rad and tips it back to the -0.5 clamp (probe_game.py on the mutant). Today the head
   stays still (look targets move it less than 1e-6 rad).
   *Fix:* pose the echo with an `s.look` target above her and one to her side, and assert headPitch stays within
   -0.2..0.3 and the head does not turn.
4. **NIT (test): the "nothing of the cistern inside her head" check covers one woman in one mode.** It only runs a
   1.67 m woman in 'speak'. Mutant `arm_across` (the arm's elbow thrown to her left) passes the suite, although the arm
   then cuts up to 0.74 px into the heads of women of other heights and modes (11 vertices deeper than 0.3 px in
   probe_devices.py). Today nothing of the plate or its arm enters her head in all 60 cases.
   *Fix:* run the echo part of DEVICES_JS for 1.50, 1.67 and 1.92 m women and the server's modes (speak, silence,
   struggle, despair, limp).

## What was checked and is in order

* **Commits:** 59eeaa7..86aae75 (10 commits). Each one is signed (one `gpgsig`), ends with the two attribution lines,
  and says what and why. The diff contains no model name. The WIP commit 59eeaa7 holds only constants and comments in
  poses.js.
* **Ownership:** owncheck.py (`--base e814499` and `--base factory`) reports CLEAN, 4 files, all in allow.txt and in
  the plan's list. Appendix A makes WP-09 the next owner of all four after WP-07. Scope:
  * poses.js: only the echo case and its helpers (`ECHO_SEAT`, `seatLow`, `SHUT`/`shutFace`, `HEAD.echo`) changed.
    probe_regress.py found every other hold kind's holdPose identical to e814499 over 40 320 combinations (3 heights x
    11 kinds plus junk kinds x 40 modes plus junk x sg x sa x t), and the echo's output stays finite and never throws
    on junk sg, sa, s or expr.
  * devices.js: only the echo, maw and memory models changed, plus the plate's shared geometry. It is disposed through
    `S.g`, and no new shader program is added.
  * devpanel.js: DESC, MODE_WORDS and KIND_WORDS for the three kinds, and the Maw's state line.
* **Merge:** fp/wp09 merges cleanly into factory 5444a31 (scratch worktree, merge aborted after). On the merged tree,
  test_hollow_registry, test_hollow_words, test_hollow_devices, test_hollow_panel_math and test_hollow_people
  --no-browser all pass (rc 0).
* **Acceptance suites, rerun on the branch through hrun as wp09-v:**
  * test_hollow_people.py --no-browser: 92 ok, 0 FAIL.
  * test_hollow_people.py with Chromium (browser lock): 94 ok, 0 FAIL; both programs compile.
  * test_hollow_devices.py: ALL OK.
  * test_hollow_words.py: 0 failures. The devpanel.js `[pending]` allow-list entry no longer matches anything (a note).
  * test_hollow_ufo_client.py, test_hud.py --no-browser and test_client_state.py: rc 0.
  * test_hive_v1_pin.py does not exist yet in this phase (skipped by name).
* **Mutants:** the suite goes red on 11 of my 14: bench_gone, plate_mouth, plate_under_jaw, talk_always, hum_open,
  knee_down, head_up, legs_apart, seat_high (a 0.5 m seat leaves her feet hanging), tray_on_her and needle (a spike
  from the halo into her head). The 3 it misses are findings 2-4.
* **The echo in the game (probe_game.py):** person.js under the emotion layer, a flinch, cold, pain, a look target and
  a spoken line, over 3 heights, every echo server mode and 8 faces (1 680 runs):
  * The mouth is never open outside speech: no 'o', 'cry' or 'grin', and talk frames only in talking modes or with
    `s.speech`.
  * She never lies down, and her soles stay on the floor.
  * Head pitch: the echo's own pose keeps it within -0.15..0.45 (G9). With no flinch the most raised head is -0.06
    with no emotion and -0.26 with full 'surprise'. The worst, -0.49, needs a flinch on top of surprise. Both come from
    person.js's generic layers, which are WP-26's.
* **Devices (probe_devices.py):** 60 echo cases (1.50/1.67/1.92 m x speak, silence, struggle, despair, limp x 2 facings
  x 8 moments).
  * No vertex of the plate or its arm is inside her head.
  * Nearest vertex: 0.20 m from her mouth, 0.20 m from her throat, 0.204 m from her trunk line and at least 0.077 m from
    her arms.
  * The plate sits in her head's frame at (4.4, 1.25, -1.9) px: the right side of the head at the jaw line.
  * Bench top 0.262 m; her hips are over the slab and her shins clear of it.
  * The Maw's nearest solid part is 0.36 m from her (in the suite).
  * The new inner fingers of the Memory Loom never enter a head, for women of 1.50 to 1.92 m.
* **Client strings vs WP-08 (fp/wp08):** DESC says for each kind what WP-08's describe says:
  * echo: a low bone seat and the plate at the side of her jaw;
  * Maw: her pockets go into the tray, a scan, a band on her left wrist;
  * Memory Loom: filaments resting on her hair.

  KIND_WORDS equal captive_mind.WORDS word for word. devpanel.js no longer contains strip, needle, burn, mark, feeler,
  kneel, probe, throat or scar.
* **Pictures (Read tool):** I re-rendered the builder's faithful gallery copy myself. It changes four lines and passes
  `hold` the way the game does. Crops are in out/wp09-v/crops.
  * echo: she sits upright on the bone bench with her feet flat, knees together, hands in her lap and head level. The
    plate on its jointed arm is at the side of her jaw: not at her throat, and nothing at her mouth. Her mouth is closed
    (a worried 'wavy') except for the talk frames of 'speak'.
  * Maw: the tray on its bone stalk stands apart from her and the scan light passes over her. No feeler, nothing
    touching her.
  * Memory Loom: she reclines, with the halo ring at the top of her head and the lens ring. No needle, no blood.
  * Nothing sexual, nothing presented, no gore.
* **Doc delta:** every old block is still present, verbatim, at the factory tip.

## For the coordinator (not WP-09's files; not counted against the branch)

* **R1, the stock devices gallery (WP-27):** `tools/hollow_devices_gallery.mjs:190` still poses the echo occupant with
  `anim: 'kneel'`, so the standard echo sheet shows her kneeling. I re-rendered it: out/wp09-v/gallery_stock/echo.png.
  The memory occupant is seated upright, so the halo cuts her head in that sheet. WP-09's acceptance line "gallery
  sheets: nothing kneeling" cannot be met with the repository's tool until WP-27 passes `hold` to the occupants (the
  faithful copy's four-line change). Until then, read the faithful sheets.
* **R2, the Memory Loom's halo height (pre-existing):** the halo ring is fixed at 1.62 m (`HALO_C` in anchors.js, the
  memory model in devices.js, and tether.js's own 1.62). For taller women the ring sits inside the head: 1.72 m 0.69
  px, 1.75 m 0.88 px, 1.80 m 1.31 px, 1.85 m 1.76 px, 1.92 m 2.46 px (about 13 cm). The fix spans devices.js,
  anchors.js and tether.js: the halo and its filaments should follow her head (WP-18/WP-19).
* **R3, person.js (WP-26):** the comments at 1168 and 1197 still describe a kneeling echo ("the echo's knees"). It
  still draws `mark: 2` as a scar and does not draw `band: 1`.
* **R4, the strip and mark effects (WP-26, server owners):**
  * fx.js: `hollow_strip` throws sparks from her hands, hips and chest; `hollow_mark` is "burning into a hand";
    `hollow_maw` has no handler.
  * The server still sends `hollow_strip` (manager.py:644, ufo.py:853).
  * On fp/wp08, alien_actions.py:1734 (outside WP-08's list) still sends `hollow_mark` and sets `med.mark` in the
    no-Maw fallback.
* **R5, needle names:** tether.js names the filaments needles (`needles`, `memory-needle`, `S.needleGeo`, its comments).
  It draws hair-fine threads that end on the top of her head. tools/hollow_ufo_gallery.mjs has a `memory_needles` shot.
* **R6, displaymenu.js:** E2's clamp display has no owner.
* **R7, the I-B closer:** remove the stale allow-list entry at tests/data/words_allow.txt:344-345 (devpanel.js
  "strips"). While it stays, the old Maw line would pass the words suite again.
* **R8, docs:** apply one of the two overlapping deltas per anchor, as WP-09's doc_delta.md says. docs/hollow.md:6-7
  ("remember needles ... strip them of every item") is in neither delta.
* **Worktrees:** v-wp09-base (detached at e814499, clean) was left by the earlier verifier attempt; I used it as the
  base and left it in place. My own v-wp09 is removed.
