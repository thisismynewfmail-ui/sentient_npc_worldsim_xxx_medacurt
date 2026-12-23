# WP-D6.5 mirrorhands, server side: FAIL

FAIL on findings 1-3, which are in the package's own file; 4-6 are in shared suites and code and need routing by the coordinator. Not checked: test_hollow_kind --world, floor2 and castes2 (not in the tree yet), a real session, and the client and pictures (the other verifier). Hidden mode was forced in the stand-in, not played. Exertion 0.08 instead of 0.12: with 0.12 the kind runner still passes on four seeds and my own runs stay at 37.7 C; LESSON 74 records the one-step overheating, which I did not reproduce, so I leave it as an accepted deviation. economy.mult gives looms the library's gain whether or not a spool was installed, so the install step changes only which false patterns are in use; that is economy.py's rule, not this package's.

## Findings

1. **bug** Rest her hands and Draw the sleeves back are partly undone: work() clears the rest window (p['off'] = None) before tick/bg integrates her strain over the same step, so she is charged strain for the part of the step she was resting. The care verb gives less than it shows, and 'one long step equals many short ones' (run_on's docstring, the docs page) is false.
   - Evidence: dev_mirrorhands.py work(): `if p.get('off') and now >= p['off'][1]: p['off'], p['sl'] = None, False`; Devices.work and background run k.work before k.bg. verify/probe1.py section a: rest, then 2 game hours out of the world (one resting, one working, want strain 0.03): 100 steps 0.0306, 20 steps 0.033, 8 steps 0.0375, 3 steps 0.040, 1 step 0.060 (no rest at all), while the library correctly gains one hour (0.24) every time. In the world (probe2.py a2): at 5x 1.4 h of strain for 1.4 h worked, at 20x and 40x 1.6 h.
   - Fix: Keep the ended window until her body has been integrated past it: let run_on read a window that is over (it is harmless there) and drop it in tick/bg/ease once now >= off[1], or at the next work() step; compute st.rest and 'back' from off[1] > now. Add a check to tests/kinds/mirrorhands.py: rest + 2 gh in 1, 3 and 100 steps, in and out of the world, gives the same strain.
2. **bug** Out of the world a failing woman still pays strain: bg() never looks at sm['failing'], although work() stops taking from her, exposure() forecasts 0 and vals() shows rate 0. Commit da9a2fb9 says a spared woman carries no load; that holds only in the world.
   - Evidence: verify/probe3.py section p: put out of the world with sm['failing'] set, 2 game hours: exposure {'hand': 0.0}, panel rate 0.0, library +0.0, strain +0.06.
   - Fix: In bg(): effort 0.0 when spared(None, sm) (and wrk False). Add the out-of-world case to the kind's own checks beside the in-world one.
3. **bug** Each loom has one fixed breaking point for false patterns, for ever and in every world. _looms() draws its threshold from hash64(did, e['n']), but mending pops the inst entry, so the next pattern starts at n = 0 with the same draw. The designed 0.02 a game hour chance becomes a constant per loom id, and no world seed enters the hash.
   - Evidence: verify/probe2.py section b: three looms, each mended and given a 0.8-false pattern six times; hours to the fault: h1:loom:2 [75,75,75,75,75,75], h1:loom:3 [50 x6], h1:loom:4 [45 x6]. The kind's own rate check misses it because it removes only the flaw and lets n grow, which never happens in play.
   - Fix: Keep a per-loom counter that survives the mending (e.g. proc['falls'][did]) or mix the install time and the hive's seed into the hash. Extend the check to go through install -> fault -> repair -> install and require different spells.
4. **bug** test_hollow_creative.py fails on the branch and passes on factory-next edca05be; the builder did not run or report it. The I-ALARM creative pair picks mirrorhands (scramble) and presses `free` directly; the two-step release refuses it.
   - Evidence: Branch: FAIL I-ALARM creative ... (mirrorhands scramble: ... 'free': {'ok': False, 'out': False ...}), log runs/d6-mirrorhands-v/logs/114403_24728_test_hollow_creative.log. Base: rc=0, 115022_28844. The kind itself is right: verify/probe6.py, with alarm.hidden forced true, runs scramble, sleeves, free: all accepted, alarm 0.0, no sabotage record, nothing later.
   - Fix: Not in the seven files: the suite should go through the device's release sequence (panel's `out` steps) instead of a bare `free`. Write it in needs.md for the coordinator; it hits every live kind with a multi-step release. Do not weaken the kind's release order.
5. **minor** test_hollow_growth.py gains a failure with this kind live, also unreported: 'U6 a non-live kind is never grown (7 shells of factory kinds left alone)'. The other growth failures are on the base too.
   - Evidence: Branch log 113902_21382_test_hollow_growth.log has the line; base log 114623_25820 does not. The check asserts that no kind any shell accepts is live, which stops being true when the first factory kind goes live. The suite's 5 s limit also fails on the branch run, under load.
   - Fix: needs.md: the test must judge the queued kinds, not demand that every shell's kinds are non-live.
6. **minor** Definition of done line 1 is not met: test_hollow_registry.py is red with the kind live, and cantor2's purity check with it. The cause is in kindspec._event (it imports life.mind), as the builder reported; it is not this package's file.
   - Evidence: registry: 'kindspec in a clean interpreter loads nothing of the game but its rows (extra: sentient.core, core.rng, life, life.memory, life.mind)'; factory-next passes. cantor2: the purity FAIL is new, its time-limit FAILs are on the base too.
   - Fix: Coordinator: route the kindspec fix from needs.md before merging the kind live.
7. **minor** A full reel waiting behind a full cradle is thrown away: _spool runs only while a woman is winding, so when the cradle is emptied after she has left, nothing is cut, and the next woman resets the reel. Up to two true hours vanish without a trace. While she works on, the lamp also says 'Winding' at a full reel.
   - Evidence: verify/probe2.py section j: reel n 1.0 (2.5 h), cradle then emptied, she is freed: 20 s later cradle 0, reel still 1.0; next woman: reel n 0.1, medicine. vals()['reel'] was 'winding' at n = 1.0.
   - Fix: In work(), cut a full reel into an empty cradle whether or not anybody sits there (the reel already holds whose and how false). In vals() test full before busy.
8. **minor** Panel sentences the mechanism does not keep (LESSONS: words follow the machine). (a) The spool's tip 'Without it the looms never learn her': the looms run on the library, installed or not. (b) 'a Wright will crank it into the looms' for a bone setter's spool, which goes to the cradles. (c) A tailor is shown as trade 'weaving' while her hands 'stitch'. (d) The falsest-pattern meter marks 0.3 as 'looms begin to fault', but any falsehood above 0 runs up the hazard.
   - Evidence: (a) probe2.py section k: nothing installed, the loom already at x1.154; after the theft x1.079 and climbing back to x1.146 within the hour. (b) probe3.py section q: a medicine spool shows that text, and install then goes to ['h1:cradle:3'] only. (c) same section: {'trade': 'weaving', 'motion': 'stitches'}, st.sk 3; the log would say 'Taken: weaving'. (d) _looms(): rate = FAULT_H * e['bad'] / GH with only `e['bad'] <= 0.0` skipped.
   - Fix: (a) Say what the theft costs: the library forgets an hour of it. (b) Name the machines from SERVES. (c) Name the trade from her motion (stitching, carving); pass her profession when alts move on, where _motion(..., None) falls back to weaving. (d) Drop the mark or call it 'often'.

## Tests

- test_hollow_kind --kind mirrorhands (dated seed, 11, 7777, 90210): pass, 0 FAIL; U-C and U5 skipped by the runner
- test_hollow_controls_fuzz --kinds mirrorhands (dated seed, 11, 7777, 90210): 1 FAIL each: S4 stops at ECO._fail, which does not exist; same on factory-next (run there with loom). So the FAILED-deck part of I-CARE never ran
- minds2, panel_kind, panel, lines, words, captive_mind --no-world, saves, devices, framework2: pass
- test_hollow_registry: 1 FAIL (kindspec imports life.mind); base passes
- test_hollow_cantor2: 4 FAIL: the same import, plus three time limits that also fail on base
- test_hollow_economy: 1 FAIL: the 3 s limit; same on base
- test_hollow_growth: FAIL; one line more than base apart from the time limit (finding 5)
- test_hollow_logistics, test_hollow_safety: 5 and 3 FAIL, identical on base
- test_hollow_creative: 1 FAIL on the branch; base passes (finding 4)
- devkit check_mind: 0 failures
- devkit panel gate.py (superseded by panel_kind): 1 FAILED in the first run, no failure in the second; the failing line was not captured
- own probes: verify/probe1.py to probe6.py: three behaviour bugs confirmed; the rest as listed in checked_ok

## Checked and right

- Ownership CLEAN, exactly seven files; all 13 commits signed; no .pyc; attribution lines present
- Procedure: +0.25 a game hour x fidelity, strain 0.03, stop at 0.4, 3 game hours at most, the same strain at 1x, 5x, 40x and out of the world in 1, 10 or 200 steps when no rest is involved; library 0.75 in the world, 0.72 out of it (the background's 0.05 of spoil)
- exposure() equals what then happens in the world, untouched, warmed and rested
- Every player's act against an untouched twin, in and out of the world: strain never higher, her end never later; resting twenty times never lengthens the session
- Worst, drained, old and thin bodies over a game day at 40x: all out of the device by the end, core temperature at most 37.7 C where read
- Power off and broken, in and out of the world: nothing taken, nothing charged
- Save round trip mid-session: JSON equal, and a reloaded twin has the same future
- Junk verbs, arguments and places, and install/collect from the player: refused through the stand-in's panel; list and dict verbs broke my harness before reaching the server, so those were not tried
- Creative mode (hidden forced true): scramble, sleeves, free and spool work, raise nothing and leave no record, then or later
- Every new line, thought, persona, label, log, tip and docs sentence read against the boundaries: no violation; touches are the two forearms by pressure, nothing pierces, units work at the cradle and crank
- All taken: her next trade or an earlier end, never a later one
