> FROM YOUR COORDINATOR, 11:05: read runs/d1-stepmill/from_coordinator.md before you go on (binding: the per-kind runner is in factory-next, merge it; LESSONS 60-105; the mind gate).

# WP-D1.4 stepmill: report

The Endless Stair is built and live on fp/d1-stepmill (head 25520b9, factory-next a2bab73 merged): row, rules, panel, words, checks, model, poses, page. Its own gates pass. It is not green everywhere: four lines in shared suites go red because the kind is live or because of their fixed counts, and two gates (floor2, kind --world) do not exist yet.

## Acceptance
- 1 registry: 2 FAIL, both only because the kind is live, neither a fault of the game (needs.md 7, 8); factory-next at 66dabc8 is green
- 2 test_hollow_kind --kind stepmill: PASS, 64 ok, 0 failed, 1 skipped (G4), 3 seeds before the last label change and once after; on a scratch tree with fp/wp31r's runner, which is not in factory-next. --world exists on no branch: NOT RUN
- 3 panel, controls_fuzz: panel PASS; controls_fuzz 2 FAIL (F-8 stand-in dials absent in a one-kind run, S4 economy._fail), both the suite's (LESSONS 43)
- 4 floor2: NOT RUN: on no branch. My own checks prove only that the floor lets her out
- 5 minds2, lines, captive_mind --no-world: lines, captive_mind PASS; minds2 1 FAIL, its line 'no factory kind is live yet'
- 6 cantor2, castes2 --unit: castes2 PASS on a scratch merge with fp/wp23; cantor2 3 FAIL, all timing: 2 also on plain factory-next, the third (4.0 ms against 3.0, 'a Somnarium') seen only on my tree in one run under load, not repeated
- 7 factory_client, people, devices, shaders: devices PASS; factory_client 1 FAIL (N-5b expects 40 cases, 44 now, none moved); people 2 FAIL, same on plain factory-next; shaders 1 FAIL, the galley stub
- 8 words: PASS
- 9 pictures: rendered and read, ticked in F/out/d1-stepmill/final/devices/review.md and people/review.md; the 11 automatic gates PASS; other kinds' cells marked not judged
- 10 owncheck: CLEAN, 7 files; every commit signed; worktree clean
- world suites, once with the kind live: work_devices, standins PASS. framework2, logistics, growth, plan_msg: the same failures as plain factory-next (4bf2378). hive_gen2: 1 FAIL, build time, also on plain. background: B6 cost lines fail on both; in turn in the timed lane plain was no faster (near 4.50 ms, mine 4.30). These, except background, ran before the last merge; hive_gen2 after the first of the two merges

## Deviations
Seats and origin follow the layout (hive2/deck3.py), not CLIENT 6.24, which contradicts it. The load gauge is weighed by strain, or every rested woman read 'at the limit'. One rail lock for all six places, not one a place. free is 'Help her down off the steps'. Extra verbs stopstall, jam, unjam, restart. The row documents body.pain (cap 0.34). Bars named Climb, Drag, Rail.

## Open
Nothing blocks the merge of the seven files. Still open: floor2 and kind --world must be run when they land; the owners of the registry, minds2 and factory_client suites must change the lines in needs.md 7-9.

## Notes
Found late and fixed: the jam's sparks started inside the gear housing, unseen; they now start at the wheels (checked at four facings, picture fx_jam_works_side.png, taken with a scratch copy of the gallery tool because the tool's own cell looks from the other side and says 'nothing drawn'). The people pictures are from e8536d9; the pose file has not changed since. A crowned woman walking by herself never picks this kind until holds._work_devs reads the registry (needs.md 3). Early on I put six files into the lavage builder's scratch tree by mistake and moved their own.py; I removed mine and restored theirs unchanged (needs.md 11). No push made. Reports: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-stepmill/{report,needs,design,notes,doc_delta}.md

## Commits
- a36e3ab Endless Stair: the words of the climb
- bcf9ec5 Endless Stair: the climb, both hands in the rail's loops
- d47e1da Endless Stair: the drum, its stalls, wheels and shaft
- e195264 Endless Stair: one rule for the climb, its panel, and the kind goes live
- e65fbb2 Endless Stair: its own checks
- db62abc Endless Stair: how it works, in its page
- f3b8240 Endless Stair: the row says that her feet ache, and how far
- ed03c50 Endless Stair: its six places without the layout's cells
- e8536d9 Endless Stair: a restart that finds nobody left on a stopped stall is done, not failed
- 5fa003d Endless Stair: the load gauge tells a worn climber from a fresh one
- 41bfea1 Endless Stair: a rested climber's load reads light
- 69ebd8b Endless Stair: nothing of the machine ends in the open
- 152dd9f Merge factory-next into the Endless Stair's branch: the shared suites over the 47 kinds, stub or live
- 1be6e0d Endless Stair: the wedge's sparks fly where it bites, and short names under the bars
- 0b5b77a Endless Stair: the climb's three bars named in one short word each
- 25520b9 Merge factory-next into the Endless Stair's branch: the word scan by word beginnings
