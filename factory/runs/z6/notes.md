# WP-Z6 checklist (builder)

- [x] read: coordinator notes, plan section, decisions, layout 0-21, hive2/*, hive_gen2, both tests, renderer, readers of hall names, halls brief
- [x] scratch copy of the untouched generator (out/z6/base, f43b66c) for the byte-for-byte comparison of variant 0
- [x] hive2/turn.py (a hall's own frame) + deck2/deck3/spots/people/tubes built through frames, variant 0 identical (30 plans, 0 differences) -> commit 0373fae; factory-next merged 380e54e (signed both)
- [ ] hive2/variants.py: places, forms, the table, seed -> variant; hive_gen2 arguments; plan["variant"] -> commit
- [ ] deck 2 arrangements read as pictures and ASCII, every size
- [ ] deck 3 arrangements, inner quadrants, sides
- [ ] the Long Throat's meander
- [ ] deck 1 forms (west wing turned, Keepers' Hall by the Paddock, the small hive's north gallery)
- [ ] tests: test_hive_gen2.py (variants, sample, --variants all, time), test_hollow_route.py loop
- [ ] siting cover contract, one world test per size on a non-zero variant
- [ ] needs.md, report.md, doc_delta.md (with ASCII plans), builder_report.json, owncheck, clean worktree
