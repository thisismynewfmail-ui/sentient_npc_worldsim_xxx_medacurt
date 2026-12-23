# DOCZ - second verification: PASS (fp/docz at dc0a4d6f)

No findings.

## Checked
* Finding 1 (heat's target): fixed in docs/hollow.md by 514c29cb. The text matches economy.py: _Window._turns, _fire, dark_pass and the releases re-read who is where, and _hsum recomputes the target only when a heat maker or consumer is touched. My own cases (a furnace emptied at 30 s and another filled at 80 s; a consumer landing on another deck at 50 s; a move with nothing to do with heat) give the same heat at beats of 1, 7, 20, 60 and 120 s, and match a piecewise calculation from the logged targets.
* The added statements hold: 1.0 where nothing needs heat, 0 where something does and none is made; the wheel's turns re-read it (dynamo is the only live kind making both power and heat); temper follows the alarm; brine leaks once a String is built; the time constants equal economy.TAU.
* Finding 2 (a dropped hive's table): fixed. The exception, the two holders and what ends it are named; nothing in sentient/ clears them on fp/docz, nor on factory-next. report.md's econz row names both sentences that had been wrong or missing.
* dc0a4d6f: tests/hivewalk.py is imported by test_hive_gen2.py alone; the two checks added to the test_hollow_econz.py row exist (Z9's Cocoon case, Z10).
* Both repair commits read in full. They change docs/hollow.md and docs/testing.md only, no code and no test, and nothing in them touches a content boundary.
* 15 of 15 commits on the branch signed, one parent each, both attribution lines; owncheck CLEAN (4 files).
* fp/docz merges into factory-next without a conflict (merge-tree).

## Tests
* tests/test_hollow_words.py (light): rc=0, 0 failures, 13.7 s
* tests/test_hollow_registry.py (timed): rc=0, 0 failures, 2.90 s of 3 s: the first run of this branch inside its time limits
* tests/test_hollow_econz.py (light): rc=0, ALL OK
* repair/page_check.py --mutate, page of 31b49399 against the repaired page: rc=0: old page red on 10 of 12 lines, repaired page green on 12, all 6 mutations red
* verify/probe_drop.py: rc=0: a hive never beaten is let go; one beaten by beat2 stays, as the page now says
* attack.py (mine: 5 heat cases at 5 beat sizes, reload under the same id): rc=0: heat as the page says; see the notes for the reload
* verify/r9.py, links.py, spans.py, idents.py, dotted.py, jsnames.py, scan.py: R-9's table conditions hold; no broken link, table or code span; no name missing; no new boundary hit
* owncheck.py: CLEAN, 4 files, rc=0

## Notes
Nits that need no change: (1) After another hive of the same id has its first beat, the old table is free to go but leaves only when a next table is built (measured: still kept after the new hive's second beat, gone once a third hive's table was built). The same delay applies to every dropped hive. (2) economy.forget() does drop a beaten hive's table; only its record stays. The page's 'exception' could be read otherwise. (3) TABS_MAX (64) newer tables would also push it out.

For the coordinator: (a) factory-next's economy.py now reads the heat multiplier of a settle's own makes as the mean over the beat (_mult_over), so the older clause 'the satisfaction and multiplier a make reads are the last settle's' needs an exception for heat when the branches meet; it is right on this branch. (b) docs/testing.md's display-stand row quotes a persona rule 'even sexual activities or exploitation'. It is on factory already (line 46), concerns the display stand and not the Hollow, and did not come from this package; the owner of that feature may want to look at it. (c) '(nothing does yet)' must go when WP-30 merges, as doc_delta.md says.

Not run: browser and heavy world suites, since the branch changes documentation only. The base's registry suite was not rerun because the branch's run was green. Probe: /tmp/claude-0/s/700943689241/scratchpad/factory/out/docz-rv2/attack.py; logs: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz-rv2/logs/. My worktree is removed; nothing was committed.
