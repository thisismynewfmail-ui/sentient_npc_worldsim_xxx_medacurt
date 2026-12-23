# WP-31 half two (wp31r): the per-kind runner - working notes and checklist
Base: factory-next f43b66c (Dec 23). Worktree .claude/worktrees/fp-wp31r, branch fp/wp31r.
Files of mine: tests/test_hollow_kind.py, tests/kinds/__init__.py, tests/kinds/specs.json (real layout specs, written by --respec).

## Checklist
- [x] coordinator notes, plan (WP-31, 0-0.4, 2.0, 4, 5, 9, D1, D3), decisions, economy_minds 11, map_tests 9, devices/kindspec/economy/panel/growth/background read
- [x] allow.txt, notes.md
- [ ] interface.md (first version)
- [ ] tests/kinds/__init__.py: Ctx, Bed, Her, Panel, chores, twins, specs
- [ ] tests/test_hollow_kind.py: U1 U2 U3 U4 U5 U6 U7 U8 U9 U-E U-W U-C U-M G1 G4 G5 + own checks; --kind --only --live --all --list
- [ ] --world
- [ ] mutations: every check turned red by a broken copy of a v1 kind (--self-test)
- [ ] --all green on the 14 v1 kinds; --live under 30 s
- [ ] merge factory-next if it moved, test_hollow_words.py / test_hollow_registry.py
- [ ] owncheck, report.md, doc_delta.md, builder_report.json, worktree clean

## Decisions (mine)
- The runner puts nothing per kind in itself; what only a kind can say (how to bring on a rare event) is REACH in its own module.
- Skips are the runner's alone and always print their reason; a module cannot skip a generic check.
- U2's "documented" = the row's med table; what the body model itself draws from those fields is computed on a halted twin that is given them.
