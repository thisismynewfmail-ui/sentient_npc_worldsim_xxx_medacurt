# WP-14r3 verifier - checklist (resumed Dec 23)
- [x] coordinator notes, builder report, plan pointers, decisions.md, postcheck.md read
- [x] fresh worktree .claude/worktrees/v-wp14r3 at de54ee0; signatures, attribution, owncheck (factory now / 380301b / 8b5c1c3) clean
- [x] scratch merge with factory 3756b6c: out/wp14r3-v/run2/merge (clean, no conflicts)
- [ ] acceptance x10 town_watch (branch) + merged tree; plan_msg, hollow, npc_life, npc_states, route, creative, smoke, words
- [ ] merge checks against in-flight branches that touch npcs.py / manager.py / test_hollow_town_watch.py
- [ ] mutations (my own set)
- [ ] probes: VA..VF rerun; VC race (birth for one taken meanwhile); loose captive out of the world; save/reload while waiting; devices.py pauses
- [ ] verdict.md, verdict.json; remove worktree
## Results as they come (Dec 23 session)
- town_watch HS=1 rc0 (085253_9552), HS=2 rc0 (085714_20893); words rc0 on the branch (085845_23951) and on the merged tree (090338_5372)
- v_birth_probe2 (090416_7146): P1 as built FAIL: abduct_record while a town job is out -> birth at the merge while HELD in the hive (n1019), her
  index preg still due -> a 2nd child (n1020) once clear. P1c (birth branch skipping ax): 0 while captive, 1 once clear. P2, P6, P5 ok.
- doc_delta entry 2 + report note 3 + birth_waits docstring: "update_held runs no body tick / never comes due there at all" is FALSE:
  devices._body -> b.tick for every non-stasis kind; VD: released from a frame with due 583.3 <= now 590.3
- test: mom of sec_birth_clear picked from young_folk (age >= 12) and aged to 28 if under 18 -> evidence run v_tw_ages.py (HS=3 line)
- base game (not this branch): sync_record rebuilds index preg from the stale n.d["body"] (nopreg's notes) -> v_birth_probe3 S1-S3, branch and BASE_r2
- v_birth_probe2 P4, P3 ok (P3: after a save+load the waiting pregnancy is on her body, index preg None)
- v_birth_probe3 on the branch (091414_23627): S1-S3 ok -> NO double birth (_birth writes her full record: d["body"] fresh). S4 FAIL x2: a waiting
  mother who leaves the world: index preg gone (sync_record from stale d["body"]), record has it, 6 town jobs of 10 min bring no child.
- v_birth_probe3 on BASE_r2 (091843_11895): S1-S3 ok, S4 "fails" only because the base has no wait (child set in the pad at once) - so S4 is
  specific to the new wait: on the base she had her child (1), on the branch a waiting mother who leaves the world gets none in 6 town jobs.
- test_npc_life on the branch (092149_31877) rc 0, 513 s.
- plan 4.1: findings go BLOCKER/MUST/SHOULD/NIT there; the task's schema is bug/boundary/minor - use the task's.
- v_tw_ages (HS=3, 093654_27114): sec_minor_founded: n481 (f) 36.47 -> 15.00; then at the start of sec_birth_clear the FIRST woman of
  young_folk is n481, aged 15.0 -> the suite makes her 28 and gives her the pregnancy. Finding 3 confirmed.
- read all test diffs of the five older commits (489ee6d..8b5c1c3) line by line: nothing wrong; checks only added or made stricter.
- queue re-ordered 09:42 (plan_msg, probe4, test_hollow, smoke, route, creative, npc_states, probe4 U1 on base, birth-only x6, merged x2, HS7)
- probe4 = does she have a SECOND child when she comes back into the world after a background birth (record's pregnancy never cleared)?
- town_watch HS=3 on the branch via v_tw_ages (093654_27114) rc 0, 746 s, load 30-40. plan_msg (095052_12702) rc 0.
- Dec 19 hash seeds confirmed in out/wp14r3-v/done.txt: 1,2,3,4,5,7,11,13, unset x2 -> all rc 0 on de54ee0.
- v_birth_probe4 on the branch (095418_13452) rc 1:
  U1 (no hive at all): with child, saved, leaves the world; her town's life brings the child (1); index None, RECORD STILL PREGNANT; back in the
     world she has a second (2 in all) -> base-game bug (npcs._birth never clears a pregnancy in the record of a mother out of the world)
  U2 (waited in the pad, saved meanwhile): same, 2 in all.   U3 (sync_record's one line patched in): 2 in all.
  U4 (sync_record's line + _birth clearing the record): exactly 1.  => recommend BOTH lines, never the first alone.
  U1 on BASE_r2 queued (pre-existing?).
- mutations now in one world: v_tw_mut_live.py (queued). VM6 (pad not counted for the child's place) may survive the suite.
- factory still 3756b6c at 09:54; trunk's changes since 380301b: background, beat2, economy, logistics + their tests - no overlap.
- all 12 commits: gpgsig, both attribution lines, no .pyc, no model names outside the attribution (10:14).
- doc_delta anchors: 3 fragments found in runs/wp14/doc_delta.md (applied first), the npc-mind paragraph on the trunk; words suite scans neither testing.md nor npc-mind.md.
- registry on the merged tree: light 101505_30156 and timed 101651_17172 rc 1, only the two speed checks (1.5 s, 3 s) - the trunk alone
  (run2/trunk, timed 101905_14684) fails the same two under the same load -> the machine, not the branch.
- queue from 10:13: smoke_server (waiting since 09:59), then run2/v_batch.py one (mut_live, route, creative, npc_states), two (base probe4, merged
  town_watch via v_tw_ages, merged test_hollow); logs run2/batch/*.log.
- smoke_server on the branch (095911_25738) rc 0, 149 s.
- v_tw_mut_live in one world (run2/batch/mut_live.log, 869 s): control GREEN; VM2 RED x2; VM3 RED x3; VM4 RED x2; VM5 RED x2; VM6 GREEN (survives:
  the pad half of the child's-place rule has no check); VM7 (the hold loses her pregnancy) RED x3; control again GREEN.
  VM4's extra red (check 3) = she never left the pad: idle 89 ticks through nine walk orders, then no action for 611: every switch refused = held
  (hooks.switch_ok) -> most likely the hive took her from the pad (1 of 8 repeats in one world; 0 of 13 real suite runs of mine, 0 of 10+ of the
  builder's on de54ee0). checks 2 and 3 fail on `free` but do not print it. fp/nopreg ends it (she is pregnant there).
- in the real suite she is clear after 99-399 of the 700 ticks.
- batch one done 11:06: test_hollow_route rc 0 (75 checks), test_hollow_creative rc 0 (85), test_npc_states rc 1: one red, "and they see to it (['work'])"
  = the base game's clothing check, nothing in the branch's diff reaches it; the builder had it green twice. Rerun on the untouched trunk and again on
  the branch is in batch two (queued 11:06:24, log 110624_27374): base probe4 U1/U2, trunk npc_states, branch npc_states, merged town_watch, merged test_hollow.
- v_birth_geom (110928_1317, 111138_29848): 18 real v2 hives, the circle in front of the pad test holds every corner (30 blocks to spare), 0 of 60,000
  points each disagree. Also read: the stage is clamped at 1 while she waits; beam, sling and ship return before the look.
- verdict_build.py holds everything but the results of batch two (@@F2EV@@, @@F3EV@@, @@BP4@@, @@STATES@@, @@MTW@@, @@MTH@@).
- 11:59 interim verdict.md / verdict.json written from out/wp14r3-v/run2/verdict_build.py --interim (FAIL, 5 findings); final: same command without a flag once batch two is read.

## Repair 1 (13:00 UTC, Dec 23)
- [x] npcs.py: findings 1, 2, 5 committed; [ ] tests (ages, mother by her own data, pad half, sec_one_child) [ ] fails-before on out/wp14r3/base (de54ee0 + new test) [ ] mutations [ ] acceptance [ ] docs
