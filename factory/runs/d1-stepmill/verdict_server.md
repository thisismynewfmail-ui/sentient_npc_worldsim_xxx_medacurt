# Verdict, server side and mind: d1-stepmill at e693668a: FAIL

## Findings
1. **[bug]** 'Salve her feet' is refused exactly when she needs it: above about 0.53 strain the panel's monitor undoes the care act and the player reads 'Nothing happens.'
   - Evidence: verify/probe4.py: strain 0.30 -> 0.27 and 0.50 -> 0.47, but 0.54, 0.58 and 0.60 stay as they are (code 'refused'), in the world and out of it; log '[hollow] the player's 'salve' on stepmill raised strain rose: undone and refused - the kind's bug'. test_hollow_controls_fuzz.py --kinds stepmill is red for it with FUZZ_SEED=303 and 404 ('MONOTONE: the monitor undid {(stepmill, salve): 1}'), green with 101, 202 and the date's seed. Cause: Stepmill.exposure returns ahead()'s strain clipped to STRAIN_CAP - strain, so taking 0.03 off leaves more room under the cap and reads as more harm.
   - Fix: In exposure(), report the strain rate without the clip at the cap (STRAIN_H x climb x _ease_f x hours); keep the clip in tick and bg. Add to tests/kinds/stepmill.py: salve at strain 0.54, 0.58 and 0.60 succeeds, in and out of the world; rerun the fuzz with seeds 303 and 404.
2. **[bug]** A woman whose crown the player has taken off is driven again by the drum if she was out of the world and the drum was wedged at that moment. The module says this never happens ('never under a woman whose crown is off'; own check 'a woman without her crown is never driven').
   - Evidence: verify/probe1.py section 5: out of the world, jam, crown (ok), unjam -> look() is {still: None, crown: False}, her steps go 4.7 -> 75.3 and e 0.94 -> 0.82 in one game hour; back in the world she still climbs (sp 0.25) while the panel holds crown False. verify/fuzz.py (40 seeds from 9000): 'driven with crown off' 61 times. In the world tick sets still='hand', so only the unseen path fails: do_crown on a wedged drum leaves still None and climb() never looks at the crown.
   - Fix: Make climb() return 0 when the stall's crown flag is off, and let do_crown set still='hand' when still is None (still_t now). Own check: jam, crown, unjam with her out of the world, then an hour of bg and her return: no steps, no strain.
3. **[bug]** The hive undoes a stop the player made a moment ago: restart() lets go of every hand-stopped stall as soon as one of them has stood for half a game hour. The page promises 'no sooner than half a game hour later'.
   - Evidence: verify/probe1.py section 1: stall 0 stopped, 26 s later stall 3 stopped, restart at once -> both still=None. verify/fuzz.py seed 9016: a stall restarted 0.0 s after the player stopped it. A player stopping six stalls one after another loses all of them to the first Wright. The own check stops one stall only.
   - Fix: In restart(), release only stalls with now - still_t >= KIND_H * GH (the test _turn uses for idle_n) and leave idle_n to the next _turn; same for the unseen restart. Add the two-stall case to the own checks.
4. **[bug]** With the kind live the looms of a v2 hive stand nearly empty, two new failures of a shared world suite. The builder reported it; I confirm it. The cause is in shared code (alloc.rosters staffs kind after kind from one pool), so this package cannot repair it in its seven files, but live=True ships the regression.
   - Evidence: tests/test_hollow_ground.py on e693668a: 4 FAIL, among them 'somebody at the looms at 0 of 37 looks' (medium harvest) and '4 of 37' (medium archive). On factory-next edca05be the same run has 2 FAIL, both the bank line; the loom lines pass.
   - Fix: Coordinator: route needs.md 1 to the owner of alloc.py (share the pool by need across the labour kinds, or keep a place at the loom) and merge that before or with this kind; else keep live=False until then. Rerun the ground suite.
5. **[minor]** The panel says things that are not so: 'The drum is wedged. Every step stands.' when the drum is only switched off or broken, and 'She climbs. The step comes down to meet her.' while the framework eases her and her step stands.
   - Evidence: verify/probe1.py section 3: st.on False, no jam -> word 'The drum is wedged...', beside gear 'still' and state 'halted'; probe2 section B: broken -> the same sentence, and gear 'meshed'. Section 4: ah.ease='blood' -> climb 0.0, left 'at rest', sp 0.0, word 'She climbs...'. vals() passes jam = not running, so stopstall and jam also give 'The drum is jammed.' as their reason. LESSONS 58 and 111 ask for the eased case.
   - Fix: Choose the word by cause: jammed, broken, stopped, eased ('The stair is sparing her. Her step stands.'); set jam from st.jam/dev.jam alone and give stopstall and jam a separate reason for a drum that is not running.
6. **[minor]** A damaged stall record in a save never heals: tick, work and bg raise on every beat, so the drum is dead and the panel's vals() raises.
   - Evidence: verify/probe1.py section 6: proc.s = None, 'x', 5, {}, [None], ['a', 3] or [{}] -> TypeError, AttributeError or KeyError in place()/tick/_turn/bg; steps 'q' breaks vals ('%d'). Damaged st values (w None, 'x', nan) do heal. LESSONS 74: junk in a save must heal, not raise every beat.
   - Fix: In place(): replace a proc.s that is no list, replace an entry that is no dict by FRESH, fill missing keys from FRESH; pass steps and still_t through f_ in vals and tick.
7. **[minor]** The rule on the page and in the module is not the code's: 'climb = running x power x drag dial x (1 - 0.6 resist)', but climb() uses power only as on or off.
   - Evidence: verify/probe1.py section 2: bank 0.3, power factor 0.50 -> climb 1.0, st.w 0.90, strain 0.0700 an hour, the same as at full power; only the torque halves, in the economy (probe3: 0.066 -> 0.031).
   - Fix: Say it as it is in docs/hollow-kinds/stepmill.md ('stands without power; at low power she climbs as before and the shaft gets less'), or multiply by power in climb() and take care that the economy does not count it twice.
8. **[minor]** 'The rail settles true. Six pairs of shoulders come down.' is said whoever is on the stair, also when it is empty.
   - Evidence: verify/probe3.py: guide on an empty drum and with one woman aboard both answer with that sentence. Binding decision 'Words follow the machine'.
   - Fix: Return P.Done from do_guide by the number aboard, or use a sentence without a number.
9. **[minor]** The mode 'count' almost never comes: one of the 'seven ways of bearing it' and its five lines go nearly unheard.
   - Evidence: verify/modes.py, 8 seeds, 350 s, ordinary rested women: 1.8 % of the time alone, 0.7 % with three aboard, 0.2 % with six; 6 of 80 women ever count. Whisper has 34 % with company. The generic suite reaches it only through REACH, which pins fear 0, disciplined 1, intellectual 1.
   - Fix: Raise its score (for example with time held or boredom, 'every step is the same step') so that a visitor of a full drum hears it; keep climb and whisper ahead.
10. **[minor]** The report is incomplete or out of date on two gates: the floor suite is said to be 'on no branch' (it is on one now), and tests/test_hollow_safety.py has two reds that come with the live kind and are named nowhere.
   - Evidence: tests/test_hollow_floor2.py is on wip/wp28-b2 (d5abfced, our WP-28 by LESSONS 37 and 136); I ran it on a scratch merge: all 8 checks pass. test_hollow_safety.py: 5 FAIL here, 3 on factory-next. The two new ones look like the suite's own: opening the panel publishes st.clue, which the suite reads as 'something changed' (I printed the hits: none, no free), and its count of refusals for dynamo/unjam reads 0 (cause not traced).
   - Fix: Put both safety lines into needs.md for the suite's owner, and the floor2 result into the report.

## Checked, in order
- Every commit of factory-next..fp/d1-stepmill is signed and carries the attribution; owncheck CLEAN, exactly the seven files; no model names in the diff.
- The trap rule (F6): in the world a wedged drum lets the crown and her go at once; no end_t moved later in my fuzz; no player verb raised any stall's climb in 40 random runs; every woman still held at the end of a run came out through the release sequence.
- One step of 400 s equals 12 and 400 steps out of the world; four hours seen and unseen agree within 0.006 in energy and 0.003 in strain.
- The crown's pulses keep their floors: 50 in 400 s at 1x, 2 at 60x, 1 at 200x.
- The crown is handed over once, in the world and out of it; loot gives one cell; salve has its cooldown.
- Hidden player: the kind's own nine-deed check passes on five seeds.
- Lines, thoughts, persona, labels and page read in full on the server side: no content-boundary fault found; adults, clothed, no lasting harm, no player verb that starts or worsens harm.
- The registry's three reds and cantor2's purity red are absent on factory-next and come with any live crowned kind or any row with mind events, as the builder says.

## Tests
- test_hollow_kind --kind stepmill: PASS on the date's seed and FUZZ_SEED 101, 202, 303, 404
- test_hollow_controls_fuzz --kinds stepmill: date's seed, 101, 202: 1 FAIL (S4 economy._fail, the suite's own); 303 and 404: 2 FAIL, the second is salve
- test_hollow_panel_kind --kind stepmill: PASS
- test_hollow_panel: 1 FAIL: 0.402 ms against 0.3 on the test kind tk_lab, on a loaded machine; not rerun, not run on the base
- test_hollow_registry: 3 FAIL; factory-next 0
- test_hollow_words, lines, minds2 --kind stepmill, captive_mind --no-world, devkit check_mind: PASS
- test_hollow_cantor2: 4 FAIL: purity and three timing lines under load; factory-next 3 FAIL in the same hour
- test_hollow_castes2 --kind stepmill --unit: PASS on a scratch merge with fp/wp23
- test_hollow_floor2 --kind stepmill: PASS on a scratch merge with wip/wp28-b2
- test_hollow_creative, saves, economy, holds, framework2: PASS
- test_hollow_safety: 5 FAIL; factory-next 3
- test_hollow_ground: 4 FAIL; factory-next 2 (the loom lines are new)
- own probes: verify/probe1-4.py, fuzz.py, modes.py: see findings

## Notes
Server side and mind only. Not run: test_hollow_kind --world (it does not exist), the balance harness of WP-29 with sabotage:stepmill:jam:5 (the wave closer's), test_hollow_background, work_devices, logistics, growth, plan_msg. My fuzz is a stand-in hive, not a world. The first three findings are repairs inside dev_stepmill.py; the loom finding needs the coordinator. Scratch worktrees removed; nothing committed.
