# WP-25 re-verification round 2 (wp25-rv2) - checklist
- [x] worktree .claude/worktrees/rv2-wp25 at 8b7ae75; signatures 12/12; owncheck CLEAN; merge-tree clean (f52e1241)
- [x] read the repair commits in full (65e0a88, 8843755, 7cf595e, b2248b6, 526f82c, 8b7ae75)
- [x] acceptance suites (light, browser), also on the merge with factory 3756b6c
- [x] verifier probes p1-p9 on HEAD
- [x] attack each fix F1-F10 from another side (verify2/a1..a9), 37 mutations (mutate.py, mutate2.py)
- [x] content boundary pass (strings, pictures)
- [x] reverdict.md / reverdict.json (FAIL: 1 bug, 4 minor); proposed fixes in verify2/proposed_fixes.diff
- [x] worktree removed
