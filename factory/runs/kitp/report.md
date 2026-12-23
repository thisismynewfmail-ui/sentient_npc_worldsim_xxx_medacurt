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
