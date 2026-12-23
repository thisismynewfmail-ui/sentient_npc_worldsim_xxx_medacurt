# WP-D3.1 carousel: report

The Grading Carousel is built in its seven files and set live: wheel, model, pose, panel, mind, words, checks and page. It is not all green. The newest per-kind runner gives 145 ok and 3 failed; I put those three down to the runner, which reads a once-per-newcomer yield as an hourly rate. Setting the kind live also turns one line red in each of three shared suites, for reasons in shared code or in the suites. Two things are not proved: no real-world session was run, and the frame time passed its limit in only 2 of 6 readings on a loaded machine.

## Commits
- 480b8f1f Hollow factory: the Grading Carousel's wheel, its verbs and its words (WP-D3.1)
- 2d1bf293 Hollow factory: the Grading Carousel's body, pose and page (WP-D3.1)
- cafadffe Hollow factory: the Grading Carousel's row says what it does to her
- 6c1ed7b7 Hollow factory: the Grading Carousel goes live
- 6b7739aa Merge factory-next into fp/d3-carousel (the shared suites over 47 kinds)
- 99847507 Hollow factory: the Grading Carousel's mast ends in a crest of thorns
- 81ca9ace Merge factory-next into fp/d3-carousel (the word scan, the items, the people suite)
- 8b9884fa Merge factory-next into fp/d3-carousel (service points in the model frame, the live-kind checks)
- 1d6f0b73 Hollow factory: the Grading Carousel's chores close, and her will is in its record
- a64fee34 Merge factory-next into fp/d3-carousel (the per-kind runner)

## Results
- **tests/test_hollow_kind.py --kind carousel (on the branch itself, after the last merge)**: 145 ok, 3 FAILED, 3 skipped, the same on 4 seeds. The three (U-E towndust, reflex, anatomy) read a once-per-newcomer yield as an hourly rate; the first hour gives the row's 1.2 towndust and 0.24 reflex (needs.md 11)
- **real session of the kind (--world)**: NOT RUN: the runner's docstring names the option, its parser refuses it
- **sabotage:stepmill:jam:5 in a world**: NOT RUN: the wave closer's scenario; the slow pace was only checked in the stand-in hive
- **test_hollow_lines, words, panel, chores, people --no-browser, captive_mind --no-world, biomech**: pass on 1d6f0b73, before the last merge, which only brought the runner; words repeated after it
- **test_hollow_holds**: pass on 9984750 (test_hollow_saves: pass on the final merge); holds not repeated after the last merge and the last server change
- **test_hollow_controls_fuzz --unit**: full run on 9984750: 1 failed, S4 calls economy._fail, which does not exist (same on factory-next). Final code, --kinds carousel, seeds 1, 3, 6: only S4 and F-8 (its two stand-in dials are left out by --kinds)
- **test_hollow_registry**: 1 failed: a fresh process's dump against the suite's own, because the panel engine writes its verbs into a live kind's row. Caused by live=True (needs.md 1)
- **test_hollow_minds2**: 1 failed: 'no factory kind is live yet'. Caused by live=True
- **test_hollow_factory_client**: 2 failed, after the last merge: carousel's pose 'not in HOLD_KINDS' (the suite does not import poses_all.js; caused by live=True), and frame() of memory and cradle over 0.05 ms under load
- **test_hollow_framework2**: 1 failed: finds 0 stand-in bodies; same on factory-next 66dabc8
- **test_hollow_economy**: 1 failed on 9984750: its running time only (8.2 s, limit 3 s), also in the timed lane; not compared with factory-next
- **test_hollow_cantor2**: 3 failed, all timing; the same three failed on factory-next
- **client gate run.py --kind carousel (timed lane)**: 13 draws, 29,844 triangles near, 10,304 far, 0 bytes a frame: ok. frame() limit 0.05 ms: on the final model 0.0765, 0.0577, 0.0682, 0.0483, 0.0427, 0.0529 at machine load 10 to 13, so 2 of 6 readings pass; not settled
- **check_pose.py**: 0 failures
- **device gallery and people gallery**: rc 0, no gate failed; every picture read. The panel was photographed on its Held tab only
- **owncheck**: clean, 7 files; every commit signed

## Commands
All through `plan/bin/hrun d3-carousel <lane>` from the worktree; logs in runs/d3-carousel/logs.
- light: the suites above; heavy: none completed
- timed: devkit client run.py --kind carousel --tree <worktree>
- browser: tools/hollow_devices_gallery.mjs --kinds carousel --sheets device,row,fx,panel; tools/hollow_people_gallery.mjs --only holds,standins --zoom .8

## Pictures
out/d3-carousel/f3, read in review_carousel.md beside them.

## Deviations
The disc is 3.04 m in radius with the plates at 2.6 m, following the server layout and not the client sketch (2.15 and 2.5). The crank and lever points sit further out because the hub encloses the anchor block. The pane is drawn as line geometry, not a canvas texture. The mast ends in a crest of thorns; an earlier banded tail ended blunt, against the look rule. The row now documents body.spo2 and body.pain.

## Notes
The panel fuzz and the newer runner found real bugs, all fixed: a halted wheel with the ratchet locked could divide by a pace of zero (kept as a fixed case); the turn and service chores never closed; a halt set on a wheel that had not yet turned was lost. For the panel's owner: every healthy woman on the wheel reads CRITICAL and load 1.00, because the shared formula from CONTROLS 4.1.1 starts at its maximum; I left it alone. Still to do by others: run a world session, and take the frame time again on a quiet machine. needs.md has 11 items. Pictures kept in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel/f3; report in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/report.md.
