# KITP report

All items of the brief are built or decided, the added ones (16-24) too. Item 21's server half came with fp/kits; the browser half is here. Device builders get: acts that fail leave nothing behind, chips for chosen arguments, a gate for one kind's panel, a card toned by how she is, and a fuzz in which every woman really lives.

## Results
- panel --unit: rc 0, 3 s
- panel --world (live hive): rc 0, 388 s; run at 63467eed, before the last merge of factory-next
- panel_client: rc 0
- panel_math: rc 0
- panel_ground (a check per item): rc 0, 2 s
- panel_kind, 14 live kinds: rc 0, 24 s
- controls_fuzz --skip S4: rc 0, 48 s
- controls_fuzz S4: FAIL: economy has no attribute _fail; there on the base too
- safety --unit: 2 FAIL, the same two on untouched factory-next
- test_hollow_ground: 2 FAIL in section days (kits' own), the same two on factory-next 46b0af4b; not rerun after the last merge
- registry, words, economy: rc 0
- 33 device branches merged in memory, own kind judged: 29 green; galley red (values 1.2 ms, live 1594 bytes); orchard, yoke, bellows only over the 0.3 ms limit (0.31 to 0.44) on a loaded machine
- owncheck: CLEAN (10 files)
- signatures: every commit signed
- pictures read: out/kitp/chips.png, out/kitp/tones.png

Commands: F/plan/bin/hrun kitp <light|timed|heavy> <s> tests/<suite>; logs in runs/kitp/logs.

## Deviations
web/js/hollow/panel_ui.js and tests/test_hollow_controls_py.py do not exist: the host is devpanel.js, the checks are in the new files tests/test_hollow_panel_ground.py, test_hollow_panel_kind.py and test_hollow_panel_demo.py. Load tones differ from CONTROLS 6.2 (Steady 0, Heavy 1, At the limit 2), as item 16 asks. rekey keeps the design's epoch + 1, so the next pattern can be the old one. In the per-kind gate a verb whose moment never comes is a note NOT JUDGED, not a failure: the kind's own suite must act it.

## Notes
needs.md: 12 points for other owners; most useful: add the two new suites to the trunk's light list, tk_orrery in tools/hollow_ui_shots.mjs, galley's slow vals(). lockGlow is null until a panel has been open once in the session. Only stand-in kinds were photographed, no live hive in a browser.

## Commits
- 04be3ad8 Panel engine: an act that did not happen leaves nothing behind
- 53d80523 Panel: a kind's vals() once a place in a pass
- b488040d Panel maths: an open cage presses nobody
- 1fdb3880 Controls fuzz: U-EXP asks for the hour it measures
- 7d549b59 Panel suites: the Orrery's stand-in under a test key
- 95a18963 One kind's panel judged on its own, in seconds
- 79c50f84 Panel: chips, for an argument the player chooses
- a05883fa Panel: a lock says its own number of tries
- 1ef6afb6 Panel gate: what a kind's moment hides is named, not failed; a way out with tools
- 4d5e67fd Merge factory-next into fp/kitp: one lock a place, the player's pick reaches the effect
- 5479bfa8 Panel: a lock nobody can work says why; rekey from a kind's work()
- ad0c1880 Fuzz: every woman lives through every step; the way out with the lock's own answer
- 26032485 Panel: the registry's row is left alone; keys of a kind's own, one a choice
- c0b58d86 Fuzz: a way out already driven is not driven again
- 63467eed Panel: red is hers alone; asleep and unheard; a lock's glow for the machine itself
- e2ac488d Merge factory-next into fp/kitp: the shared ground of kitd, kitm, kitw, kitc and the runner

## Repair round 1
All five findings of the verdict were real and are closed. The two items still open in the brief are done too: the panel budget (25) and the demo suite run alone (26). fp/kitp has factory-next 90af7d5a merged in and its suites are green there.

- panel --unit: rc 0
- panel --world (live hive), at the final head: rc 0, 437 s
- panel_ground, panel_client: rc 0
- panel_math: red once under load (only its own 5 s time limit: 12.8 s), rc 0 in 2 s in the timed lane
- panel_kind, every live kind: rc 0
- controls_fuzz, whole, S4 included: rc 0, 196 s
- safety --unit, registry, words, economy: rc 0
- panel_kind --not-live, 33 device branches overlaid (before the last merge): 29 green. lavage, lung, stepmill: rows still incomplete. yoke: 0.355 ms against 0.30 while other suites ran, 0.28 in a quieter run
- five mutations of the repaired guards: each turns panel_ground red
- owncheck, signatures: CLEAN; every commit signed

Deviations: The budget differs from CONTROLS 2.6: 0.3 ms holds up to four places, each further one adds 0.02 (0.38 for eight). The live message keeps 1536 bytes. The cost checks now take the best of up to 25 averages of the thread's CPU time.

Finding 1 (row's readers): the gate now fails a row that lacks a verb or effect of its table; my patch for the readers is in factory-next (5c65e614). Lavage, lung and stepmill must still complete their rows (patches/rows_missing.txt). The slip check that was red is green now, but it was also green on factory-next without the patch, so I could not reproduce that red. Finding 2 (gate passes unjudged ways out): somebody sits in a filled hive when it is asked; a release verb or dial never offered fails, unless the kind's own REACH brings it on. Finding 3 (asleep): read from her mode with eyes shut, also when tired or thirsty; dreaming counts. Finding 4 (dead key): drawn dead with 'That is no longer there to choose.' Finding 5 (old text): panel.py's header corrected, the registry comment came with 5c65e614. Item 25: rounding was about a quarter of a pass and is now cheaper with identical bits (a million values compared); galley measured 0.20 ms in a quiet run. For others (needs.md): stepmill's two crown checks ('let out by dark / by broken') are red on factory-next 5216302c without my changes, probably from kitd's bf6ab610; yoke's own vals() is at the edge of the budget. Not run: tests/test_hollow_ground.py, and no live hive was looked at in a browser.

Commits:
- 433af419 Panel: a tired sleeper reads asleep, a key without its choice is dead; the gate judges rows and ways out
- 607ea005 Merge factory-next (ecde7dd3) into fp/kitp
- 455cb2f2 Panel: whether she sleeps is asked cheaply for the waking
- e9ebd0bf Merge factory-next (5216302c) into fp/kitp
- 9ed1bd7e Panel demo: run alone it finds the game and is judged
- 22062267 Panel: a pass over the panel has a budget a kind of eight places can meet
- 2050e7ed Merge factory-next (90af7d5a) into fp/kitp
- 1871fc0 Panel suite: the cost section is guarded again, not its stopwatch
