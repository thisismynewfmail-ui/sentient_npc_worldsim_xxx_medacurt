# WP-31 half two (wp31r): the per-kind runner - working notes and checklist
Base: factory-next f43b66c (Dec 23). Worktree .claude/worktrees/fp-wp31r, branch fp/wp31r.
Files of mine: tests/test_hollow_kind.py, tests/kinds/__init__.py, tests/kinds/specs.json (real layout specs, written by --respec).

## Checklist
- [x] coordinator notes, plan (WP-31, 0-0.4, 2.0, 4, 5, 9, D1, D3), decisions, economy_minds 11, map_tests 9, devices/kindspec/economy/panel/growth/background read
- [x] allow.txt, notes.md
- [x] interface.md (first version)
- [x] tests/kinds/__init__.py: Ctx, Bed, Her, Panel, chores, twins, specs
- [x] tests/test_hollow_kind.py: U1 U2 U3 U4 U5 U6 U7 U8 U9 U-E U-W U-C U-M G1 G4 G5 + own checks; --kind --only --live --all --list
- [ ] --world
- [ ] mutations: every check turned red by a broken copy of a v1 kind (--self-test)
- [ ] --all green on the 14 v1 kinds; --live under 30 s
- [ ] merge factory-next if it moved, test_hollow_words.py / test_hollow_registry.py
- [ ] owncheck, report.md, doc_delta.md, builder_report.json, worktree clean

## Decisions (mine)
- The runner puts nothing per kind in itself; what only a kind can say (how to bring on a rare event) is REACH in its own module.
- Skips are the runner's alone and always print their reason; a module cannot skip a generic check.
- U2's "documented" = the row's med table; what the body model itself draws from those fields is computed on a halted twin that is given them.

## 11:10 (after c6ac9db, merge 7adb5dd)
- [x] runner fixes 1-12 (REACH woman/bed, tended machines, whole-machine rates, tables, water, find rows, session ends, settled lines)
- [ ] SOUND / CASES for them in _broken.py; --self-test whole
- [ ] --world: tests/kinds/_world.py (F6, prefill/Cantor, 30 s, chore, away and back, release, own world()), its own broken copies
- [ ] LESSONS 110/111: at her stop (and eased) her load never rises, and no player's verb sets it going again: generic check (U2/U-E)
- [ ] check_mind.py: decide
- [ ] interface.md, report.md, doc_delta.md, builder_report.json
- Direct quick runs before 11:01 went past hrun (nice 5, a few s each): say so in the report; everything through hrun since.

## 12:08 (merge eaddeb0 = factory-next ecde7dd; five files changed on top, not committed)
- [x] MIND (check_mind.py's rules asked of the suites that own them), U-S, U4's watch, --world, --self-test --world, the builders' 13 requests, broken copies for all of it
- [x] the merged framework followed: effects/verbs asked of the kind, rule path `world`, dials set where the rules read them, places kept (slot_ok), a husk
- [x] interface.md second version (12:05)
- [ ] light batch (live7, live12345) and heavy batch (world3, self, farm): read, sort, repair
- [ ] commit (allow.txt: _mind.py), READY.md line
- [ ] --live --world; --self-test --world; time of it
- [ ] full --self-test on the final state
- [ ] acceptance through hrun from the worktree: --all, --live, words, registry; merge factory-next again; owncheck
- [ ] report.md, doc_delta.md, builder_report.json, clean worktree
