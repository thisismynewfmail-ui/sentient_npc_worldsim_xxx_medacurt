# V1TXT builder checklist

Base: factory-next f43b66c (branch fp/v1txt created from it); factory-next 4bf2378 merged at 7877d06.

- [x] allow.txt first
- [x] read the rest: KIND.cocoon as merged, icons.js helpers, textures.js shape API, bmat.js, the suites that pin strings
- [x] kspec/cocoon.py: describe, touches; commit 5cbce99
- [x] captive_lines.py: LINES cocoon.* and THOUGHTS cocoon.* (same counts and moods); captive_mind.py WORDS, PAINS, P_DEVICE, EVENTS crack; commit cfffa83
- [x] devpanel.js: DESC.cocoon, neutral generic claustro, KIND_WORDS cocoon.*; commit b55c1b7
- [x] icons.js I.cocoon, textures.js sigil: redraw, render, read, iterate; commit 16e60f5
- [x] anchors.js COCOON gone; bmat.js RESIN_FRAG/resinB/resinF stay (the tracked design names them for 4 kinds to come), comment true; commit 7b94020
- [x] captive_mind.py HELD_IN/_held_in: "in the cocoon's bands" in every sentence that has her in or out of it; commit 87bb935
- [x] tests: lines (what never comes back, what she does say), captive_mind section, panel_client section 18 (panel, icon, sigil), devices fixture; 21 of 21 mutations caught; commits 87bb935, 093233b, ac0c2d6
- [x] merge factory-next (4bf2378, WP-31's stubs) signed 7877d06
- [x] note for WP-21b: runs/wp21b/from_v1txt.md (the v2 cocoon controls' strings)
- [ ] acceptance through hrun; [x] owncheck CLEAN (12 files); [x] signatures; [ ] clean worktree at the end
- [x] doc_delta.md; [ ] report.md, builder_report.json; StructuredOutput

## Runs on the merged tree (7877d06)
- panel_client timed rc 0; shaders browser rc 0; devices light rc 0
- registry light rc 1, 12 fails: 10 from the 33 stub rows (pins "14 v1 kinds"), 2 wall-clock under load -> proof on exports of 4bf2378 and ac0c2d6 running
- factory_client light rc 1, 2 fails: the arbour stub's pose names (WP-31), frame() cost under load -> timed rerun, and on the export of 4bf2378
