# WP-D2.2 somnarium, server and mind: FAIL

The rates, the closed form, the panel and the safety guards hold up. What fails is the shift change and the traffic in and out of the beds, which the builder's own checks miss because they set the groups and empty the beds by hand. The tide probes run the stand-in hive with women out of the world and no roster staffed, so the wrong-group finding rests on reading alloc.rosters plus p_bell2, not on a hive seen working its shifts. Corrupt device records (proc.s or st set to None, NaN seconds) raise errors that the framework catches; I saw no path that produces them and do not count it as a finding. The gen-2 floor gate stays open until its suite lands. Pictures and the client were left to the other verifier. Probes are in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/verify/

## Findings

1. **bug** The bell, the Keeper's `wake` chore, the `due` count and the `shift` event look for the wrong group, so in the roster's real rotation nobody in the beds is ever called up. The shift change, which is what this kind is for, does not happen.
   - Evidence: alloc.rosters puts group (n-1)%3 to bed during shift n. dev_somnarium.due() (line 309) looks for (n+1)%3, and at the bell happen() (line 219) wakes group n%3, which at that moment is the group that slept two shifts ago. /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/verify/p_bell2.py: a sleeper of the group that just came off work gets due 0 and no shift event; only a sleeper artificially given the next shift's group gets due 1 and the event. By the row's exit she leaves after about 6 to 7 gh (p_bell.py), while her own next shift is 16 gh after she lay down. p_tide.py (5 days, stand-in hive): call_up woke nobody. economy_minds.md 5.3 and 8.3: exit 'or the shift change', 'woken gently at the shift change'. The kind's own `_bell` REACH hands her the matching group, which hides it.
   - Fix: Call up the sleepers whose night ends at the coming bell: group (n-1)%3 in due(), and in happen() the group that slept the shift now ending, (sn-2)%3. Adjust the shift line, memory, `called` reading, docs and tests to that meaning. Add a check that uses the groups alloc.rosters really produces.

2. **bug** The row has no 'or the shift change' exit, so a sleeper whose strain is not yet under 0.2 keeps her bed past the bell and the next shift has none (A7: a bed for every sleeper). The builder's test hides this by emptying the beds itself.
   - Evidence: economy_minds.md 5.3, somnarium: 'strain < 0.2 and energy > 0.85, or the shift change -> off (niche)'; kspec exit has only strain with energy or held_h. p_bell.py, the row's own rule: strain 0.6 at canopy factor 0.75 leaves after 8.9 gh, at 0.5 (dark or stopped) after 13.4 gh; strain 0.8 at full strength after 10.1 gh; the next shift needs the beds at 8. tests/kinds/somnarium.py _tide moves every sleeper to the shelves at each bell with the comment 'the row's exit', which the row does not contain.
   - Fix: Add the shift-change exit (for instance a held_h >= 8 clause or a note set at the bell). In _tide, let people out only by the compiled row exit, and include a dark-canopy case.

3. **bug** Rested women on no roster are kept for days: the exit sends them back into a Somnarium. This breaks the package's own check 'never a non-labour woman kept here'.
   - Evidence: exit to=('@wants','shelfward'): in a labour hive resolve_to returns only ('loom','dynamo') and rest_for('somnarium') adds 'somnarium' itself. p_why.py lists the exits as ('loom','dynamo','somnarium') and the moves as ('w0','somnarium','off'). p_tide.py, seeds 1-3, stand-in hive with the kinds live today, women out of the world: stays of 71.6, 71.2, 71.2, 71.2 and 68.0 gh at strain 0. With the shelfward stub made live as a hold kind: 78.8, 77.0, 40.8, 40.2 gh. Women from the Memory Loom are sent in too, with strain 0: entry is None although the design's entry is 'a worker off her shift'. Rosters staffed nobody in this simulation (the known body.* gate fault), so all of these were idle women. The builder's check passes because its snapshot is the 47-kind model with a free Shelf Ward.
   - Fix: Name the holding kinds in the exit, for instance to=('shelfward','berth'). Tried in p_tide_fix.py: stays fall to mostly 3.6-6.6 gh, one 10.8. Also give the row an entry rule for a tired worker (strain and/or energy), so rested women are not cycled in. Test it with the live registry, not only the 47-kind model.

4. **bug** With the clock running fast, a frightened woman's nightmares never end: each adds fear, and she stays over the 0.5 mark for days. There is no real-time floor on nightmare, dreaming, woken or stirred, which section 2.0 asks for ('real-time floors on chatty events, proven at 60x').
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-somnarium/verify/p_fear60.py, four women, four game days, same seed. Profile `fresh` at 1x: fear 0.00 after day 1, no nightmare in the first two women listed. At 20x: fear 0.58-0.61 for three of four on day 4, 6-7 nightmares a day. At 60x: 0.81 and 0.79 on day 4, 6-7 nightmares a day, 14 spoken lines each in 20 real seconds. dev_echo and dev_organ both keep a real-seconds floor; this module has none.
   - Fix: Add a real-seconds floor per woman for these events, as dev_echo does. Make a nightmare unable to sustain itself: at most one a night, or fear added only up to a cap below FEAR_DREAM. Add a 60x check to tests/kinds/somnarium.py.

5. **bug** Every dream stores a memory, always the same one, and the copies push out her real memories for good.
   - Evidence: dream() calls n.mind.remember every cycle, about 16 a game day. p_dreams.py: 'I dreamed of it again: the old mill below the weir' 15 times in one day. p_forget.py: a woman with 211 'talk' memories has 148 after four days in bed, beside 60 dream copies (the store is capped at 220). That is lasting harm from a care device, and not a dream life anybody would believe.
   - Fix: Keep at most one dream memory a night, refreshing the existing one instead of adding, and choose among several memories with a seeded weighted draw that skips recently dreamed ones.

6. **bug** The wake chore fails the castes' suite, the package's gate 6. The builder listed the suite as not run because it is not in factory-next; the coordinator's notes ask for the owning branch to be merged into a scratch tree, or the rule proven in the kind's own file.
   - Evidence: Scratch merge of fp/wp31r, fp/wp28 and fp/wp23 into the branch (all three merged cleanly): tests/test_hollow_castes2.py --kind somnarium --unit gives 40 checks, 1 failed: 'somnarium/wake: done by a keeper of the hive (False)'. The chore opens on proc.due, but call_up recounts and returns False when no bed matches.
   - Fix: Make the opening condition and call_up read the same thing after the group fix, then run the suite in a scratch merge. If it can still only open the chore by forcing proc.due, write that into needs.md with the reproduction.

7. **minor** The device log says 'Shift C woke' at every bell when anybody lies in the row, even if nobody woke.
   - Evidence: dev_somnarium.work() lines 319-321. p_misc2.py: one woman on no roster, asleep and dreaming at the bell (stage 3000, no shift event), log entry 'Shift C woke'.
   - Fix: Log it only when the bell really woke at least one sleeper in this row, with that group's letter.

8. **boundary** Three strings sit badly with the content boundaries.
   - Evidence: klines nightmare, strong: 'Get off - get - oh. Hell. It's only the threads.' (reads as an assault; boundary 1). klines THOUGHTS stirred: 'She sounds so young when she cries out.' (stresses a captive's youth; adults only). dev_somnarium.body_text: 'like water out of cloth' (a wet-cloth image about a clothed captive; nothing wet). The words and lines suites pass, so only reading finds these.
   - Fix: Reword all three, for instance: waking and not knowing the room; 'I know that cry. I made it last night.'; 'slowly, like a fist opening'.

9. **minor** Some of her lines, a memory and a doc sentence state things that are often false.
   - Evidence: 'We've lain here three nights and never said it' can come on the first night; 'Mine's the oars' whatever her line is; the shift memory 'four of us opened our eyes at once' when one or none did; docs: rested women leave 'unless a roster has her', but p_bell.py shows a rostered sleeper gets the same exit.
   - Fix: Use {job} or neutral wording, drop the counts, and correct the doc sentence to what the exit does.

10. **minor** Consequences of the row going live, in shared code: kindspec.recovery_for ignores the generator and puts the Somnarium first when no vital is given. The builder reported this correctly; it must land with or before this merge.
   - Evidence: Registry suite: 12 FAIL lines on factory-next, 22 on the branch. KS.recovery_for(None, 2) = ('somnarium','cradle','berth'), although ECONOMY 8.2 says a failing vital is never sent there. R-11's 12 recorded v1 fixture hives still behave identically. Related: a woman who starts failing in the bed (blood 0.36) is flagged but neither eased nor put up for rotation, because the framework exempts every recovery kind.
   - Fix: Coordinator: filter by SPECS[k]['gen'] and by treated vitals in recovery_for, raise the fixed live-kind counts, and decide whether a labour-only recovery kind should ask for rotation when a vital fails.

## Holds
- Ownership: owncheck clean, 7 files; the three commits are signed and carry the required attribution lines
- Rates: energy +0.3, strain -0.06 a gh; stress falls; blood, platelet, plasma and voice recovery at the row's rates
- One 1200 s background step equals 1200 one-second steps (rested and worst); catch_up agrees; no record reads or writes over 47.6 gh
- The weakest women live two game days at scale 20, caps hold, no body part hurt
- Every player verb is offered, does what it says, and is refused unchanged when not offered; junk verbs, NaN, out-of-range dials and wrong places refused
- cutclock stops the hive's clock and rosters; only the hive's hand restarts it
- Waking takes 20 clock seconds and the bands wait for it; touches are shins and upper arms only
- Under-age women and men refused by put and put_record; clothes kept
- Device record round-trips through JSON mid-session
- No sedation, no loot, no verb that lengthens a stay

## Runs
- test_hollow_kind.py --kind somnarium, FUZZ_SEED 11, 7771, 90210 (scratch merge with fp/wp31r, wp28, wp23): seed 11: 101 ok, 3 failed, 2 skipped; the same three FAIL lines on every seed. U4 'phrase' is the runner's; G4 (a pregnant woman not refused) also fails for the cradle in the same tree, so it is not this kind's
- test_hollow_castes2.py --kind somnarium --unit (scratch merge): 1 failed of 40: somnarium/wake
- test_hollow_controls_fuzz.py --kinds somnarium, seeds 5 and 4711: 1 failed each: S4, economy has no _fail (suite fault; not re-run on factory-next)
- test_hollow_panel.py --kind somnarium, test_hollow_lines.py, test_hollow_words.py, test_hollow_captive_mind.py --no-world, test_hollow_saves.py: pass
- test_hollow_creative.py: branch: pass. factory-next: 1 failed ('back in survival the Hollow go for the player again'), not seen on the branch
- test_hollow_registry.py: 22 FAIL lines on the branch, 12 on factory-next
- test_hollow_minds2.py: 1 failed, 'no factory kind is live yet'; passes on factory-next
- test_hollow_economy.py, test_hollow_framework2.py: 1 FAIL line each, on the branch and on factory-next
- test_hollow_cantor2.py, timed: 3 failed on both trees. A12: branch 3.36 / 3.17 ms, factory-next 4.56 / 3.99 ms, limit 3.0. One run each on a loaded machine; no sign of a regression
- Real session (builder's script, copied and extended, scratch merge, heavy lane): rc 0, 61 s, no errors; four fall asleep, dream, whisper. A day later their index shows no device. eco.shift is None there, so this run says nothing about the shift clock
- Own probes: p_bell, p_bell2, p_tide, p_tide_shelf, p_tide_fix, p_why, p_fear60, p_real60, p_dreams, p_forget, p_misc, p_misc2, p_junk: the findings above
- test_hollow_kind.py --world; test_hollow_floor2.py: not run: the runner has no --world option in fp/wp31r here; the floor suite is in none of the branches I merged
