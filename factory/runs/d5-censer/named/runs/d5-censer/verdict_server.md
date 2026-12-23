# WP-D5.1 censer: server verdict: FAIL

FAIL: five bugs and two minor points, all in the package's own files; the haze's safety limits held in every probe. factory-next moved to 66dabc8 (the registry suite rewritten for 47 kinds) and the runner to d01ac2e, so the builder's green results were true for older gates: merge factory-next and rerun the registry and the current runner. Purging a breath can bring the next one a little sooner (ward at 0.65: 261 s instead of 274 s), inside the same rest and day limits; I do not count it as a finding. The bench helper life() in tests/kinds/censer.py overheats the women (dead of hyperthermia after about 550 s, with the Censer capped too); longer scenes need milder numbers. The builder's deviations are stated openly; the threshold binding the Keeper too is stricter than the design and safe. My three worktrees are removed.

## Findings

1. **bug** The live class no longer takes its attributes from its row: the builder dropped the stub's @from_spec, so the Censer has no needs_power and no med_drift, an empty describe, and recovery False instead of None. The registry suite crashes on the live kind (definition of done line 1).
   - Evidence: dev_censer.py: '@register / class Censer(Kind)'; the stub at 4bf2378 had '@register @from_spec' (LESSONS 46). On factory-next 66dabc8 merged with the branch, tests/test_hollow_registry.py gives AttributeError: 'Censer' object has no attribute 'needs_power' and 'FAIL factory_shared ran'; the suite is all green on factory-next itself. The panel still shows the description, because panel_text reads the row.
   - Fix: Import from_spec from .dev_basic and put @from_spec under @register; drop the class attributes the row already gives. In a scratch tree this removes the crash and shows the next finding.

2. **bug** Two more registry requirements fail once the class is mended: the words module lacks the PERSONA and PAINS tables the stub had, and the page's title is not the required one.
   - Evidence: After adding from_spec in scratch: 'FAIL censer (live): row, class, words, tests, client, pose and page agree (a word table missing; its page's title is not Lull Censer (`censer`))'. klines/censer.py has no PERSONA or PAINS; docs/hollow-kinds/censer.md starts '# The Lull Censer (`censer`)'. With all three changed in scratch the registry suite is green (rc 0).
   - Fix: klines/censer.py: add PERSONA = None and PAINS = None. docs/hollow-kinds/censer.md: first line '# Lull Censer (`censer`)'.

3. **bug** Her fear never comes back when the haze goes. The page, the module's docstring and the Purge tip all say it does ('her fear comes back, less what she has calmed of herself'; 'They will be themselves again, and afraid'). settle_on records her fear without the haze but only ever writes fear down, so the lens is a lasting cut that compounds with every breath.
   - Evidence: settle_on: low = min(fear, raw * ...) and 'if low < fear: em[fear] = low'; nothing raises it as hz falls. verify/probe1.py: fear 1.0 -> 0.700 in the haze, still 0.700 after a purge with hz 0.016. verify/probe3.py B, with nothing else touching her fear: six breaths, each purged, leave 0.70, 0.49, 0.34, 0.24, 0.17, 0.12. tests/kinds/censer.py has no check that fear returns.
   - Fix: Write em['fear'] = raw * (1 - (1 - FEAR_X) * g) in both directions while the entry lives, never above raw, and put raw back when the entry is removed; settle what happens to a woman who walks out of reach. Add checks for the return after a breath and after a purge, and for no compounding over several breaths. If the lasting cut is wanted instead, change the page, the docstring and the tip.

4. **bug** The row says the Censer eats 0.25 resin a game hour, but the design is 0.25 a breath with at most 6 breaths a day. The hive's resin target is therefore several times too high, and above what its vault can hold.
   - Evidence: kspec/censer.py eats={'resin': 0.25}; economy._targets uses eats * 48 + 2. Measured with one Censer: target 14.0, cap 12.0. The '2-day censer use + 2' of ECONOMY 2.2 is at most 2 * 1.5 + 2 = 5. The need for resin stays above 0 until the bank is 90 % full. The current per-kind runner (fp/wp31r d01ac2e) also fails: 'it eats 0 of resin a game hour; the row says 0.25 x 1'. The number came from the stub; LESSONS 22 says a per-event cost is 0.0 in the row and paid by the chore's needs, as the refill already does.
   - Fix: Set eats={'resin': 0.0}. The target then becomes 2.0, so ask through needs.md for the 2-day use to be added in economy._targets (an event-use figure), or agree another form with the runner's owner.

5. **bug** The per-kind runner is red for the Censer at its current head: 105 ok, 3 failed. The builder's '75 ok, 0 failed' was measured on 7f61f73, before the runner had its economy and chore checks (U-E, U-C). The third failure is a missing REACH entry in the kind's own checks.
   - Evidence: fp/wp31r d01ac2e, FUZZ_SEED=1834406179, --only U-E,U-C: 'calm stands at 0.002; the row says 0.3 x 1', 'it eats 0 of resin', 'refill: open, and its wright cannot do it'. The refill line: the runner sets only st.ch under 0.25 while proc.doses stays 20, so refill() refuses. The calm line: the runner expects a steady line, and the Censer makes calm only during a breath. At 7f61f73 I got 75 ok, 0 failed on 6 seeds.
   - Fix: tests/kinds/censer.py: add REACH['chore:refill'] that really empties the glass (proc doses under 6, then work). Report the calm line to the runner's owner in needs.md (a line made only during an event), with an own check that the settled calm line reaches 0.3 during a breath. Rerun on the current runner.

6. **minor** A long beat leaves the haze's sedation on her far beyond the haze. The entry lasts max(12 s, 2.5 x the beat), so after a time skip it can run for up to 3000 clock s (2.5 game days) if she leaves the reach before the next beat. The page says all of it leaves as the haze does.
   - Evidence: settle_on: max(12.0, 2.5 * dtc). probe1.py 3: after one 100 s step the entry is ['sedation', 0.35, 250.0, 'haze', ...]; after one 1200 s step, 3000.0 s (at 0.0713). In my real-session run ordinary beats left entries of 52.5 s.
   - Fix: Cap the entry's life, for instance min(60, max(12, 2.5 * dtc)), or at the time the haze needs to clear. Add a check with one long step after which she walks away.

7. **minor** The row's makes names a hook that does not exist: '_how': 'breath'. The Censer has breathe and begin, no method breath.
   - Evidence: kspec/censer.py makes={'calm': 0.3, '_how': 'breath'}; hasattr(KINDS['censer'], 'breath') is False; kindspec calls _how 'a hook name' and 01_server.md:403 says makes._how must exist. The stub did not have it.
   - Fix: Remove '_how', or name a method that exists.

## Checked and right
- All 6 commits are signed; owncheck is CLEAN (6 files). I read the row, the server module, the words, the checks and the page in full; the client model is the other verifier's.
- Real session (new world, medium harvest hive founded with the row live): 3 Censers at their hang cells, block 488 in the world. Three women frightened under one brought a breath at about 50 s; sedation 0.35, consciousness 0.72, fear dulled; the panel opened and sent live messages; no error counted. The hive ran the beat now in factory-next, not WP-30's.
- Limits: no breath over anyone faint, short of breath, sedated or under 18, by itself or at a Keeper's pull; a breath under way ends; never more than 6 breaths in any game day.
- The player cannot start a breath or lower the threshold: 18 dial messages, 15 of them junk or the wrong way, moved the threshold only upward; the hive's levers refuse the player's hand.
- Controls fuzz with 3 new seeds, plus one --full run, all with a stand-in for the missing economy._fail (the --full run judged 5 verbs on the Censer's own dark deck, no captive worse): only the 'I-PREFIX on 0 prefixes' line is red.
- One 1200 s step equals 1200 one-second steps for the process; the device record survives JSON in mid-breath.
- Canister: refused with a full pack, nothing lost; resin is conserved by refill and unseen refill.
- Speed: with 88 people active and 30 in reach, panel values 0.12 ms and work 0.22 ms (best of 60 calls).
- Content boundaries, server side: no finding in names, labels, lines, logs or page; it touches nobody, holds nobody, minors never take the haze.

## Tests
- test_hollow_kind --kind censer, runner 7f61f73, 6 seeds: PASS: 75 ok, 0 failed, 9 skipped
- test_hollow_kind --kind censer, runner d01ac2e (current): FAIL: 105 ok, 3 failed (U-E calm, U-E resin, U-C refill)
- test_hollow_registry, branch merged with factory-next 66dabc8: FAIL: crash on needs_power; the same suite is green on factory-next 66dabc8, and green on the branch with from_spec, PERSONA/PAINS and the title changed in scratch
- test_hollow_castes2 --kind censer --unit (wp23 files laid over): PASS: 53 checks
- test_hollow_controls_fuzz --kinds censer: RED as the builder says: I-PREFIX (one-kind run) and economy._fail; with _fail stood in, 3 seeds and one --full seed leave only I-PREFIX
- words, lines, devices, chores, panel, panel_math, decks, site2, creative, tools, route, captive_mind --no-world, minds2: PASS
- test_hollow_factory_client, test_hollow_people: PASS on the merged tree, with the registry repairs in place in scratch
- test_hollow_economy: RED on its 3 s time limit only, the same on factory-next (machine under load)
- background, logistics, cantor2, framework2, plan_msg, growth: RED; no failure line that factory-next 66dabc8 does not have too. background is not in the builder's report
- test_hollow_safety: RED: 4 lines. 3 are the same on factory-next (two verb-table lines and the sec_world crash, min() of an empty list); 'each refusal is counted' is new with the Censer live, as the builder says (the REFUSED cap, needs.md 4)
- own probes: verify/probe1-4.py, perf.py, world.py, fuzz_failed.py: ran; results in the findings and in checked_ok
- test_hollow_floor2, test_hollow_balance, runner --world: NOT RUN: not on the branches I looked at
