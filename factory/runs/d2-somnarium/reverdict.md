# d2-somnarium: re-verdict, round 2

**FAIL** (branch head 34730a59)

## Findings

1. **bug** S3 is only half fixed. In a hive with the kinds live today, rested women on no roster are still sent into the beds, can still lie there for days, and with no berth or shelf free are sent from one Somnarium to another, or back into the same one. The row's own exit is now right, but its new entry rule has no effect on this path. The remaining cause is in shared alloc.py; the repair report calls the finding fixed and needs.md does not mention it. The page states the opposite: 'never to another bed of the ward'.
   - Evidence: Probes in runs/d2-somnarium/verify/ (set TREE to the branch), stand-in hive, 5 days. rv2_t5.py with Keepers present: 20 of 49 entries had strain 0 (women from berths, cradles, the Memory Loom), and w5 lay there 56.2 gh at strain 0; without Keepers 26 of 52 entries and 84.0 gh. rv2_t3.py names the moves: 'w5 from berth, needed, strain 0.0'. rv2_t2.py: w5's exit ('shelfward','berth','somnarium') is listed at every sampled decision from her sixth hour on, but alloc._exit_list sorts by (prio, nid) and about 2 background moves a decision go to other women first. rv2_t4.py: with no holding place free, a strain-0 woman in 'som' is moved to 'som2', or to 'som' itself. Cause: alloc._with_rest appends every rest kind, the kind she is leaving included, and _best_dest checks entry gates for working kinds only. Making the entry rule None leaves the kind's suite green.
   - Fix: Shared code, for needs.md and the coordinator: in _with_rest leave out the kind she is leaving; in _best_dest honour a rest or recovery kind's own entry rule; order equal-priority exits by how long they have been due, not by nid. In the package: correct the page's sentence until that lands, and add a check through the real allocator that a strain-0 woman from a berth is not sent in and that a rested one does not move between two rows when no berth is free. If it must hold without the shared fix, let the kind's own unwatched lead-off also take rested women on no roster to a free holding place.

2. **bug** S10 is still open: kindspec.recovery_for ignores the generation and puts the Somnarium first when no vital is known. It is shared code outside the seven files and the repairer reported it correctly, but the row must not go live in the shared tree without it.
   - Evidence: factory-next edca05be, kindspec.py:1367 has no check of SPECS[k]['gen']. p_plan.py on the branch: recovery_for(None) = ('somnarium','cradle','berth'). test_hollow_registry.py: 3 FAIL lines on the branch, 0 on factory-next (recovery_for; dump_kindspec JSON; kindspec imports life.mind through _event).
   - Fix: Coordinator: apply the three kindspec/dump_kindspec changes proposed in needs.md with or before this merge, then rerun the registry and cantor2 suites.

3. **minor** The 'one nightmare a night' limit has no test. At normal speed it is the limit that matters, since the 90 real-second floor alone would allow far more; the kind's checks cover only 20x and 60x.
   - Evidence: Replacing 'now - r["nm"] >= NIGHT_S' with 'True' in dream() leaves test_hollow_kind.py --kind somnarium green (175 ok, 0 failed). The branch itself behaves: with fear held at 0.9 for a day at 1x she has 3 nightmares, one a night.
   - Fix: Add a 1x check to _nights: fear held high for one day gives at most 3 nightmares; confirm it goes red without the limit.

## Checked, in order

- S1, S2: beds belong to group (n-1)%3; p_bell2 gives due 1 and the shift event for the group alloc.rosters puts to bed. With Keepers in the stand-in hive all rostered sleepers who left did so within 8.4 gh, 37 of 37 call-ups woke someone. Mutations of the group rule and of the lead-off go red
- S4: p_fear60 at 1x, 20x and 60x: fear falls every day, one nightmare at most in the two women listed
- S5: p_forget: 211 real memories kept over ten days, three dream memories at most
- S6: castes2 40 checks and floor2 8 checks pass in a scratch merge with fp/wp23 and fp/wp28
- S7: p_misc2: nothing logged when nobody on a roster woke
- S8, S9, C10: strings reworded; all lines, thoughts, persona, panel text and the page read, no boundary problem found (the one false sentence is in finding 1)
- C1: seven states drawn as seven bodies on the holds sheet, eyes shut asleep, head raised on waking; all neutral and clothed
- C2, C3: check_fit.py, four beds, five heights (1.50 to 1.92 m), four outfits, six modes: no solid part inside a body. Remaining lines are the skirt lying on the hide (dark shell up to 12 cm2) and the soles line, which a lying woman cannot pass. The repairer's copy of the tool differs only in the lying flag and her hip position
- C4: whisperers turn to each other (sketch in talk mode; Node check)
- C5: one backbone carries beds, fringe and clock; the grey slab under the first bed is the block the gallery draws, not part of the model
- C6: beds, crest and fringe are legible at night and empty; at 30 m dim but readable. Accepted
- C7, C8, C9: hand drops on st.cut, beacon follows sleepers, dim and power (code and Node checks); panel chips and empty bed read in the pictures
- Budgets: 5 draws, 7,928 of 8,000 triangles near; 2,922 far; largest light step 0.2
- Ownership clean (7 files); all eight commits signed with the required attribution; no check found weakened

## Tests

- test_hollow_kind.py --kind somnarium, FUZZ_SEED 11, 7771, 90210: pass
- panel, lines, words, devices, shaders, minds2, captive_mind --no-world, people --no-browser, saves, creative, standins: pass
- castes2 --unit and floor2, --kind somnarium (scratch merge): pass
- test_hollow_registry.py: 3 FAIL on the branch, 0 on factory-next; see finding 2
- test_hollow_factory_client.py: 1 FAIL on the branch (pose not in HOLD_KINDS), 0 on factory-next; the needs.md explanation, that the suite does not import poses_all.js, was not re-proved
- test_hollow_controls_fuzz.py --kinds somnarium: 1 FAIL, S4: economy has no _fail; same on factory-next with --kinds cradle
- test_hollow_cantor2.py, timed, one run: 4 FAIL: purity (life.mind), two A12 speed lines (4.2 and 4.0 ms of 3.0), total time. Not rerun on factory-next by me; the first verdict and the repairer report the speed lines there too
- check_pose.py, check_mind.py, devkit client run.py: pass
- check_fit.py, slots 0-3: 2 FAIL lines each: skirt on the hide, soles; judged tool limits
- hollow_devices_gallery.mjs --sheets all, 900x675: every gate passes but the hue gate: 168, off by 50 from the declared palette
- hollow_people_gallery.mjs --only holds: rendered; the seven Somnarium rows read
- mutations (6): 4 red (one of them, the nightmare floor set to 0, only by a ZeroDivisionError in the test itself, so it proves little); 2 stayed green: the once-a-night limit and the entry rule

## Notes

The model, pose, panel, words and shift change are fixed. The verdict is FAIL because the package's own rule, 'never a non-labour woman kept here', does not hold in a live-registry hive, and because S10 is open; both causes are in shared code (alloc.py, kindspec.py), so the repairer can only route them, correct the page and add tests. The Keeper figures come from the stand-in hive with has_caste forced true, not from Keepers walking. Not covered: no real session was run by me, so a shift change in a running game is still unproven (the repairer reports eco.shift is None there); machine, hive and looks tabs were not seen as pictures. The hue gate stays red: every light of the kind is blue in the code, and the repairer's explanation (it averages the hive-green lit surfaces) is plausible but I did not measure it. Nothing was committed to the package's branch.
