# wp13 post-merge fix: my notes (agent of the resumed 'fix' stage, started 2026-12-23 13:12Z)
Branch fp/wp13-r2 (worktree .claude/worktrees/fp-wp13-r2) from factory 3756b6cc. Scratch: out/wp13-rv/r2fix/. Logs: runs/wp13/logs/ (hrun tag wp13).
Work list: postverdict.json (4 findings) + from_coordinator_dec23.md (binding):
 - F1 junk records (devices.py) mine; F3 looks at every place (tests) mine; F4 guard (tests/test_hollow_registry.py) take factory-next's 3da8272 text;
 - F2: hand-off is fp/kitc's, wheel seats fp/wp18-r2's: do NOT touch chunk.py or TILE_V2. Mine only: optional no-walk branch of dev_basic.Dynamo.body_at, if right.
   Check once: git merge-tree --write-tree of my branch and fp/kitc into factory-next; say which checks read a tile WITHOUT g on purpose.
## Checklist
- [ ] confirm F1 (a)(b)(c) on trunk code
- [ ] F1 fix + test + mutations
- [ ] F2 optional: body_at's no-walk branch: judge
- [ ] F3 test + mutations
- [ ] F4 guard
- [ ] acceptance suites through hrun
- [ ] merge-tree with kitc into factory-next
- [ ] report.md section 'Post-merge fix', postfix_report.json, doc_delta

# Resumed 2026-12-23/24 (third agent of the 'fix' stage)
- Read: resume_note, last_steps, from_coordinator_dec24 (binding: merge factory-next first; only bug/boundary findings; minor ones go to later.md, one line each; do not polish), focus, postverdict, dark.md, decisions.md, plan 0-0.4/4/5/WP-13/WP-20.
- State found: fp/wp13-r2 at 3756b6cc, no commit of its own, clean; factory-next be88ae38 is 519 commits ahead, 0 behind.
