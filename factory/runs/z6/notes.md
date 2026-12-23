# WP-Z6 checklist (builder)

- [x] read: coordinator notes, plan section, decisions, layout 0-21, hive2/*, hive_gen2, both tests, renderer, readers of hall names, halls brief
- [x] scratch copy of the untouched generator (out/z6/base, f43b66c) for the byte-for-byte comparison of variant 0
- [x] hive2/turn.py (a hall's own frame) + deck2/deck3/spots/people/tubes built through frames, variant 0 identical -> 0373fae; merge 380e54e
- [x] hive2/variants.py: places, forms, the table of sixteen, seed -> variant; hive_gen2 arguments; plan["variant"] -> 1b78c3d
- [x] tests: check o in test_hive_gen2.py, variant loop in test_hollow_route.py -> 143f55c; merge of factory-next 1418ad4 -> eab7b7f
- [x] medium plans of all sixteen read (ASCII, decks 2 and 3), no fault
- [x] test_hollow_ground --days on seed 3: failures are the first plan's too (ground_ab.log) -> seed 3 pinned, needs.md 9
- [ ] in the worktree, not committed: PINNED +3; rows printed as they come; sanguine_catwalk's frame; the Keepers' Hall behind the
      Paddock at its full size (13,45..20,63), ribs and niches in the first plan's rhythm; the build's time against fixed work
      (verbatim from fp/wp31s)
- [ ] matrix: small done on snap/d (only the Keepers' Hall's size and one timing under load failed); the nine changed variants again
      from snap/f; then medium, large (one size at a time)
- [ ] read the small and large plans (sheets/t2)
- [ ] WALK_MORE from the printed ratios, "(provisional)" out
- [ ] times: --quick, default, route quick/default/all
- [ ] regressions: site2, plan_msg, framework2, growth, decks, registry, kind; identity of variant 0 on the final code
- [ ] world_var.py in the heavy lane, once
- [ ] doc_delta.md again (numbers.json), needs.md, report.md, builder_report.json, owncheck, clean worktree, merge factory-next (edca05b+)
