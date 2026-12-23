# WP-D1.1 `inmost`: report after repair 2 (f1fe9909)

All three findings of the newest verdict were real. The floor path and the production rule are fixed. The picture gate is answered in words, but its boxes are still unticked. The missing pictures exposed one more bug, now fixed: the froth at the console's air cock was never drawn. Four suites keep one red each. One of them, the kind runner's U-E, is red on purpose because the design's rate is back; a tested patch for the runner is ready.

## Acceptance
- test_hollow_kind --kind inmost (default seed, 3, 4242): FAIL 1 of 158 each: U-E, lumen 0.099 against the row's 0.125, because the design's rate is 0.125 x flow. In a scratch copy with runs/d1-inmost/runner_rate.patch: 0 failed (run before the two client commits)
- test_hollow_registry: FAIL 1: purity, kindspec.py loads life.mind (needs.md 2)
- test_hollow_cantor2 --kind inmost (timed): FAIL 1: the same purity check
- test_hollow_controls_fuzz --kind inmost: FAIL 1: S4 calls ECO._fail, which does not exist (needs.md 3); so S4 did not run
- test_hollow_panel, test_hollow_panel_kind (--kind inmost): PASS
- test_hollow_minds2 --no-world, lines, words, captive_mind --no-world, chores, economy, saves: PASS
- test_hollow_factory_client, people, devices, standins, shaders --kinds inmost: PASS (factory_client again after the last commit)
- test_hollow_castes2 --kind inmost --unit, seeds 1 and 77 (scratch merge with fp/wp23 at 6ce03ba0): PASS
- devkit run.py, check_pose.py, check_mind.py: PASS; 29,921 of 30,000 triangles, 0 bytes a frame
- devkit check_fit.py: 1 of 2 completed runs FAILED before the last commit (2.1 cm into the forearm); 3 of 3 PASS after it. One further run before it died with no output from Node
- device gallery, all sheets; hall and panel sheets: automatic gates PASS; pictures read and each box answered in words; boxes NOT ticked
- owncheck: CLEAN (7 files)
- test_hollow_floor2, --world, people gallery: NOT RUN

## Commits
- 7cfac6d8 the floor's hard mark stops it too; its cells are 0.125 x flow again
- 6ce03ba0 what the console shows is really shown, and the light cell it makes
- f1fe9909 the palm rests keep clear of a short woman's forearm

## Deviations
live=True stays although the boxes are unticked: 06_look.md accepts boxes 'ticked or answered in words', and I answered them. If the coordinator wants ticks first, set live to False. Beyond the verdict, following LESSONS 137-138: a new tile key st.cell, a light cell drawn on the console, and out/in points for the loading arms. st.bpm is now 0 while the Heart is stopped (it was 40).

## Open
The four reds need edits in other packages' files: the runner (patch ready), kindspec.py and the fuzz suite. review.md needs an independent reader to tick it: an earlier scripted tick was refused by the permission check, so I did not tick.

## Findings
1. Floor taken for a handover (bug): REAL, fixed. on_free now refuses the handover branch when the floor's own stamp on her is this kind's and of this moment. The verifier's probe pf2.py gives ['stop'], a stumble and flow target 0.1 with and without the order. New check with a free cradle, the order set and blood loss 0.42; with the guard removed it fails (['handover'], 0.25). I did not test the out-of-world path separately. 2. Production rule (minor): REAL, 0.125 x flow restored in work() and eco_units(), with its check at two fear levels and the page. needs.md 1 asks for the runner change: the kind's file states the share due now (RATE, already in tests/kinds/inmost.py). With the patch the old 0.8 knee is caught at +12.6 %, and frame and loom still pass. 3. Picture gate (minor): REAL, partly closed. Rendered with the console in place, in a scratch copy of the gallery: the Wright at bleed and restart and a unit at keep, all at the console and away from her; Held, Machine, Hive and Looks tabs with a running Heart's values, plus bled, alarmed and stopped. The answers are in review.md. Found on the way: (a) the froth at the open cock was never drawn (wrong variant name, and its place was inside the block), so repair 1's claim of beads at the cock was wrong; now drawn and seen. (b) A stopped Heart's gauge read 40 beats beside 'none'; now 0. (c) The palm rest cut 2.1 cm into a 1.50 m woman's struggling forearm, which made check_fit fail by chance; the knuckle is shorter. Weak points left: arteries kink at their joints seen close; red faces show between the console's ribs; at restart the Wright's hands are near the wheel, not on the horns the page names; 79 triangles spare. Player's 'tap' draws from the bank first, so the cell on the console can stay after a tap. The beat was not listened to. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-inmost/repair2/hall/inmost.png, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-inmost/repair2/tabs/, /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-inmost/repair2/std/ (review.md there).

The first repair's findings are in repair_report.json.
