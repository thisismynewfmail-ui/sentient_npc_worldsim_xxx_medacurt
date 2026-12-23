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
- [x] "before" numbers on HEAD (a8g goods, a8 all pairs, a8b rims, a8e turns, a5 map, a5b, a9 courtyard)
- [x] 1 the swell: the tube's own wall, rings along the path (conduits.js), tests on real plans
- [x] 2 the map: the title kept clear, a clashing stair label moved before it is dropped
- [x] 3 wells: the column is not open to the surface; courtyard + grate checks
- [x] 4 stale words, shardGeo, docstring, the missed mutations
- [x] 5 clock checks made robust
- [x] mutations: the 8 missed, and my new guards
- [x] pictures before / after (straight, bends, narrow, wide; map); content gate
- [x] acceptance suites; merge with factory; owncheck; signatures
- [x] report.md section 9, doc_delta.md, repair2_report.json

State 11:50 (nothing committed yet; edits in the worktree):
- conduits.js: ownWay (branch tails), skinOf (tube rings as drawn), tripPath with legs + heap, swallowRows, _caps/_swallow/_swellMesh, _fromNear; shardGeo gone; stale words fixed
- decks.js: WELL_OPEN 1 (P.surf - WELL_OPEN)
- map.js: title box first in `taken`, four places for a stair's label, marks (stairs, column) avoided
- tests/test_hollow_decks.py: out.swallow (new), wells near/court/late/fall, knotMat, farDecks, edge/near/crowd labels, least-of-N clocks
- rep2/head = scratch copy of 8b7ae75; q1_swallow.mjs = probe on real plans; suite_both.sh = suite on new and old code

Resumed after the stop: all of it done and committed (tip 8150797); probes and pictures in repair2/.
