# WP-D2.1 Twin Yoke: report

The Twin Yoke is built in its seven files and live=True on fp/d2-yoke. Not every acceptance suite is green: seven exit 1. I traced most of those failures to suite faults or to checks already red on factory-next; two are not settled (put lets a pregnant woman through; cantor2 defy_with). The official floor suite, the runner's --world lane and the balance suite do not exist yet, so they were not run.

## Acceptance
- **test_hollow_kind --kind yoke (fp/wp31r runner, scratch merge)**: RED: 84 ok, 7 failed. hollow_where counted as an effect (2), pins lock answered with unsolved rows (1), clue compared across opening the panel (2), pregnant woman not refused by put / put_record (2; put also lets v1 frame and loom through). All 7 modes, all events and U1-U4, U7-U9 pass.
- **test_hollow_panel --kind yoke**: PASS
- **devkit panel gate --kind yoke**: PASS, 3 runs of 3 on the final code
- **test_hollow_controls_fuzz --kinds yoke**: RED: 2 failures (F-8 dials, S4 economy._fail), the same on factory-next
- **test_hollow_registry**: RED: 6 failures (14-row counts, CROWNED, R-10), the same kinds of failure on factory-next
- **test_hollow_minds2**: RED: 1 failure, 'no factory kind is live yet', which any live factory kind trips
- **test_hollow_captive_mind --no-world**: RED: 1 failure; its lone-woman scene cannot reach yoke carry, rest, defy, answer. The per-kind runner reaches them.
- **test_hollow_cantor2 --kind yoke**: RED with live=True: 1 failure, 'defy_with: no rest kind is gentler than yoke'. Passed with live=False. Probably wave order; not proved.
- **test_hollow_castes2 --kind yoke --unit (scratch merge with fp/wp23)**: PASS
- **test_hollow_factory_client**: RED: 2 failures: arbour pose (also on factory-next) and N-5b's fixed count of 40 cases (44 with yoke)
- **test_hollow_people --no-browser**: RED: 2 failures, the same on factory-next (module copy incomplete). The browser part was not run.
- **test_hollow_lines, words, standins, devices, shaders**: PASS
- **Client budgets**: 14 of 14 draws, 29,904 of 30,000 triangles near; far within 40 %. Aim of zero allocation MISSED: 15.9 bytes a frame (shared bound 256).
- **Floor (own stand-in script, not the official suite)**: 48 runs: 12 profiles, 40x and 200x, 2 game days, in and out of the world: no death, strain never over 0.8. Energy did reach 0.00 while held, in 5 of 6 further runs; v1 loom did the same in the same 5.
- **test_hollow_floor2, runner --world, balance suite**: NOT RUN: they do not exist yet
- **Pictures**: Device sheet of the final model read cell by cell; panel, holds and stand-ins read. fx and together sheets were read before the skull changed, not after. Gallery: no browser errors, no gate failed.
- **Ownership, signatures, worktree**: CLEAN (7 files); every commit signed; worktree clean

## Deviations
Plan mode `talk` is named `answer`, because the framework owns `talk`. The `phrase` event is left to the framework. The skull was redrawn (three pairs of sockets, a crest) to meet the binding look rule. No st keys added.

## Blocked
Nothing stops the branch. For others: decide whether put must refuse a pregnant woman (needs.md 11); re-run cantor2 when a gentler rest kind is live (17); run the floor, world and balance suites when they land.

## Notes
Energy at 0 while held: the device eases below 0.1 and the exit rule sends her to the somnarium, which is not live yet; I did not establish that this is why she stays. Suites ran on an archive of the final head (t2), or on a scratch merge with fp/wp31r, fp/wp28 and fp/wp23 for the runner, castes2 and floor script. factory-next was still 4bf2378. Files: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-yoke/report.md, needs.md, doc_delta.md, design.md; pictures and review.md in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke.

## Commits
- 3d93382 Hollow factory: the Twin Yoke's words (WP-D2.1)
- ae158f5 Hollow factory: the Twin Yoke's row, procedure, mind and panel (WP-D2.1)
- 9fcfc4e Hollow factory: the Twin Yoke's own checks (WP-D2.1)
- 1c72078 Hollow factory: the Twin Yoke's model and pose (WP-D2.1)
- d35f775 Hollow factory: the Twin Yoke's page (WP-D2.1)
- 422933c Hollow factory: the Twin Yoke stands in its real hall (WP-D2.1)
- a200fcf Hollow factory: the Twin Yoke's fouled valve and its chore agree (WP-D2.1)
- 64b1187 Hollow factory: the Twin Yoke's skull is a beast's (WP-D2.1)
- 1ca38fe Hollow factory: the Twin Yoke is live (WP-D2.1)
- f5906c6 Hollow factory: the Twin Yoke's place cards read her energy as it is (WP-D2.1)
