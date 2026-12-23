# V1TXT builder checklist

Base: factory-next f43b66c (branch fp/v1txt created from it).

- [x] allow.txt first
- [ ] read the rest: KIND.cocoon as merged, icons.js helpers, textures.js shape API, bmat.js, the suites that pin strings
- [ ] kspec/cocoon.py: describe, touches; commit
- [ ] captive_lines.py: LINES cocoon.* and THOUGHTS cocoon.* (same counts and moods); captive_mind.py WORDS, PAINS, P_DEVICE, EVENTS crack; commit
- [ ] devpanel.js: DESC.cocoon, neutral generic claustro, KIND_WORDS cocoon.*; commit
- [ ] icons.js I.cocoon, textures.js sigil: redraw, render, read, iterate; commit
- [ ] anchors.js COCOON, bmat.js RESIN_FRAG/resinB/resinF: remove if nothing references them; commit
- [ ] tests: what never comes back (lines), persona/words/pains/describe/touches (captive_mind), panel tables (panel_client), icon and sigil; mutations; commit
- [ ] merge factory-next if it moved
- [ ] acceptance through hrun; owncheck; signatures; clean worktree
- [ ] report.md, doc_delta.md, builder_report.json; StructuredOutput
