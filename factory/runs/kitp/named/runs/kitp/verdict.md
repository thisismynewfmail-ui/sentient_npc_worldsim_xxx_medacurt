# KITP verdict: FAIL

Findings 1 and 2 matter most: item 17 turns the Stepmill's own suite red, and the per-kind gate lets a kind pass without judging its release verbs. Not run: tests/test_hollow_ground.py, and any live hive in a browser. The device branches were judged by overlaying their own files on each tree, not by merging. Probes: runs/kitp/verify/.

## Findings

1. **bug** Item 17 leaves the KindSpec row incomplete, but its readers were not moved to the kind: kindspec.chores_for and tests/kinds Bed.effect still read the row's verbs/effects. compile_controls used to complete them. A table whose row lacks entries now silently loses them: a machine loses its generic 'service' chore, and the per-kind runner acts the wrong effect. The new gate line in test_hollow_panel_kind.py sec_verbs names only entries the row has wrong, never entries it lacks, so all of this passes. needs.md does not mention these readers.
   - Evidence: All 33 device branches overlaid on both trees (runs/kitp/verify/overlay.sh, rows.py). factory-next: no row lacks an entry. fp/kitp: lavage, lung, stepmill, somnarium, ganglion and arbour lack 3 to 14 verbs each; arbour (not live yet) has no 'service' chore. FUZZ_SEED=468148516 tests/test_hollow_kind.py --kind stepmill --only OWN: green on factory-next, red on fp/kitp in 2 of 2 repeats each ('with the shaft unshipped they climb for nothing': torque 0.03 against 0.90; kinds/stepmill.py calls bed.effect('slip')). verify/service.py: a row with only free, and a table with a dial and a sabotage verb: jobs [unjam, restart, repair, regrow, service] on the base, no service on fp/kitp. The panel gate still says rc 0 for stepmill, lung and somnarium.
   - Fix: Make the readers use the compiled table: a helper giving the live kind's verbs/effects (KINDS[k].verbs/.effects, else the row) for kindspec.chores_for and tests/kinds Bed.effect; those files belong to others, so route it through needs.md and land it together with item 17. In sec_verbs also FAIL on verbs or effects the table has and the row lacks (the handbook asks for exactly the compiled table's). Until then the listed branches must complete their rows.

2. **bug** The per-kind gate (item 10) passes a kind whose release verbs were never tried in its verbs section. Since 1ef6afb6 a verb never offered is only a note, also for free, override, a release step or a dial. sec_verbs warms every filled hive for at least 60 s; if she has left by then the place is empty, no reason is collected and the note reads 'nobody in it, or no row to find'. A dial always gets that text (vb is None), even when its `when` can never be true.
   - Evidence: tests/test_hollow_panel_kind.py --kind bloom --not-live on the overlay: 'ALL OK', rc 0, with free, override, ret, withdraw, ease and cancel all NOT JUDGED (nobody in it). verify/bloom2.py: her stand-in session is 10 s and _bound_out lets her out after 36 s, so every 'filled' world is empty. On factory-next the same command fails ret and withdraw as never offered and does judge free and override. verify/gate_dead.py: a dial with when=lambda c: False gives only the note 'nobody in it, or no row to find'. (The bloom's walks and prefix sections do drive its release sequence.)
   - Fix: In sec_verbs judge a filled world while she is in it (warm=0 first, or put her back when the place is empty after the warm-up). Keep FAIL for a release verb or a dial never offered; allow the note only for care, loot and sabotage whose `when` gave a reason in an occupied place. Give a dial its own `when` reason.

3. **bug** The new 'asleep' tone (item 23) hardly ever appears. _her_tone gives 4 only when every other reading is tone 0 and the English mode words contain 'asleep'. A tired or slightly thirsty sleeper reads WARN, and the captive mind itself puts a woman to sleep at energy < 0.45, which is already the 'tired' band (< 0.5). A dreaming woman never reads asleep.
   - Evidence: verify/tone.py on the overlay: mode doze gives 4 when fully rested, but 1 at energy 0.44 and 1 at thirst 0.35, in cradle, somnarium, shelfward and orchard. Somnarium mode 'dream' ('dreaming') gives 0. captive_mind.py 3799: asleep = night or b.energy < 0.45. The ground suite tests only a fully rested woman with P._doing replaced by 'asleep'.
   - Fix: Return 4 when she sleeps and the tone is at most 1; decide sleep from her mode (doze, sleep, dream, through the row's hm map), not from the text. Test it with a real mode and energy 0.44.

4. **minor** A key of the kind's own (Wd.button(..., arg=x), up to 64 since 26032485) is drawn live even when its argument is no longer among the pick's choices; pressing it is refused as junk.
   - Evidence: verify/keys.py: sixteen keys, the pick then answers [0, 1]: key 9 has {'en': True, 'why': None}; pressing it gives code 'bad', 'That cannot be set so.', counted in devices.REFUSED.
   - Fix: In _v_verb, for a button with its own arg whose verb has a pick, set en False with WHY['choice_gone'] when the arg is not among choices(); add it to the ground suite's 'many' section.

5. **minor** Text still describes the removed behaviour.
   - Evidence: sentient/hollow/panel.py lines 11-13 say the effect keys are 'written into its KindSpec row: one truth for the registry, the guard and the sync test'. tests/test_hollow_registry.py (about line 260) says compile_controls writes them into the row.
   - Fix: Correct the panel.py header; send the registry comment to its owner through needs.md.

## Checked, in order
- 8 commits in factory-next..fp/kitp read in full; of the 8 already merged, the server and web hunks of 04be3ad8, 53d80523, b488040d and 79c50f84 read (79c50f84's widgets.js in part)
- all 8 unmerged commits signed, with the right attribution
- owncheck CLEAN, 10 files
- devkit proofs for items 1, 3, 6, 7, 8, 9's lock and 21 now show the repaired behaviour; proofs.py as a whole stops at widget_holds because the table is now refused by design
- item 16: all 47 load kinds read Steady or less at IN's defaults
- item 20: frame and loom walks identical under PYTHONHASHSEED 0 to 3
- content boundaries: no violation in the diff's code and strings, nor in chips.png and tones.png

## Tests
- panel --unit, panel_ground, panel_client, panel_math, registry, words, economy: rc 0
- panel --world (live hive), at the merged head e2ac488d: rc 0, 557 s
- panel_kind, 14 live kinds: rc 0, 37 s
- controls_fuzz --skip S4: rc 0, 70 s
- controls_fuzz --only S4: 1 FAIL: economy has no _fail; not run on the base, but factory-next's economy.py has no _fail either and its fuzz calls it
- safety --unit: 2 FAIL, the same two on factory-next
- panel_kind --not-live, 33 device branches overlaid: 30 rc 0; lavage, orchard, yoke red: over 0.3 ms on a shared machine, orchard also 1584 bytes live
- test_hollow_kind stepmill: green on factory-next, RED on fp/kitp (finding 1)
- test_hollow_kind lung: rc 0 on both trees
- test_hollow_kind lavage, somnarium: 1 FAIL each on both trees; somnarium's is a file missing from my overlay (web/lib), lavage's a Node.js error not traced
