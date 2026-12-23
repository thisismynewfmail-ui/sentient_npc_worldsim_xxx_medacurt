# WP-D1.1 `inmost`: report after repair 3

The one finding was real and is fixed: a tap now takes the light cell that stands in the console's socket and leaves the hive's battery alone. One detail of the finding was wrong: the refusal text it quotes was never shown to a player. factory-next ecde7dd3 is merged in, which turned the registry suite green. The remaining reds come from code outside this package; the kind runner's needs the coordinator's decision or patch.

## Acceptance
- test_hollow_kind --kind inmost (default seed, 3, 4242): FAIL 1 of 164 each: U-E, lumen 0.099 against the row's flat 0.125; the design's rate is 0.125 x flow. With runner_rate.patch in a scratch copy (seeds 3, 4242): 0 failed
- test_hollow_registry: PASS (red before factory-next was merged in)
- test_hollow_cantor2 --kind inmost (timed): First run FAIL on a timing check (3.055 ms against 3.0), PASS on the one rerun
- test_hollow_controls_fuzz --kind inmost: FAIL 1: S4 calls ECO._fail, which does not exist. With the earlier verifier's shim for it (seeds 3, 4242): PASS, S4 included
- test_hollow_panel, panel_kind (--kind inmost), minds2 and captive_mind --no-world, lines, saves, creative, nopreg, kept: PASS
- test_hollow_factory_client, people, devices, standins, shaders --kinds inmost: PASS
- test_hollow_castes2 --kind inmost --unit, seeds 1 and 77 (scratch merge with fp/wp23): PASS
- devkit client run.py, check_mind.py: PASS
- test_hollow_words: FAIL 1: words in devices.py and kindspec.py; fails on factory-next too
- test_hollow_economy, safety, logistics: FAIL 1, 3 and 5; the same failures on factory-next
- test_hollow_chores: Intermittent: one check on the maw kind failed in 2 of 30 runs here and 2 of 30 on factory-next
- owncheck: CLEAN (7 files)
- check_fit, check_pose, galleries: NOT RERUN: no client file of this package changed. Not rendered by me after the merge that stops drawing the blocks; the last verifier looked at it that way
- test_hollow_floor2, --world: NOT RUN

## Commits
- 79f190ca Inmost Heart: the page says how the Wright stands at the console
- a9ee1637 Inmost Heart: a tap takes the light cell that stands in the socket
- e5e4c090 Merge factory-next ecde7dd3 into fp/d1-inmost: rows with feelings load nothing of the game, blocks under models are not drawn

## Deviations
With an empty socket a tap still draws one cell from the battery, as the design's loot row says; the page now states both cases. live=True stays with review.md answered in words and unticked, as before.

## Open
Needs other packages' files: the runner's lumen expectation (runner_rate.patch is ready) and the fuzz suite's ECO._fail. review.md's boxes still need an independent reader's tick.

## Findings
Finding (tap leaves the cell standing): REAL, fixed in do_tap. If a whole cell is in the socket, the tap takes it from the device's tray, st.cell goes to 0 at once and the battery is unchanged. A full pack leaves everything as it was. New checks cover: full socket, empty socket, second tap the same day, battery at care's reserve with and without a cell in the socket, full pack. With the fix disabled the first of them fails (socket still 1, battery -1).
Part of the finding that was wrong: 'No cell to spare in the conduit.' is in the code but was unreachable. The panel's own reserve rule answers first, with "The hive keeps that for its captives' care.", on the old commit too. That sentence is true beside a visible cell, so I removed the dead text instead of rewording it; the check pins what the panel really shows.
Verifier's nit also done: the page now says the Wright leans in between the console's horns, not 'braced against' them.
Left as they are: the arteries kink at their joints seen close, and the beat has not been listened to. The new D.wave light effect is not used: the Heart already drives the conduits' pulse, and only one wave can run on a deck at a time.

Earlier repairs: repair_report.json, repair2_report.json.
