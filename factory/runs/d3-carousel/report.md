# WP-D3.1 carousel: report

The Grading Carousel is built in its seven files and set live: wheel, model, pose, panel, mind, words, checks and page. Its own runner passes (103 ok). Two things are not proved: a real-world session was never run, and the frame time passed its 0.05 ms limit in only one of four readings on a loaded machine. Setting it live turns four lines in three shared suites red; all four are traced to the shared code or to the suites' own assumptions and written up in needs.md.

## Commits
- 480b8f1f Hollow factory: the Grading Carousel's wheel, its verbs and its words (WP-D3.1)
- 2d1bf293 Hollow factory: the Grading Carousel's body, pose and page (WP-D3.1)
- cafadffe Hollow factory: the Grading Carousel's row says what it does to her
- 6c1ed7b7 Hollow factory: the Grading Carousel goes live
- 6b7739aa Merge factory-next into fp/d3-carousel (the shared suites over 47 kinds)
- 99847507 Hollow factory: the Grading Carousel's mast ends in a crest of thorns
- 81ca9ace Merge factory-next into fp/d3-carousel (the word scan, the items, the people suite)

## Results
- **tests/test_hollow_kind.py --kind carousel (fp/wp31r 7f61f73 laid over this branch; not in factory-next yet)**: 103 ok, 0 failed, 1 skipped (G4: hollow.takeable does not exist yet). Before the going-live commit, five more seeds with 0 failed
- **test_hollow_kind.py --world (real session)**: NOT RUN: the runner names the option in its docstring but its parser refuses it
- **sabotage:stepmill:jam:5 in a world**: NOT RUN: the wave closer's scenario; the pace below torque 0.3 is only checked in the stand-in hive
- **test_hollow_lines, test_hollow_words, test_hollow_people --no-browser, test_hollow_captive_mind --no-world**: pass, on the final merge
- **test_hollow_chores, test_hollow_holds, test_hollow_biomech, test_hollow_saves**: pass, on 9984750 (before the last merge of factory-next)
- **test_hollow_panel**: pass in the timed lane on 9984750; one timing line (tk_ward 0.324 ms, limit 0.3) in the light lane
- **test_hollow_controls_fuzz --unit**: 1 failed: S4 calls economy._fail, which does not exist; same on factory-next. Seeds 3, 5, 6, 7 with --kinds carousel: only S4 and F-8 (needs stand-ins that --kinds leaves out)
- **test_hollow_registry**: 1 failed: the dump of a fresh process against the suite's own. The panel engine writes its framework verbs into a live kind's row; follows from live=True (needs.md 1)
- **test_hollow_minds2**: 1 failed: 'no factory kind is live yet'; follows from live=True
- **test_hollow_factory_client**: 3 failed: carousel's pose 'not in HOLD_KINDS' (the suite does not import poses_all.js; gone when it does), N-5b (the suite's own ax formula ignores the wheel centre; the server gives [0,0,0]), and frame() over 0.05 ms for loom and memory under load. The first two follow from live=True
- **test_hollow_framework2**: 1 failed: finds 0 stand-in bodies; same on factory-next 66dabc8
- **test_hollow_economy**: 1 failed: its running time only (8.2 s, limit 3 s), also in the timed lane; not compared with factory-next
- **test_hollow_cantor2**: 3 failed, all timing (A12 at 3.3 to 6.3 ms, limit 3.0); the same three fail on factory-next
- **client gate run.py --kind carousel (timed lane)**: all ok except frame(): 13 draws, 29,844 triangles near, 10,304 far, 0 bytes a frame. frame() read 0.0765, 0.0577, 0.0682 and 0.0483 ms on the final model at machine load 10 (limit 0.05): one pass in four, so not settled
- **check_pose.py**: 0 failures
- **device gallery and people gallery**: rc 0, 11 gates pass, none failed; every picture read, Held tab only for the panel
- **owncheck**: clean, 7 files; every commit signed

## Commands
All through `plan/bin/hrun d3-carousel <lane>` from the worktree; logs in runs/d3-carousel/logs.
- light: the suites above; heavy: none completed
- timed: devkit client run.py --kind carousel --tree <worktree>
- browser: tools/hollow_devices_gallery.mjs --kinds carousel --sheets device,row,fx,panel; tools/hollow_people_gallery.mjs --only holds,standins --zoom .8

## Pictures
out/d3-carousel/f2, read in review_carousel.md beside them.

## Deviations
The disc is 3.04 m in radius with the plates at 2.6 m, following the server layout and not the client sketch (2.15 and 2.5). The crank and lever points sit further out because the hub encloses the anchor block. The pane is drawn as line geometry, not a canvas texture. The mast ends in a crest of thorns; an earlier banded tail ended blunt, against the look rule. The row now documents body.spo2 and body.pain. The runner used was the unmerged one from fp/wp31r.

## Notes
The panel fuzz found a real bug, now fixed with a fixed case: a halted wheel with the ratchet locked could divide by a pace of zero. For the panel's owner: every healthy woman on the wheel reads CRITICAL and load 1.00, because the shared formula from CONTROLS 4.1.1 starts at its maximum; I left it alone. Still to do by others: run a world session, and take the frame time again on a quiet machine. needs.md has 10 items. Pictures kept in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel/f2; report in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/report.md.
