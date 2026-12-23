# WP-16 re-verification (round 2): FAIL

Verified fp/wp16 at e0358b9 (base 380301b) and merged with factory 3756b6c. All findings of the first verdict that are WP-16's are fixed at the root. The FAIL rests only on the one new minor defect, which no path in the game reaches today; the coordinator may judge it a follow-up, since the branch is already in factory-next. Notes, no change required: (a) _let_go_all's docstring still says she is freed at ESCAPED_R, the code frees her out of the walls; (b) a woman in the world while the gate's chunk is not loaded has no captive route until it loads; (c) on this base the manager still runs v1's beat, so growth.step is driven by the tests. Probes: runs/wp16/verify2/; logs: runs/wp16-rv2/logs.

## Findings
- **minor** New in the repair: a failing hive whose crew is back 'stirs' with every machine switched off for good. _fail sets dev['on'] = False on every device; _stir clears the failing state, the slack and lists the fallen doors as walls, but never restores dev['on']. Nothing else does it either: on this branch economy.resume has no caller and only _renew (a regrowth after a break) sets it. The hive is alive and crewed, but all its devices stay dead. U10's stir check does not look at the devices. Today no path in the game brings a unit back to life (growth's own docstring: 'an admin's'), so this is latent, not a live fault; the seven old findings do not depend on it.
  - Evidence: runs/wp16/verify2/probe_beat_fail.py, log runs/wp16-rv2/logs/125556_2797_probe_beat_fail.log: 'FAIL stir: running devices before 74, two game days after the crew is back 0 (dead None)'. growth.py _fail ('dev["on"] = False') against _stir (no 'on'); the same in factory-next (90af7d5a), where fp/wp16 is already merged.
  - Fix: In _fail record which devices it switched off (e.g. dec['off'] = ids that were on) and in _stir set those that are not broken back to on (and _touch them), leaving off the ones already off; drop the key in _silent. Add to U10's stir check: the devices that ran before the fall run again, one that was off before stays off. Or remove _stir and its claim if a crew can never come back.

## Checked
- Finding 1 (women locked in at dormancy): fixed at the root. W6 on seeds 4242, 31337 and (merged with factory) 777: 21/21, 26/26, 25/25 women free on their own feet, 0 dead, 0 of 88 door cells standing (seed 4242), silent only after the last. Own probe, unlike W6: at night (failing from 0.1 h) and by day, player deep on deck 3, world saved and reloaded mid-fall, seeds 4242 harvest / 777 choir: 21/21 free in 261 s, 24/24 in 251 s, none dead or held, no errors
- Finding 1 under the real beat2 (stand-ins), beats of 1, 20, 120 and 1200 s, with and without a JSON reload, 4 pending moves outstanding: nobody held at any beat's end, all free, then silent
- Finding 2 (gallery stand): the old probe now shows her off the stand and loose; W6 the same; reverting to H.s.display turns U10 red
- Finding 3 (CAP_GROW): the old probe gives 2 looms; 20 game days of plans in three variants never pass 2 of a kind; mutation red
- Finding 4 (order of scarce materials, payment time): 0 of 15 scenarios differ, paid_t 6200; both mutations red
- Finding 5 (false escape log): one 'falters' line, then one 'got away' per woman when she leaves; no alarm; mutation red
- Finding 6 (economy.mult clamps after the fault factor): rightly declined, economy.py is not WP-16's file; still open in factory and factory-next, for the coordinator
- Finding 7 (W2 seed): seed 31337 passes
- 7 of 7 of my own guard mutations red
- owncheck CLEAN (2 files); all 15 commits signed with attribution; merge with factory 3756b6c clean
- The removed U10/W5 dormancy checks asserted the old free-in-place behaviour and are replaced by stronger ones; no other coverage dropped
- Boundaries: the new log lines, names and comments read; no forbidden content, nothing locks or holds a woman in a failing hive

## Runs
- test_hollow_growth.py full, branch, seed 4242: ALL OK, 125 s (125510_2362)
- test_hollow_growth.py --world 31337, branch: ALL OK (125715_3274)
- test_hollow_growth.py --world 909, branch: not a result: no v2 hive could be founded on that seed (setup, 125857_2361)
- test_hollow_growth.py --unit and --world 777, merged with factory: ALL OK (125655_3091, 130219_5594)
- verify/probe_caps_slices.py: all ok (125513_2422)
- verify/probe_dormant_stand.py: 1 FAIL, outdated expectation: it wants the hive silent at once, it now fails first; the woman is off the stand (125515_2452)
- verify/probe_dormant_world.py: 2 FAIL: the same outdated expectation; and woman B's captive route to the gate not found in that probe, which I did not trace to a cause (it loads chunks by hand; a door in an unloaded chunk counts as shut). With normal chunk loading deck-3 women walked out in every W6 run and both own world runs (125534_2654)
- verify2/probe_beat_fail.py: 11 of 12 ok, 1 FAIL: the stir (125556_2797)
- verify2/probe_world_fail.py 4242 harvest 21 / 777 choir 8: all ok (125936_4590, 130100_4813); a first run was stopped, my probe did not call growth's beat
- economy, logistics, words, v1 pin, hivetwin --self-test, merged: rc 0
- test_hollow_registry.py: 2 timing FAILs merged, the same 2 on the factory base, under load
- test_hollow_background.py (B6), timed lane, base vs merged: base 4 of 6 runs pass, merged 4 of 7; all fails are timings on a loaded machine; the last four alternated pairs: merged 4 of 4, base 3 of 4. Merged also failed once on the light lane. The merged far beat reads somewhat dearer (about 5.4-6.5 against 4.1-7.5 ms mean)
