# WP-D3.1 carousel: report

The Grading Carousel is built in its seven files and set live: wheel, model, pose, panel, mind, words, checks and page. The newest per-kind runner passes (149 ok, 0 failed). Setting it live turns one line red in the registry suite and one in the factory-client suite; both come from shared code or the suite itself and are written up in needs.md. It has not been run in a real world session, because the runner cannot do that yet.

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
- c692e058 Hollow factory: the Grading Carousel stands dark without power, and is worked from its edge
- 12f3bb2f Merge factory-next into fp/d3-carousel (one lock a place)
- b926e6d4 Hollow factory: the Grading Carousel reads nothing of a woman the floor is sparing
- 774cfad0 Merge factory-next into fp/d3-carousel (the runner, second half; the sigils)
- 31cb4cf3 Hollow factory: the Grading Carousel's row names the grade it writes

## Results
- **tests/test_hollow_kind.py --kind carousel (runner of fp/wp31r 7adb5dd0, in factory-next)**: 149 ok, 0 failed, 2 skipped, on 3 seeds
- **a real session of the kind (--world)**: NOT RUN: the runner has no such option yet
- **sabotage:stepmill:jam:5 in a world**: NOT RUN: the wave closer's scenario; the slow pace was only checked in the stand-in hive
- **test_hollow_registry**: 1 failed: 'kindspec in a clean interpreter'. kindspec.py:958 imports life.mind for a live row's event feelings; caused by live=True, factory-next alone passes (needs.md 1)
- **test_hollow_factory_client**: 1 failed: carousel's pose 'not in HOLD_KINDS'; the suite does not import poses_all.js; caused by live=True (needs.md 5)
- **test_hollow_panel, words, lines, chores, captive_mind --no-world, people --no-browser, minds2, framework2**: pass, after the last merge; only the row's note of med.grade was committed after them
- **test_hollow_holds**: pass one merge earlier
- **test_hollow_saves, test_hollow_biomech**: pass on earlier commits, not repeated on the last ones
- **test_hollow_controls_fuzz --unit --kinds carousel**: 2 failed: S4 (economy._fail does not exist, same on factory-next) and F-8 (its stand-in dials are left out by --kinds). The full unit run was last done on 9984750, S4 only
- **test_hollow_economy**: last run on 9984750: 1 failed, its own running time (8.2 s, limit 3 s); not compared with factory-next
- **test_hollow_cantor2**: last run on 81ca9ace: 3 failed, all timing; the same three failed on factory-next
- **client gate run.py --kind carousel (timed lane)**: all ok: 13 draws, 29,994 triangles (limit 30,000), 10,428 far, 0 bytes a frame, frame() 0.0285, 0.0414, 0.0331, 0.0264 ms (limit 0.05) on the final model. Earlier the same day, under more load, the previous model read 0.043 to 0.077
- **check_fit.py**: ok with the wheel standing still. As shipped the tool reports 11 cm, because it does not carry her with the wheel (needs.md 3). Bracelets press up to 5.9 cm into a broad woman's hip, listed by the tool as allowed
- **check_mind.py**: 0 failures
- **check_pose.py**: 0 failures
- **device gallery and people gallery**: rc 0, no gate failed; every picture read, also jammed and without power. The panel was photographed on its Held tab only
- **owncheck**: clean, 7 files; every commit signed

## Commands
All through `plan/bin/hrun d3-carousel <lane>` from the worktree; logs in runs/d3-carousel/logs.
- light: the suites above; heavy: none
- timed: devkit client run.py --kind carousel --tree <worktree>
- browser: tools/hollow_devices_gallery.mjs --kinds carousel --sheets device,row,fx,panel; tools/hollow_people_gallery.mjs --only holds,standins --zoom .8

## Pictures
out/d3-carousel/f4, read in review_carousel.md beside them.

## Deviations
In the row, makes has towndust, reflex and anatomy at 0.0 instead of the stub's 0.2, 0.04 and 0.06: each comes once from a new subject and is no hourly rate (LESSONS 115). The amounts are unchanged, kept in dev_carousel.NEWCOMER and counted by the kind's own checks; the runner's rate check no longer covers them. The disc is 3.04 m in radius with the plates at 2.6 m, after the server layout, not the client sketch (2.15 and 2.5). A lever at the bed's edge was added, since a unit cannot reach the hub from its stand. The pane is line geometry, not a canvas texture.

## Notes
Real bugs found by the fuzz and the runner, all fixed: a halted, locked wheel could divide by a pace of zero; the turn and service chores never closed; a halt set on a wheel that had not yet turned was lost. Known weak points: every healthy woman reads CRITICAL and load 1.00 on the panel, which follows from the shared formula (needs.md 2); the triangle count is 6 under its limit; my sabotage and loot verbs were not tested one by one for a hidden (creative) player. Pictures and review: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel/f4. Report: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/report.md.
