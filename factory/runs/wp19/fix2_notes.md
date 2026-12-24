# WP-19 post-merge fix - notes (agent of Dec 23, 13:14 UTC on; tag wp19)
Worktree .claude/worktrees/fp-wp19-r2, branch fp/wp19-r2 from factory 3756b6cc. My probes: runs/wp19/fix2/. Pictures: out/wp19-rv/fix2/.
## Checklist (coordinator's from_coordinator_dec23.md is binding)
- [ ] merge fp/wp18-r2 (--no-ff, signed, attribution) - findings 1, 2, 4 are repaired there; merge again when it moves
- [ ] 3 women drawn by nobody at the hand-over (patch 2 of the re-verifier: judge)
- [ ] 5 `shut` on her own model: take factory-next's text (198c9087, fp/kitc)
- [ ] 6 hair cap / head coplanar  - [ ] 7 shoes under the ground
- [ ] 8 joined suite test_hollow_crowd_manager.py
- [ ] (9) kick place (6_kick_place.patch): judge
- [ ] each: fails before, passes after, a mutation turns it red
- [ ] acceptance suites through hrun
- [ ] git merge-tree factory-next fp/wp19-r2 clean, or merge_notes.md
- [ ] doc_delta.md names the new suite; report.md 'Post-merge fix'; postfix_report.json; worktree clean
## Log
Wed Dec 23 13:14:04 UTC 2026
- 13:14 merged fp/wp18-r2 19e93454 as 7aadb364
## Second agent (resumed Dec 23, 23:50 UTC; machine restarted 23:37, quiet)
- binding now: from_coordinator_dec24.md (base = factory-next be88ae38, dark.md v2 rules, only bug/boundary count, minor -> later.md; threads boundary first; conflict only in tests/test_hollow_factory_client.py, keep both sides).
- fp/wp18-r2 is being finished in parallel by its own agent (d09a278f at 23:50:22): it also merges factory-next. Plan: take ITS merge of factory-next when it is there (one resolution of the shared conflict), else make my own.
- uncommitted at the stop: tests/test_hollow_crowd_manager.py = the re-verifier's file as it was (untracked copy).
- 23:53 merged fp/wp18-r2 05cad8a4 (holds factory-next be88ae38) as 08a94d6e (signed). Against factory-next the branch differs only in devices.js + test_hollow_factory_client.py (WP-18's).
- STATE of the findings on the merged tree: 1 (threads) is STILL OPEN: tether.js is WP-19's, WP-18 only prepared devices.js haloOf(..).on and left runs/wp18/fix2/tether_filaments.patch for me. 2 (wheel) + 4 (broken) are in the merge. 5 (shut) came with the trunk (198c9087). 3, 6, 7, 8 + kick place: mine.
- plan: apply tether_filaments.patch -> own proof; hand-over in standins.js (one set `_drv`, both directions in flush); boxes; kickAt by the manager's rule; joined suite; mutations; suites; sheets re-rendered.
