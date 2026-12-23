# WP-25 re-verification round 2 (wp25-rv2) - checklist
- [x] worktree .claude/worktrees/rv2-wp25 at 8b7ae75; signatures 12/12; owncheck CLEAN; merge-tree clean (f52e1241)
- [x] read the repair commits in full (65e0a88, 8843755, 7cf595e, b2248b6, 526f82c, 8b7ae75)
- [x] acceptance suites (light, browser), also on the merge with factory 3756b6c
- [x] verifier probes p1-p9 on HEAD
- [x] attack each fix F1-F10 from another side (verify2/a1..a9), 37 mutations (mutate.py, mutate2.py)
- [x] content boundary pass (strings, pictures)
- [x] reverdict.md / reverdict.json (FAIL: 1 bug, 4 minor); proposed fixes in verify2/proposed_fixes.diff
- [x] worktree removed

# WP-25 repair round 2 (repairer) - checklist
Base: 8b7ae75 on fp/wp25; factory tip at start 3756b6c; outputs in out/wp25/rep2/
- [x] papers, reverdict, all of conduits.js / decks.js / map.js _drawDecks / test_hollow_decks.py read
- [x] verifier's probes read (verify2/*)
- [ ] "before" numbers on HEAD (a8g goods, a8 all pairs, a8b rims, a8e turns, a5 map, a5b, a9 courtyard)
- [ ] 1 the swell: the tube's own wall, rings along the path (conduits.js), tests on real plans
- [ ] 2 the map: the title kept clear, a clashing stair label moved before it is dropped
- [ ] 3 wells: the column is not open to the surface; courtyard + grate checks
- [ ] 4 stale words, shardGeo, docstring, the missed mutations
- [ ] 5 clock checks made robust
- [ ] mutations: the 8 missed, and my new guards
- [ ] pictures before / after (straight, bends, narrow, wide; map); content gate
- [ ] acceptance suites; merge with factory; owncheck; signatures
- [ ] report.md section 9, doc_delta.md, repair2_report.json
