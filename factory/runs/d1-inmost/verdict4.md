# Verdict 4: d1-inmost at 79f190ca - PASS

No findings.

## Checked, right
- The one finding of verdict 3 (a tap left the lit cell in its socket) is fixed at the root, in do_tap: tray 1.0 -> 0, st.cell 1 -> 0 at once, battery unchanged, exactly one cell in the player's pack, no alarm. Same result with the main bled, the Heart halted, switched off, dark or broken, with nobody on the couch, on the next day, and after a JSON round trip of the device record
- Empty or part-filled socket: one cell comes from the battery and the tray keeps its part, as the page now says. Damaged trays (text, NaN) do not break the tap
- Refusal at care's reserve: the panel's own sentence, true beside a visible cell. The repairer was right that the old 'No cell to spare' text could not be reached
- A tray just under 1 (1 - 1e-10) would show a cell the tap cannot take, but logistics.put rounds to 6 places: 0 cases in about 2000 random fillings
- Mutations, each caught by the kind's own checks: tap ignores the socket; tile not refreshed; floor guard removed; once-a-day guard removed
- Earlier findings still hold: pf2.py gives ['stop'], a stumble and flow target 0.1 at blood loss 0.40, 0.42 and 0.44, with and without the order; the rate is 0.125 x flow
- The page's sentence on the Wright (leaning in between the console's horns) matches the repairer's chore pictures
- Pictures: I rendered the standard sheet and panels on newest factory-next + branch, blocks not drawn, and read the kind sheet and four of the five panel pictures. The hall sheet, machine tab and console pictures were read from earlier rounds' renders; no client file of this package changed since
- Boundary: side views show her whole body in front of the wall; clothed adult, neutral seat, wrist cuffs only, dry clothes, leaves folded back, units at the console only. No finding
- Both repair commits and the merge read; no test weakened. All commits of the branch over factory-next that I listed are signed with the attribution lines; owncheck CLEAN, 7 files
- The branch merges into factory-next 5216302c without a conflict

## Tests
- test_hollow_kind --kind inmost, branch, seeds 23 and 6061: FAIL 1 of 164 each: U-E, lumen 0.099 against a flat 0.125 (the runner's expectation, needs.md 1)
- test_hollow_kind --kind inmost, merged with factory-next 5216302c + runner_rate.patch, seeds 11 and 5150: PASS
- merged: registry, words, economy, safety, logistics, factory_client, panel, panel_kind, lines, devices, standins, people, kept: PASS
- branch: registry, panel, panel_kind, minds2 and captive_mind --no-world, cantor2, lines, saves, chores, kept, nopreg, factory_client, people, devices, standins, shaders: PASS
- branch: words, economy, safety, logistics: FAIL; the earlier rounds showed the same failures on the older factory-next. All four PASS on newest factory-next and in the merge
- test_hollow_controls_fuzz: FAIL 1: S4 calls ECO._fail; also red on newest factory-next (--kind frame). With the earlier verifier's shim: PASS for inmost, S4 included
- test_hollow_cantor2, merged, timed: 1 FAIL under load (3.053 ms against 3.0), then 3 of 3 PASS
- test_hollow_creative, unmodified suite: INTERMITTENT. Branch 3 of 4 runs failed, merged 2 of 9, old base ecde7dd3 1 of 8, newest factory-next 0 of 9. See notes
- test_hollow_castes2 --kind inmost --unit (scratch merge with fp/wp23), seeds 5 and 91: PASS
- devkit check_mind, client run.py, check_fit, check_pose (merged): PASS (fit and pose after correcting my own wrong arguments)
- device gallery, all sheets (merged): ran clean, automatic gates PASS
- test_hollow_floor2, a live-world runner mode: NOT RUN: neither is in factory-next

## Notes
For the coordinator. (1) Before or with the merge, apply runner_rate.patch or decide the rate: without it the live-kind runner is red on inmost. It still applies to 5216302c. (2) test_hollow_creative is a flake to know about, and it shows more often with the Heart live (5 of 13 runs against 1 of 17 without; small samples, so I cannot rule out that the Heart raises the odds). Two checks are involved. 'Back in survival the Hollow go for the player again' (3 runs with the Heart, one of which also missed 'a Sentinel runs to the player's footsteps') failed once on the old base too; its cause was not found; passing runs take anywhere from 2 to 1032 of the 1200 ticks allowed. 'I-ALARM creative' failed twice with alarm 0.048, nobody told, nothing heard. I attribute that to dev_organ.py:114, where a Choir voice that breaks by itself adds 0.05 straight to the alarm: a trace showed that write happening in this world, and the other 0.05 writer goes through raise_alarm, which would have been recorded as told. I did not catch it in the act in a failing run. Proposed fix, in the suite: do not count an organ's own break during the pair. (3) The fuzz suite's ECO._fail is still missing. (4) review.md's boxes are answered in words, not ticked; I did not tick them. (5) The tap is refused at care's reserve even though the cell in the socket is not the battery's; that is the panel's general rule and the page says so. Nits left: arteries kink at their joints seen close; the beat was not listened to. My tracing probe (verify4/alarm_who.py) replaces the hive record by a copy and so breaks other checks of that suite: its pass/fail results were discarded, only its call stacks used. Probes: runs/d1-inmost/verify4/; pictures: out/d1-inmost-rv4/new/std/. Nothing committed. I removed my scratch worktrees; rv4b-d1-inmost and rv4m-d1-inmost, left by the stopped verifier, are still there.
