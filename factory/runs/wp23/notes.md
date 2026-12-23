# WP-23 Castes v2: working notes and checklist
Worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp23, branch fp/wp23. Base: factory-next f43b66c; merged since: 4bf2378, d6a9bea.
## Commits
bd65394 chore index | a2c2763 takeable everywhere | f17f2d6 v2 actions | f63debe merge | b0e5cd8 v2 minds | 94400aa crowns hear nerve + scream, HollowSettle | 143a88d merge d6a9bea
## Checklist
- [x] coordinator_notes, from_coordinator, from_coordinator_3 (10:40 UTC file), decisions, plan, audit, ECONOMY parts read
- [x] chores.py, interface.md (first version)
- [x] crews_v2, legs, handoff, call, called, still, seat, settle (written; handoff/call/called/seat/still/settle not yet run in a world)
- [x] alien_mind v2, background half (first live run of 12 units, 1200 ticks: no errors, 0.181 ms cpu a tick per alien)
- [x] holds v2: nerve line, scream, crown_order, serve hook (checks failed first)
- [ ] lure willingness + 0.1 x lexicon of the town (from_coordinator_3 item 3)
- [ ] test_hollow_castes2.py C1, C4-C8, D1 in a small world
- [ ] test_hollow_aliens.py: action names, 777 sections 2 and 5, 4242 section 8
- [ ] sling check cause (test_hollow_holds)
- [ ] HollowGoods re-test with pneuma 0
- [ ] from_kits.md when it comes (study.mimic, study.reflex readers)
- [ ] acceptance through hrun; owncheck; interface.md corrections; report.md, doc_delta.md, builder_report.json
## To say in the report
- Some runs were started directly, not through hrun: castes2 --unit / --only H, words, registry (small ones, up to 10:39 UTC). All later ones through hrun.
- test_hollow_registry.py showed 12 failures just before 94400aa was committed (51 kspec modules loaded, the 3 s bound); 0 failures right after merging d6a9bea, which brought the newer suite. Not looked into further.
- test_hollow_chores.py section K (service points): not my file; kitm mends it.
- town_watch.py (dev_lexicon.slip_factor / noted_slip): not my file.
